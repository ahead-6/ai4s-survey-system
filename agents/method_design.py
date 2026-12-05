"""方法设计智能体 / Method Design Agent.

作业2 图3 的 `AG2 方法设计智能体`，图4 工作流第 3 步（分类归档 → 提纲设计）。

职责
----
1. **方法分类学（Taxonomy）**：为「智能体思维链压缩」构建分类维度，例如
   压缩对象（token 级 / 步骤级 / 轨迹级 / 隐空间）、压缩时机（在线 / 离线）、
   监督信号（蒸馏 / 强化学习 / 无监督）、评测协议（精度-长度权衡）。
2. **提纲设计（Outline）**：按作业2 建议结构（摘要、引言、理论基础、
   相关工作、关键技术、挑战与趋势、结论）生成三级提纲，并给每节分配文献预算。
3. **方法对比表**：抽取各方法的压缩率、精度损失、适用场景，生成对比矩阵。
4. **论证结构**：为每节给出「论点 → 证据 → 引用」三元组草案，供写作智能体填充。

输入 / 输出
-----------
- 输入: ``{"topic": str, "screened": [...], "outline_template": "assignment2"}``
- 输出: ``{"taxonomy": {...}, "outline": {...}, "method.matrix": {...}}``

账本事件
--------
``taxonomy.built`` / ``outline.proposed`` / ``matrix.built``

实现状态：**SUPPORTING（支撑实现）** —— 提纲用模板 + 规则生成，保证写作流程闭环；
分类学与对比矩阵的自动抽取为增强项（P5）。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry


@registry.register
class MethodDesignAgent(BaseAgent):
    """构建领域分类学与综述提纲。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="method_design",
        display_name="方法设计智能体 / Method Design",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.SUPPORTING,
        summary="从筛选后的文献中归纳分类学、生成三级提纲与章节文献预算，并输出方法对比矩阵。",
        capabilities=("taxonomy_building", "outline_design", "comparison_matrix", "argument_structuring"),
        consumes=("search.screened", "search.coverage"),
        produces=("taxonomy", "outline", "method.matrix"),
        tools=("pdf_parse", "reference_manager"),
        required_inputs=("screened",),
        max_retries=1,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """生成分类学 + 提纲 + 对比矩阵。

        TODO(P5):
        1. 从 ``screened`` 记录中抽取「压缩对象/时机/监督信号/评测」四维标签
           （规则 + 关键词，模型兜底）；
        2. 按作业2 建议结构生成三级提纲，每节标注 ``citations_budget``；
        3. 抽取方法性能数据生成对比矩阵（缺失值显式标记，不得编造）；
        4. 产物登记为 Artifact：``taxonomy`` / ``outline`` / ``method.matrix``。
        """
        raise NotImplementedError("MethodDesignAgent.run 计划在里程碑 P5 实现")

    async def build_outline(self, topic: str, taxonomy: dict[str, Any]) -> dict[str, Any]:
        """生成提纲树：``{section: {title, pages, citations_budget, key_points[]}}``。"""
        raise NotImplementedError("TODO(P5): 模板 + 分类学驱动")

    async def comparison_matrix(self, papers: list[dict]) -> list[dict]:
        """方法对比矩阵：压缩率、精度损失、是否需要训练、开源情况。"""
        raise NotImplementedError("TODO(P5): 表格抽取 + 人工复核标记")
