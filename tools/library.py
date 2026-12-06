"""本地文献库与规则引擎的 MCP 工具封装 / MCP tools over the local library.

step 6 起，智能体不再直接从 ``backend.db`` 抓数据，而是走 MCP 工具 ——
这样「谁在什么时候查了什么」都会在账本里留下 ``tool.called`` 事件。

三个工具（都在 ``tools/base.py`` 的 ``ToolRegistry`` 注册）：

====================  ===============================================================
工具名                 作用
====================  ===============================================================
``library_query``     按条数/来源类型/分类/关键词查 SQLite 文献表（只读）
``library_stats``     按来源类型、分类、年份做分组计数（只读）
``citation_rules``    调用引用规则引擎（``agents/citation_validation_agent.py``）
====================  ===============================================================

分工说明：本模块只做**协议外壳 + 参数校验**，业务逻辑分别在 ``backend.db``（数据）
与规则引擎（判定）里；``citation_rules`` 是规则引擎的 MCP 门面，规则本身仍放在
agents 层，避免把 400 行判定逻辑复制两份。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import MCPTool, ToolMaturity, ToolResult, ToolSpec


class LibraryQueryTool(MCPTool):
    """只读查询本地文献表（200 篇规模的 SQLite）。"""

    spec: ClassVar[ToolSpec] = ToolSpec(
        name="library_query",
        description="查询本地文献库（SQLite）。支持按来源类型、主题分类与关键词过滤，返回按被引倒序的文献元数据。",
        maturity=ToolMaturity.CORE,
        input_schema={
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "minimum": 1, "maximum": 1000, "default": 200},
                "source_type": {"type": "string", "description": "期刊会议 / 综述 / 标准 / 中文核心 / 白皮书 / 专著 / 预印本"},
                "category": {"type": "string", "description": "显式压缩 / 隐式压缩 / 智能体场景特化 / 评估基准"},
                "keyword": {"type": "string", "description": "标题/摘要关键词，空格分隔多个"},
            },
            "required": [],
        },
        output_schema={"type": "object", "properties": {"papers": {"type": "array"}, "total": {"type": "integer"}}},
        side_effects=("db",),
    )

    async def call(self, **kwargs: Any) -> ToolResult:
        from backend import db

        limit = int(kwargs.get("limit") or 200)
        source_type = str(kwargs.get("source_type") or "").strip()
        category = str(kwargs.get("category") or "").strip()
        keyword = str(kwargs.get("keyword") or "").strip()

        if keyword:
            papers, total = db.search_papers(keywords=keyword.split(), limit=limit)
        else:
            papers, total = db.list_papers(limit=limit), db.count_papers()

        if source_type:
            papers = [paper for paper in papers if paper.get("source_type") == source_type]
        if category:
            papers = [paper for paper in papers if paper.get("category") == category]

        return ToolResult.success({"papers": papers, "total": total}, count=float(len(papers)))


class LibraryStatsTool(MCPTool):
    """文献计量：来源类型 / 主题分类 / 年份分布。"""

    spec: ClassVar[ToolSpec] = ToolSpec(
        name="library_stats",
        description="统计本地文献库的来源类型、主题分类与年份分布，返回可直接进综述的达标表数据。",
        maturity=ToolMaturity.CORE,
        input_schema={"type": "object", "properties": {}, "required": []},
        output_schema={"type": "object"},
        side_effects=("db",),
    )

    async def call(self, **kwargs: Any) -> ToolResult:
        from backend import db

        rows = db.list_papers(limit=1000)
        years: dict[str, int] = {}
        for paper in rows:
            key = str(paper.get("year") or "未知")
            years[key] = years.get(key, 0) + 1
        data = {
            "total": len(rows),
            "by_source_type": db.count_by_source_type(),
            "by_category": db.count_by_category(),
            "by_year": dict(sorted(years.items())),
            "with_doi": sum(1 for paper in rows if paper.get("doi")),
            "verified": sum(1 for paper in rows if paper.get("verified")),
        }
        return ToolResult.success(data, rows=float(len(rows)))


class CitationRulesTool(MCPTool):
    """引用规则引擎的 MCP 门面（规则实现仍在 agents 层，避免复制两份判定逻辑）。"""

    spec: ClassVar[ToolSpec] = ToolSpec(
        name="citation_rules",
        description="对一组引用执行三条硬规则：ID 存在性、DOI 重复、IEEE 格式，返回结构化报告。",
        maturity=ToolMaturity.CORE,
        input_schema={
            "type": "object",
            "properties": {
                "citations": {"type": "array", "description": "引用列表：[3] / P0003 / doi / 完整 IEEE 串 / {ref_no: 3}"},
                "check_db_integrity": {"type": "boolean", "default": True},
            },
            "required": ["citations"],
        },
        output_schema={"type": "object"},
        side_effects=("db",),
    )

    async def call(self, **kwargs: Any) -> ToolResult:
        from agents.citation_validation_agent import validate_citations
        from backend import db

        citations = list(kwargs.get("citations") or [])
        report = validate_citations(
            citations,
            db.list_papers(limit=1000),
            check_db_integrity=bool(kwargs.get("check_db_integrity", True)),
        )
        return ToolResult.success(report.to_dict(), issues=float(len(report.issues)))
