"""引用管理工具 / Reference management MCP tool.

对应作业2 图3 的 `T5 引用管理`，以及「所有引用需进入引用管理工具，
生成 BibTeX 或 RIS」的硬性要求。

职责：
- 归一化引用记录（DOI 优先，缺失时用 arXiv id / ISBN 兜底）
- 去重（DOI、标题+年、作者+标题模糊匹配三级）
- 生成稳定 citekey：``firstauthorYYYYkeyword``
- 导出 BibTeX / RIS / CSL-JSON
- 统计来源结构（期刊会议 / 综述 / 标准 / 中文核心 / 白皮书 / 专著 / 预印本），
  直接对应作业2 的「参考文献来源建议」表

实现状态：CORE（骨架已定义，P3 落地）。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import MCPTool, ToolMaturity, ToolResult, ToolSpec

#: 作业要求的来源配额，供 ``coverage_report`` 对照检查。
REQUIRED_QUOTA: dict[str, int] = {
    "journal_conference": 80,
    "survey": 30,
    "standard": 20,
    "chinese_core": 30,
    "whitepaper_report": 20,
    "book": 10,
    "preprint": 10,
}


class ReferenceManagerTool(MCPTool):
    """引用库管理：增删查、去重、导出、覆盖率报告。"""

    spec: ClassVar[ToolSpec] = ToolSpec(
        name="reference_manager",
        description=(
            "Maintain the survey bibliography: upsert normalized records, deduplicate, "
            "assign citekeys, export BibTeX/RIS/CSL-JSON, and report source coverage against quotas."
        ),
        maturity=ToolMaturity.CORE,
        input_schema={
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["upsert", "list", "dedupe", "export", "coverage_report"],
                },
                "records": {"type": "array", "items": {"type": "object"}},
                "fmt": {"type": "string", "enum": ["bibtex", "ris", "csl-json"], "default": "bibtex"},
                "project_id": {"type": "string"},
            },
            "required": ["action"],
        },
        side_effects=("db",),
    )

    async def call(self, **kwargs: Any) -> ToolResult:
        """按 ``action`` 分发。

        TODO(P3): 引用库落 PostgreSQL（``references`` / ``reference_sources`` 表），
        导出结果作为 Artifact 登记到账本（``kind="refs.bib"``）。
        """
        raise NotImplementedError("ReferenceManagerTool.call 计划在里程碑 P3 实现")

    async def coverage_report(self, project_id: str) -> ToolResult:
        """返回各来源类别的实际数量与配额差距，驱动下一轮定向补检。"""
        raise NotImplementedError("TODO(P3): 按 REQUIRED_QUOTA 计算缺口")
