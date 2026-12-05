"""智能体接口基类 / Agent interface contracts.

本模块定义 AI4S 编排层（作业2 图3 的 `ORCH 智能体编排层`）中所有智能体共用的契约：

- ``AgentSpec``    : 静态元数据。注册表、前端智能体卡片、账本审计都依赖它；
                     其中 ``implementation`` 明确标注**核心实现 / 支撑实现 / 占位**。
- ``AgentTask``    : 主智能体下发给子智能体的一个任务，对应执行计划中的一个步骤。
- ``AgentContext`` : 运行时上下文（工具、账本、产物、配置），由编排引擎注入。
- ``AgentResult``  : 统一返回结构（状态、产物、指标、备注）。
- ``BaseAgent``    : 抽象基类，子类只实现 ``run()``。

设计约束（对应作业2 第4节 Plan-First 编排机制）：
1. **子智能体不决定全局流程**，只接收 ``AgentTask``、返回 ``AgentResult``；
   计划与调度权在 ``PlanningMasterAgent``。
2. **所有副作用必须落账本**：工具调用、模型调用、产物写入都通过
   ``AgentContext.ledger`` 记录，否则该 run 不可复现。
3. **智能体之间不直接互调**，只通过 ``AgentContext.artifacts`` 交换产物，
   保证依赖关系显式、可审计。
4. **失败不抛异常穿透编排层**：``invoke()`` 捕获异常并返回 ``AgentStatus.FAILED``，
   由主智能体决定重试、降级或阻塞。

实现状态：CORE（接口契约已定稿，随 P2 编排引擎冻结）。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, ClassVar, Mapping, Protocol, Sequence


# --------------------------------------------------------------------------- 枚举
class AgentRole(str, Enum):
    """智能体在编排中的角色。"""

    MASTER = "master"   # 规划与调度，唯一入口
    WORKER = "worker"   # 执行具体子任务


class ImplementationLevel(str, Enum):
    """实现级别 —— 作业要求「标注哪些是核心实现、哪些是占位」。"""

    CORE = "core"                # 核心实现：评分点，必须端到端可运行
    SUPPORTING = "supporting"    # 支撑实现：保证流程完整，可轻量/规则式
    PLACEHOLDER = "placeholder"  # 占位：仅接口 + 账本埋点，逻辑待补


class AgentStatus(str, Enum):
    """单次任务执行结果状态。"""

    SUCCEEDED = "succeeded"
    FAILED = "failed"
    BLOCKED = "blocked"   # 等待人工审批或上游依赖缺失
    SKIPPED = "skipped"   # 计划裁剪或条件不满足


# --------------------------------------------------------------------------- 元数据
@dataclass(frozen=True, slots=True)
class AgentSpec:
    """智能体静态元数据。"""

    name: str                                    # 唯一标识，同时作为账本 actor
    display_name: str                            # 前端展示名（中英混排）
    role: AgentRole
    implementation: ImplementationLevel
    summary: str                                 # 一句话职责
    capabilities: tuple[str, ...] = ()           # 能力标签，供主智能体做能力匹配
    consumes: tuple[str, ...] = ()               # 依赖的 Artifact kind
    produces: tuple[str, ...] = ()               # 产出的 Artifact kind
    tools: tuple[str, ...] = ()                  # 依赖的 MCP 工具名
    required_inputs: tuple[str, ...] = ()        # AgentTask.inputs 的必填键
    ledger_namespace: str = ""                   # 事件前缀，默认 "agent.<name>"
    max_retries: int = 1

    def __post_init__(self) -> None:
        if not self.ledger_namespace:
            object.__setattr__(self, "ledger_namespace", f"agent.{self.name}")

    def to_dict(self) -> dict[str, Any]:
        """序列化给前端（智能体卡片 / 注册表页）与 MCP 能力发现。"""
        return {
            "name": self.name,
            "display_name": self.display_name,
            "role": self.role.value,
            "implementation": self.implementation.value,
            "summary": self.summary,
            "capabilities": list(self.capabilities),
            "consumes": list(self.consumes),
            "produces": list(self.produces),
            "tools": list(self.tools),
            "required_inputs": list(self.required_inputs),
        }

    # ------------------------------------------------------------------ 接口契约字段
    @property
    def type(self) -> str:
        """``master`` / ``sub``（作业2 架构图的两类节点）。"""
        return "master" if self.role is AgentRole.MASTER else "sub"

    @property
    def status(self) -> str:
        """``core`` / ``placeholder``：CORE 与 SUPPORTING 都算已实现。"""
        return "placeholder" if self.implementation is ImplementationLevel.PLACEHOLDER else "core"

    @property
    def description(self) -> str:
        """接口里的一句话职责（与 ``summary`` 同源，避免两处维护）。"""
        return self.summary


# --------------------------------------------------------------------------- 任务
@dataclass(slots=True)
class AgentTask:
    """一个计划步骤对应的可执行任务。"""

    task_id: str
    step_id: str                                  # 对应 ExecutionPlan 中的 step.id
    objective: str                                # 该步骤要达成的目标（自然语言）
    inputs: Mapping[str, Any] = field(default_factory=dict)
    depends_on: tuple[str, ...] = ()              # 上游 step_id，仅用于展示与校验
    budget: Mapping[str, Any] = field(default_factory=dict)  # token / 时长 / 检索条数上限
    acceptance: tuple[str, ...] = ()              # 验收条件，供自动校验


@dataclass(slots=True)
class AgentResult:
    """任务执行结果。"""

    status: AgentStatus
    outputs: Mapping[str, Any] = field(default_factory=dict)   # kind -> 产物内容或引用
    notes: str = ""
    metrics: Mapping[str, float] = field(default_factory=dict)  # tokens / latency / counts
    events: tuple[str, ...] = ()                                # 本次写入的关键事件类型

    @classmethod
    def ok(cls, outputs: Mapping[str, Any] | None = None, *, notes: str = "", metrics: Mapping[str, float] | None = None) -> "AgentResult":
        return cls(AgentStatus.SUCCEEDED, outputs or {}, notes, metrics or {})

    @classmethod
    def failed(cls, notes: str, *, metrics: Mapping[str, float] | None = None) -> "AgentResult":
        return cls(AgentStatus.FAILED, {}, notes, metrics or {})

    @classmethod
    def blocked(cls, notes: str) -> "AgentResult":
        return cls(AgentStatus.BLOCKED, {}, notes)

    @classmethod
    def skipped(cls, notes: str) -> "AgentResult":
        return cls(AgentStatus.SKIPPED, {}, notes)

    @property
    def succeeded(self) -> bool:
        return self.status is AgentStatus.SUCCEEDED


# --------------------------------------------------------------------------- 依赖协议
class LedgerSink(Protocol):
    """账本写入口（实现见 ``ledger.LedgerRecorder``）。"""

    def emit(self, event_type: str, payload: Mapping[str, Any] | None = None, *, actor: str | None = None) -> Any:
        ...


class ToolInvoker(Protocol):
    """MCP 工具调用口（实现见 ``tools.ToolRegistry.call``）。"""

    async def call(self, name: str, args: Mapping[str, Any]) -> Any:
        ...


class ArtifactResolver(Protocol):
    """产物读取口（实现见 P4 的 ArtifactStore）。"""

    def latest(self, kind: str) -> Any | None:
        ...

    def get(self, artifact_id: str) -> Any | None:
        ...


# --------------------------------------------------------------------------- 上下文
@dataclass(slots=True)
class AgentContext:
    """运行时上下文，由编排引擎构造并注入。"""

    run_id: str
    trace_id: str
    ledger: LedgerSink
    tools: ToolInvoker
    artifacts: ArtifactResolver
    config: Mapping[str, Any] = field(default_factory=dict)
    user_id: str = "local"
    #: 审批开关：高风险动作（外网写操作、发布）需要人工确认
    require_approval: bool = True


# --------------------------------------------------------------------------- 基类
class BaseAgent(ABC):
    """所有智能体的抽象基类。

    子类必须声明类属性 ``spec`` 并实现 ``run()``；不要重写 ``invoke()``，
    因为校验、账本埋点、异常兜底都在那里统一处理。

    示例::

        class MyAgent(BaseAgent):
            spec: ClassVar[AgentSpec] = AgentSpec(name="my_agent", ...)

            async def run(self, task: AgentTask) -> AgentResult:
                return AgentResult.ok({"note": "done"})
    """

    spec: ClassVar[AgentSpec]

    def __init__(self, context: AgentContext) -> None:
        self.context = context
        self.log = context.ledger  # 便捷别名

    # ------------------------------------------------------------------ 必须实现
    @abstractmethod
    async def run(self, task: AgentTask) -> AgentResult:
        """执行任务。实现中不得吞掉需要上报的错误，应返回 ``AgentResult.failed``。"""
        raise NotImplementedError

    # ------------------------------------------------------------------ 模板方法
    async def invoke(self, task: AgentTask) -> AgentResult:
        """统一执行入口：校验 → 记录开始 → run() → 记录结束/失败。"""
        problems = self.validate_inputs(task)
        if problems:
            self.emit("agent.blocked", {"task_id": task.task_id, "problems": problems})
            return AgentResult.blocked("; ".join(problems))

        self.emit(
            "agent.started",
            {"task_id": task.task_id, "step_id": task.step_id, "objective": task.objective},
        )
        try:
            result = await self.run(task)
        except NotImplementedError as exc:
            # 占位智能体：明确标记为未实现，而不是伪装成失败
            self.emit("agent.unimplemented", {"task_id": task.task_id, "reason": str(exc)})
            return AgentResult.blocked(f"未实现: {exc}")
        except Exception as exc:  # noqa: BLE001 - 编排层统一兜底
            self.emit(
                "agent.failed",
                {"task_id": task.task_id, "error": f"{type(exc).__name__}: {exc}"},
            )
            return AgentResult.failed(f"{type(exc).__name__}: {exc}")

        self.emit(
            "agent.finished",
            {
                "task_id": task.task_id,
                "status": result.status.value,
                "outputs": list(result.outputs),
                "metrics": dict(result.metrics),
            },
        )
        return result

    # ------------------------------------------------------------------ 工具方法
    def validate_inputs(self, task: AgentTask) -> list[str]:
        """检查 ``AgentTask.inputs`` 是否满足 ``spec.required_inputs``。"""
        return [f"missing input: {key}" for key in self.spec.required_inputs if key not in task.inputs]

    def emit(self, event_type: str, payload: Mapping[str, Any] | None = None) -> None:
        """写一条以本智能体为 actor 的事件（事件类型自动加命名空间）。"""
        if not event_type.startswith(self.spec.ledger_namespace):
            event_type = f"{self.spec.ledger_namespace}.{event_type}"
        self.log.emit(event_type, payload, actor=self.spec.name)

    async def call_tool(self, name: str, args: Mapping[str, Any]) -> Any:
        """调用 MCP 工具并自动记录 ``tool.called`` 事件。"""
        result = await self.context.tools.call(name, args)
        self.emit(
            "tool.called",
            {"tool": name, "args": dict(args), "ok": getattr(result, "ok", None)},
        )
        return result

    def upstream(self, kind: str) -> Any | None:
        """读取上游产物（按 kind 取最新版本）。"""
        return self.context.artifacts.latest(kind)

    @classmethod
    def describe(cls) -> dict[str, Any]:
        """给前端 / 注册表用的元数据。"""
        return cls.spec.to_dict()

    # ------------------------------------------------------------------ 实例快捷属性
    @property
    def name(self) -> str:
        """智能体名（= ``AgentSpec.name``，也是账本 ``actor``）。"""
        return self.spec.name

    @property
    def type(self) -> str:
        """``master`` / ``sub``。"""
        return self.spec.type

    @property
    def status(self) -> str:
        """``core`` / ``placeholder``。"""
        return self.spec.status

    @property
    def description(self) -> str:
        """一句话职责。"""
        return self.spec.description

    def __repr__(self) -> str:
        return f"<{type(self).__name__} run={self.context.run_id} impl={self.spec.implementation.value}>"


def merge_metrics(*parts: Mapping[str, float]) -> dict[str, float]:
    """合并多个指标字典，同名指标求和（用于跨步骤累计 token / 条数）。"""
    total: dict[str, float] = {}
    for part in parts:
        for key, value in part.items():
            total[key] = total.get(key, 0.0) + float(value)
    return total


def ensure_spec(spec: AgentSpec, *, allowed_tools: Sequence[str] | None = None) -> AgentSpec:
    """注册期自检：工具名必须在 MCP 注册表中，避免运行期才发现拼写错误。"""
    if allowed_tools is not None:
        unknown = [tool for tool in spec.tools if tool not in allowed_tools]
        if unknown:
            raise ValueError(f"{spec.name} 引用了未注册的工具: {unknown}")
    return spec
