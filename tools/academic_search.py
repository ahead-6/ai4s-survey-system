"""学术检索工具 / Academic search tool（step 5：真实数据源）。

数据源与策略（对应作业架构图 `T1 学术检索`）：

==============  ============================================================  ==========
数据源           用途                                                          是否需要 key
==============  ============================================================  ==========
OpenAlex        主源：标题/作者/年份/DOI/venue/摘要/被引/参考文献（可做滚雪球）   免费，建议带 mailto
Semantic Scholar 辅源：TLDR 摘要与 influentialCitationCount（限流严格）          免费
arXiv Atom API   辅源：预印本首发时间（OpenAlex 的 preprint 覆盖已够，按需启用）  免费
CNKI/万方        中文核心：**不做爬取**，由 ``tools/manual_import.py`` 手动导入      机构权限
==============  ============================================================  ==========

OpenAlex 免费额度按「出口 IP 共享每日 $0.10」，所以本模块：

1. **所有响应落盘缓存**（``data/cache/openalex/<sha1>.json``），重跑不重复计费；
2. **硬预算** ``max_requests``（默认 60），超了直接抛 ``BudgetExceeded``；
3. ``per_page=200`` 尽量一次多拿，9 篇种子滚雪球只用个位数请求。

用法::

    from tools.academic_search import OpenAlexClient

    client = OpenAlexClient(mailto="you@example.edu")
    works = client.search("chain-of-thought compression", per_page=200)
    paper = client.normalize(works[0])
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, ClassVar, Iterable, Sequence

from .base import MCPTool, ToolMaturity, ToolResult, ToolSpec

REPO_ROOT = Path(__file__).resolve().parents[1]
CACHE_DIR = REPO_ROOT / "data" / "cache" / "openalex"

OPENALEX_BASE = "https://api.openalex.org"

#: 主题词：判定「是否属于本综述范围」的标题/摘要关键词（双语，命中任一即可）
TOPIC_TERMS: tuple[str, ...] = (
    "chain-of-thought",
    "chain of thought",
    "cot",
    "reasoning",
    "thought",
    "rationale",
    "test-time",
    "inference-time",
)

#: 压缩词：与主题词**同时**命中才算强相关（滚雪球来的文献允许只命中主题词）
COMPRESS_TERMS: tuple[str, ...] = (
    "compress",
    "compression",
    "compressible",
    "prune",
    "pruning",
    "truncat",
    "shorten",
    "short",
    "length",
    "token",
    "budget",
    "brevity",
    "distill",
    "distillation",
    "efficien",
    "latent",
    "adaptive",
    "skip",
    "condens",
    "summar",
    "sparse",
    "early exit",
    "speculative",
    "memory",
    "context",
    "agent",
)

#: OpenAlex ``type`` → 本系统 ``source_type`` 枚举
TYPE_MAP: dict[str, str] = {
    "journal-article": "期刊会议",
    "conference-paper": "期刊会议",
    "proceedings-article": "期刊会议",
    "article": "期刊会议",
    "posted-content": "预印本",
    "preprint": "预印本",
    "review": "综述",
    "book": "专著",
    "book-chapter": "专著",
    "monograph": "专著",
    "standard": "标准",
    "report": "白皮书",
    "technical-report": "白皮书",
    "editorial": "期刊会议",
}


class BudgetExceeded(RuntimeError):
    """请求数超过预算（保护 OpenAlex 的每日免费额度）。"""


@dataclass(slots=True)
class RetrievedPaper:
    """统一中间表示：不同数据源都先归一到这里，再落库。"""

    external_id: str
    title: str
    authors: list[str]
    year: int | None
    doi: str = ""
    venue: str = ""
    source_type: str = "期刊会议"
    category: str = "显式压缩"
    abstract: str = ""
    url: str = ""
    arxiv_id: str = ""
    language: str = "en"
    citation_count: int = 0
    origin: str = "openalex"
    raw_type: str = ""
    referenced_works: list[str] = field(default_factory=list)
    note: str = ""

    def to_record(self) -> dict[str, Any]:
        """转成 ``backend.db.insert_papers`` 需要的 dict（``ref_no`` 由编排层统一分配）。

        ``verified`` 语义：1 = DOI 来自 DOI 注册库（OpenAlex/Crossref）的机器核验；
        0 = 策展目录或手动导入，需人工核对（不臆造核验状态）。
        """
        payload = asdict(self)
        payload.pop("referenced_works", None)
        payload["id"] = self.external_id
        payload["authors"] = list(self.authors)
        payload["citation_count"] = int(self.citation_count)
        registry_sources = ("openalex", "keyword", "snowball")
        payload["verified"] = 1 if self.doi and self.origin in registry_sources else 0
        payload["note"] = self.note or f"检索渠道：{self.origin}"
        return payload


# --------------------------------------------------------------------------- 归类规则
def classify_category(title: str, abstract: str = "", venue: str = "") -> str:
    """规则式分类（4 类方法分类学）。P6 换成 LLM 分类，接口不变。

    优先级：隐式压缩 > 评估基准 > 智能体场景特化 > 显式压缩（默认）。
    """
    text = f"{title} {abstract} {venue}".lower()
    if any(key in text for key in ("latent", "continuous thought", "hidden state", "embedding space", "coconut")):
        return "隐式压缩"
    if any(key in text for key in ("benchmark", "evaluation", "empirical study", "analysis of", "when more is less", "scaling of")):
        return "评估基准"
    if any(key in text for key in ("agent", "agentic", "long-horizon", "context management", "memory", "multi-turn")):
        return "智能体场景特化"
    return "显式压缩"


def detect_source_type(work_type: str, title: str, venue: str) -> str:
    """OpenAlex type + 标题启发式 → source_type。"""
    base = TYPE_MAP.get(work_type, "期刊会议")
    lowered = f"{title} {venue}".lower()
    if base in ("期刊会议", "综述") and re.search(r"\b(survey|review|overview|systematic)\b", lowered):
        return "综述"
    return base


def abstract_from_inverted(index: dict[str, list[int]] | None) -> str:
    """OpenAlex 用「词 → 位置列表」存摘要，这里还原成正常段落。"""
    if not index:
        return ""
    positions: list[tuple[int, str]] = []
    for word, spots in index.items():
        for spot in spots:
            positions.append((spot, word))
    positions.sort()
    return " ".join(word for _, word in positions)


def is_relevant(paper: RetrievedPaper, *, allow_topic_only: bool = False) -> bool:
    """相关性过滤：默认要求主题词 + 压缩词双命中；滚雪球来源放宽为主题词命中。"""
    text = f"{paper.title} {paper.abstract}".lower()
    if not any(term in text for term in TOPIC_TERMS):
        return False
    if allow_topic_only:
        return True
    return any(term in text for term in COMPRESS_TERMS)


# --------------------------------------------------------------------------- 客户端
class OpenAlexClient:
    """极简 OpenAlex 客户端（stdlib only：urllib + json + 磁盘缓存）。"""

    name = "openalex"

    def __init__(
        self,
        *,
        mailto: str | None = None,
        cache_dir: Path | None = None,
        max_requests: int = 60,
        min_interval: float = 0.25,
        timeout: float = 30.0,
        verbose: bool = True,
    ) -> None:
        self.mailto = mailto or os.environ.get("AI4S_CONTACT_EMAIL", "student@example.edu")
        self.api_key = os.environ.get("OPENALEX_API_KEY", "")
        self.cache_dir = cache_dir or CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_requests = max_requests
        self.min_interval = min_interval
        self.timeout = timeout
        self.verbose = verbose
        self.requests_made = 0
        self.cache_hits = 0
        self.exhausted = False
        self._last_call = 0.0

    # ------------------------------------------------------------------ 底层
    def _cache_path(self, url: str) -> Path:
        return self.cache_dir / f"{hashlib.sha1(url.encode()).hexdigest()[:16]}.json"

    def _request(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        if self.exhausted:
            raise BudgetExceeded("OpenAlex 额度已耗尽，本轮不再尝试（编排层降级到 Crossref/arXiv）")
        query = {k: v for k, v in params.items() if v not in (None, "", [])}
        if self.api_key:
            query.setdefault("api_key", self.api_key)
        query.setdefault("mailto", self.mailto)
        url = f"{OPENALEX_BASE}{path}?{urllib.parse.urlencode(query)}"

        cached = self._cache_path(url)
        if cached.exists():
            self.cache_hits += 1
            return json.loads(cached.read_text(encoding="utf-8"))

        if self.requests_made >= self.max_requests:
            raise BudgetExceeded(
                f"已达到请求预算 {self.max_requests}（OpenAlex 免费额度按 IP 共享，需节省）。"
                "缓存已落盘，重跑会用缓存。"
            )

        wait = self.min_interval - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)

        for attempt in range(3):
            try:
                request = urllib.request.Request(url, headers={"User-Agent": f"ai4s-survey-workbench ({self.mailto})"})
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.requests_made += 1
                self._last_call = time.monotonic()
                cached.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                if self.verbose:
                    print(f"  [openalex] {path} {query.get('search') or query.get('filter') or ''} → {len(payload.get('results', []))} 条")
                return payload
            except urllib.error.HTTPError as error:
                body = ""
                try:
                    body = error.read().decode("utf-8", errors="replace")
                except Exception:  # 读不到 body 不影响主流程
                    body = ""
                # 429/403 一律视为「本机不可用」：不死磕重试，交给编排层降级到下一源
                if error.code in (429, 403):
                    self.exhausted = True
                    reason = "免费额度已耗尽（同 IP 共享 $0.10/天，UTC 午夜重置）" if "budget" in body.lower() else f"HTTP {error.code}"
                    raise BudgetExceeded(
                        f"OpenAlex {reason}；可设置 OPENALEX_API_KEY 换用自己的额度，编排层将降级到下一数据源。"
                    ) from error
                if error.code in (500, 502, 503):
                    time.sleep(2 * (attempt + 1))
                    continue
                raise RuntimeError(f"OpenAlex {error.code}: {error.reason} ({url})") from error
            except (urllib.error.URLError, TimeoutError) as error:
                if attempt == 2:
                    raise RuntimeError(f"OpenAlex 网络错误：{error}") from error
                time.sleep(2 * (attempt + 1))

        raise RuntimeError("OpenAlex 重试 3 次仍失败")

    # ------------------------------------------------------------------ 检索
    def search(
        self,
        query: str,
        *,
        per_page: int = 200,
        page: int = 1,
        year_from: int | None = 2022,
        extra_filter: str | None = None,
        sort: str | None = None,
    ) -> list[dict[str, Any]]:
        """关键词检索（默认 2022 年起的英文文献）。"""
        filters = []
        if year_from:
            filters.append(f"from_publication_date:{year_from}-01-01")
        filters.append("language:en")
        if extra_filter:
            filters.append(extra_filter)
        params: dict[str, Any] = {
            "search": query,
            "per-page": min(per_page, 200),
            "page": page,
            "filter": ",".join(filters),
        }
        if sort:
            params["sort"] = sort
        payload = self._request("/works", params)
        return payload.get("results", [])

    def by_doi(self, doi: str) -> dict[str, Any] | None:
        """按 DOI 精确查一条（DOI 归一化为小写、去前缀）。"""
        cleaned = (doi or "").strip().lower()
        for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
            cleaned = cleaned.removeprefix(prefix)
        if not cleaned:
            return None
        payload = self._request("/works", {"filter": f"doi:{cleaned}", "per-page": 1})
        results = payload.get("results", [])
        return results[0] if results else None

    def by_ids(self, ids: Sequence[str], *, per_page: int = 200) -> list[dict[str, Any]]:
        """批量按 OpenAlex ID 取元数据（用于把 ``referenced_works`` 展开成文献）。"""
        cleaned = [item.rsplit("/", 1)[-1] for item in ids if item]
        if not cleaned:
            return []
        chunks = [cleaned[index : index + 50] for index in range(0, len(cleaned), 50)]
        results: list[dict[str, Any]] = []
        for chunk in chunks:
            filter_value = "openalex_id:" + "|".join(chunk)
            payload = self._request("/works", {"filter": filter_value, "per-page": min(per_page, 200)})
            results.extend(payload.get("results", []))
        return results

    def cited_by(self, openalex_id: str, *, per_page: int = 100, year_from: int | None = 2022) -> list[dict[str, Any]]:
        """前向滚雪球：引用 ``openalex_id`` 的文献。"""
        short = openalex_id.rsplit("/", 1)[-1]
        filters = [f"cites:{short}", "language:en"]
        if year_from:
            filters.append(f"from_publication_date:{year_from}-01-01")
        payload = self._request(
            "/works",
            {"filter": ",".join(filters), "per-page": min(per_page, 200), "sort": "cited_by_count:desc"},
        )
        return payload.get("results", [])

    # ------------------------------------------------------------------ 归一
    def normalize(self, work: dict[str, Any], *, origin: str = "openalex") -> RetrievedPaper | None:
        """OpenAlex work → :class:`RetrievedPaper`；无标题的直接丢弃。"""
        title = (work.get("title") or work.get("display_name") or "").strip()
        if not title:
            return None

        source = (work.get("primary_location") or {}).get("source") or {}
        venue = source.get("display_name") or ""
        location_type = source.get("type") or ""
        work_type = work.get("type") or ""
        abstract = abstract_from_inverted(work.get("abstract_inverted_index"))

        doi_raw = work.get("doi") or ""
        doi = doi_raw.replace("https://doi.org/", "").strip().lower()
        ids = work.get("ids") or {}
        arxiv_id = ""
        if ids.get("arxiv"):
            arxiv_id = str(ids["arxiv"]).rsplit("/", 1)[-1]

        authors = [entry.get("author", {}).get("display_name", "") for entry in work.get("authorships", [])]
        authors = [name for name in authors if name]

        source_type = detect_source_type(work_type or location_type, title, venue)
        return RetrievedPaper(
            external_id=(work.get("id") or "").rsplit("/", 1)[-1] or f"oa-{hashlib.sha1(title.encode()).hexdigest()[:10]}",
            title=title,
            authors=authors,
            year=work.get("publication_year"),
            doi=doi,
            venue=venue,
            source_type=source_type,
            category=classify_category(title, abstract, venue),
            abstract=abstract,
            url=(work.get("primary_location") or {}).get("landing_page_url") or doi_raw or "",
            arxiv_id=arxiv_id,
            language=work.get("language") or "en",
            citation_count=int(work.get("cited_by_count") or 0),
            origin=origin,
            raw_type=work_type,
            referenced_works=list(work.get("referenced_works") or []),
        )


# --------------------------------------------------------------------------- MCP 封装
class AcademicSearchTool(MCPTool):
    """多源学术检索（MCP 工具，供 ``LiteratureSearchAgent`` 调用）。

    典型调用::

        result = AcademicSearchTool().call(query="chain-of-thought compression", limit=50)
    """

    spec: ClassVar[ToolSpec] = ToolSpec(
        name="academic_search",
        description=(
            "Search academic literature via OpenAlex (primary), with optional Semantic Scholar / arXiv. "
            "Returns normalized records: title, authors, year, venue, doi, abstract, citation count."
        ),
        maturity=ToolMaturity.CORE,
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "检索式（OpenAlex search 语法）"},
                "limit": {"type": "integer", "description": "返回条数上限", "default": 50},
                "year_from": {"type": "integer", "description": "起始年份", "default": 2022},
                "sources": {"type": "array", "items": {"type": "string"}, "default": ["openalex"]},
            },
            "required": ["query"],
        },
        output_schema={
            "type": "object",
            "properties": {
                "papers": {"type": "array"},
                "count": {"type": "integer"},
                "requests": {"type": "integer"},
            },
        },
    )

    def __init__(self, client: OpenAlexClient | None = None) -> None:
        self.client = client or OpenAlexClient()

    def search_sync(self, query: str, *, limit: int = 50, year_from: int | None = 2022) -> list[RetrievedPaper]:
        """同步检索（编排脚本直接用；``call()`` 只是补一层 async 壳）。"""
        works = self.client.search(query, per_page=min(limit, 200), year_from=year_from)
        papers: list[RetrievedPaper] = []
        for work in works[:limit]:
            paper = self.client.normalize(work)
            if paper is None or not is_relevant(paper):
                continue
            papers.append(paper)
        return papers

    async def call(self, query: str, limit: int = 50, year_from: int | None = 2022, **_kwargs: Any) -> ToolResult:
        """MCP 调用入口：业务失败返回 ``ok=False``，不抛异常击穿编排层。"""
        try:
            papers = self.search_sync(query, limit=limit, year_from=year_from)
        except (BudgetExceeded, RuntimeError) as error:
            return ToolResult.failure(str(error), requests=float(self.client.requests_made))

        return ToolResult.success(
            {
                "papers": [paper.to_record() for paper in papers],
                "count": len(papers),
                "requests": self.client.requests_made,
                "cache_hits": self.client.cache_hits,
            },
            count=float(len(papers)),
            requests=float(self.client.requests_made),
            cache_hits=float(self.client.cache_hits),
        )


def load_curated(path: Path) -> list[RetrievedPaper]:
    """读取策展目录（标准 / 白皮书），转成 :class:`RetrievedPaper`。"""
    if not path.exists():
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    papers: list[RetrievedPaper] = []
    for index, item in enumerate(payload.get("records", []), start=1):
        title = item.get("title", "")
        papers.append(
            RetrievedPaper(
                external_id=item.get("id") or f"{path.stem}-{index:03d}",
                title=title,
                authors=list(item.get("authors") or [item.get("org", "")]),
                year=item.get("year"),
                doi=(item.get("doi") or "").lower(),
                venue=item.get("venue") or item.get("org", ""),
                source_type=item.get("source_type") or ("标准" if path.stem == "standards" else "白皮书"),
                category=item.get("category") or classify_category(title),
                abstract=item.get("abstract") or item.get("note", ""),
                url=item.get("url", ""),
                citation_count=int(item.get("citation_count") or 0),
                origin="curated",
                note=item.get("note", ""),
            )
        )
    return papers


def dedupe(papers: Iterable[RetrievedPaper]) -> list[RetrievedPaper]:
    """按 DOI → 归一化标题去重，保留被引更高的那条。"""
    seen: dict[str, RetrievedPaper] = {}
    for paper in papers:
        key = paper.doi or re.sub(r"[^a-z0-9]+", "", paper.title.lower())[:80]
        if not key:
            continue
        current = seen.get(key)
        if current is None or paper.citation_count > current.citation_count:
            seen[key] = paper
    return list(seen.values())


# --------------------------------------------------------------------------- Crossref
CROSSREF_BASE = "https://api.crossref.org"
CROSSREF_CACHE = REPO_ROOT / "data" / "cache" / "crossref"

#: Crossref ``type`` → 本系统 ``source_type``
CROSSREF_TYPE_MAP: dict[str, str] = {
    "journal-article": "期刊会议",
    "proceedings-article": "期刊会议",
    "posted-content": "预印本",
    "book-chapter": "专著",
    "book": "专著",
    "monograph": "专著",
    "report": "白皮书",
    "standard": "标准",
    "reference-entry": "专著",
    "dataset": "预印本",
}

CROSSREF_SELECT: tuple[str, ...] = (
    "DOI",
    "title",
    "author",
    "issued",
    "container-title",
    "type",
    "is-referenced-by-count",
    "abstract",
    "URL",
    "publisher",
    "reference",
)

JATS_TAG = re.compile(r"<[^>]+>")


class CrossrefClient:
    """Crossref REST 客户端（免费、无 key，礼貌池建议带 mailto）。

    覆盖出版社侧元数据：DOI / 作者 / 年份 / 期刊会议名 / 参考文献列表，
    因此即使 OpenAlex 额度耗尽，也能完成「检索 + 后向滚雪球」。
    """

    name = "crossref"

    def __init__(
        self,
        *,
        mailto: str | None = None,
        cache_dir: Path | None = None,
        max_requests: int = 400,
        min_interval: float = 0.35,
        timeout: float = 40.0,
        verbose: bool = True,
    ) -> None:
        self.mailto = mailto or os.environ.get("AI4S_CONTACT_EMAIL", "student@example.edu")
        self.cache_dir = cache_dir or CROSSREF_CACHE
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_requests = max_requests
        self.min_interval = min_interval
        self.timeout = timeout
        self.verbose = verbose
        self.requests_made = 0
        self.cache_hits = 0
        self._last_call = 0.0

    def _request(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        query = {k: v for k, v in (params or {}).items() if v not in (None, "", [])}
        query.setdefault("mailto", self.mailto)
        url = f"{CROSSREF_BASE}{path}" + (f"?{urllib.parse.urlencode(query)}" if query else "")

        cached = self.cache_dir / f"{hashlib.sha1(url.encode()).hexdigest()[:16]}.json"
        if cached.exists():
            self.cache_hits += 1
            return json.loads(cached.read_text(encoding="utf-8"))

        if self.requests_made >= self.max_requests:
            raise BudgetExceeded(f"Crossref 请求预算 {self.max_requests} 已用完（本轮跳过）")

        wait = self.min_interval - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)

        for attempt in range(3):
            try:
                request = urllib.request.Request(url, headers={"User-Agent": f"ai4s-survey-workbench/0.3 (mailto:{self.mailto})"})
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.requests_made += 1
                self._last_call = time.monotonic()
                cached.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                if self.verbose:
                    items = (payload.get("message") or {}).get("items")
                    size = len(items) if items is not None else 1
                    print(f"  [crossref] {path} → {size} 条")
                return payload
            except urllib.error.HTTPError as error:
                if error.code in (429, 500, 502, 503):
                    time.sleep(2 * (attempt + 1))
                    continue
                raise RuntimeError(f"Crossref {error.code}: {error.reason} ({url})") from error
            except (urllib.error.URLError, TimeoutError) as error:
                if attempt == 2:
                    raise RuntimeError(f"Crossref 网络错误：{error}") from error
                time.sleep(2 * (attempt + 1))
        raise RuntimeError("Crossref 重试 3 次仍失败")

    # ------------------------------------------------------------------ 检索
    def search(
        self,
        query: str,
        *,
        per_page: int = 100,
        year_from: int | None = 2022,
        type_filter: str | None = None,
        extra_filter: str | None = None,
    ) -> list[dict[str, Any]]:
        filters = []
        if year_from:
            filters.append(f"from-pub-date:{year_from}-01-01")
        if type_filter:
            filters.append(f"type:{type_filter}")
        if extra_filter:
            filters.append(extra_filter)
        params: dict[str, Any] = {
            "query.bibliographic": query,
            "rows": min(per_page, 100),
            "select": ",".join(CROSSREF_SELECT),
        }
        if filters:
            params["filter"] = ",".join(filters)
        payload = self._request("/works", params)
        return list((payload.get("message") or {}).get("items") or [])

    def by_doi(self, doi: str) -> dict[str, Any] | None:
        cleaned = normalize_doi_text(doi)
        if not cleaned:
            return None
        try:
            payload = self._request(f"/works/{urllib.parse.quote(cleaned)}", {"select": ",".join(CROSSREF_SELECT)})
        except RuntimeError:
            return None
        return payload.get("message")

    def references_of(self, doi: str) -> list[str]:
        """后向滚雪球：取该 DOI 的参考文献列表里的 DOI（Crossref ``reference`` 字段）。"""
        item = self.by_doi(doi)
        if not item:
            return []
        refs: list[str] = []
        for reference in item.get("reference") or []:
            ref_doi = normalize_doi_text(str(reference.get("DOI") or ""))
            if ref_doi:
                refs.append(ref_doi)
        return refs

    # ------------------------------------------------------------------ 归一
    def normalize(self, item: dict[str, Any], *, origin: str = "keyword") -> RetrievedPaper | None:
        raw_title = item.get("title") or []
        title = str(raw_title[0] if isinstance(raw_title, list) and raw_title else ("" if isinstance(raw_title, list) else raw_title)).strip()
        if not title:
            return None

        raw_venue = item.get("container-title") or []
        venue = str(raw_venue[0] if isinstance(raw_venue, list) and raw_venue else ("" if isinstance(raw_venue, list) else raw_venue)).strip()
        doi = normalize_doi_text(str(item.get("DOI") or ""))

        issued = (item.get("issued") or {}).get("date-parts") or [[]]
        year = issued[0][0] if issued and issued[0] else None

        authors: list[str] = []
        for author in item.get("author") or []:
            name = " ".join(part for part in (author.get("given", ""), author.get("family", "")) if part).strip()
            if not name and author.get("name"):
                name = str(author["name"])
            if name:
                authors.append(name)

        abstract = JATS_TAG.sub(" ", str(item.get("abstract") or "")).strip()
        abstract = re.sub(r"\s+", " ", abstract)

        raw_type = str(item.get("type") or "")
        source_type = CROSSREF_TYPE_MAP.get(raw_type, "期刊会议")
        if source_type in ("期刊会议", "综述") and re.search(
            r"\b(survey|review|overview|systematic)\b", f"{title} {venue}".lower()
        ):
            source_type = "综述"

        return RetrievedPaper(
            external_id="cr-" + hashlib.sha1((doi or title).encode()).hexdigest()[:12],
            title=title,
            authors=authors,
            year=year,
            doi=doi,
            venue=venue or str(item.get("publisher") or ""),
            source_type=source_type,
            category=classify_category(title, abstract, venue),
            abstract=abstract,
            url=str(item.get("URL") or (f"https://doi.org/{doi}" if doi else "")),
            language="en",
            citation_count=int(item.get("is-referenced-by-count") or 0),
            origin=origin,
            raw_type=raw_type,
        )


def normalize_doi_text(doi: str) -> str:
    """DOI 归一化：去前缀、小写、去空白。"""
    cleaned = (doi or "").strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        cleaned = cleaned.removeprefix(prefix)
    return cleaned.strip()


# --------------------------------------------------------------------------- arXiv
ARXIV_BASE = "https://export.arxiv.org/api/query"
ARXIV_CACHE = REPO_ROOT / "data" / "cache" / "arxiv"
ATOM = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


class ArxivClient:
    """arXiv Atom API 客户端（免费；官方要求请求间隔 ≥ 3 秒，本类默认 3.1s）。"""

    name = "arxiv"

    def __init__(
        self,
        *,
        cache_dir: Path | None = None,
        max_requests: int = 30,
        min_interval: float = 3.1,
        timeout: float = 40.0,
        verbose: bool = True,
    ) -> None:
        self.cache_dir = cache_dir or ARXIV_CACHE
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_requests = max_requests
        self.min_interval = min_interval
        self.timeout = timeout
        self.verbose = verbose
        self.requests_made = 0
        self.cache_hits = 0
        self._last_call = 0.0

    def _request(self, params: dict[str, Any]) -> str:
        query = {k: v for k, v in params.items() if v not in (None, "", [])}
        url = f"{ARXIV_BASE}?{urllib.parse.urlencode(query)}"
        cached = self.cache_dir / f"{hashlib.sha1(url.encode()).hexdigest()[:16]}.xml"
        if cached.exists():
            self.cache_hits += 1
            return cached.read_text(encoding="utf-8")
        if self.requests_made >= self.max_requests:
            raise BudgetExceeded(f"arXiv 请求预算 {self.max_requests} 已用完（本轮跳过）")

        wait = self.min_interval - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)

        request = urllib.request.Request(url, headers={"User-Agent": "ai4s-survey-workbench/0.3"})
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            text = response.read().decode("utf-8")
        self.requests_made += 1
        self._last_call = time.monotonic()
        cached.write_text(text, encoding="utf-8")
        return text

    def search(self, query: str, *, per_page: int = 50, sort: str = "relevance") -> list[dict[str, Any]]:
        params = {
            "search_query": f'all:"{query}"',
            "start": 0,
            "max_results": min(per_page, 100),
            "sortBy": sort,
        }
        text = self._request(params)
        return self._parse(text, label=query)

    def by_ids(self, arxiv_ids: list[str], *, chunk: int = 50) -> list[dict[str, Any]]:
        """按 arXiv id 批量取元数据（滚雪球时把 arXiv DOI 一次解析完，省请求）。"""
        items: list[dict[str, Any]] = []
        for start in range(0, len(arxiv_ids), chunk):
            batch = [item for item in arxiv_ids[start:start + chunk] if item]
            if not batch:
                continue
            text = self._request({"id_list": ",".join(batch), "max_results": len(batch)})
            items.extend(self._parse(text, label=f"id_list[{len(batch)}]"))
        return items

    def _parse(self, text: str, *, label: str = "") -> list[dict[str, Any]]:
        root = ET.fromstring(text)
        items: list[dict[str, Any]] = []
        for entry in root.findall("a:entry", ATOM):
            items.append(
                {
                    "id": entry.findtext("a:id", "", ATOM),
                    "title": (entry.findtext("a:title", "", ATOM) or "").strip(),
                    "summary": (entry.findtext("a:summary", "", ATOM) or "").strip(),
                    "published": entry.findtext("a:published", "", ATOM),
                    "authors": [node.findtext("a:name", "", ATOM) for node in entry.findall("a:author", ATOM)],
                    "journal_ref": entry.findtext("arxiv:journal_ref", "", ATOM),
                    "doi": entry.findtext("arxiv:doi", "", ATOM),
                }
            )
        if self.verbose:
            print(f"  [arxiv] {label} → {len(items)} 条")
        return items

    def normalize(self, item: dict[str, Any], *, origin: str = "keyword") -> RetrievedPaper | None:
        title = re.sub(r"\s+", " ", str(item.get("title") or "")).strip()
        if not title:
            return None
        raw_id = str(item.get("id") or "")
        arxiv_id = raw_id.rsplit("/abs/", 1)[-1]
        published = str(item.get("published") or "")
        year = int(published[:4]) if published[:4].isdigit() else None
        abstract = re.sub(r"\s+", " ", str(item.get("summary") or "")).strip()
        journal_ref = str(item.get("journal_ref") or "").strip()
        doi = normalize_doi_text(str(item.get("doi") or ""))
        # 已正式发表（有 journal_ref / DOI）的按会议期刊计，否则按预印本
        source_type = "期刊会议" if (journal_ref or doi) else "预印本"
        return RetrievedPaper(
            external_id=f"arxiv-{arxiv_id.replace('/', '-')}",
            title=title,
            authors=[name for name in item.get("authors") or [] if name],
            year=year,
            doi=doi,
            venue=journal_ref or "arXiv",
            source_type=source_type,
            category=classify_category(title, abstract, journal_ref),
            abstract=abstract,
            url=f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else "",
            arxiv_id=arxiv_id,
            language="en",
            citation_count=0,
            origin=origin,
            raw_type="preprint",
        )


def build_clients(
    *,
    mailto: str | None = None,
    openalex_requests: int = 30,
    crossref_requests: int = 400,
    arxiv_requests: int = 24,
    s2_requests: int = 12,
    include_mock: bool = True,
    verbose: bool = True,
) -> list[Any]:
    """按优先级装配数据源（全部失败时由编排层启用 ``local_mock`` 兜底）。

    顺序：OpenAlex（主）→ Semantic Scholar → arXiv → Crossref（免费无 key 的补充源）
    → local_mock（离线兜底，只读本地 9 篇种子）。
    """
    return [
        OpenAlexClient(mailto=mailto, max_requests=openalex_requests, verbose=verbose),
        SemanticScholarClient(max_requests=s2_requests, verbose=verbose),
        ArxivClient(max_requests=arxiv_requests, verbose=verbose),
        CrossrefClient(mailto=mailto, max_requests=crossref_requests, verbose=verbose),
        OpenCitationsClient(verbose=verbose),
        LocalMockClient(verbose=verbose),
    ] if include_mock else [
        OpenAlexClient(mailto=mailto, max_requests=openalex_requests, verbose=verbose),
        SemanticScholarClient(max_requests=s2_requests, verbose=verbose),
        ArxivClient(max_requests=arxiv_requests, verbose=verbose),
        CrossrefClient(mailto=mailto, max_requests=crossref_requests, verbose=verbose),
        OpenCitationsClient(verbose=verbose),
    ]


# --------------------------------------------------------------------------- OpenCitations
OC_BASE = "https://api.opencitations.net/index/v2"
OC_CACHE = REPO_ROOT / "data" / "cache" / "opencitations"


class OpenCitationsClient:
    """OpenCitations Index（COCI）客户端：只提供引文链接，不提供元数据。

    用途：OpenAlex ``cites`` / S2 ``citations`` 不可用时的滚雪球替代——
    先拿 ``references``（后向）与 ``citations``（前向）的 DOI，再把 DOI 交给
    Crossref（出版社 DOI）或 arXiv ``id_list``（arXiv DOI）解析成元数据。
    """

    name = "opencitations"

    def __init__(
        self,
        *,
        cache_dir: Path | None = None,
        max_requests: int = 40,
        min_interval: float = 0.5,
        timeout: float = 30.0,
        verbose: bool = True,
    ) -> None:
        self.cache_dir = cache_dir or OC_CACHE
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_requests = max_requests
        self.min_interval = min_interval
        self.timeout = timeout
        self.verbose = verbose
        self.requests_made = 0
        self.cache_hits = 0
        self._last_call = 0.0

    def _request(self, path: str) -> list[dict[str, Any]]:
        url = f"{OC_BASE}{path}"
        cached = self.cache_dir / f"{hashlib.sha1(url.encode()).hexdigest()[:16]}.json"
        if cached.exists():
            self.cache_hits += 1
            return json.loads(cached.read_text(encoding="utf-8"))
        if self.requests_made >= self.max_requests:
            raise BudgetExceeded(f"OpenCitations 请求预算 {self.max_requests} 已用完")

        wait = self.min_interval - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)
        request = urllib.request.Request(url, headers={"User-Agent": "ai4s-survey-workbench/0.3"})
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
        self.requests_made += 1
        self._last_call = time.monotonic()
        cached.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        if self.verbose:
            print(f"  [opencitations] {path} → {len(payload) if isinstance(payload, list) else '?'} 条")
        return payload

    @staticmethod
    def _doi_of(field: str) -> str:
        """从 ``omid:br/0 doi:xxx openalex:W1`` 这样的串里抠出 DOI。"""
        for token in str(field or "").split():
            if token.startswith("doi:"):
                return normalize_doi_text(token[4:])
        return ""

    def references(self, doi: str) -> list[str]:
        """后向：该 DOI 引用了谁。"""
        payload = self._request(f"/references/doi:{urllib.parse.quote(normalize_doi_text(doi), safe='')}")
        return [self._doi_of(row.get("cited", "")) for row in payload if self._doi_of(row.get("cited", ""))]

    def citations(self, doi: str) -> list[str]:
        """前向：谁引用了该 DOI。"""
        payload = self._request(f"/citations/doi:{urllib.parse.quote(normalize_doi_text(doi), safe='')}")
        return [self._doi_of(row.get("citing", "")) for row in payload if self._doi_of(row.get("citing", ""))]


# --------------------------------------------------------------------------- Semantic Scholar
S2_BASE = "https://api.semanticscholar.org/graph/v1"
S2_CACHE = REPO_ROOT / "data" / "cache" / "s2"
S2_FIELDS = "title,year,venue,externalIds,citationCount,abstract,authors,publicationTypes,publicationVenue"


class SemanticScholarClient:
    """Semantic Scholar Graph API（免费；无 key 时约 1 req/s 且常 429，需优雅降级）。

    支持 ``references`` / ``citations``，因此在前向滚雪球时是 OpenAlex cites 的替代品。
    """

    name = "semantic_scholar"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        cache_dir: Path | None = None,
        max_requests: int = 12,
        min_interval: float = 3.0,
        timeout: float = 30.0,
        verbose: bool = True,
    ) -> None:
        self.api_key = api_key or os.environ.get("S2_API_KEY", "")
        self.cache_dir = cache_dir or S2_CACHE
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_requests = max_requests
        self.min_interval = min_interval
        self.timeout = timeout
        self.verbose = verbose
        self.requests_made = 0
        self.cache_hits = 0
        self.degraded = False
        self._last_call = 0.0

    def _request(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        if self.degraded:
            raise BudgetExceeded("Semantic Scholar 已限流（429），本轮跳过")

        query = {k: v for k, v in params.items() if v not in (None, "", [])}
        url = f"{S2_BASE}{path}?{urllib.parse.urlencode(query)}"
        cached = self.cache_dir / f"{hashlib.sha1(url.encode()).hexdigest()[:16]}.json"
        if cached.exists():
            self.cache_hits += 1
            return json.loads(cached.read_text(encoding="utf-8"))
        if self.requests_made >= self.max_requests:
            raise BudgetExceeded(f"Semantic Scholar 请求预算 {self.max_requests} 已用完")

        wait = self.min_interval - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)

        headers = {"User-Agent": "ai4s-survey-workbench/0.3"}
        if self.api_key:
            headers["x-api-key"] = self.api_key
        for attempt in range(2):
            try:
                request = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.requests_made += 1
                self._last_call = time.monotonic()
                cached.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                return payload
            except urllib.error.HTTPError as error:
                if error.code in (429, 403):
                    self.degraded = True
                    raise BudgetExceeded(f"Semantic Scholar {error.code}（无 key 限流），自动降级") from error
                if error.code in (500, 502, 503) and attempt == 0:
                    time.sleep(3)
                    continue
                raise RuntimeError(f"Semantic Scholar {error.code}: {error.reason}") from error
            except (urllib.error.URLError, TimeoutError) as error:
                if attempt == 0:
                    time.sleep(3)
                    continue
                raise RuntimeError(f"Semantic Scholar 网络错误：{error}") from error
        raise RuntimeError("Semantic Scholar 重试失败")

    def search(self, query: str, *, per_page: int = 100, year_from: int | None = 2022) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"query": query, "limit": min(per_page, 100), "fields": S2_FIELDS}
        if year_from:
            params["year"] = f"{year_from}-"
        payload = self._request("/paper/search", params)
        items = list(payload.get("data") or [])
        if self.verbose:
            print(f"  [s2] {query} → {len(items)} 条")
        return items

    def references(self, paper_id: str, *, limit: int = 100) -> list[dict[str, Any]]:
        payload = self._request(f"/paper/{urllib.parse.quote(paper_id, safe=':/')}/references", {"fields": S2_FIELDS, "limit": min(limit, 100)})
        return [row.get("citedPaper") or {} for row in payload.get("data") or []]

    def citations(self, paper_id: str, *, limit: int = 100) -> list[dict[str, Any]]:
        payload = self._request(f"/paper/{urllib.parse.quote(paper_id, safe=':/')}/citations", {"fields": S2_FIELDS, "limit": min(limit, 100)})
        return [row.get("citingPaper") or {} for row in payload.get("data") or []]

    def normalize(self, item: dict[str, Any], *, origin: str = "keyword") -> RetrievedPaper | None:
        title = re.sub(r"\s+", " ", str(item.get("title") or "")).strip()
        if not title:
            return None
        ids = item.get("externalIds") or {}
        doi = normalize_doi_text(str(ids.get("DOI") or ""))
        arxiv_id = str(ids.get("ArXiv") or "")
        venue = str(item.get("venue") or "")
        abstract = re.sub(r"\s+", " ", str(item.get("abstract") or "")).strip()
        types = [str(kind) for kind in item.get("publicationTypes") or []]
        if doi:
            source_type = "期刊会议"
        elif arxiv_id or "arXiv" in venue:
            source_type = "预印本"
        else:
            source_type = "期刊会议"
        if source_type == "期刊会议" and re.search(r"\b(survey|review|overview|systematic)\b", f"{title} {venue}".lower()):
            source_type = "综述"
        return RetrievedPaper(
            external_id="s2-" + str(ids.get("CorpusId") or hashlib.sha1(title.encode()).hexdigest()[:10]),
            title=title,
            authors=[str((author or {}).get("name") or "") for author in item.get("authors") or [] if (author or {}).get("name")],
            year=item.get("year"),
            doi=doi,
            venue=venue,
            source_type=source_type,
            category=classify_category(title, abstract, venue),
            abstract=abstract,
            url=str(item.get("url") or (f"https://doi.org/{doi}" if doi else f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else "")),
            arxiv_id=arxiv_id,
            language="en",
            citation_count=int(item.get("citationCount") or 0),
            origin=origin,
            raw_type=",".join(types),
        )


# --------------------------------------------------------------------------- 离线兜底
class LocalMockClient:
    """全部在线源不可用时的兜底：只读本地 9 篇种子元数据，保证管道可跑通。

    产出记录的 ``origin="mock"``，``verified=0``——它们是真实的种子文献，
    但不是本轮联网检索得到的，报告里会明确标注，避免把「离线兜底」当成「检索结果」。
    """

    name = "local_mock"

    def __init__(self, *, verbose: bool = True) -> None:
        self.verbose = verbose
        self.requests_made = 0
        self.cache_hits = 0
        self._papers: list[RetrievedPaper] | None = None

    def _load(self) -> list[RetrievedPaper]:
        if self._papers is not None:
            return self._papers
        from backend import db

        papers: list[RetrievedPaper] = []
        for record in db.load_seed_records():
            title = str(record.get("title") or "").strip()
            if not title:
                continue
            papers.append(
                RetrievedPaper(
                    external_id=str(record.get("id") or f"seed-{len(papers) + 1}"),
                    title=title,
                    authors=list(record.get("authors") or []),
                    year=record.get("year"),
                    doi=normalize_doi_text(str(record.get("doi") or "")),
                    venue=str(record.get("venue") or ""),
                    source_type=str(record.get("source_type") or "预印本"),
                    category=str(record.get("category") or classify_category(title)),
                    abstract=str(record.get("abstract") or ""),
                    url=str(record.get("url") or ""),
                    arxiv_id=str(record.get("arxiv_id") or ""),
                    language=str(record.get("language") or "en"),
                    citation_count=int(record.get("citation_count") or 0),
                    origin="mock",
                    note="离线兜底：本地种子元数据",
                )
            )
        self._papers = papers
        if self.verbose:
            print(f"  [local_mock] 载入本地种子 {len(papers)} 条（离线兜底）")
        return papers

    def search(self, query: str, *, per_page: int = 200, year_from: int | None = None) -> list[RetrievedPaper]:
        return self._load()

    def normalize(self, item: RetrievedPaper, *, origin: str = "mock") -> RetrievedPaper:
        return item
