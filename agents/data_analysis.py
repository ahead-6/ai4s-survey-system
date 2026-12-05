"""数据分析智能体 / Data Analysis Agent.

作业2 图3 的 `AG3 数据分析智能体`，图4 工作流第 3 步（分类归档）。

职责
----
1. **文献计量**：年份分布、来源类型分布、国家/机构分布、被引分布，
   直接生成作业2 要求的「参考文献来源建议」达标表。
2. **主题聚类**：对标题摘要做嵌入聚类，输出主题簇与代表文献，用于章节划分。
3. **趋势分析**：关键词热度随年份变化（思维链压缩领域的关键拐点，
   如 CoT 提出 → 隐空间推理 → 轨迹蒸馏/压缩）。
4. **图表产物**：生成可直接嵌入综述的图（SVG/PNG），并登记为 Artifact。

输入 / 输出
-----------
- 输入: ``{"records": [...], "group_by": ["year", "venue_type", "topic"]}``
- 输出: ``{"stats.tables": {...}, "stats.figures": [...], "stats.clusters": [...]}``

账本事件
--------
``stats.computed`` / ``figure.created``（图表文件引用写入 payload）

实现状态：**PLACEHOLDER（占位）** —— 接口与事件已定义，P5 实现；
期间由 SurveyWritingAgent 用简单计数兜底，不阻塞主线。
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
        summary="统计文献来源与年份分布、聚类主题、生成综述所需图表（占位，P5 实现）。",
        capabilities=("bibliometrics", "topic_clustering", "trend_detection", "chart_rendering"),
        consumes=("search.records", "search.screened"),
        produces=("stats.tables", "stats.figures", "stats.clusters"),
        tools=("data_visualization",),
        required_inputs=("records",),
        max_retries=1,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """计算统计表与图表。

        TODO(P5):
        1. 用 pandas 做分组统计（year / venue_type / country / citations 分箱）；
        2. 嵌入聚类（可用 sentence-transformers + HDBSCAN，或 LLM 直接归纳）；
        3. 生成图表（matplotlib/vega-lite），文件存 MinIO，Artifact 记录 object key；
        4. 输出必须带 ``n=`` 与口径说明，禁止无样本量的百分比。
        """
        raise NotImplementedError("DataAnalysisAgent.run 为占位实现，计划在里程碑 P5 补齐")

    async def source_coverage(self, records: list[dict]) -> dict[str, int]:
        """按作业2 的 7 类来源统计数量，与配额比对。"""
        raise NotImplementedError("TODO(P5): 与 tools.reference_manager.REQUIRED_QUOTA 对齐")
