"""规划主智能体 / Planning Master Agent.

作业2 图3 的 `MASTER 规划主智能体`，图4 工作流的调度者。

职责
----
1. **需求澄清**：把用户的自然语言请求（如「帮我写一篇智能体思维链压缩的综述，
   不少于 200 篇文献」）解析为结构化目标：主题、篇幅、文献配额、语言、截止时间。
2. **计划生成（Plan-First）**：产出 ``ExecutionPlan``（DAG），为每一步指定
   目标智能体、依赖、验收条件与预算；高风险步骤标记 ``require_approval``。
3. **调度**：按 ``ready_steps`` 派发 ``AgentTask``，处理重试、降级、可选步骤跳过。
4. **冲突与收敛**：引用校验不通过 → 回到写作/检索步骤；文献配额不足 → 追加检索轮次。
5. **人机协同**：计划提交用户审批（左栏计划卡片 + 中栏进度），审批结果写账本。

输入 / 输出
-----------
- 输入 ``AgentTask.inputs``: ``{"request": str, "constraints": {...}}``
- 输出 ``AgentResult.outputs``:
  ``{"plan.execution": ExecutionPlan, "plan.rationale": str}``

账本事件
--------
``agent.planning_master.started`` / ``plan.created`` / ``plan.step.scheduled`` /
``plan.step.finished`` / ``plan.revised`` / ``human.approved``

实现状态：**CORE（核心实现）** —— 评分点「智能体编排机制」。
P2 阶段实现：模板计划 + 规则化重规划；LLM 生成计划作为增强项。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .plan import ExecutionPlan
from .registry import registry


@registry.register
class PlanningMasterAgent(BaseAgent):
    """把请求变成计划，并驱动子智能体执行。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="planning_master",
        display_name="规划主智能体 / Planning Master",
        role=AgentRole.MASTER,
        implementation=ImplementationLevel.CORE,
        summary="将自然语言研究请求转化为带依赖关系的执行计划，并调度 5 个子智能体协同完成综述。",
        capabilities=("intent_parsing", "plan_generation", "dag_scheduling", "replanning", "human_approval"),
        consumes=("user.request", "validation.report"),
        produces=("plan.execution", "plan.rationale"),
        tools=(),  # 主智能体只编排，不直接调工具（保持职责单一）
        required_inputs=("request",),
        max_retries=0,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """生成执行计划并等待审批。

        TODO(P2):
        1. 解析 ``task.inputs["request"]``：抽取主题、页数、文献数、语言、时间窗；
        2. 生成计划：先用 ``ExecutionPlan.from_template`` 打底，再用 LLM 补
           ``objective`` / ``acceptance``；校验 ``plan.validate()``；
        3. 落账本 ``plan.created``，并把计划登记为 Artifact（kind="plan.execution"）；
        4. 若 ``context.require_approval``：返回 ``AgentStatus.BLOCKED`` 等待审批，
           审批回调再触发 ``dispatch``；
        5. 否则直接进入调度循环（见 ``dispatch``）。
        """
        raise NotImplementedError("PlanningMasterAgent.run 计划在里程碑 P2 实现")

    async def dispatch(self, plan: ExecutionPlan) -> AgentResult:
        """按拓扑序调度子智能体，直到计划完成或阻塞。

        TODO(P2):
        - 取 ``plan.ready_steps(done)``，为每步构造 ``AgentTask`` 并并发执行；
        - 失败处理：``step.optional`` 则标记 skipped，否则触发 ``replan``；
        - 每步结束写 ``plan.step.finished``，携带 status / metrics / artifact 引用；
        - 全部完成后汇总为 ``run.finished`` 事件与最终 Artifact 清单。
        """
        raise NotImplementedError("PlanningMasterAgent.dispatch 计划在里程碑 P2 实现")

    async def replan(self, plan: ExecutionPlan, failed_step_id: str, reason: str) -> ExecutionPlan:
        """局部重规划：保留已完成步骤，只重写下游子图。

        TODO(P2): 规则表（如「引用校验失败 → 回到 draft」「配额不足 → 追加 search」）
        + 版本号自增，旧计划保留为历史 Artifact 以支持分支对比。
        """
        raise NotImplementedError("PlanningMasterAgent.replan 计划在里程碑 P2 实现")
