"""文献检索智能体 / Literature Search Agent（step 5：真实检索 + 多源降级）。

作业2 图3 的 `AG1 文献检索智能体`，图4 工作流第 1–2 步（检索 → 筛选）。

一次运行做五件事：

1. **关键词批量检索**：按 ``DEFAULT_QUERIES`` 依次向多个源发请求；
2. **优先级降级**：OpenAlex → Semantic Scholar → arXiv → Crossref，某一源返回
   429/403/额度耗尽即标记 ``限流``，后续检索式直接跳过，不再死磕；
3. **引文滚雪球**：OpenCitations 取前后向引用 DOI → arXiv 批量 ``id_list`` 解析
   + Crossref 逐条解析（OpenAlex cites 不可用时的替代链路）；
4. **策展补充 + 中文手动导入**：``data/curated/*.json``（标准/白皮书）与
   ``data/inbox/*.csv|*.bib``（中文核心，由用户从知网导出）；
5. **配额选片 + 入库 + 报告**：按 200 篇与 7 类来源配额选片，写 SQLite，
   产出 ``data/retrieval/report-*.json``。

**不伪造**：配额不足时如实记录缺口（``quota_gap``），缺口按约定摊到
「期刊会议 / 预印本」（``redistribution``），原因写进 README 与综述「文献来源说明」。
三个在线源全挂时启用 ``local_mock`` 兜底（只读本地 9 篇种子），报告里标注 ``mock`` 来源。

命令行::

    python -m agents.literature_search --limit 200            # 正式入库
    python -m agents.literature_search --limit 200 --reset    # 清库重建（含 9 篇种子）
    python -m agents.literature_search --limit 20 --dry-run   # 只检索不写库
"""

from __future__ import annotations

import argparse
import asyncio
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry

REPO_ROOT = Path(__file__).resolve().parents[1]
CURATED_DIR = REPO_ROOT / "data" / "curated"
REPORT_DIR = REPO_ROOT / "data" / "retrieval"

#: 检索式：主题词 × 压缩词 × 场景词，覆盖 4 类方法分类学
DEFAULT_QUERIES: tuple[str, ...] = (
    "chain-of-thought compression",
    "chain of thought length control",
    "reasoning token reduction",
    "chain-of-thought pruning",
    "thought pruning reinforcement learning",
    "reasoning distillation compression",
    "latent reasoning continuous thought",
    "implicit chain-of-thought",
    "test-time compute efficiency",
    "adaptive reasoning length",
    "token budget reasoning",
    "agent context compression memory",
    "long-horizon agent context management",
    "overthinking reasoning LLM",
    "chain-of-thought faithfulness evaluation",
    "reasoning trace summarization",
    "survey chain-of-thought reasoning efficiency",
    "systematic review efficient reasoning large language models",
)

#: 作业配额的内部表示（键 = 本系统 source_type，值 = 目标篇数，合计 200）
QUOTA: dict[str, int] = {
    "期刊会议": 80,
    "综述": 30,
    "标准": 20,
    "中文核心": 30,
    "白皮书": 20,
    "专著": 10,
    "预印本": 10,
}

#: 缺口调配顺序：先摊到「期刊会议」，再摊到「预印本」（用户已确认的方案）
OVERFLOW_ORDER: tuple[str, ...] = ("期刊会议", "预印本")

#: 去重优先级：策展/手动 > 滚雪球 > 关键词检索 > 离线兜底
ORIGIN_PRIORITY: dict[str, int] = {"curated": 4, "manual": 3, "snowball": 2, "keyword": 1, "openalex": 1, "mock": 0}

#: 日志与报告里用的数据源中文名
SOURCE_LABEL: dict[str, str] = {
    "openalex": "OpenAlex",
    "semantic_scholar": "Semantic Scholar",
    "arxiv": "arXiv",
    "crossref": "Crossref",
    "opencitations": "OpenCitations",
    "local_mock": "local_mock 离线兜底",
}


@dataclass
class RetrievalReport:
    """检索报告（写进 ``data/retrieval/``，也是综述「文献来源说明」的数据来源）。"""

    generated_at: str
    target: int
    papers_in_db: int = 0
    added: int = 0
    kept_seeds: int = 0
    by_source_type: dict[str, int] = field(default_factory=dict)
    by_category: dict[str, int] = field(default_factory=dict)
    by_origin: dict[str, int] = field(default_factory=dict)
    quota: dict[str, int] = field(default_factory=lambda: dict(QUOTA))
    quota_gap: dict[str, int] = field(default_factory=dict)
    redistribution: dict[str, int] = field(default_factory=dict)
    queries: list[str] = field(default_factory=list)
    snowball_seeds: list[str] = field(default_factory=list)
    requests: int = 0
    cache_hits: int = 0
    candidates: int = 0
    selected: int = 0
    skipped_existing: int = 0
    manual_import: dict[str, Any] = field(default_factory=dict)
    curated_files: list[str] = field(default_factory=list)
    source_stats: dict[str, int] = field(default_factory=dict)
    source_health: dict[str, str] = field(default_factory=dict)
    snowball_refs: int = 0
    snowball_backward: int = 0
    snowball_forward: int = 0
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "target": self.target,
            "papers_in_db": self.papers_in_db,
            "added": self.added,
            "kept_seeds": self.kept_seeds,
            "by_source_type": self.by_source_type,
            "by_category": self.by_category,
            "by_origin": self.by_origin,
            "quota": self.quota,
            "quota_gap": self.quota_gap,
            "redistribution": self.redistribution,
            "queries": self.queries,
            "snowball_seeds": self.snowball_seeds,
            "requests": self.requests,
            "cache_hits": self.cache_hits,
            "candidates": self.candidates,
            "selected": self.selected,
            "skipped_existing": self.skipped_existing,
            "manual_import": self.manual_import,
            "curated_files": self.curated_files,
            "source_stats": self.source_stats,
            "source_health": self.source_health,
            "snowball_refs": self.snowball_refs,
            "snowball_backward": self.snowball_backward,
            "snowball_forward": self.snowball_forward,
            "notes": self.notes,
        }


def _tally(values: Any) -> dict[str, int]:
    """按值计数（``None`` 记作「未知」），保持插入顺序。"""
    counts: dict[str, int] = {}
    for value in values:
        key = str(value or "未知")
        counts[key] = counts.get(key, 0) + 1
    return counts


def _looks_relevant(record: dict[str, Any]) -> bool:
    """标题级筛选：复用检索阶段的主题词判定，保证与 step 5 同一口径。"""
    from tools.academic_search import RetrievedPaper, is_relevant

    paper = RetrievedPaper(
        external_id=str(record.get("id") or ""),
        title=str(record.get("title") or ""),
        authors=list(record.get("authors") or []),
        year=record.get("year"),
        abstract=str(record.get("abstract") or ""),
    )
    return is_relevant(paper, allow_topic_only=True)


def _select_by_quota(papers: list[Any], *, target: int) -> tuple[list[Any], dict[str, int], dict[str, int]]:
    """按来源配额选片；某类不足时把缺口按 ``OVERFLOW_ORDER`` 摊掉。

    返回 ``(选中的文献, 实际各类数量, 调配记录)``。选片后若超过 ``target``，
    从数量最多的类里回退，保证「篇数」与「分布」自洽。
    """
    buckets: dict[str, list[Any]] = {name: [] for name in QUOTA}
    for paper in papers:
        buckets.setdefault(paper.source_type, []).append(paper)
    for items in buckets.values():
        items.sort(key=lambda item: (item.citation_count, item.year or 0), reverse=True)

    chosen: dict[str, list[Any]] = {name: buckets.get(name, [])[:cap] for name, cap in QUOTA.items()}

    gap = target - sum(len(items) for items in chosen.values())
    redistribution: dict[str, int] = {}
    for name in OVERFLOW_ORDER:
        if gap <= 0:
            break
        pool = buckets.get(name, [])[len(chosen.get(name, [])):]
        extra = pool[:gap]
        if extra:
            chosen.setdefault(name, []).extend(extra)
            redistribution[name] = len(extra)
            gap -= len(extra)

    while sum(len(items) for items in chosen.values()) > target:
        biggest = max(chosen, key=lambda key: len(chosen[key]))
        if not chosen[biggest]:
            break
        chosen[biggest].pop()
        if biggest in redistribution:
            redistribution[biggest] = max(0, redistribution[biggest] - 1)

    selected = [paper for items in chosen.values() for paper in items]
    counts = {name: len(items) for name, items in chosen.items()}
    return selected, counts, {key: value for key, value in redistribution.items() if value}


def retrieve(
    *,
    target: int = 200,
    limit: int | None = None,
    max_requests: int = 60,
    year_from: int = 2022,
    seed_limit: int = 9,
    queries: tuple[str, ...] = DEFAULT_QUERIES,
    use_snowball: bool = True,
    use_curated: bool = True,
    manual_files: list[Path] | None = None,
    write_db: bool = True,
    verbose: bool = True,
) -> RetrievalReport:
    """执行一次完整检索（同步，便于 CLI 与测试直接调用）。

    ``limit`` 是 ``target`` 的别名：最终入库篇数上限，默认 200。
    数据源不够时如实返回实际条数（不会为了凑数伪造文献）。
    """
    if limit:
        target = limit
    from backend import db
    from tools.academic_search import BudgetExceeded, build_clients, dedupe, is_relevant, load_curated
    from tools.manual_import import load_manual_files

    report = RetrievalReport(
        generated_at=datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        target=target,
        queries=list(queries),
    )

    # 多源装配：OpenAlex → S2 → arXiv → Crossref（+ OpenCitations 引文 + 本地兜底）
    clients = build_clients(
        mailto=None,
        openalex_requests=max_requests,
        crossref_requests=max_requests * 4,
        arxiv_requests=24,
        s2_requests=12,
        verbose=verbose,
    )
    by_name = {client.name: client for client in clients}
    crossref = by_name["crossref"]
    arxiv = by_name["arxiv"]
    mock = by_name.get("local_mock")
    candidates: list[Any] = []
    per_page = {"openalex": 200, "semantic_scholar": 100, "crossref": 100, "arxiv": 40}

    # ---------------------------------------------------------------- 1. 关键词检索
    for query in queries:
        for client in clients:
            if client.name in ("local_mock", "opencitations"):
                continue  # 兜底源/引文源不参与关键词检索
            if report.source_health.get(client.name) in ("限流", "不可用"):
                continue
            try:
                if client.name in ("arxiv", "semantic_scholar"):
                    items = client.search(query, per_page=per_page.get(client.name, 40))
                else:
                    items = client.search(query, per_page=per_page.get(client.name, 100), year_from=year_from)
            except BudgetExceeded as error:
                report.source_health[client.name] = "限流"
                report.notes.append(f"{SOURCE_LABEL[client.name]}不可用（自动降级）：{error}")
                continue
            except Exception as error:  # 单源失败不终止整轮
                report.source_health[client.name] = "不可用"
                report.notes.append(f"{SOURCE_LABEL[client.name]}检索失败（自动降级）：{query}（{error}）")
                continue

            report.source_health[client.name] = "可用"
            kept = 0
            for item in items:
                paper = client.normalize(item, origin="keyword")
                if paper is None or not is_relevant(paper):
                    continue
                candidates.append(paper)
                kept += 1
            report.source_stats[client.name] = report.source_stats.get(client.name, 0) + kept
            if verbose:
                print(f"  [{client.name}]「{query}」：{len(items)} 条 → 相关 {kept} 条")

    # ---------------------------------------------------------------- 1b. 类型补检
    # 综述 / 专著供给天然稀少，用 Crossref type 过滤器单独补两轮
    if report.source_health.get("crossref") != "限流":
        type_probes: tuple[tuple[str, str, int], ...] = (
            ("book-chapter", "chain-of-thought large language model reasoning", 40),
            ("book", "reasoning large language models", 30),
            ("journal-article", "survey chain-of-thought reasoning compression", 40),
        )
        for type_filter, probe, rows in type_probes:
            try:
                items = crossref.search(probe, per_page=rows, year_from=year_from, type_filter=type_filter)
            except Exception as error:
                report.notes.append(f"类型补检失败（{type_filter}）：{error}")
                continue
            kept = 0
            for item in items:
                paper = crossref.normalize(item, origin="keyword")
                if paper is None or not is_relevant(paper, allow_topic_only=True):
                    continue
                candidates.append(paper)
                kept += 1
            report.source_stats["crossref"] = report.source_stats.get("crossref", 0) + kept
            if verbose:
                print(f"  [crossref/{type_filter}] {probe}：{len(items)} 条 → 相关 {kept} 条")

    # 全部在线源都没有结果 → 离线兜底（只读本地 9 篇种子，保证管道可跑通）
    if not candidates and mock is not None:
        report.source_health["local_mock"] = "可用"
        for paper in mock.search("", per_page=target):
            if is_relevant(paper, allow_topic_only=True):
                candidates.append(paper)
        report.source_stats["local_mock"] = len(candidates)
        report.notes.append("全部在线源不可用，已启用 local_mock 兜底（仅本地 9 篇种子，不代表本轮检索结果）")

    # ---------------------------------------------------------------- 2. 引文滚雪球
    if use_snowball:
        oc = by_name.get("opencitations")
        s2 = by_name.get("semantic_scholar")
        seeds = [paper for paper in db.list_papers(limit=50) if paper.get("doi")][:seed_limit]
        back_dois: list[str] = []
        forward_dois: list[str] = []

        for seed in seeds:
            doi = str(seed.get("doi") or "")
            if not doi:
                continue
            try:
                refs = oc.references(doi)
                cites = oc.citations(doi)
            except BudgetExceeded as error:
                report.source_health["opencitations"] = "限流"
                report.notes.append(f"OpenCitations 不可用（滚雪球降级）：{error}")
                break
            except Exception as error:
                report.notes.append(f"OpenCitations 查询失败：{doi}（{error}）")
                continue
            report.source_health["opencitations"] = "可用"
            report.snowball_seeds.append(f"{seed['id']} → 后向 {len(refs)} 条 / 前向 {len(cites)} 条")
            back_dois.extend(refs)
            forward_dois.extend(cites)

        all_dois = list(dict.fromkeys(back_dois + forward_dois))
        arxiv_ids = [doi.split("arxiv.", 1)[-1] for doi in all_dois if "10.48550/arxiv." in doi.lower()]
        resolved = 0

        # arXiv DOI 一次批量解析（单个请求最多 50 个 id）
        if arxiv_ids:
            try:
                for item in arxiv.by_ids(arxiv_ids[:50]):
                    paper = arxiv.normalize(item, origin="snowball")
                    if paper is None or not is_relevant(paper, allow_topic_only=True):
                        continue
                    candidates.append(paper)
                    resolved += 1
            except (BudgetExceeded, RuntimeError) as error:
                report.notes.append(f"arXiv 批量解析失败：{error}")

        # 出版社 DOI 逐条用 Crossref 解析（上限 60）
        publisher_dois = [doi for doi in all_dois if "10.48550/" not in doi][:60]
        for ref_doi in publisher_dois:
            item = crossref.by_doi(ref_doi)
            if not item:
                continue
            paper = crossref.normalize(item, origin="snowball")
            if paper is None or not is_relevant(paper, allow_topic_only=True):
                continue
            candidates.append(paper)
            resolved += 1

        # OpenCitations 也拿不到时，退回 Semantic Scholar references
        if not all_dois and s2 is not None and not s2.degraded:
            for seed in seeds:
                doi = str(seed.get("doi") or "")
                try:
                    for item in s2.references(f"DOI:{doi}", limit=50):
                        paper = s2.normalize(item, origin="snowball")
                        if paper is not None and is_relevant(paper, allow_topic_only=True):
                            candidates.append(paper)
                            resolved += 1
                except (BudgetExceeded, RuntimeError):
                    report.source_health["semantic_scholar"] = "限流"
                    break

        report.snowball_refs = resolved
        report.snowball_backward = len(back_dois)
        report.snowball_forward = len(forward_dois)
        report.source_stats["snowball"] = resolved
        if verbose:
            print(
                f"  滚雪球：后向 {len(back_dois)} 条引用 + 前向 {len(forward_dois)} 条被引 "
                f"→ arXiv {len(arxiv_ids)} 个 / Crossref {len(publisher_dois)} 个 → 相关 {resolved} 条"
            )

    # ---------------------------------------------------------------- 3. 策展目录
    if use_curated:
        for name in ("surveys.json", "standards.json", "whitepapers.json"):
            path = CURATED_DIR / name
            if path.exists():
                curated = load_curated(path)
                candidates.extend(curated)
                report.curated_files.append(f"{name}（{len(curated)} 条）")
                if verbose:
                    print(f"  策展 {name}：{len(curated)} 条")

    # ---------------------------------------------------------------- 4. 中文手动导入
    manual, manual_report = load_manual_files(manual_files)
    report.manual_import = manual_report
    if manual:
        candidates.extend(manual)

    # ---------------------------------------------------------------- 5. 去重 + 配额
    report.candidates = len(candidates)
    unique = dedupe(candidates)
    by_key: dict[str, Any] = {}
    for paper in unique:
        key = paper.doi or paper.title.strip().lower()
        current = by_key.get(key)
        if current is None or ORIGIN_PRIORITY.get(paper.origin, 0) > ORIGIN_PRIORITY.get(current.origin, 0):
            by_key[key] = paper
    unique = list(by_key.values())

    existing_dois = db.existing_dois()
    existing_ids = db.existing_ids()
    filtered = [paper for paper in unique if paper.doi not in existing_dois and paper.external_id not in existing_ids]
    report.skipped_existing = len(unique) - len(filtered)

    selected, counts, redistribution = _select_by_quota(filtered, target=target)
    report.by_source_type = counts
    report.redistribution = redistribution
    report.quota_gap = {name: cap - counts.get(name, 0) for name, cap in QUOTA.items() if counts.get(name, 0) < cap}
    report.selected = len(selected)
    for paper in selected:
        report.by_origin[paper.origin] = report.by_origin.get(paper.origin, 0) + 1
        report.by_category[paper.category] = report.by_category.get(paper.category, 0) + 1

    # ---------------------------------------------------------------- 6. 写库
    if write_db and selected:
        db.init_db()
        next_ref = db.next_ref_no()
        records = []
        for offset, paper in enumerate(selected):
            record = paper.to_record()
            record["ref_no"] = next_ref + offset
            records.append(record)
        report.added = db.insert_papers(records)

    report.papers_in_db = db.count_papers()
    report.requests = sum(getattr(item, "requests_made", 0) for item in clients)
    report.cache_hits = sum(getattr(item, "cache_hits", 0) for item in clients)
    report.kept_seeds = min(9, report.papers_in_db)
    if report.quota_gap:
        gap_text = "、".join(f"{name} 缺 {value}" for name, value in report.quota_gap.items())
        report.notes.append(f"配额缺口：{gap_text}（已按约定摊到 {'/'.join(OVERFLOW_ORDER)}，明细见 redistribution）")
    if not manual:
        report.notes.append("中文核心 30 篇待手动导入（data/inbox/*.csv|*.bib），当前缺口如实保留")
    report.notes = list(dict.fromkeys(report.notes))
    return report


@registry.register
class LiteratureSearchAgent(BaseAgent):
    """面向研究主题的多源检索与筛选。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="literature_search",
        display_name="文献检索智能体 / Literature Search",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.CORE,
        summary="构造检索式，跨源检索并筛选文献，输出满足 200 篇与来源配额的候选集合。",
        capabilities=("query_expansion", "multi_source_search", "screening", "deduplication", "citation_snowballing"),
        consumes=("plan.execution", "user.request"),
        produces=("search.query_plan", "search.records", "search.screened", "search.coverage"),
        tools=("academic_search", "library_query", "pdf_parse", "reference_manager"),
        required_inputs=("topic",),
        max_retries=2,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """检索并筛选文献。

        两种模式：

        - ``use_db=True``（step 6 编排默认）：经 MCP 工具 ``library_query`` 读**本地文献库**
          （step 5 已入库的 200 篇真实元数据），零网络、可复现、秒级返回；
        - ``use_db=False``：走 ``retrieve()`` 的多源在线检索（OpenAlex→S2→arXiv→Crossref）。
        """
        if task.inputs.get("use_db", True):
            return await self._from_library(task)

        topic = str(task.inputs.get("topic") or "智能体思维链压缩综述")
        target = int(task.inputs.get("target_count") or task.inputs.get("limit") or 200)
        queries = tuple(task.inputs.get("queries") or DEFAULT_QUERIES)

        report = await asyncio.to_thread(
            retrieve,
            limit=target,
            queries=queries,
            write_db=bool(task.inputs.get("write_db", True)),
            verbose=False,
        )
        outputs = {
            "search.query_plan": {"topic": topic, "queries": list(queries)},
            "search.coverage": report.to_dict(),
        }
        notes = f"入库 {report.added} 篇，库内合计 {report.papers_in_db} 篇"
        if report.quota_gap:
            notes += "；存在配额缺口（见 search.coverage.quota_gap）"
        return AgentResult.ok(
            outputs,
            notes=notes,
            metrics={"added": float(report.added), "requests": float(report.requests)},
        )

    async def _from_library(self, task: AgentTask) -> AgentResult:
        """从本地文献库取证（经 MCP 工具 ``library_query``，并落 ``tool.called``）。"""
        target = int(task.inputs.get("target_count") or task.inputs.get("limit") or 200)
        result = await self.call_tool("library_query", {"limit": min(target, 1000)})
        if not getattr(result, "ok", False):
            return AgentResult.failed(f"library_query 失败：{getattr(result, 'error', '未知错误')}")

        data = result.data or {}
        papers: list[dict[str, Any]] = list(data.get("papers") or [])
        if not papers:
            return AgentResult.failed("本地文献库为空：先跑 python -m agents.literature_search --limit 200")

        records = [
            {
                "id": paper.get("id"),
                "ref_no": paper.get("ref_no"),
                "title": paper.get("title"),
                "authors": paper.get("authors") or [],
                "year": paper.get("year"),
                "venue": paper.get("venue"),
                "doi": paper.get("doi") or "",
                "source_type": paper.get("source_type"),
                "category": paper.get("category"),
                "citation_count": paper.get("citation_count") or 0,
                "verified": paper.get("verified") or 0,
                "citekey": paper.get("citekey"),
            }
            for paper in papers
        ]
        # 标题摘要级筛选：与主题词/压缩词命中即保留（规则式，标记为 screened）
        screened = [record for record in records if _looks_relevant(record)]

        coverage: dict[str, Any] = {
            "topic": task.inputs.get("topic"),
            "total": len(records),
            "screened": len(screened),
            "by_source_type": _tally(record["source_type"] for record in records),
            "by_category": _tally(record["category"] for record in records),
            "quota": dict(QUOTA),
            "quota_gap": {
                name: cap - _tally(record["source_type"] for record in records).get(name, 0)
                for name, cap in QUOTA.items()
                if _tally(record["source_type"] for record in records).get(name, 0) < cap
            },
            "with_doi": sum(1 for record in records if record["doi"]),
            "verified": sum(1 for record in records if record["verified"]),
        }

        saved = self.save_artifact("search.records", records, metadata={"total": len(records), "screened": len(screened)})
        self.save_artifact("search.coverage", coverage, metadata={"source": "local_library"})

        return AgentResult.ok(
            {
                "search.records": records,
                "search.screened": screened,
                "search.coverage": coverage,
                "search.query_plan": {"topic": task.inputs.get("topic"), "source": "local_library"},
            },
            notes=f"本地文献库 {len(records)} 篇，筛出 {len(screened)} 篇（{saved['path']}）",
            metrics={"records": float(len(records)), "screened": float(len(screened))},
        )

    async def build_query(self, topic: str, *, synonyms: dict[str, list[str]] | None = None) -> str:
        """把主题拆成概念块并拼成布尔检索式（纯函数，便于单测与缓存）。"""
        blocks: dict[str, tuple[str, ...]] = {
            "reasoning": ("chain-of-thought", "chain of thought", "CoT", "reasoning trace", "rationale"),
            "compress": ("compress*", "prun*", "distill*", "summariz*", "shorten", "token reduction", "latent"),
            "agent": ("agent", "LLM", "multi-agent", "long-horizon"),
        }
        if synonyms:
            for key, extra in synonyms.items():
                if key in blocks:
                    blocks[key] = tuple(dict.fromkeys((*blocks[key], *extra)))

        def _or_block(terms: tuple[str, ...]) -> str:
            quoted = " OR ".join(f'"{term}"' for term in terms)
            return f"({quoted})"

        return f"主题：{topic}；检索式：" + " AND ".join(_or_block(terms) for terms in blocks.values())

    async def snowball(self, seed_dois: list[str], *, rounds: int = 2, limit_per_seed: int = 20) -> AgentResult:
        """以种子 DOI 为起点做前后向滚雪球（OpenCitations → arXiv / Crossref 解析）。"""
        from tools.academic_search import ArxivClient, BudgetExceeded, CrossrefClient, OpenCitationsClient, is_relevant

        oc = OpenCitationsClient(verbose=False)
        crossref = CrossrefClient(verbose=False)
        arxiv = ArxivClient(verbose=False)
        collected: list[dict[str, Any]] = []
        dois: list[str] = []

        for doi in seed_dois[: max(1, rounds * 4)]:
            try:
                dois.extend(oc.references(doi))
                dois.extend(oc.citations(doi))
            except (BudgetExceeded, RuntimeError):
                continue

        arxiv_ids = [doi.split("arxiv.", 1)[-1] for doi in dois if "10.48550/arxiv." in doi.lower()]
        if arxiv_ids:
            for item in arxiv.by_ids(arxiv_ids[:limit_per_seed]):
                paper = arxiv.normalize(item, origin="snowball")
                if paper and is_relevant(paper, allow_topic_only=True):
                    collected.append(paper.to_record())
        for doi in [item for item in dois if "10.48550/" not in item][:limit_per_seed]:
            item = crossref.by_doi(doi)
            if not item:
                continue
            paper = crossref.normalize(item, origin="snowball")
            if paper and is_relevant(paper, allow_topic_only=True):
                collected.append(paper.to_record())

        return AgentResult.ok(
            {"search.records": collected},
            notes=f"滚雪球得到 {len(collected)} 条候选（引用链接 {len(dois)} 条，{rounds} 轮预算）",
        )

    async def screen(self, records: list[dict], criteria: dict[str, Any]) -> list[dict]:
        """可解释筛选：每条记录返回 ``{keep, reason, stage}``（标题摘要级）。"""
        from tools.academic_search import RetrievedPaper, is_relevant

        results: list[dict[str, Any]] = []
        for record in records:
            paper = RetrievedPaper(
                external_id=str(record.get("id") or ""),
                title=str(record.get("title") or ""),
                authors=list(record.get("authors") or []),
                year=record.get("year"),
                abstract=str(record.get("abstract") or ""),
            )
            keep = is_relevant(paper, allow_topic_only=bool(criteria.get("allow_topic_only", False)))
            results.append(
                {
                    "keep": keep,
                    "stage": "title_abstract",
                    "reason": "主题词 + 压缩词双命中" if keep else "未命中主题词/压缩词",
                }
            )
        return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="文献检索（多源降级：OpenAlex → S2 → arXiv → Crossref + 引文滚雪球）")
    parser.add_argument("--limit", "--target", dest="target", type=int, default=200, help="最终入库篇数上限（默认 200）")
    parser.add_argument("--max-requests", type=int, default=60, help="OpenAlex 请求预算（默认 60）")
    parser.add_argument("--year-from", type=int, default=2022)
    parser.add_argument("--seed-limit", type=int, default=9, help="参与滚雪球的种子数量")
    parser.add_argument("--no-snowball", action="store_true", help="跳过引文滚雪球")
    parser.add_argument("--dry-run", action="store_true", help="只检索不写库")
    parser.add_argument("--reset", action="store_true", help="先清库（只留 9 篇种子）再检索")
    parser.add_argument("--report", help="报告输出路径（默认 data/retrieval/report-<时间>.json）")
    args = parser.parse_args(argv)

    from backend import db

    if args.reset and not args.dry_run:
        removed = db.reset_db()
        print(f"已清库：删除 {removed} 篇后重新灌入 {db.seed_if_empty(force=True)} 篇种子")

    started = time.monotonic()
    report = retrieve(
        limit=args.target,
        max_requests=args.max_requests,
        year_from=args.year_from,
        seed_limit=args.seed_limit,
        use_snowball=not args.no_snowball,
        write_db=not args.dry_run,
    )
    elapsed = time.monotonic() - started

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_path = Path(args.report) if args.report else REPORT_DIR / f"report-{stamp}.json"
    out_path.write_text(json.dumps(report.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n=== 检索报告 ===")
    print("数据源健康度：")
    for name, state in report.source_health.items():
        print(f"  {SOURCE_LABEL.get(name, name):<18} {state:<4} 贡献 {report.source_stats.get(name, 0)} 条")
    print(f"候选 {report.candidates} 条 → 剔除已存在 {report.skipped_existing} 条 → 选中 {report.selected} 条（limit={report.target}）")
    print(f"写入 {report.added} 篇；库内合计 {report.papers_in_db} 篇；请求 {report.requests} 次（缓存命中 {report.cache_hits}）")
    print(f"滚雪球：后向 {report.snowball_backward} 条 / 前向 {report.snowball_forward} 条 → 入库候选 {report.snowball_refs} 条")
    print(f"耗时 {elapsed:.1f}s；报告：{out_path}")
    print("来源分布：")
    for name, cap in QUOTA.items():
        actual = report.by_source_type.get(name, 0)
        flag = "  ← 缺口" if actual < cap else ("  ← 调配" if name in report.redistribution else "")
        print(f"  {name:<6} {actual:>3} / 目标 {cap}{flag}")
    print("分类分布：", report.by_category)
    print("来源渠道：", report.by_origin)
    for note in report.notes:
        print("  !", note)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
