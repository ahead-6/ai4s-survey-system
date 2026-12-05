"""学术搜索工具 / Academic search MCP tool.

对应作业2 图3 的 `T1 学术搜索`，以及综述写作工作流第 1 步「文献检索」。

目标：为「智能体思维链压缩（Agent Chain-of-Thought Compression）」方向
检索不少于 200 篇参考文献，且来源结构满足作业要求（期刊/会议 80+、
综述 30+、标准 20+、中文核心 30+、白皮书 20+、专著 10+、预印本 10+）。

数据源规划（多源去重，DOI 归一）：
- OpenAlex        : 覆盖广、有 cited_by_count，适合做引用网络
- Semantic Scholar: 有 TLDR 摘要与 influentialCitationCount
- Crossref        : DOI 元数据权威来源，用于引用校验兜底
- arXiv           : 预印本（CoT / reasoning compression 主战场）
- CNKI/万方        : 中文核心（占位，需机构权限，P3 视情况接入）

实现状态：CORE（骨架已定义，P3 落地）。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import MCPTool, ToolMaturity, ToolResult, ToolSpec


class AcademicSearchTool(MCPTool):
    """多源学术检索。

    典型调用::

        await tool.call(
            query='("chain-of-thought" OR CoT) AND (compress* OR distill* OR prun*)',
            sources=["openalex", "arxiv", "semantic_scholar"],
            year_from=2022,
            limit=50,
        )
    """

    spec: ClassVar[ToolSpec] = ToolSpec(
        name="academic_search",
        description=(
            "Search academic literature across OpenAlex / Semantic Scholar / Crossref / arXiv. "
            "Returns normalized records (title, authors, year, venue, doi, abstract, citation counts)."
        ),
        maturity=ToolMaturity.CORE,
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "检索式，支持布尔与字段限定"},
                "sources": {"type": "array", "items": {"type": "string"}},
                "year_from": {"type": "integer"},
                "year_to": {"type": "integer"},
                "limit": {"type": "integer", "default": 50},
                "venue_types": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["query"],
        },
        side_effects=("network",),
        rate_limit="10 req/s",
    )

    async def call(self, **kwargs: Any) -> ToolResult:
        """执行检索并返回规范化文献记录列表。

        TODO(P3):
        1. 按 source 并发请求（``httpx.AsyncClient`` + 令牌桶限流）；
        2. 归一化字段：doi 小写、title 去标点、author 姓在前；
        3. 跨源去重：DOI 优先，其次 title 的 SimHash；
        4. 返回 ``{"records": [...], "source_stats": {...}}``，
           原始响应存 MinIO，``raw_ref`` 回填 object key。
        """
        raise NotImplementedError("AcademicSearchTool.call 计划在里程碑 P3 实现")

    async def fetch_by_doi(self, doi: str) -> ToolResult:
        """按 DOI 拉取权威元数据，供 CitationValidationAgent 使用。"""
        raise NotImplementedError("TODO(P3): Crossref /doi/{doi} 查询")

    async def expand_citations(self, doi: str, *, direction: str = "forward", limit: int = 20) -> ToolResult:
        """引文扩展（forward: 谁引用了我；backward: 参考文献）。用于滚雪球检索。"""
        raise NotImplementedError("TODO(P3): OpenAlex cited_by / referenced_works")
