"""执行计划数据结构 / Execution plan.

Plan-First 编排模型（作业2 第4节）的中间表示：主智能体把自然语言请求
转换为带依赖关系的 DAG，编排引擎按拓扑序调度子智能体。

本模块只放**纯数据 + 图算法**，不做调度、不调模型，便于单测：
``ExecutionPlan.ready_steps(done)`` 与 ``ExecutionPlan.validate()``。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

#: 作业2 图4 给出的标准综述工作流，作为主智能体的默认模板。
DEFAULT_SURVEY_WORKFLOW: tuple[tuple[str, str, str], ...] = (
    ("topic", "选题与需求确认", "planning_master"),
    ("search", "文献检索", "literature_search"),
    ("screen", "筛选与去重", "literature_search"),
    ("classify", "分类与计量", "data_analysis"),
    ("outline", "提纲设计", "method_design"),
    ("draft", "综述撰写", "survey_writing"),
    ("validate", "引用校验", "citation_validation"),
    ("revise", "交叉引用与修订", "survey_writing"),
    ("finalize", "终稿与导出", "survey_writing"),
)


@dataclass(slots=True)
class PlanStep:
    """计划中的一个步骤。"""

    id: str
    title: str
    agent: str                       # 目标智能体名（AgentSpec.name）
    objective: str = ""
    depends_on: tuple[str, ...] = ()
    inputs: Mapping[str, Any] = field(default_factory=dict)
    acceptance: tuple[str, ...] = ()
    optional: bool = False           # True 表示失败可跳过而不阻塞主线
    status: str = "pending"          # pending / running / done / failed / skipped

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "agent": self.agent,
            "objective": self.objective,
            "depends_on": list(self.depends_on),
            "acceptance": list(self.acceptance),
            "optional": self.optional,
            "status": self.status,
        }


@dataclass(slots=True)
class ExecutionPlan:
    """一次运行的完整计划（DAG）。"""

    run_id: str
    goal: str
    steps: list[PlanStep] = field(default_factory=list)
    version: int = 1
    notes: str = ""

    # ------------------------------------------------------------------ 图算法
    def validate(self) -> list[str]:
        """检查 id 唯一、依赖存在、无环。返回问题列表（空表示合法）。"""
        problems: list[str] = []
        ids = [step.id for step in self.steps]
        if len(ids) != len(set(ids)):
            problems.append("duplicate step id")
        known = set(ids)
        for step in self.steps:
            problems += [f"unknown dependency {dep} in step {step.id}" for dep in step.depends_on if dep not in known]
        if not problems and self._has_cycle():
            problems.append("plan contains a cycle")
        return problems

    def _has_cycle(self) -> bool:
        state: dict[str, int] = {}  # 0=未访问 1=访问中 2=已完成
        graph = {step.id: step.depends_on for step in self.steps}

        def visit(node: str) -> bool:
            if state.get(node) == 1:
                return True
            if state.get(node) == 2:
                return False
            state[node] = 1
            for dep in graph.get(node, ()):
                if visit(dep):
                    return True
            state[node] = 2
            return False

        return any(visit(node) for node in graph)

    def ready_steps(self, done: Sequence[str]) -> list[PlanStep]:
        """返回当前可执行步骤：状态 pending 且全部依赖已完成。"""
        done_set = set(done)
        return [s for s in self.steps if s.status == "pending" and set(s.depends_on) <= done_set]

    def topo_order(self) -> list[PlanStep]:
        """拓扑序（稳定：同层按定义顺序）。"""
        remaining = {s.id: set(s.depends_on) for s in self.steps}
        order: list[PlanStep] = []
        by_id = {s.id: s for s in self.steps}
        while remaining:
            ready = [sid for sid, deps in remaining.items() if not deps]
            if not ready:
                raise ValueError("plan contains a cycle")
            for sid in ready:
                order.append(by_id[sid])
                remaining.pop(sid)
            for deps in remaining.values():
                deps.difference_update(ready)
        return order

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "goal": self.goal,
            "version": self.version,
            "notes": self.notes,
            "steps": [step.to_dict() for step in self.steps],
        }

    @classmethod
    def from_template(cls, run_id: str, goal: str, topic: str = "") -> "ExecutionPlan":
        """用作业2 图4 的标准工作流生成初版计划（9 步细粒度版本，供完整流水线用）。"""
        steps: list[PlanStep] = []
        previous: str | None = None
        for step_id, title, agent in DEFAULT_SURVEY_WORKFLOW:
            steps.append(
                PlanStep(
                    id=step_id,
                    title=title,
                    agent=agent,
                    objective=f"{title}：{topic}" if topic else title,
                    depends_on=(previous,) if previous else (),
                )
            )
            previous = step_id
        return cls(run_id=run_id, goal=goal, steps=steps)


#: step 6 真正派发的 5 步流水线（与前端计划卡片、``_plan_steps`` 完全一致）。
#: 每项：``(step_id, 标题, 智能体, 目标)``。数据流靠产物（artifact）串起来：
#: search.records → stats.tables/outline → survey.draft → validation.report。
SURVEY_PIPELINE: tuple[tuple[str, str, str, str], ...] = (
    (
        "step-1",
        "文献检索",
        "literature_search",
        "查本地文献库（{papers} 篇：{sources}），按主题分类归档并输出检索覆盖度",
    ),
    (
        "step-2",
        "分类归档",
        "data_analysis",
        "按来源类型与主题分类学（显式压缩/隐式压缩/智能体场景特化/评估基准）统计，输出达标表",
    ),
    (
        "step-3",
        "提纲设计",
        "method_design",
        "生成三级提纲与每节文献预算，输出分类学（taxonomy）与论证结构",
    ),
    (
        "step-4",
        "分节写作",
        "survey_writing",
        "按提纲分节撰写「{topic}」正文，每段绑定 [n] 引用占位符，正文 ≥5 页",
    ),
    (
        "step-5",
        "引用校验",
        "citation_validation",
        "校验 [n] 是否存在、DOI 是否重复、IEEE 格式是否统一，产出可执行的修订报告",
    ),
)


def build_survey_plan(run_id: str, topic: str, *, papers: int = 0, sources: str = "") -> ExecutionPlan:
    """构造 5 步执行计划（前端 PlanResponse 与编排引擎共用的唯一真相）。"""
    steps: list[PlanStep] = []
    previous: str | None = None
    for step_id, title, agent, objective in SURVEY_PIPELINE:
        steps.append(
            PlanStep(
                id=step_id,
                title=title,
                agent=agent,
                objective=objective.format(topic=topic, papers=papers, sources=sources or "—"),
                depends_on=(previous,) if previous else (),
                acceptance=("产出非空产物并登记账本", "失败可在时间线看到原因"),
            )
        )
        previous = step_id
    return ExecutionPlan(run_id=run_id, goal=f"撰写「{topic}」综述（≥5 页 / ≥200 篇参考文献）", steps=steps)
