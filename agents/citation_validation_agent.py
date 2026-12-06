"""引用校验智能体 + 引用规则引擎 / Citation validation agent & rule engine.

作业2 图3 的 `AG5 引用校验智能体`，图4 工作流第 5 步，也是「质量保证」一节的执行者：
「确保引用真实、格式统一、可追溯」。

本文件包含两部分，刻意分层：

1. **规则引擎（纯函数，step 2 已可用）**：``validate_citations()`` 及其三个子规则。
   不依赖数据库、不依赖网络、不依赖文献数量 —— 3 条引用和 200 条引用走同一套代码。
   ``backend/main.py`` 的 ``POST /validate`` 直接调用它。
2. **智能体骨架（P5 实现）**：``CitationValidationAgent.run()`` 负责编排
   「取草稿 → 取引用库 → 调规则 → 生成报告 → 触发修订」，规则引擎只是它的第一步。

三条硬规则（step 2 要求，与文献数量无关）
------------------------------------------
- ``CITE_NOT_FOUND``        引用的 [ID] 在文献表中不存在
- ``DOI_DUPLICATE``         同一 DOI 被多条引用重复使用（或库内 DOI 重复）
- ``IEEE_FORMAT_*``         引用字符串不符合 IEEE 格式

IEEE 格式检查采用**分级严重度**：编号/年份缺失是 error，标点/作者缩写/引号是 warning。
理由：中文期刊模板常省略引号，一律判 error 会造成大面积误报，反而让人忽略真正的问题。

规则版本 ``RULE_VERSION``：规则变更必须升版本号，否则历史报告无法比较。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, ClassVar, Iterable, Mapping, Sequence

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry
#: 规则集版本：改动判定逻辑时递增，保证报告可比。
RULE_VERSION = "ieee-2024.1"

#: 引用字符串里「像 IEEE」的最小特征：以 [n] 开头且含逗号分隔的作者段。
_INDEX_PREFIX = re.compile(r"^\s*\[(?P<no>\d+)\]\s*")
_YEAR = re.compile(r"\b(?:19|20)\d{2}\b")
_AUTHOR_INITIALS = re.compile(
    r"(?:\b[A-Z]\.\s*){1,3}[A-Z][a-zA-Z'\-]+"          # IEEE：A. B. Surname
    r"|\b[A-Z][a-zA-Z'\-]+,\s*(?:[A-Z]\.\s*){1,3}"     # GB/T 7714 风格：Surname, A. B.
)
_ET_AL = re.compile(r"\bet\s+al\.", re.IGNORECASE)
_QUOTED_TITLE = re.compile(r"[“\"][^”\"]{4,}[”\"]")
_PAGES = re.compile(r"\bpp?\.\s*\d+")


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(slots=True)
class CitationIssue:
    """单条问题。``code`` 稳定，前端据此做筛选与批量修复。"""

    code: str
    severity: str
    message: str
    citation: str = ""            # 原始输入（截断展示）
    ref_no: int | None = None
    paper_id: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "severity": self.severity,
            "message": self.message,
            "citation": self.citation[:160],
            "ref_no": self.ref_no,
            "paper_id": self.paper_id,
        }


@dataclass(slots=True)
class CitationInput:
    """归一化后的引用输入。"""

    raw: str
    text: str = ""                 # 完整引用字符串（有则做格式校验）
    ref_no: int | None = None
    paper_id: str = ""
    citekey: str = ""
    doi: str = ""


@dataclass(slots=True)
class ValidationReport:
    """校验报告。``ok`` 仅当没有 error 级问题时为 True。"""

    total: int
    resolved: int
    issues: list[CitationIssue] = field(default_factory=list)
    rule_version: str = RULE_VERSION
    counts_by_code: dict[str, int] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not any(issue.severity == Severity.ERROR.value for issue in self.issues)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "total": self.total,
            "resolved": self.resolved,
            "rule_version": self.rule_version,
            "counts_by_code": dict(self.counts_by_code),
            "issues": [issue.to_dict() for issue in self.issues],
        }


# --------------------------------------------------------------------------- 归一化
def _looks_like_full_citation(text: str) -> bool:
    """区分「[3] A. Author, "Title," Venue, 2024.」与「[3]」「P0001」这类短标识。"""
    return bool(_INDEX_PREFIX.match(text)) and ("," in text) and len(text) > 20


def parse_citation(item: Any) -> CitationInput:
    """把任意形态的引用输入归一化。

    支持：``"[3] A. Ma, ... 2025."``（完整串）、``"[3]"`` / ``"3"``（编号）、
    ``"P0003"``（文献 id）、``"ma2025cot"``（citekey）、``"10.48550/arXiv.2503.04697"``（DOI）、
    以及 ``{"id": ...}`` / ``{"ref_no": 3}`` / ``{"text": ...}`` 这类对象。
    """
    if isinstance(item, Mapping):
        text = str(item.get("text") or item.get("citation") or "").strip()
        paper_id = str(item.get("id") or item.get("paper_id") or "").strip()
        citekey = str(item.get("citekey") or "").strip()
        doi = str(item.get("doi") or "").strip()
        raw_ref = item.get("ref_no", item.get("index"))
        ref_no = int(raw_ref) if str(raw_ref or "").isdigit() else None
        if ref_no is None and text:
            match = _INDEX_PREFIX.match(text)
            ref_no = int(match.group("no")) if match else None
        raw = text or paper_id or citekey or doi or (f"[{ref_no}]" if ref_no else "")
        return CitationInput(raw=raw, text=text, ref_no=ref_no, paper_id=paper_id, citekey=citekey, doi=doi)

    text = str(item).strip()
    if _looks_like_full_citation(text):
        match = _INDEX_PREFIX.match(text)
        return CitationInput(raw=text, text=text, ref_no=int(match.group("no")) if match else None)

    # 短标识：剥掉可能的 [n] 包装
    bare = _INDEX_PREFIX.sub("", text).strip() or text
    if bare.isdigit():
        return CitationInput(raw=text, ref_no=int(bare))
    if bare.lower().startswith("10."):
        return CitationInput(raw=text, doi=bare)
    if re.fullmatch(r"P\d{3,}", bare):
        return CitationInput(raw=text, paper_id=bare)
    return CitationInput(raw=text, citekey=bare)


def _index_papers(papers: Iterable[Mapping[str, Any]]) -> dict[str, dict[str, Mapping[str, Any]]]:
    """按 id / citekey / doi / ref_no 建四张索引，便于 O(1) 解析。"""
    index: dict[str, dict[str, Mapping[str, Any]]] = {"id": {}, "citekey": {}, "doi": {}, "ref_no": {}}
    for paper in papers:
        if paper.get("id"):
            index["id"][str(paper["id"])] = paper
        if paper.get("citekey"):
            index["citekey"][str(paper["citekey"])] = paper
        if paper.get("doi"):
            index["doi"][str(paper["doi"]).lower()] = paper
        if paper.get("ref_no") is not None:
            index["ref_no"][str(paper["ref_no"])] = paper
    return index


def resolve_citation(
    citation: CitationInput, index: Mapping[str, Mapping[str, Mapping[str, Any]]]
) -> Mapping[str, Any] | None:
    """按 paper_id → citekey → doi → ref_no 的顺序解析到文献表记录。"""
    for key, bucket in (
        ("paper_id", "id"),
        ("citekey", "citekey"),
        ("doi", "doi"),
        ("ref_no", "ref_no"),
    ):
        value = getattr(citation, key)
        if value in (None, ""):
            continue
        lookup = str(value).lower() if key == "doi" else str(value)
        hit = index[bucket].get(lookup)
        if hit is not None:
            return hit
    return None


# --------------------------------------------------------------------------- 规则 1：ID 存在性
def check_reference_exists(
    citations: Sequence[CitationInput], index: Mapping[str, Mapping[str, Mapping[str, Any]]]
) -> tuple[list[tuple[CitationInput, Mapping[str, Any]]], list[CitationIssue]]:
    """规则 1：每条引用必须能在文献表里找到。"""
    resolved: list[tuple[CitationInput, Mapping[str, Any]]] = []
    issues: list[CitationIssue] = []
    for citation in citations:
        paper = resolve_citation(citation, index)
        if paper is None:
            issues.append(
                CitationIssue(
                    code="CITE_NOT_FOUND",
                    severity=Severity.ERROR.value,
                    message=(
                        f"引用 {citation.raw[:60]!r} 在文献表中不存在"
                        "（按 id / citekey / DOI / 编号均未命中）"
                    ),
                    citation=citation.raw,
                    ref_no=citation.ref_no,
                )
            )
        else:
            resolved.append((citation, paper))
    return resolved, issues


# --------------------------------------------------------------------------- 规则 2：DOI 重复
def check_duplicate_dois(
    resolved: Sequence[tuple[CitationInput, Mapping[str, Any]]],
) -> list[CitationIssue]:
    """规则 2：同一 DOI 被多条引用重复使用。

    去重键优先用 DOI，**没有 DOI 的文献退化为按 id 判重**（种子里有 3 篇 ACL/EMNLP
    论文暂时没有 DOI，如果只按 DOI 判重，这类文献被重复引用就查不出来）。
    每个重复键只报一次，避免同一问题刷屏。
    """
    issues: list[CitationIssue] = []
    groups: dict[str, list[Mapping[str, Any]]] = {}
    key_is_doi: dict[str, bool] = {}

    for _citation, paper in resolved:
        doi = str(paper.get("doi") or "").strip().lower()
        key = doi or f"id:{paper.get('id')}"
        key_is_doi[key] = bool(doi)
        groups.setdefault(key, []).append(paper)

    for key, papers in groups.items():
        if len(papers) < 2:
            continue
        ids = ", ".join(sorted({str(p.get("id")) for p in papers}))
        if key_is_doi[key]:
            issues.append(
                CitationIssue(
                    code="DOI_DUPLICATE",
                    severity=Severity.ERROR.value,
                    message=f"DOI {key} 被 {len(papers)} 条引用重复使用（{ids}），应合并为一条编号",
                    paper_id=ids,
                )
            )
        else:
            issues.append(
                CitationIssue(
                    code="CITE_DUPLICATE_ID",
                    severity=Severity.ERROR.value,
                    message=f"文献 {ids} 无 DOI，被 {len(papers)} 条引用重复使用，应合并为一条编号",
                    paper_id=ids,
                )
            )
    return issues


def check_db_duplicate_dois(papers: Iterable[Mapping[str, Any]]) -> list[CitationIssue]:
    """规则 2 的库侧检查：文献表内部 DOI 重复（唯一索引之外的第二道防线）。"""
    seen: dict[str, list[str]] = {}
    for paper in papers:
        doi = str(paper.get("doi") or "").strip().lower()
        if doi:
            seen.setdefault(doi, []).append(str(paper.get("id")))
    return [
        CitationIssue(
            code="DOI_DUPLICATE_IN_DB",
            severity=Severity.ERROR.value,
            message=f"文献表内 DOI {doi} 重复：{', '.join(ids)}",
            paper_id=", ".join(ids),
        )
        for doi, ids in seen.items()
        if len(ids) > 1
    ]


# --------------------------------------------------------------------------- 规则 3：IEEE 格式
def check_ieee_format(citation: CitationInput, *, expected_ref_no: int | None = None) -> list[CitationIssue]:
    """规则 3：IEEE 格式检查（无完整引用串时只记 info，不误判）。"""
    issues: list[CitationIssue] = []
    text = citation.text.strip()

    if not text:
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_UNVERIFIABLE",
                severity=Severity.INFO.value,
                message="只提供了标识符，未提供引用字符串，无法校验格式",
                citation=citation.raw,
                ref_no=citation.ref_no,
            )
        )
        return issues

    match = _INDEX_PREFIX.match(text)
    if not match:
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_MISSING_INDEX",
                severity=Severity.ERROR.value,
                message="IEEE 引用必须以 [n] 编号开头",
                citation=text,
                ref_no=citation.ref_no,
            )
        )
    elif expected_ref_no is not None and int(match.group("no")) != expected_ref_no:
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_INDEX_MISMATCH",
                severity=Severity.WARNING.value,
                message=f"编号 [{match.group('no')}] 与文献表编号 [{expected_ref_no}] 不一致",
                citation=text,
                ref_no=expected_ref_no,
            )
        )

    if not _YEAR.search(text):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_MISSING_YEAR",
                severity=Severity.ERROR.value,
                message="缺少出版年份（19xx/20xx）",
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    if not text.rstrip().endswith("."):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_MISSING_TERMINATOR",
                severity=Severity.WARNING.value,
                message="IEEE 引用应以句号结尾",
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    if not (_AUTHOR_INITIALS.search(text) or _ET_AL.search(text)):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_AUTHOR",
                severity=Severity.WARNING.value,
                message='作者段应为「A. B. Surname」或「Surname, A. B.」，未匹配到',
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    if not _QUOTED_TITLE.search(text):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_TITLE_QUOTES",
                severity=Severity.WARNING.value,
                message="题名建议使用引号包裹（中文模板可忽略此项）",
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    if not _PAGES.search(text):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_PAGES",
                severity=Severity.INFO.value,
                message="未提供页码（pp. x-y），会议/期刊论文建议补全",
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    return issues


# --------------------------------------------------------------------------- 汇总
def validate_citations(
    citations: Sequence[Any],
    papers: Sequence[Mapping[str, Any]],
    *,
    check_db_integrity: bool = True,
) -> ValidationReport:
    """执行三条规则并汇总报告。

    :param citations: 任意形态的引用输入（字符串/对象混合均可）
    :param papers:    文献表快照（``backend.db.list_papers()`` 的结果）
    """
    parsed = [parse_citation(item) for item in citations]
    index = _index_papers(papers)

    issues: list[CitationIssue] = []
    if check_db_integrity:
        issues.extend(check_db_duplicate_dois(papers))

    resolved, missing = check_reference_exists(parsed, index)
    issues.extend(missing)
    issues.extend(check_duplicate_dois(resolved))

    for citation, paper in resolved:
        expected = paper.get("ref_no")
        issues.extend(check_ieee_format(citation, expected_ref_no=int(expected) if expected is not None else None))

    counts: dict[str, int] = {}
    for issue in issues:
        counts[issue.code] = counts.get(issue.code, 0) + 1

    return ValidationReport(
        total=len(parsed),
        resolved=len(resolved),
        issues=issues,
        rule_version=RULE_VERSION,
        counts_by_code=counts,
    )


# --------------------------------------------------------------------------- 智能体骨架
def _same_value(field: str, expected: Any, actual: Any) -> bool:
    """字段比对：DOI 归一化、标题去标点空白、年份按整数比。"""
    def norm(value: Any) -> str:
        text = str(value or "").strip().lower()
        return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", text)

    if field == "year":
        try:
            return int(expected) == int(actual)
        except (TypeError, ValueError):
            return False
    return norm(expected) == norm(actual)


def db_ref_nos() -> list[int]:
    """文献库里的全部编号（找不到库时返回空表，便于预览上下文安全降级）。"""
    try:
        from backend import db

        return [int(row["ref_no"]) for row in db.list_papers(limit=1000) if row.get("ref_no") is not None]
    except Exception:  # noqa: BLE001 - 预览/测试环境可以没有数据库
        return []


@registry.register
class CitationValidationAgent(BaseAgent):
    """引用真实性、格式与支撑性三重校验（编排层，P5 实现）。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="citation_validation",
        display_name="引用校验智能体 / Citation Validation",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.CORE,
        summary="校验每条引用的真实性与格式一致性，并判定论断是否被原文支持，输出可执行的修订报告。",
        capabilities=("doi_resolution", "metadata_matching", "format_check", "claim_support_check", "quota_check"),
        consumes=("survey.draft", "refs.bib", "search.records"),
        produces=("validation.report", "validation.stats"),
        tools=("citation_rules", "academic_search", "pdf_parse", "reference_manager"),
        required_inputs=("draft",),
        max_retries=1,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """对草稿里的 ``[n]`` 跑三条硬规则，产出可执行的修订报告 + 覆盖度统计。

        step 6 的链路：``survey.draft`` 里的每个 ``[n]`` → ``citation_rules`` 工具 →
        ``CITE_NOT_FOUND`` / ``DOI_DUPLICATE`` / ``IEEE_FORMAT_*`` 三类判定 →
        ``validation.report`` 产物（写盘 + 账本），主智能体据此决定是否回退修订。
        """
        from .survey_writing import extract_citations

        draft = task.inputs.get("draft") or {}
        markdown = draft.get("markdown") if isinstance(draft, dict) else str(draft or "")
        if not markdown:
            latest = self.upstream("survey.draft")
            markdown = str(getattr(latest, "content", "") or "")
        citations = extract_citations(markdown)
        if not citations:
            return AgentResult.failed("草稿里没有 [n] 引用标记，无法校验")

        tool_result = await self.call_tool("citation_rules", {"citations": [{"ref_no": n} for n in citations]})
        if not getattr(tool_result, "ok", False):
            return AgentResult.failed(f"citation_rules 失败：{getattr(tool_result, 'error', '未知错误')}")
        report: dict[str, Any] = dict(tool_result.data or {})

        records = list(task.inputs.get("records") or [])
        total_records = len(records) or len(db_ref_nos())
        coverage = len(citations) / max(1, total_records)
        stats = {
            "cited": len(citations),
            "library_total": total_records,
            "coverage": round(coverage, 3),
            "ok": bool(report.get("ok")),
            "errors": sum(1 for issue in report.get("issues", []) if issue.get("severity") == "error"),
            "warnings": sum(1 for issue in report.get("issues", []) if issue.get("severity") == "warning"),
            "infos": sum(1 for issue in report.get("issues", []) if issue.get("severity") == "info"),
            "rule_version": report.get("rule_version", RULE_VERSION),
            "counts_by_code": report.get("counts_by_code", {}),
        }
        self.save_artifact("validation.report", {**report, "coverage_stats": stats}, metadata={"cited": len(citations)})
        self.save_artifact("validation.stats", stats, metadata={"coverage": stats["coverage"]})

        note = (
            f"校验 {len(citations)} 个引用：error {stats['errors']} / warning {stats['warnings']} / "
            f"info {stats['infos']}；正文覆盖文献库 {stats['coverage']:.1%}"
        )
        return AgentResult.ok(
            {"validation.report": report, "validation.stats": stats},
            notes=note,
            metrics={"cited": float(len(citations)), "errors": float(stats["errors"])},
        )

    async def verify_existence(self, ref: dict[str, Any]) -> dict[str, Any]:
        """单条文献真实性校验（以本地库为准，返回 ``{status, matched_fields, diffs}``）。

        step 6 的正式校验走 ``citation_rules`` 工具（``CITE_NOT_FOUND``）；本方法给
        「逐条深挖」用：先按 ``ref_no`` / DOI / 标题归一在库里定位，再逐字段比对差异。
        联网双源交叉验证（Crossref ↔ OpenAlex）留到 step 7——现在库里每条都是真实检索
        或人工策展来的，本地库就是真相源，再联网属于「复核」而非「必需」。
        """
        from backend import db

        ref_no = ref.get("ref_no") or ref.get("paper_id") or ref.get("doi") or ref.get("title")
        if not ref_no:
            return {"status": "not_found", "matched_fields": [], "diffs": [], "source": "local-library"}

        paper = db.get_paper(int(ref["ref_no"])) if isinstance(ref.get("ref_no"), int) else db.get_paper(str(ref_no))
        if paper is None:
            return {"status": "not_found", "matched_fields": [], "diffs": [], "source": "local-library"}

        matched: list[str] = []
        diffs: list[dict[str, Any]] = []
        for field in ("title", "year", "doi", "venue"):
            expected = ref.get(field)
            if expected in (None, ""):
                continue
            actual = paper.get(field)
            if _same_value(field, expected, actual):
                matched.append(field)
            else:
                diffs.append({"field": field, "expected": expected, "actual": actual})
        return {
            "status": "mismatch" if diffs else "found",
            "matched_fields": matched,
            "diffs": diffs,
            "ref_no": paper.get("ref_no"),
            "source": "local-library",
        }

    async def check_support(self, claim: str, citekeys: list[str], *, top_k: int = 3) -> dict[str, Any]:
        """判定论断是否被引用文献支持。

        step 6 **不假装能做**：没有 NLI 模型也没有 LLM，任何「支持/不支持」结论都会是编的。
        因此如实返回 ``verdict="unverified"``，并把所需能力写清楚；step 7 接入模型后在此实现
        「段落定位（pdf_parse）+ 蕴含判定」。
        """
        return {
            "verdict": "unverified",
            "claim": claim[:200],
            "citations": list(citekeys)[:top_k],
            "confidence": 0.0,
            "reason": "需要段落定位 + 蕴含判定（NLI/LLM），step 7 实现；当前不产出无法验证的结论",
        }

    async def check_quota(self, refs: list[dict[str, Any]]) -> dict[str, Any]:
        """对照作业「参考文献来源建议」配额，返回各类别数量与缺口（真实计算）。"""
        from .literature_search import QUOTA

        counts: dict[str, int] = {name: 0 for name in QUOTA}
        for ref in refs:
            name = str(ref.get("source_type") or "未分类")
            counts[name] = counts.get(name, 0) + 1

        gaps = {name: max(0, target - counts.get(name, 0)) for name, target in QUOTA.items()}
        overflow = {name: max(0, counts.get(name, 0) - target) for name, target in QUOTA.items()}
        return {
            "target": dict(QUOTA),
            "actual": counts,
            "gaps": gaps,
            "gap_total": sum(gaps.values()),
            "overflow": {name: value for name, value in overflow.items() if value},
            "total": len(refs),
            "ok": sum(gaps.values()) == 0,
        }
