"""数据分析智能体 / Data Analysis Agent.

作业2 图3 的 `AG3 数据分析智能体`，图4 工作流第 3 步（分类归档）。

职责
----
1. **文献计量**：来源类型分布、主题分类分布、年份分布，直接产出作业2 要求的
   「参考文献来源建议」达标表（含配额与缺口）。
2. **主题聚类**：P7 接嵌入聚类；当前**不做**聚类，如实标注为规则式计量。
3. **图表产物**：P7 接 matplotlib/vega-lite；当前只给可渲染的表格数据。

输入 / 输出
-----------
- 输入: ``{"records": [...], "topic": str}``
- 输出: ``{"stats.tables": {...}, "stats.figures": [], "stats.clusters": []}``

账本事件
--------
``tool.called``（library_stats）/ ``agent.degraded``（诚实标注降级理由）/
``artifact.created``（stats.tables）

实现状态：**PLACEHOLDER（占位）** —— 计量部分用规则脚本真实计算，
聚类与图表仍未实现，因此在时间线上显式发 ``agent.degraded`` 事件。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry


@registry.register
class DataAnalysisAgent(BaseAgent):
    """文献计量与主题聚类。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="data_analysis",
        display_name="数据分析智能体 / Data Analysis",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.PLACEHOLDER,
        summary="统计文献来源与年份分布、聚类主题、生成综述所需图表（占位：仅规则式计量）。",
        capabilities=("bibliometrics", "topic_clustering", "trend_detection", "chart_rendering"),
        consumes=("search.records", "search.screened"),
        produces=("stats.tables", "stats.figures", "stats.clusters"),
        tools=("library_stats",),
        required_inputs=("records",),
        max_retries=1,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """计算达标表：来源类型、主题分类、年份分布与配额缺口。"""
        from .literature_search import QUOTA

        records = list(task.inputs.get("records") or [])
        tool_result = await self.call_tool("library_stats", {})
        stats: dict[str, Any] = dict(tool_result.data or {}) if getattr(tool_result, "ok", False) else {}

        by_source = stats.get("by_source_type") or _count(record.get("source_type") for record in records)
        by_category = stats.get("by_category") or _count(record.get("category") for record in records)
        by_year = stats.get("by_year") or _count(record.get("year") for record in records)
        total = int(stats.get("total") or len(records))

        quota_table = [
            {
                "来源类型": name,
                "目标": cap,
                "实际": int(by_source.get(name, 0)),
                "缺口": max(0, cap - int(by_source.get(name, 0))),
            }
            for name, cap in QUOTA.items()
        ]
        gap_total = sum(row["缺口"] for row in quota_table)

        self.emit(
            "agent.degraded",
            {
                "step_id": task.step_id,
                "reason": "占位实现：只做规则式计量，未做嵌入聚类与图表渲染（P7）",
                "n": total,
            },
        )

        tables = {
            "total": total,
            "by_source_type": by_source,
            "by_category": by_category,
            "by_year": dict(sorted(by_year.items())),
            "quota_table": quota_table,
            "quota_gap_total": gap_total,
            "with_doi": int(stats.get("with_doi") or 0),
            "verified": int(stats.get("verified") or 0),
            "note": "计数口径：本地文献库全量（含 9 篇种子）；百分比一律给分母 n。",
        }
        saved = self.save_artifact("stats.tables", tables, metadata={"total": total, "gap": gap_total})

        return AgentResult.ok(
            {"stats.tables": tables, "stats.figures": [], "stats.clusters": []},
            notes=f"共 {total} 篇；来源缺口合计 {gap_total} 篇（规则式计量，无聚类/图表）→ {saved['path']}",
            metrics={"records": float(total), "gap": float(gap_total)},
        )


def _count(values: Any) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        key = str(value or "未知")
        counts[key] = counts.get(key, 0) + 1
    return counts
