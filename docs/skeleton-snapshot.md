# 骨架快照 / Skeleton Snapshot

> 由脚本从仓库自动生成，用于一次性审阅「目录树 + 各文件完整内容 + README」。
> 以仓库源文件为准；改动代码后重新生成即可。已排除 node_modules / dist / *.db / 锁文件。

## 1. 目录树

```text
requirement_homework/
├── agents/
│   ├── __init__.py
│   ├── base.py
│   ├── citation_validation_agent.py
│   ├── data_analysis.py
│   ├── literature_search.py
│   ├── method_design.py
│   ├── plan.py
│   ├── planning_master.py
│   ├── registry.py
│   └── survey_writing.py
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   └── __init__.py
│   │   │   └── __init__.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── schemas/
│   │   │   └── __init__.py
│   │   ├── services/
│   │   │   └── __init__.py
│   │   ├── ws/
│   │   │   └── __init__.py
│   │   └── __init__.py
│   ├── Dockerfile
│   ├── __init__.py
│   ├── db.py
│   └── main.py
├── data/
│   └── seed_papers.json
├── docs/
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── .gitkeep
│   │   ├── components/
│   │   │   ├── Badge.tsx
│   │   │   ├── Icon.tsx
│   │   │   └── Resizer.tsx
│   │   ├── data/
│   │   │   └── mock.ts
│   │   ├── layout/
│   │   │   ├── TopBar.tsx
│   │   │   └── WorkspaceLayout.tsx
│   │   ├── panels/
│   │   │   ├── CenterPanel.tsx
│   │   │   ├── LeftPanel.tsx
│   │   │   └── RightPanel.tsx
│   │   ├── stores/
│   │   │   └── .gitkeep
│   │   ├── styles/
│   │   │   └── index.css
│   │   ├── views/
│   │   │   └── .gitkeep
│   │   ├── App.tsx
│   │   ├── README.md
│   │   ├── main.tsx
│   │   └── types.ts
│   ├── Dockerfile
│   ├── index.html
│   ├── package.json
│   ├── pnpm-workspace.yaml
│   ├── postcss.config.js
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── vite.config.ts
├── ledger/
│   ├── __init__.py
│   ├── models.py
│   ├── recorder.py
│   └── store.py
├── tools/
│   ├── __init__.py
│   ├── academic_search.py
│   ├── base.py
│   ├── mcp_server.py
│   ├── pdf_parsing.py
│   └── reference_manager.py
├── .env.example
├── .gitignore
├── README.md
├── docker-compose.yml
└── pyproject.toml
```

## 2. 文件清单

| 文件 | 行数 |
|---|---|
| `agents/__init__.py` | 86 |
| `agents/base.py` | 331 |
| `agents/citation_validation_agent.py` | 462 |
| `agents/data_analysis.py` | 66 |
| `agents/literature_search.py` | 89 |
| `agents/method_design.py` | 72 |
| `agents/plan.py` | 144 |
| `agents/planning_master.py` | 88 |
| `agents/registry.py` | 237 |
| `agents/survey_writing.py` | 82 |
| `ledger/__init__.py` | 21 |
| `ledger/models.py` | 130 |
| `ledger/recorder.py` | 105 |
| `ledger/store.py` | 120 |
| `tools/__init__.py` | 24 |
| `tools/academic_search.py` | 80 |
| `tools/base.py` | 145 |
| `tools/mcp_server.py` | 62 |
| `tools/pdf_parsing.py` | 59 |
| `tools/reference_manager.py` | 71 |
| `backend/Dockerfile` | 23 |
| `backend/__init__.py` | 12 |
| `backend/app/__init__.py` | 12 |
| `backend/app/api/__init__.py` | 1 |
| `backend/app/api/routes/__init__.py` | 5 |
| `backend/app/core/config.py` | 51 |
| `backend/app/schemas/__init__.py` | 6 |
| `backend/app/services/__init__.py` | 5 |
| `backend/app/ws/__init__.py` | 5 |
| `backend/db.py` | 395 |
| `backend/main.py` | 349 |
| `frontend/Dockerfile` | 13 |
| `frontend/index.html` | 13 |
| `frontend/package.json` | 28 |
| `frontend/pnpm-workspace.yaml` | 8 |
| `frontend/postcss.config.js` | 6 |
| `frontend/src/App.tsx` | 11 |
| `frontend/src/README.md` | 46 |
| `frontend/src/api/.gitkeep` | 0 |
| `frontend/src/components/Badge.tsx` | 59 |
| `frontend/src/components/Icon.tsx` | 141 |
| `frontend/src/components/Resizer.tsx` | 72 |
| `frontend/src/data/mock.ts` | 478 |
| `frontend/src/layout/TopBar.tsx` | 95 |
| `frontend/src/layout/WorkspaceLayout.tsx` | 107 |
| `frontend/src/main.tsx` | 15 |
| `frontend/src/panels/CenterPanel.tsx` | 284 |
| `frontend/src/panels/LeftPanel.tsx` | 207 |
| `frontend/src/panels/RightPanel.tsx` | 219 |
| `frontend/src/stores/.gitkeep` | 0 |
| `frontend/src/styles/index.css` | 77 |
| `frontend/src/types.ts` | 102 |
| `frontend/src/views/.gitkeep` | 0 |
| `frontend/tailwind.config.ts` | 43 |
| `frontend/tsconfig.json` | 24 |
| `frontend/vite.config.ts` | 21 |
| `data/seed_papers.json` | 235 |
| `docs/README.md` | 25 |
| `.env.example` | 38 |
| `.gitignore` | 35 |
| `README.md` | 427 |
| `docker-compose.yml` | 86 |
| `pyproject.toml` | 51 |

共 63 个文件、87 行目录树。

## 3. 各文件完整内容

### `agents/__init__.py`

```python
"""智能体层 / Agent orchestration layer.

作业2 图3 的 `ORCH 智能体编排层` 的 Python 实现入口。

导入本包即完成全部智能体注册（各模块用 ``@registry.register`` 自动登记），
编排引擎只需 ``registry.build(name, context)``；``GET /agents`` 用
``agent_cards()`` 读取元数据（不触发任何工具调用）。

模块清单::

    base.py                       接口基类与契约（AgentSpec / AgentTask / AgentResult / BaseAgent）
    plan.py                       Plan-First 的计划数据结构与 DAG 算法
    registry.py                   类注册表 + 预览实例 + 卡片（/agents 数据源）
    planning_master.py            规划主智能体      [CORE]
    literature_search.py          文献检索智能体    [CORE]
    method_design.py              方法设计智能体    [SUPPORTING]
    data_analysis.py              数据分析智能体    [PLACEHOLDER]
    survey_writing.py             综述写作智能体    [CORE]
    citation_validation_agent.py  引用校验智能体 + 引用规则引擎  [CORE]
"""

from .base import (
    AgentContext,
    AgentResult,
    AgentRole,
    AgentSpec,
    AgentStatus,
    AgentTask,
    ArtifactResolver,
    BaseAgent,
    ImplementationLevel,
    LedgerSink,
    ToolInvoker,
    ensure_spec,
    merge_metrics,
)
from .plan import DEFAULT_SURVEY_WORKFLOW, ExecutionPlan, PlanStep
from .registry import (
    REQUIRED_AGENTS,
    AgentCard,
    AgentRegistry,
    agent_cards,
    get_agents,
    preview_context,
    registry,
)

# 触发注册（顺序无关，但保持与架构图一致便于阅读）
from .planning_master import PlanningMasterAgent  # noqa: E402,F401
from .literature_search import LiteratureSearchAgent  # noqa: E402,F401
from .method_design import MethodDesignAgent  # noqa: E402,F401
from .data_analysis import DataAnalysisAgent  # noqa: E402,F401
from .survey_writing import SurveyWritingAgent  # noqa: E402,F401
from .citation_validation_agent import CitationValidationAgent  # noqa: E402,F401

__all__ = [
    "AgentContext",
    "AgentResult",
    "AgentRole",
    "AgentSpec",
    "AgentStatus",
    "AgentTask",
    "ArtifactResolver",
    "BaseAgent",
    "ImplementationLevel",
    "LedgerSink",
    "ToolInvoker",
    "ensure_spec",
    "merge_metrics",
    "ExecutionPlan",
    "PlanStep",
    "DEFAULT_SURVEY_WORKFLOW",
    "AgentCard",
    "AgentRegistry",
    "agent_cards",
    "get_agents",
    "preview_context",
    "registry",
    "REQUIRED_AGENTS",
    "PlanningMasterAgent",
    "LiteratureSearchAgent",
    "MethodDesignAgent",
    "DataAnalysisAgent",
    "SurveyWritingAgent",
    "CitationValidationAgent",
]
```

### `agents/base.py`

```python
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
```

### `agents/citation_validation_agent.py`

```python
"""引用校验智能体 + 引用规则引擎 / Citation validation agent & rule engine.

作业2 图3 的 `AG5 引用校验智能体`，图4 工作流第 5 步，也是「质量保证」一节的执行者：
「确保引用真实、格式统一、可追溯」。

本文件包含两部分，刻意分层：

1. **规则引擎（纯函数，step 2 已可用）**：``validate_citations()`` 及其三个子规则。
   不依赖数据库、不依赖网络、不依赖文献数量 —— 3 条引用和 200 条引用走同一套代码。
   ``backend/main.py`` 的 ``POST /validate`` 直接调用它。
2. **智能体骨架（P5 实现）**：``CitationValidationAgent.run()`` 负责编排
   「取草稿 → 取引用库 → 调规则 → 生成报告 → 触发修订」，规则引擎只是它的第一步。

三条硬规则（step 2 要求，与文献数量无关）
------------------------------------------
- ``CITE_NOT_FOUND``        引用的 [ID] 在文献表中不存在
- ``DOI_DUPLICATE``         同一 DOI 被多条引用重复使用（或库内 DOI 重复）
- ``IEEE_FORMAT_*``         引用字符串不符合 IEEE 格式

IEEE 格式检查采用**分级严重度**：编号/年份缺失是 error，标点/作者缩写/引号是 warning。
理由：中文期刊模板常省略引号，一律判 error 会造成大面积误报，反而让人忽略真正的问题。

规则版本 ``RULE_VERSION``：规则变更必须升版本号，否则历史报告无法比较。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, ClassVar, Iterable, Mapping, Sequence

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry
#: 规则集版本：改动判定逻辑时递增，保证报告可比。
RULE_VERSION = "ieee-2024.1"

#: 引用字符串里「像 IEEE」的最小特征：以 [n] 开头且含逗号分隔的作者段。
_INDEX_PREFIX = re.compile(r"^\s*\[(?P<no>\d+)\]\s*")
_YEAR = re.compile(r"\b(?:19|20)\d{2}\b")
_AUTHOR_INITIALS = re.compile(
    r"(?:\b[A-Z]\.\s*){1,3}[A-Z][a-zA-Z'\-]+"          # IEEE：A. B. Surname
    r"|\b[A-Z][a-zA-Z'\-]+,\s*(?:[A-Z]\.\s*){1,3}"     # GB/T 7714 风格：Surname, A. B.
)
_ET_AL = re.compile(r"\bet\s+al\.", re.IGNORECASE)
_QUOTED_TITLE = re.compile(r"[“\"][^”\"]{4,}[”\"]")
_PAGES = re.compile(r"\bpp?\.\s*\d+")


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(slots=True)
class CitationIssue:
    """单条问题。``code`` 稳定，前端据此做筛选与批量修复。"""

    code: str
    severity: str
    message: str
    citation: str = ""            # 原始输入（截断展示）
    ref_no: int | None = None
    paper_id: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "severity": self.severity,
            "message": self.message,
            "citation": self.citation[:160],
            "ref_no": self.ref_no,
            "paper_id": self.paper_id,
        }


@dataclass(slots=True)
class CitationInput:
    """归一化后的引用输入。"""

    raw: str
    text: str = ""                 # 完整引用字符串（有则做格式校验）
    ref_no: int | None = None
    paper_id: str = ""
    citekey: str = ""
    doi: str = ""


@dataclass(slots=True)
class ValidationReport:
    """校验报告。``ok`` 仅当没有 error 级问题时为 True。"""

    total: int
    resolved: int
    issues: list[CitationIssue] = field(default_factory=list)
    rule_version: str = RULE_VERSION
    counts_by_code: dict[str, int] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not any(issue.severity == Severity.ERROR.value for issue in self.issues)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "total": self.total,
            "resolved": self.resolved,
            "rule_version": self.rule_version,
            "counts_by_code": dict(self.counts_by_code),
            "issues": [issue.to_dict() for issue in self.issues],
        }


# --------------------------------------------------------------------------- 归一化
def _looks_like_full_citation(text: str) -> bool:
    """区分「[3] A. Author, "Title," Venue, 2024.」与「[3]」「P0001」这类短标识。"""
    return bool(_INDEX_PREFIX.match(text)) and ("," in text) and len(text) > 20


def parse_citation(item: Any) -> CitationInput:
    """把任意形态的引用输入归一化。

    支持：``"[3] A. Ma, ... 2025."``（完整串）、``"[3]"`` / ``"3"``（编号）、
    ``"P0003"``（文献 id）、``"ma2025cot"``（citekey）、``"10.48550/arXiv.2503.04697"``（DOI）、
    以及 ``{"id": ...}`` / ``{"ref_no": 3}`` / ``{"text": ...}`` 这类对象。
    """
    if isinstance(item, Mapping):
        text = str(item.get("text") or item.get("citation") or "").strip()
        paper_id = str(item.get("id") or item.get("paper_id") or "").strip()
        citekey = str(item.get("citekey") or "").strip()
        doi = str(item.get("doi") or "").strip()
        raw_ref = item.get("ref_no", item.get("index"))
        ref_no = int(raw_ref) if str(raw_ref or "").isdigit() else None
        if ref_no is None and text:
            match = _INDEX_PREFIX.match(text)
            ref_no = int(match.group("no")) if match else None
        raw = text or paper_id or citekey or doi or (f"[{ref_no}]" if ref_no else "")
        return CitationInput(raw=raw, text=text, ref_no=ref_no, paper_id=paper_id, citekey=citekey, doi=doi)

    text = str(item).strip()
    if _looks_like_full_citation(text):
        match = _INDEX_PREFIX.match(text)
        return CitationInput(raw=text, text=text, ref_no=int(match.group("no")) if match else None)

    # 短标识：剥掉可能的 [n] 包装
    bare = _INDEX_PREFIX.sub("", text).strip() or text
    if bare.isdigit():
        return CitationInput(raw=text, ref_no=int(bare))
    if bare.lower().startswith("10."):
        return CitationInput(raw=text, doi=bare)
    if re.fullmatch(r"P\d{3,}", bare):
        return CitationInput(raw=text, paper_id=bare)
    return CitationInput(raw=text, citekey=bare)


def _index_papers(papers: Iterable[Mapping[str, Any]]) -> dict[str, dict[str, Mapping[str, Any]]]:
    """按 id / citekey / doi / ref_no 建四张索引，便于 O(1) 解析。"""
    index: dict[str, dict[str, Mapping[str, Any]]] = {"id": {}, "citekey": {}, "doi": {}, "ref_no": {}}
    for paper in papers:
        if paper.get("id"):
            index["id"][str(paper["id"])] = paper
        if paper.get("citekey"):
            index["citekey"][str(paper["citekey"])] = paper
        if paper.get("doi"):
            index["doi"][str(paper["doi"]).lower()] = paper
        if paper.get("ref_no") is not None:
            index["ref_no"][str(paper["ref_no"])] = paper
    return index


def resolve_citation(
    citation: CitationInput, index: Mapping[str, Mapping[str, Mapping[str, Any]]]
) -> Mapping[str, Any] | None:
    """按 paper_id → citekey → doi → ref_no 的顺序解析到文献表记录。"""
    for key, bucket in (
        ("paper_id", "id"),
        ("citekey", "citekey"),
        ("doi", "doi"),
        ("ref_no", "ref_no"),
    ):
        value = getattr(citation, key)
        if value in (None, ""):
            continue
        lookup = str(value).lower() if key == "doi" else str(value)
        hit = index[bucket].get(lookup)
        if hit is not None:
            return hit
    return None


# --------------------------------------------------------------------------- 规则 1：ID 存在性
def check_reference_exists(
    citations: Sequence[CitationInput], index: Mapping[str, Mapping[str, Mapping[str, Any]]]
) -> tuple[list[tuple[CitationInput, Mapping[str, Any]]], list[CitationIssue]]:
    """规则 1：每条引用必须能在文献表里找到。"""
    resolved: list[tuple[CitationInput, Mapping[str, Any]]] = []
    issues: list[CitationIssue] = []
    for citation in citations:
        paper = resolve_citation(citation, index)
        if paper is None:
            issues.append(
                CitationIssue(
                    code="CITE_NOT_FOUND",
                    severity=Severity.ERROR.value,
                    message=(
                        f"引用 {citation.raw[:60]!r} 在文献表中不存在"
                        "（按 id / citekey / DOI / 编号均未命中）"
                    ),
                    citation=citation.raw,
                    ref_no=citation.ref_no,
                )
            )
        else:
            resolved.append((citation, paper))
    return resolved, issues


# --------------------------------------------------------------------------- 规则 2：DOI 重复
def check_duplicate_dois(
    resolved: Sequence[tuple[CitationInput, Mapping[str, Any]]],
) -> list[CitationIssue]:
    """规则 2：同一 DOI 被多条引用重复使用。

    去重键优先用 DOI，**没有 DOI 的文献退化为按 id 判重**（种子里有 3 篇 ACL/EMNLP
    论文暂时没有 DOI，如果只按 DOI 判重，这类文献被重复引用就查不出来）。
    每个重复键只报一次，避免同一问题刷屏。
    """
    issues: list[CitationIssue] = []
    groups: dict[str, list[Mapping[str, Any]]] = {}
    key_is_doi: dict[str, bool] = {}

    for _citation, paper in resolved:
        doi = str(paper.get("doi") or "").strip().lower()
        key = doi or f"id:{paper.get('id')}"
        key_is_doi[key] = bool(doi)
        groups.setdefault(key, []).append(paper)

    for key, papers in groups.items():
        if len(papers) < 2:
            continue
        ids = ", ".join(sorted({str(p.get("id")) for p in papers}))
        if key_is_doi[key]:
            issues.append(
                CitationIssue(
                    code="DOI_DUPLICATE",
                    severity=Severity.ERROR.value,
                    message=f"DOI {key} 被 {len(papers)} 条引用重复使用（{ids}），应合并为一条编号",
                    paper_id=ids,
                )
            )
        else:
            issues.append(
                CitationIssue(
                    code="CITE_DUPLICATE_ID",
                    severity=Severity.ERROR.value,
                    message=f"文献 {ids} 无 DOI，被 {len(papers)} 条引用重复使用，应合并为一条编号",
                    paper_id=ids,
                )
            )
    return issues


def check_db_duplicate_dois(papers: Iterable[Mapping[str, Any]]) -> list[CitationIssue]:
    """规则 2 的库侧检查：文献表内部 DOI 重复（唯一索引之外的第二道防线）。"""
    seen: dict[str, list[str]] = {}
    for paper in papers:
        doi = str(paper.get("doi") or "").strip().lower()
        if doi:
            seen.setdefault(doi, []).append(str(paper.get("id")))
    return [
        CitationIssue(
            code="DOI_DUPLICATE_IN_DB",
            severity=Severity.ERROR.value,
            message=f"文献表内 DOI {doi} 重复：{', '.join(ids)}",
            paper_id=", ".join(ids),
        )
        for doi, ids in seen.items()
        if len(ids) > 1
    ]


# --------------------------------------------------------------------------- 规则 3：IEEE 格式
def check_ieee_format(citation: CitationInput, *, expected_ref_no: int | None = None) -> list[CitationIssue]:
    """规则 3：IEEE 格式检查（无完整引用串时只记 info，不误判）。"""
    issues: list[CitationIssue] = []
    text = citation.text.strip()

    if not text:
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_UNVERIFIABLE",
                severity=Severity.INFO.value,
                message="只提供了标识符，未提供引用字符串，无法校验格式",
                citation=citation.raw,
                ref_no=citation.ref_no,
            )
        )
        return issues

    match = _INDEX_PREFIX.match(text)
    if not match:
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_MISSING_INDEX",
                severity=Severity.ERROR.value,
                message="IEEE 引用必须以 [n] 编号开头",
                citation=text,
                ref_no=citation.ref_no,
            )
        )
    elif expected_ref_no is not None and int(match.group("no")) != expected_ref_no:
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_INDEX_MISMATCH",
                severity=Severity.WARNING.value,
                message=f"编号 [{match.group('no')}] 与文献表编号 [{expected_ref_no}] 不一致",
                citation=text,
                ref_no=expected_ref_no,
            )
        )

    if not _YEAR.search(text):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_MISSING_YEAR",
                severity=Severity.ERROR.value,
                message="缺少出版年份（19xx/20xx）",
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    if not text.rstrip().endswith("."):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_MISSING_TERMINATOR",
                severity=Severity.WARNING.value,
                message="IEEE 引用应以句号结尾",
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    if not (_AUTHOR_INITIALS.search(text) or _ET_AL.search(text)):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_AUTHOR",
                severity=Severity.WARNING.value,
                message='作者段应为「A. B. Surname」或「Surname, A. B.」，未匹配到',
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    if not _QUOTED_TITLE.search(text):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_TITLE_QUOTES",
                severity=Severity.WARNING.value,
                message="题名建议使用引号包裹（中文模板可忽略此项）",
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    if not _PAGES.search(text):
        issues.append(
            CitationIssue(
                code="IEEE_FORMAT_PAGES",
                severity=Severity.INFO.value,
                message="未提供页码（pp. x-y），会议/期刊论文建议补全",
                citation=text,
                ref_no=citation.ref_no,
            )
        )

    return issues


# --------------------------------------------------------------------------- 汇总
def validate_citations(
    citations: Sequence[Any],
    papers: Sequence[Mapping[str, Any]],
    *,
    check_db_integrity: bool = True,
) -> ValidationReport:
    """执行三条规则并汇总报告。

    :param citations: 任意形态的引用输入（字符串/对象混合均可）
    :param papers:    文献表快照（``backend.db.list_papers()`` 的结果）
    """
    parsed = [parse_citation(item) for item in citations]
    index = _index_papers(papers)

    issues: list[CitationIssue] = []
    if check_db_integrity:
        issues.extend(check_db_duplicate_dois(papers))

    resolved, missing = check_reference_exists(parsed, index)
    issues.extend(missing)
    issues.extend(check_duplicate_dois(resolved))

    for citation, paper in resolved:
        expected = paper.get("ref_no")
        issues.extend(check_ieee_format(citation, expected_ref_no=int(expected) if expected is not None else None))

    counts: dict[str, int] = {}
    for issue in issues:
        counts[issue.code] = counts.get(issue.code, 0) + 1

    return ValidationReport(
        total=len(parsed),
        resolved=len(resolved),
        issues=issues,
        rule_version=RULE_VERSION,
        counts_by_code=counts,
    )


# --------------------------------------------------------------------------- 智能体骨架
@registry.register
class CitationValidationAgent(BaseAgent):
    """引用真实性、格式与支撑性三重校验（编排层，P5 实现）。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="citation_validation",
        display_name="引用校验智能体 / Citation Validation",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.CORE,
        summary="校验每条引用的真实性与格式一致性，并判定论断是否被原文支持，输出可执行的修订报告。",
        capabilities=("doi_resolution", "metadata_matching", "format_check", "claim_support_check", "quota_check"),
        consumes=("survey.draft", "refs.bib", "search.records"),
        produces=("validation.report", "validation.stats"),
        tools=("academic_search", "pdf_parse", "reference_manager"),
        required_inputs=("draft", "refs"),
        max_retries=1,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """执行三重校验并产出报告。

        TODO(P5):
        1. 从 ``task.inputs`` 取草稿与引用库，调本模块 ``validate_citations`` 跑硬规则；
        2. 逐条解析 DOI/arXiv id（``academic_search.fetch_by_doi``），失败即 ``not_found``；
        3. 元数据比对：标题规范化后相似度 < 阈值 → ``mismatch``（记录差异字段）；
        4. 支撑性校验：对每条引用调 ``pdf_parse.locate_quote``，输出三分类与页码；
        5. 汇总严重级别（``blocker`` / ``major`` / ``minor``），生成 ``validation.report``。
        """
        raise NotImplementedError("CitationValidationAgent.run 计划在里程碑 P5 实现")

    async def verify_existence(self, ref: dict[str, Any]) -> dict[str, Any]:
        """单条文献真实性校验，返回 ``{status, matched_fields, diffs}``。"""
        raise NotImplementedError("TODO(P5): Crossref/OpenAlex 双源交叉验证")

    async def check_support(self, claim: str, citekeys: list[str], *, top_k: int = 3) -> dict[str, Any]:
        """判定论断是否被引用文献支持，返回 ``{verdict, quote, page, confidence}``。"""
        raise NotImplementedError("TODO(P5): 段落检索 + 蕴含判定（NLI 或 LLM 判别）")

    async def check_quota(self, refs: list[dict[str, Any]]) -> dict[str, Any]:
        """对照作业配额，返回各类别数量与缺口。"""
        raise NotImplementedError("TODO(P5): 复用 reference_manager.coverage_report")
```

### `agents/data_analysis.py`

```python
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
```

### `agents/literature_search.py`

```python
"""文献检索智能体 / Literature Search Agent.

作业2 图3 的 `AG1 文献检索智能体`，图4 工作流第 1–2 步（检索 → 筛选）。

职责
----
1. **检索式构造**：把研究主题拆成概念块并扩展同义词，生成布尔检索式。
   示例（智能体思维链压缩方向）::

       ("chain-of-thought" OR "CoT" OR "reasoning trace")
       AND ("compress*" OR "summariz*" OR "distill*" OR "prun*" OR "latent")
       AND ("agent" OR "LLM" OR "multi-agent")

2. **多源检索**：OpenAlex / Semantic Scholar / Crossref / arXiv（中文核心可选）。
3. **筛选（Screening）**：标题摘要级 → 全文级；纳入/排除标准可解释、可回放。
4. **去重与配额管理**：DOI 归一 + 标题 SimHash；对照作业配额（期刊会议 80+、
   综述 30+、标准 20+、中文核心 30+、白皮书 20+、专著 10+、预印本 10+）
   给出缺口并触发补充检索轮次。
5. **滚雪球**：前向/后向引文扩展，直到达到 200 篇且覆盖饱和。

输入 / 输出
-----------
- 输入: ``{"topic": str, "query": str | None, "year_from": int, "target_count": 200,
  "quota": {...}}``
- 输出: ``{"search.query_plan": {...}, "search.records": [...],
  "search.screened": [...], "search.coverage": {...}}``

账本事件
--------
``tool.called``（academic_search）/ ``search.round`` / ``search.screened`` /
``search.coverage``

实现状态：**CORE（核心实现）** —— 评分点「200 篇真实可追溯文献」。
P3 阶段实现；依赖 ``tools.academic_search``。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry


@registry.register
class LiteratureSearchAgent(BaseAgent):
    """面向研究主题的多源检索与筛选。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="literature_search",
        display_name="文献检索智能体 / Literature Search",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.CORE,
        summary="构造检索式，跨源检索并筛选文献，输出满足 200 篇与来源配额的候选集合。",
        capabilities=("query_expansion", "multi_source_search", "screening", "deduplication", "citation_snowballing"),
        consumes=("plan.execution", "user.request"),
        produces=("search.query_plan", "search.records", "search.screened", "search.coverage"),
        tools=("academic_search", "pdf_parse", "reference_manager"),
        required_inputs=("topic",),
        max_retries=2,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """执行一轮「构造检索式 → 检索 → 去重 → 筛选 → 配额核算」。

        TODO(P3):
        1. 主题词抽取与同义词扩展（可用领域词表 + LLM 生成，结果落账本便于复现）；
        2. 调 ``academic_search``（多源并发），按 DOI/标题去重；
        3. 标题摘要级筛选：纳入/排除标准显式记录（``search.screened`` 事件带理由）；
        4. 调 ``reference_manager`` 的 ``upsert`` 与 ``coverage_report``；
        5. 配额不足则返回 ``AgentStatus.SUCCEEDED`` 但 ``notes`` 标注缺口，
           由主智能体决定追加轮次（不要在此处自循环，避免失去全局预算控制）。
        """
        raise NotImplementedError("LiteratureSearchAgent.run 计划在里程碑 P3 实现")

    async def build_query(self, topic: str, *, synonyms: dict[str, list[str]] | None = None) -> str:
        """把主题转换为布尔检索式（纯函数，便于单测与缓存）。"""
        raise NotImplementedError("TODO(P3): 概念块拆分 + 同义词扩展 + 字段限定")

    async def snowball(self, seed_dois: list[str], *, rounds: int = 2, limit_per_seed: int = 20) -> AgentResult:
        """以 10 篇种子文献为起点做引文滚雪球，补齐长尾文献。

        TODO(P3): 前向/后向扩展 → 去重 → 按被引量与新近度排序 → 交筛选。
        """
        raise NotImplementedError("TODO(P3): 依赖 academic_search.expand_citations")

    async def screen(self, records: list[dict], criteria: dict[str, Any]) -> list[dict]:
        """可解释筛选：每条记录返回 ``{keep, reason, stage}``。"""
        raise NotImplementedError("TODO(P3): 规则 + 模型双通道，理由必须可回放")
```

### `agents/method_design.py`

```python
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
```

### `agents/plan.py`

```python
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
        """用作业2 图4 的标准工作流生成初版计划（占位：P2 改为 LLM 生成 + 人工审批）。"""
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
```

### `agents/planning_master.py`

```python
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
```

### `agents/registry.py`

```python
"""智能体注册表 / Agent registry.

两个层次，别混淆：

1. **类注册表**（``AgentRegistry.register``）：各智能体模块导入时用
   ``@registry.register`` 把类登记进来，供编排引擎按名字实例化。
2. **实例注册表**（``get_agents()`` / ``agent_cards()``）：step 2 为 ``GET /agents``
   准备的「预览实例」——用空上下文（无工具、无账本落库）构造 6 个智能体对象，
   对外只暴露 ``name / type / status / description`` 四个字段，契约稳定。

映射规则（对应作业2 架构图的 master/sub 与实现分级）：

===============  ====================  ==========================================
字段              取值                  来源
===============  ====================  ==========================================
``type``         ``master`` / ``sub``  ``AgentSpec.role``
``status``       ``core`` / ``placeholder``  ``AgentSpec.implementation``
                 （CORE 与 SUPPORTING 都算已实现；PLACEHOLDER 为占位）
``description``  中文一句话职责         ``AgentSpec.summary``
===============  ====================  ==========================================

用法::

    from agents import registry
    registry.agent_cards()                      # -> [AgentCard, ...] 给 /agents
    registry.get_agents()["literature_search"]  # -> 智能体实例
    agent = registry.build("survey_writing", ctx)  # 编排引擎按 run 创建真实实例
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Mapping

from .base import (
    AgentContext,
    AgentSpec,
    ArtifactResolver,
    BaseAgent,
    LedgerSink,
    ToolInvoker,
)


# --------------------------------------------------------------------------- 空上下文
class _NullLedger:
    """预览实例用的空账本：吞掉事件，不落库、不产生副作用。"""

    def emit(self, event_type: str, payload: Mapping[str, Any] | None = None, *, actor: str | None = None) -> None:
        return None


class _NullTools:
    """预览实例用的空工具层：任何调用都报错，避免误以为真的执行了检索。"""

    async def call(self, name: str, args: Mapping[str, Any]) -> Any:
        raise RuntimeError(f"step 2 未接入真实工具: {name}")


class _NullArtifacts:
    """预览实例用的空产物库。"""

    def latest(self, kind: str) -> Any | None:
        return None

    def get(self, artifact_id: str) -> Any | None:
        return None


def preview_context() -> AgentContext:
    """构造「只读元数据」用的上下文（无 run、无持久化）。"""
    return AgentContext(
        run_id="preview",
        trace_id="preview",
        ledger=_NullLedger(),
        tools=_NullTools(),
        artifacts=_NullArtifacts(),
        require_approval=False,
    )


# --------------------------------------------------------------------------- 卡片
@dataclass(frozen=True, slots=True)
class AgentCard:
    """``GET /agents`` 的响应单元（严格四字段 + 内部细粒度分级）。"""

    name: str
    type: str            # master | sub
    status: str          # core | placeholder
    description: str
    implementation: str  # core | supporting | placeholder（细粒度，仅内部/文档用）

    def to_dict(self) -> dict[str, str]:
        """对外契约：只返回 name/type/status/description。"""
        return {
            "name": self.name,
            "type": self.type,
            "status": self.status,
            "description": self.description,
        }

    @classmethod
    def from_agent(cls, agent: BaseAgent) -> "AgentCard":
        """直接从智能体**实例**取四个属性（实例本身也带这四个属性）。"""
        return cls(
            name=agent.name,
            type=agent.type,
            status=agent.status,
            description=agent.description,
            implementation=agent.spec.implementation.value,
        )

    def to_detail(self) -> dict[str, str]:
        """调试/文档用的完整视图（含细粒度实现级别）。"""
        return {**self.to_dict(), "implementation": self.implementation}


def card_of(spec: AgentSpec) -> AgentCard:
    """由 spec 生成卡片（``type`` / ``status`` 的唯一真相在 ``AgentSpec``）。"""
    return AgentCard(
        name=spec.name,
        type=spec.type,
        status=spec.status,
        description=spec.description,
        implementation=spec.implementation.value,
    )


# --------------------------------------------------------------------------- 类注册表
class AgentRegistry:
    """智能体类注册表（不持有运行期实例）。"""

    def __init__(self) -> None:
        self._classes: dict[str, type[BaseAgent]] = {}
        self._preview: dict[str, BaseAgent] | None = None

    # ------------------------------------------------------------------ 注册
    def register(self, agent_cls: type[BaseAgent]) -> type[BaseAgent]:
        """注册一个智能体类，可作为装饰器使用。"""
        spec = getattr(agent_cls, "spec", None)
        if spec is None:
            raise TypeError(f"{agent_cls.__name__} 缺少类属性 spec")
        if spec.name in self._classes:
            raise ValueError(f"duplicate agent name: {spec.name}")
        self._classes[spec.name] = agent_cls
        self._preview = None  # 新类登记后使预览实例失效
        return agent_cls

    def build(self, name: str, context: AgentContext) -> BaseAgent:
        """按名字实例化智能体，并注入上下文。"""
        try:
            agent_cls = self._classes[name]
        except KeyError as exc:
            raise KeyError(f"agent not registered: {name}") from exc
        return agent_cls(context)

    # ------------------------------------------------------------------ 查询
    def specs(self) -> list[AgentSpec]:
        return [cls.spec for cls in self._classes.values()]

    def names(self) -> list[str]:
        return sorted(self._classes)

    def get_class(self, name: str) -> type[BaseAgent]:
        return self._classes[name]

    def to_dicts(self) -> list[dict[str, Any]]:
        """完整元数据（含 capabilities / tools），供后续 /agents/{name} 使用。"""
        return [spec.to_dict() for spec in self.specs()]

    # ------------------------------------------------------------------ 实例
    def instantiate_all(self, context: AgentContext | None = None) -> dict[str, BaseAgent]:
        """实例化全部已注册智能体（默认用预览上下文）。"""
        ctx = context or preview_context()
        return {name: cls(ctx) for name, cls in self._classes.items()}

    def get_agents(self) -> dict[str, BaseAgent]:
        """预览实例（懒加载并缓存），供 /agents 与前端智能体面板读取。"""
        if self._preview is None:
            self._preview = self.instantiate_all()
        return self._preview

    def agent_cards(self) -> list[AgentCard]:
        """按作业2 架构图顺序返回 6 张智能体卡片。"""
        ordered = [name for name in REQUIRED_AGENTS if name in self._classes]
        ordered += [name for name in self._classes if name not in ordered]
        return [card_of(self._classes[name].spec) for name in ordered]

    # ------------------------------------------------------------------ 自检
    def assert_ready(self, required_agents: Iterable[str], tool_names: Iterable[str] | None = None) -> list[str]:
        """启动自检，返回告警（不抛异常，便于开发期带病启动）。"""
        warnings: list[str] = []
        known_tools = set(tool_names or ())
        for name in required_agents:
            if name not in self._classes:
                warnings.append(f"缺少智能体: {name}")
        if known_tools:
            for spec in self.specs():
                missing = [tool for tool in spec.tools if tool not in known_tools]
                if missing:
                    warnings.append(f"{spec.name} 引用了未注册工具: {missing}")
        return warnings

    def coverage(self) -> Mapping[str, int]:
        """按实现级别统计，用于 README / 答辩展示进度。"""
        counts: dict[str, int] = {}
        for spec in self.specs():
            counts[spec.implementation.value] = counts.get(spec.implementation.value, 0) + 1
        return counts


#: 全局注册表。各智能体模块在导入时通过 ``@registry.register`` 自动登记。
registry = AgentRegistry()

#: 作业2 架构图要求的 6 个智能体（顺序即 /agents 的展示顺序）。
REQUIRED_AGENTS: tuple[str, ...] = (
    "planning_master",
    "literature_search",
    "method_design",
    "data_analysis",
    "survey_writing",
    "citation_validation",
)


def get_agents() -> dict[str, BaseAgent]:
    """模块级便捷入口：确保 ``agents`` 包已导入（触发注册）后返回预览实例。"""
    import agents as _agents_pkg  # noqa: F401  —— 触发 6 个模块的 @registry.register

    return registry.get_agents()


def agent_cards() -> list[AgentCard]:
    """模块级便捷入口：返回 6 张卡片。"""
    import agents as _agents_pkg  # noqa: F401

    return registry.agent_cards()
```

### `agents/survey_writing.py`

```python
"""综述写作智能体 / Survey Writing Agent.

作业2 图3 的 `AG4 综述写作智能体`，图4 工作流第 4–6 步（提纲 → 撰写 → 修订）。

职责
----
1. **分节撰写**：按提纲逐节生成，每节显式携带引用键（citekey），
   严禁出现无出处论断；篇幅按 ``citations_budget`` 与页数预算分配。
2. **证据约束**：每段写作前先取 ``search.screened`` + ``pdf_parse`` 的原文片段，
   生成「引用 → 原文 → 论断」映射，随草稿一起入库（这是引用校验的输入）。
3. **交叉引用**：确保正文引用的每个 citekey 都存在于引用库，反之引用库中的
   每条都在正文至少出现一次（双向闭环，避免"凑数文献"）。
4. **修订**：消费 ``validation.report``，逐条修复（删、换、补证据、改表述）。
5. **成稿导出**：Markdown / DOCX / PDF，参考文献按 GB/T 7714 或 IEEE 排序。

输入 / 输出
-----------
- 输入: ``{"outline": {...}, "records": [...], "validation": {...} | None,
  "target_pages": 6, "language": "zh"}``
- 输出: ``{"survey.draft": {...}, "survey.final": {...}, "refs.bib": str}``

账本事件
--------
``section.drafted`` / ``draft.revised`` / ``artifact.created``（kind=survey.draft）

实现状态：**CORE（核心实现）** —— 评分点「5 页正文 + 200 引用 + 论证质量」。
P5 阶段实现。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry


@registry.register
class SurveyWritingAgent(BaseAgent):
    """分节撰写、交叉引用与修订。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="survey_writing",
        display_name="综述写作智能体 / Survey Writing",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.CORE,
        summary="按提纲分节撰写综述，逐段绑定引用证据，消费校验报告完成修订并导出终稿。",
        capabilities=("section_writing", "citation_binding", "cross_reference", "revision", "format_export"),
        consumes=("outline", "search.screened", "validation.report"),
        produces=("survey.draft", "survey.final", "refs.bib"),
        tools=("pdf_parse", "reference_manager"),
        required_inputs=("outline",),
        max_retries=1,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """按提纲撰写全文并产出草稿 Artifact。

        TODO(P5):
        1. 遍历提纲章节，逐节构造提示（含本节文献清单与要点），流式写入；
        2. 每段输出结构化引用：``{"text": ..., "cites": ["key1", ...], "evidence": [...]}``；
        3. 汇总为 ``survey.draft``（Markdown + 引用映射表），登记 Artifact；
        4. 页数估算：按 ``chars_per_page``（中文约 900–1100 字/页）换算，
           不足 5 页正文则回到 method_design 扩充提纲。
        """
        raise NotImplementedError("SurveyWritingAgent.run 计划在里程碑 P5 实现")

    async def revise(self, draft: dict[str, Any], report: dict[str, Any]) -> AgentResult:
        """根据 ``validation.report`` 逐条修订。

        TODO(P5): 支持三类修复动作 —— 删除无据论断、替换为可核实文献、
        补充原文引用位置；修订产生新版本 Artifact（version+1），旧版本保留。
        """
        raise NotImplementedError("TODO(P5): 校验报告驱动的定点修订")

    async def export(self, draft: dict[str, Any], *, fmt: str = "docx", style: str = "gbt7714") -> AgentResult:
        """导出终稿与参考文献文件。

        TODO(P5): python-docx 生成 DOCX；bibtex 由 reference_manager 输出；
        导出的文件登记为 Artifact（kind=survey.final / refs.bib）。
        """
        raise NotImplementedError("TODO(P5): 导出与排版")
```

### `ledger/__init__.py`

```python
"""轨迹账本模块 / Audit ledger.

职责：为 AI4S 系统提供 append-only、可校验哈希链的执行轨迹，
支撑作业2要求的「可追溯、可复现、可审计」。
"""

from .models import Artifact, RunRecord, TraceEvent, canonical_json, utcnow
from .recorder import LedgerRecorder
from .store import InMemoryLedgerStore, LedgerStore, PostgresLedgerStore

__all__ = [
    "Artifact",
    "TraceEvent",
    "RunRecord",
    "canonical_json",
    "utcnow",
    "LedgerRecorder",
    "LedgerStore",
    "InMemoryLedgerStore",
    "PostgresLedgerStore",
]
```

### `ledger/models.py`

```python
"""轨迹账本的数据模型 / Audit ledger data models.

对应作业2架构图中的 `LEDGER 轨迹账本`（基础设施层）。本模块只放**数据结构**，
不含任何存储实现，便于后续替换为 PostgreSQL / 事件流存储。

三个核心对象：

- ``Artifact``   版本化产物。综述写作工作流中每一份中间结果（检索式、筛选表、
                 分类表、提纲、草稿、校验报告、BibTeX）都是一个 Artifact，
                 每次重写产生新的 ``version``。
- ``TraceEvent`` 追加写（append-only）轨迹事件。一次 run 内的每个动作
                 （计划、工具调用、模型调用、产物写入、人工审批）都落一条事件。
- ``RunRecord``  一次完整编排运行的元信息，供 Timeline 视图与复现使用。

可追溯性设计（对应作业2第4节）：
    同一 run 内 ``seq`` 单调递增；``prev_hash`` 指向上一事件的 ``hash``，
    形成哈希链，任何篡改都会使 ``verify_chain()`` 失败。
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping


def utcnow() -> datetime:
    """统一使用带时区的 UTC 时间，避免账本时间戳歧义。"""
    return datetime.now(timezone.utc)


def canonical_json(payload: Mapping[str, Any] | None) -> str:
    """稳定序列化：键排序 + 紧凑分隔符，保证哈希可复算。"""
    return json.dumps(payload or {}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


@dataclass(frozen=True, slots=True)
class Artifact:
    """版本化产物 / Versioned artifact."""

    artifact_id: str
    kind: str                 # 例："search.query_plan" / "refs.bib" / "survey.draft"
    version: int              # 从 1 开始，每次修订 +1
    produced_by: str          # 产出它的智能体名（AgentSpec.name）
    run_id: str
    content_hash: str         # sha256(canonical_json(content))
    content_ref: str          # 内容存放位置：MinIO object key / DB 行 id / inline:
    created_at: datetime = field(default_factory=utcnow)
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "kind": self.kind,
            "version": self.version,
            "produced_by": self.produced_by,
            "run_id": self.run_id,
            "content_hash": self.content_hash,
            "content_ref": self.content_ref,
            "created_at": self.created_at.isoformat(),
            "metadata": dict(self.metadata),
        }


@dataclass(frozen=True, slots=True)
class TraceEvent:
    """追加写轨迹事件 / Append-only trace event."""

    event_id: str
    run_id: str
    seq: int
    ts: datetime
    actor: str                # 智能体名 / "human" / "system"
    event_type: str           # 例："run.started" / "tool.called" / "artifact.created"
    payload: Mapping[str, Any] = field(default_factory=dict)
    prev_hash: str = ""
    hash: str = ""

    def compute_hash(self) -> str:
        """事件哈希 = sha256(prev_hash + 事件全部字段的规范序列化)。"""
        body = canonical_json(
            {
                "run_id": self.run_id,
                "seq": self.seq,
                "ts": self.ts.isoformat(),
                "actor": self.actor,
                "event_type": self.event_type,
                "payload": dict(self.payload),
            }
        )
        return hashlib.sha256(f"{self.prev_hash}|{body}".encode("utf-8")).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "run_id": self.run_id,
            "seq": self.seq,
            "ts": self.ts.isoformat(),
            "actor": self.actor,
            "event_type": self.event_type,
            "payload": dict(self.payload),
            "prev_hash": self.prev_hash,
            "hash": self.hash,
        }


@dataclass(slots=True)
class RunRecord:
    """一次编排运行的元信息 / One orchestration run."""

    run_id: str
    goal: str                       # 用户自然语言请求
    status: str = "created"         # created / planning / running / succeeded / failed / cancelled
    plan_ref: str | None = None     # 执行计划 Artifact 引用
    started_at: datetime = field(default_factory=utcnow)
    ended_at: datetime | None = None
    metrics: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "goal": self.goal,
            "status": self.status,
            "plan_ref": self.plan_ref,
            "started_at": self.started_at.isoformat(),
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "metrics": dict(self.metrics),
        }
```

### `ledger/recorder.py`

```python
"""账本记录器 / Ledger recorder.

智能体不直接碰存储，只通过 ``LedgerRecorder`` 写事件。这样：
1. 所有事件自动带上 run_id / actor / 统一字段，前端 Timeline 可以直接渲染；
2. 换存储（内存 → PostgreSQL）时智能体代码零改动；
3. 便于统一加采样、脱敏（如 DOI、API key）与体积截断。

事件命名规范（点分两级）::

    run.started | run.finished | run.failed
    plan.created | plan.step.scheduled | plan.step.finished
    agent.started | agent.finished | agent.blocked
    tool.called | tool.failed
    model.called
    artifact.created
    human.approved | human.rejected
"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any, Mapping

from .models import Artifact, TraceEvent, canonical_json
from .store import LedgerStore

#: 单条事件 payload 的落库上限（字符），超出部分截断并标记 truncated。
MAX_PAYLOAD_CHARS = 8_000


class LedgerRecorder:
    """某个 run 下、某个 actor 视角的事件写入器。"""

    def __init__(self, store: LedgerStore, run_id: str, actor: str = "system") -> None:
        self.store = store
        self.run_id = run_id
        self.actor = actor

    # ------------------------------------------------------------------ 事件
    def emit(self, event_type: str, payload: Mapping[str, Any] | None = None, *, actor: str | None = None) -> TraceEvent:
        """写入一条事件。payload 会被截断以控制存储体积。"""
        return self.store.append(
            run_id=self.run_id,
            actor=actor or self.actor,
            event_type=event_type,
            payload=_shrink(dict(payload or {})),
        )

    def for_agent(self, agent_name: str) -> "LedgerRecorder":
        """派生一个以子智能体为 actor 的记录器（共享同一 run）。"""
        return LedgerRecorder(self.store, self.run_id, actor=agent_name)

    # ------------------------------------------------------------------ 产物
    def register_artifact(
        self,
        *,
        kind: str,
        content: Mapping[str, Any] | str,
        produced_by: str,
        version: int = 1,
        content_ref: str | None = None,
        metadata: Mapping[str, Any] | None = None,
    ) -> Artifact:
        """登记一个版本化产物，并自动写 ``artifact.created`` 事件。

        TODO(P4): ``content_ref`` 改为写入 MinIO 后返回的 object key；
        当前用 ``inline:sha256`` 表示内容未外置。
        """
        body = content if isinstance(content, str) else canonical_json(content)
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        artifact = Artifact(
            artifact_id=str(uuid.uuid4()),
            kind=kind,
            version=version,
            produced_by=produced_by,
            run_id=self.run_id,
            content_hash=digest,
            content_ref=content_ref or f"inline:{digest[:16]}",
            metadata=metadata or {},
        )
        self.emit(
            "artifact.created",
            {
                "artifact_id": artifact.artifact_id,
                "kind": artifact.kind,
                "version": artifact.version,
                "produced_by": artifact.produced_by,
                "content_hash": artifact.content_hash,
            },
            actor=produced_by,
        )
        return artifact


def _shrink(payload: dict[str, Any]) -> dict[str, Any]:
    """把过大的字段替换为摘要，保证账本可读且体积可控。"""
    for key, value in list(payload.items()):
        if isinstance(value, str) and len(value) > MAX_PAYLOAD_CHARS:
            payload[key] = value[:MAX_PAYLOAD_CHARS] + f"...[truncated,{len(value)} chars]"
        elif isinstance(value, (list, dict)):
            text = canonical_json(value) if isinstance(value, dict) else str(value)
            if len(text) > MAX_PAYLOAD_CHARS:
                payload[key] = {"_truncated": True, "_chars": len(text)}
    return payload
```

### `ledger/store.py`

```python
"""账本存储 / Ledger store.

``LedgerStore`` 是存储抽象（Protocol），当前提供：

- ``InMemoryLedgerStore`` : 开发与单元测试用，进程内哈希链，零依赖。
- ``PostgresLedgerStore`` : **占位**，P4 阶段实现（表结构见 ``docs/ledger.sql`` 待补）。

替换存储不得改变事件语义：只能追加，不能更新或删除既有事件。
"""

from __future__ import annotations

import uuid
from typing import Iterable, Protocol, Sequence, runtime_checkable

from .models import RunRecord, TraceEvent, utcnow


@runtime_checkable
class LedgerStore(Protocol):
    """账本存储接口（append-only）。"""

    def append(
        self,
        *,
        run_id: str,
        actor: str,
        event_type: str,
        payload: dict | None = None,
    ) -> TraceEvent:
        """追加一条事件，返回带 seq / hash 的完整事件。"""
        ...

    def events(self, run_id: str, *, since_seq: int = 0) -> Sequence[TraceEvent]:
        """按 seq 升序读取某次运行的事件（Timeline 视图 / 复现用）。"""
        ...

    def verify_chain(self, run_id: str) -> bool:
        """校验哈希链完整性，用于审计与答辩演示。"""
        ...

    def save_run(self, record: RunRecord) -> None: ...

    def get_run(self, run_id: str) -> RunRecord | None: ...


class InMemoryLedgerStore:
    """进程内账本：开发期默认实现。"""

    def __init__(self) -> None:
        self._events: dict[str, list[TraceEvent]] = {}
        self._runs: dict[str, RunRecord] = {}

    def append(
        self,
        *,
        run_id: str,
        actor: str,
        event_type: str,
        payload: dict | None = None,
    ) -> TraceEvent:
        stream = self._events.setdefault(run_id, [])
        prev_hash = stream[-1].hash if stream else ""
        draft = TraceEvent(
            event_id=str(uuid.uuid4()),
            run_id=run_id,
            seq=len(stream) + 1,
            ts=utcnow(),
            actor=actor,
            event_type=event_type,
            payload=payload or {},
            prev_hash=prev_hash,
        )
        event = TraceEvent(
            event_id=draft.event_id,
            run_id=draft.run_id,
            seq=draft.seq,
            ts=draft.ts,
            actor=draft.actor,
            event_type=draft.event_type,
            payload=draft.payload,
            prev_hash=draft.prev_hash,
            hash=draft.compute_hash(),
        )
        stream.append(event)
        return event

    def events(self, run_id: str, *, since_seq: int = 0) -> Sequence[TraceEvent]:
        return [e for e in self._events.get(run_id, ()) if e.seq > since_seq]

    def verify_chain(self, run_id: str) -> bool:
        prev = ""
        for event in self._events.get(run_id, ()):
            if event.prev_hash != prev or event.compute_hash() != event.hash:
                return False
            prev = event.hash
        return True

    def save_run(self, record: RunRecord) -> None:
        self._runs[record.run_id] = record

    def get_run(self, run_id: str) -> RunRecord | None:
        return self._runs.get(run_id)

    def iter_all_events(self) -> Iterable[TraceEvent]:
        for stream in self._events.values():
            yield from stream


class PostgresLedgerStore:
    """占位实现 / Placeholder.

    TODO(P4): 使用 ``asyncpg`` 写入 ``ledger_events`` 表；
    ``(run_id, seq)`` 建唯一索引，``prev_hash``/``hash`` 为定长字符串；
    通过事务 + ``SELECT ... FOR UPDATE`` 保证并发下 seq 连续。
    """

    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        raise NotImplementedError("PostgresLedgerStore 计划在里程碑 P4 实现")
```

### `tools/__init__.py`

```python
"""MCP 工具层 / Tools & capabilities layer.

对外只暴露：``MCPTool`` / ``ToolSpec`` / ``ToolResult`` / ``ToolRegistry``。
具体工具见 ``academic_search`` / ``pdf_parsing`` / ``reference_manager``，
MCP 协议入口见 ``mcp_server``。
"""

from .base import (
    MCPTool,
    ToolMaturity,
    ToolRegistry,
    ToolResult,
    ToolSpec,
    build_default_registry,
)

__all__ = [
    "MCPTool",
    "ToolSpec",
    "ToolResult",
    "ToolMaturity",
    "ToolRegistry",
    "build_default_registry",
]
```

### `tools/academic_search.py`

```python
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
```

### `tools/base.py`

```python
"""MCP 工具封装基类 / Tool contracts for the MCP layer.

架构位置：作业2 图3 的 `TOOLS 工具与能力层`。所有外部能力（学术搜索、PDF 解析、
代码执行、可视化、引用管理、技能市场）都实现为本模块的 ``MCPTool``，
再由 ``tools/mcp_server.py`` 以 MCP 协议暴露给智能体。

约定：
1. 工具**无状态**，一次调用只做一件事，便于单独缓存与重放；
2. 每次调用返回 ``ToolResult``，错误不外抛为异常而是 ``ok=False``，
   由智能体决定重试 / 降级 / 阻塞；
3. 所有工具必须声明 ``spec.side_effects``，涉及网络的工具要能被 mock，
   否则账本无法复现（见 README「可复现性约定」）。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, ClassVar, Mapping, Sequence


class ToolMaturity(str, Enum):
    """工具实现成熟度，用于在 UI 与 README 中标注进度。"""

    CORE = "core"                # 核心实现：综述流程直接依赖
    SUPPORTING = "supporting"    # 支撑实现
    PLACEHOLDER = "placeholder"  # 占位：仅接口，逻辑待补


@dataclass(frozen=True, slots=True)
class ToolSpec:
    """工具元数据：既用于 MCP 的 tools/list，也用于前端工具面板。"""

    name: str                              # MCP 工具名，如 "academic_search"
    description: str                       # 给模型看的自然语言说明
    maturity: ToolMaturity
    input_schema: Mapping[str, Any] = field(default_factory=dict)   # JSON Schema
    output_schema: Mapping[str, Any] = field(default_factory=dict)
    side_effects: tuple[str, ...] = ()      # ("network",) / ("db",) / ("fs",) / ()
    cacheable: bool = True
    rate_limit: str = ""                    # 例："10 req/s"

    def to_mcp_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": dict(self.input_schema),
        }


@dataclass(slots=True)
class ToolResult:
    """工具调用结果。失败也返回本对象，避免用异常表达业务失败。"""

    ok: bool
    data: Any = None
    error: str = ""
    metrics: Mapping[str, float] = field(default_factory=dict)  # 耗时/条数/费用
    raw_ref: str = ""                                          # 原始响应存放位置（MinIO key）

    @classmethod
    def success(cls, data: Any, **metrics: float) -> "ToolResult":
        return cls(ok=True, data=data, metrics=metrics)

    @classmethod
    def failure(cls, error: str, **metrics: float) -> "ToolResult":
        return cls(ok=False, error=error, metrics=metrics)


class MCPTool(ABC):
    """所有工具的抽象基类。"""

    spec: ClassVar[ToolSpec]

    @abstractmethod
    async def call(self, **kwargs: Any) -> ToolResult:
        """执行一次工具调用。参数应满足 ``spec.input_schema``。"""
        raise NotImplementedError

    def validate(self, kwargs: Mapping[str, Any]) -> list[str]:
        """轻量参数校验：只检查 required 与未知字段。

        完整 JSON Schema 校验留给 ``jsonschema``（P3 接入），
        这里保证开发期尽早暴露参数拼写错误。
        """
        schema = self.spec.input_schema or {}
        required: Sequence[str] = schema.get("required", ())
        properties: Mapping[str, Any] = schema.get("properties", {})
        problems = [f"missing required arg: {name}" for name in required if name not in kwargs]
        if properties:
            problems += [f"unknown arg: {name}" for name in kwargs if name not in properties]
        return problems


class ToolRegistry:
    """工具注册表：name -> 工具实例，供 MCP server 与智能体查询。"""

    def __init__(self) -> None:
        self._tools: dict[str, MCPTool] = {}

    def register(self, tool: MCPTool) -> MCPTool:
        if tool.spec.name in self._tools:
            raise ValueError(f"duplicate tool name: {tool.spec.name}")
        self._tools[tool.spec.name] = tool
        return tool

    def get(self, name: str) -> MCPTool:
        try:
            return self._tools[name]
        except KeyError as exc:
            raise KeyError(f"tool not registered: {name}") from exc

    def specs(self) -> list[ToolSpec]:
        return [tool.spec for tool in self._tools.values()]

    def names(self) -> list[str]:
        return sorted(self._tools)

    async def call(self, name: str, args: Mapping[str, Any]) -> ToolResult:
        """统一入口：先校验参数，再调用，并保证返回 ToolResult。"""
        tool = self.get(name)
        problems = tool.validate(args)
        if problems:
            return ToolResult.failure("; ".join(problems))
        try:
            return await tool.call(**args)
        except Exception as exc:  # 工具内部异常不应击穿编排层
            return ToolResult.failure(f"{type(exc).__name__}: {exc}")


def build_default_registry() -> ToolRegistry:
    """装配默认工具集（P3 阶段填充实现）。

    TODO(P3): 注册 code_execution / data_visualization / skills_marketplace。
    """
    from .academic_search import AcademicSearchTool
    from .pdf_parsing import PdfParsingTool
    from .reference_manager import ReferenceManagerTool

    registry = ToolRegistry()
    registry.register(AcademicSearchTool())
    registry.register(PdfParsingTool())
    registry.register(ReferenceManagerTool())
    return registry
```

### `tools/mcp_server.py`

```python
"""MCP 服务器 / MCP server entrypoint.

对应作业2 图3 的 `MCP 服务器`：把 ``tools/`` 下的工具按 Model Context Protocol
暴露给智能体（以及外部 MCP 客户端，如 Claude Desktop / Cursor）。

传输方式（P3 决定，二选一或并存）：
- ``stdio``  : 本地单进程调试，``python -m tools.mcp_server --transport stdio``
- ``http+sse``: 容器内以独立服务运行，供 backend 的编排引擎远程调用

协议约定：
1. ``tools/list`` 直接返回 ``ToolSpec.to_mcp_dict()``；
2. ``tools/call`` 先走 ``MCPTool.validate``，再执行，异常统一转 ``ToolResult.failure``；
3. 每次调用由调用方（智能体）写入账本 ``tool.called``，MCP server 自身不写账本，
   避免出现两个写入口导致 seq 冲突。

实现状态：PLACEHOLDER（P3 用官方 SDK 填充；当前仅完成装配逻辑与校验路径）。
"""

from __future__ import annotations

import argparse
from typing import Any, Mapping

from .base import ToolRegistry, ToolResult, build_default_registry


class MCPServer:
    """极简 MCP server 骨架，只保留可测试的装配与分发逻辑。"""

    def __init__(self, registry: ToolRegistry | None = None) -> None:
        self.registry = registry or build_default_registry()

    # ------------------------------------------------------------------ 协议方法
    def list_tools(self) -> list[dict[str, Any]]:
        """对应 MCP ``tools/list``。"""
        return [spec.to_mcp_dict() for spec in self.registry.specs()]

    async def call_tool(self, name: str, arguments: Mapping[str, Any]) -> ToolResult:
        """对应 MCP ``tools/call``。"""
        return await self.registry.call(name, arguments)

    # ------------------------------------------------------------------ 生命周期
    def serve(self, transport: str = "stdio", host: str = "0.0.0.0", port: int = 8765) -> None:
        """启动服务。

        TODO(P3): 使用 ``mcp`` 官方 Python SDK 的 ``Server`` + ``stdio_server`` /
        ``SseServerTransport``；此处保留签名以便 docker-compose 先行编排。
        """
        raise NotImplementedError(f"MCP server transport={transport} 计划在里程碑 P3 实现")


def main() -> None:
    parser = argparse.ArgumentParser(description="AI4S MCP tool server")
    parser.add_argument("--transport", choices=["stdio", "sse"], default="stdio")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    MCPServer().serve(transport=args.transport, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
```

### `tools/pdf_parsing.py`

```python
"""PDF 解析工具 / PDF parsing MCP tool.

对应作业2 图3 的 `T2 PDF解析`，以及「质量保证」一节要求的
「使用文献检索、PDF 解析、引用校验智能体，确保引用真实、格式统一、可追溯」。

能力规划：
- 版面分析：标题/作者/摘要/章节/图表标题/参考文献区分块
- 章节树：输出 ``[{level, heading, text, page}]``，供写作智能体做证据定位
- 参考文献抽取：把 PDF 末尾条目解析为结构化记录（作者、题名、年、DOI）
- 证据定位：``(paper_id, page, quote)``，用于综述中的引文溯源

实现状态：SUPPORTING（P3 落地；先支持文本层 PDF，扫描件 OCR 为可选增强）。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import MCPTool, ToolMaturity, ToolResult, ToolSpec


class PdfParsingTool(MCPTool):
    """PDF 结构化解析。"""

    spec: ClassVar[ToolSpec] = ToolSpec(
        name="pdf_parse",
        description=(
            "Parse a PDF into sections, references and page-anchored quotes. "
            "Returns a document tree plus extracted bibliography entries."
        ),
        maturity=ToolMaturity.SUPPORTING,
        input_schema={
            "type": "object",
            "properties": {
                "uri": {"type": "string", "description": "MinIO key / 本地路径 / https URL"},
                "mode": {"type": "string", "enum": ["sections", "references", "full"], "default": "full"},
                "max_pages": {"type": "integer"},
            },
            "required": ["uri"],
        },
        side_effects=("network", "fs"),
        cacheable=True,
    )

    async def call(self, **kwargs: Any) -> ToolResult:
        """解析 PDF 并返回文档树。

        TODO(P3): 选用 ``pymupdf``（速度快）或 ``docling``（版面质量高）；
        大文件走异步任务 + 结果缓存（按 content hash 命中）。
        """
        raise NotImplementedError("PdfParsingTool.call 计划在里程碑 P3 实现")

    async def extract_references(self, uri: str) -> ToolResult:
        """抽取参考文献条目并尽量补全 DOI。"""
        raise NotImplementedError("TODO(P3): 参考文献切分 + Crossref 反查")

    async def locate_quote(self, uri: str, claim: str, *, top_k: int = 3) -> ToolResult:
        """为一条论断定位支撑原文（页 + 引文），供引用校验与综述写作共用。"""
        raise NotImplementedError("TODO(P3): 向量检索 + 段落级匹配")
```

### `tools/reference_manager.py`

```python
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
```

### `backend/Dockerfile`

```
# 后端镜像 / Backend image（构建上下文为仓库根目录）
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# 先装依赖以利用镜像层缓存
COPY pyproject.toml ./
RUN pip install --upgrade pip && pip install -e . || pip install fastapi uvicorn[standard] pydantic pydantic-settings

COPY agents ./agents
COPY tools ./tools
COPY ledger ./ledger
COPY backend ./backend
COPY data ./data

EXPOSE 8000

# step 2：单文件应用（backend/main.py）；P2 拆分路由后仍走同一入口
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### `backend/__init__.py`

```python
"""后端包 / Backend package.

当前结构（step 2）：

- ``main.py``  FastAPI 应用与 5 个接口（``GET /agents``、``POST /plan|/search|/write|/validate``）
- ``db.py``    SQLite 数据层（文献表，200 篇规模字段已定稿）

``app/`` 下是 P1–P4 的分层预留目录（api/services/schemas/ws/core），
step 2 尚未使用，避免过早抽象。
"""

__version__ = "0.2.0-step2"
```

### `backend/app/__init__.py`

```python
"""后端应用包 / Backend application package.

分层约定：

- ``api/routes``   HTTP 路由（薄，只做参数校验与调用服务）
- ``services``     用例编排（调用 agents / tools / ledger）
- ``schemas``      Pydantic 请求/响应模型（与前端 types 对齐）
- ``ws``           WebSocket 事件推送（run 进度、账本增量）
- ``core``         配置、日志、安全、依赖注入
"""

__version__ = "0.1.0"
```

### `backend/app/api/__init__.py`

```python
"""API 层 / API layer."""
```

### `backend/app/api/routes/__init__.py`

```python
"""HTTP 路由 / API routes.

P1 起按资源拆分模块：``projects.py`` / ``runs.py`` / ``agents.py`` /
``artifacts.py`` / ``ledger.py``。当前为空包，``main.py`` 中保留挂载点。
"""
```

### `backend/app/core/config.py`

```python
"""配置 / Settings.

统一从环境变量读取，避免在代码里写死连接串。
变量清单见仓库根目录 ``.env.example``。
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """运行时配置（前缀 ``AI4S_``）。"""

    model_config = SettingsConfigDict(env_prefix="AI4S_", env_file=".env", extra="ignore")

    # 基础
    env: str = "dev"
    debug: bool = True
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # 存储（P2/P4 接入）
    database_url: str = "postgresql+asyncpg://ai4s:ai4s@postgres:5432/ai4s"
    redis_url: str = "redis://redis:6379/0"
    minio_endpoint: str = "minio:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "ai4s-artifacts"
    qdrant_url: str = "http://qdrant:6333"

    # 模型接入（LiteLLM 统一多模型接口）
    litellm_base_url: str = "http://localhost:4000"
    litellm_api_key: str = ""
    default_model: str = "deepseek-chat"

    # 编排与账本
    ledger_backend: str = "memory"          # memory | postgres
    require_plan_approval: bool = True
    max_parallel_steps: int = 3

    # 综述约束（作业硬指标）
    survey_min_pages: int = 5
    survey_min_references: int = 200


@lru_cache
def get_settings() -> Settings:
    """进程内单例配置。"""
    return Settings()
```

### `backend/app/schemas/__init__.py`

```python
"""Pydantic 模型 / Schemas.

与前端 ``frontend/src/types`` 保持一致；变更时同步更新两端。
计划中的模型：``Project`` / ``Run`` / ``Plan`` / ``PlanStep`` / ``Artifact`` /
``TraceEvent`` / ``AgentCard``。
"""
```

### `backend/app/services/__init__.py`

```python
"""服务层 / Services.

用例编排：一个服务方法 = 一个前端动作（发起 run、审批计划、导出 BibTeX）。
服务层负责组合 ``agents`` / ``tools`` / ``ledger``，不直接写 SQL。
"""
```

### `backend/app/ws/__init__.py`

```python
"""WebSocket 层 / Realtime channel.

``/ws/runs/{run_id}`` 把账本新增事件推给中栏（进度）与右栏（Timeline），
保证前端看到的事件序与 ``ledger.seq`` 完全一致。
"""
```

### `backend/db.py`

```python
"""SQLite 数据层 / SQLite persistence layer.

Step 2 的唯一数据源：**文献表按 200 篇规模设计**，字段与枚举一次定死，
后续灌 200 篇只增行、不改结构（见 README「文献表契约」）。

设计要点
--------
1. 单文件 SQLite（默认 ``data/ai4s.db``），零外部依赖，便于课程演示与备份；
   P4 迁移 PostgreSQL 时只替换本模块，上层 API 与智能体不受影响。
2. 枚举用 ``CHECK`` 约束 + Python 常量双保险，避免脏值入库。
3. ``citekey`` / ``bibtex`` **由字段自动生成**（``make_citekey`` / ``make_bibtex``），
   不手工拼写，避免 200 条引用格式漂移。
4. ``ref_no`` 是「参考文献编号」（正文里的 [1][2]），step 2 由插入顺序生成；
   P4 改由稿件层分配（同一文献在不同稿件里编号可以不同）。
5. DOI 唯一索引只作用于非空 DOI：预印本/中文文献允许无 DOI，但不能重复。

约定：所有 SQL 只出现在本模块；``backend/main.py`` 与 ``agents/*`` 只调函数。
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = REPO_ROOT / "data" / "ai4s.db"
SEED_PATH = REPO_ROOT / "data" / "seed_papers.json"

#: source_type 枚举（作业2「参考文献来源建议」的 7 类）
SOURCE_TYPES: tuple[str, ...] = ("期刊会议", "综述", "标准", "中文核心", "白皮书", "专著", "预印本")
#: category 枚举（本方向的方法分类学）
CATEGORIES: tuple[str, ...] = ("显式压缩", "隐式压缩", "智能体场景特化", "评估基准")

SCHEMA_VERSION = "2"

#: 列清单：插入与查询共用，避免两处字段漂移。
PAPER_COLUMNS: tuple[str, ...] = (
    "id",
    "ref_no",
    "title",
    "authors",
    "year",
    "doi",
    "source_type",
    "venue",
    "abstract",
    "bibtex",
    "category",
    "citekey",
    "arxiv_id",
    "url",
    "language",
    "citation_count",
    "verified",
)

SCHEMA_SQL = f"""
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS papers (
    id             TEXT    PRIMARY KEY,
    ref_no         INTEGER UNIQUE,
    title          TEXT    NOT NULL,
    authors        TEXT    NOT NULL,              -- JSON 数组字符串
    year           INTEGER,
    doi            TEXT,                          -- 归一化小写；允许为空
    source_type    TEXT    NOT NULL CHECK (source_type IN {SOURCE_TYPES!r}),
    venue          TEXT,
    abstract       TEXT,
    bibtex         TEXT,
    category       TEXT    NOT NULL CHECK (category IN {CATEGORIES!r}),
    citekey        TEXT    UNIQUE,
    arxiv_id       TEXT,
    url            TEXT,
    language       TEXT    NOT NULL DEFAULT 'en',
    citation_count INTEGER NOT NULL DEFAULT 0,
    verified       INTEGER NOT NULL DEFAULT 0,    -- 0 未核验 / 1 已核验
    created_at     TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_papers_year        ON papers(year);
CREATE INDEX IF NOT EXISTS idx_papers_source_type ON papers(source_type);
CREATE INDEX IF NOT EXISTS idx_papers_category    ON papers(category);
CREATE INDEX IF NOT EXISTS idx_papers_citekey     ON papers(citekey);
CREATE UNIQUE INDEX IF NOT EXISTS uq_papers_doi
    ON papers(doi) WHERE doi IS NOT NULL AND doi <> '';

CREATE TABLE IF NOT EXISTS schema_meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


# --------------------------------------------------------------------------- 连接
def db_path() -> Path:
    """数据库位置，可用 ``AI4S_DB_PATH`` 覆盖（测试时指向临时文件）。"""
    return Path(os.getenv("AI4S_DB_PATH", str(DEFAULT_DB_PATH)))


@contextmanager
def connect(path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    """打开连接并保证提交/关闭；``row_factory`` 让查询返回可按列名取值。"""
    target = Path(path) if path else db_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(path: Path | str | None = None) -> Path:
    """建表 + 写入 schema 版本（幂等）。"""
    target = Path(path) if path else db_path()
    with connect(target) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.execute(
            "INSERT INTO schema_meta(key, value) VALUES('schema_version', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (SCHEMA_VERSION,),
        )
    return target


# --------------------------------------------------------------------------- 生成规则
def normalize_doi(doi: str | None) -> str:
    """DOI 归一化：小写、去 URL/前缀、去尾部标点。无 DOI 返回空串。"""
    if not doi:
        return ""
    value = doi.strip().lower()
    value = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", value)
    return value.strip().rstrip(".,;)")


def _ascii_slug(text: str) -> str:
    """取姓氏/关键词的 ASCII 形式（去掉变音符号与非字母字符）。"""
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z]", "", ascii_text.lower())


_STOPWORDS = {
    "the", "a", "an", "of", "for", "and", "on", "in", "to", "with", "via", "by",
    "towards", "toward", "from", "is", "are", "how", "when", "what", "why",
}


def make_citekey(record: dict[str, Any], *, suffix: str = "") -> str:
    """生成稳定 citekey：``firstauthor + year + keyword``，如 ``li2026making``。"""
    authors = record.get("authors") or []
    first = authors[0] if isinstance(authors, list) and authors else str(authors or "anon")
    surname = _ascii_slug(first.split()[-1]) if first.strip() else "anon"
    year = record.get("year") or 0
    words = re.findall(r"[A-Za-z][A-Za-z\-]+", record.get("title") or "")
    keyword = next((_ascii_slug(w) for w in words if w.lower() not in _STOPWORDS and len(w) > 3), "paper")
    return f"{surname or 'anon'}{year}{keyword[:12]}{suffix}"


def make_bibtex(record: dict[str, Any]) -> str:
    """按字段生成 BibTeX（不臆造未知字段：缺 DOI 就不写 doi）。"""
    authors = record.get("authors") or []
    author_field = " and ".join(authors) if isinstance(authors, list) else str(authors)
    source_type = record.get("source_type") or ""
    venue = record.get("venue") or ""
    key = record.get("citekey") or make_citekey(record)

    if source_type == "预印本":
        entry_type = "misc"
    elif source_type == "专著":
        entry_type = "book"
    else:
        entry_type = "inproceedings"

    fields: list[tuple[str, str]] = [
        ("author", author_field),
        ("title", "{" + str(record.get("title") or "") + "}"),
        ("year", str(record.get("year") or "")),
    ]
    if entry_type == "inproceedings" and venue:
        fields.append(("booktitle", venue))
    elif entry_type == "book" and venue:
        fields.append(("publisher", venue))
    if record.get("arxiv_id"):
        fields.append(("eprint", str(record["arxiv_id"])))
        fields.append(("archivePrefix", "arXiv"))
    if record.get("doi"):
        fields.append(("doi", str(record["doi"])))
    if record.get("url"):
        fields.append(("url", str(record["url"])))

    body = ",\n  ".join(f"{name} = {{{value}}}" for name, value in fields if value)
    return f"@{entry_type}{{{key},\n  {body}\n}}"


# --------------------------------------------------------------------------- 写入
def _paper_params(record: dict[str, Any], *, citekey: str, bibtex: str) -> tuple[Any, ...]:
    authors = record.get("authors") or []
    if not isinstance(authors, str):
        authors = json.dumps(list(authors), ensure_ascii=False)
    return (
        record["id"],
        record.get("ref_no"),
        record["title"],
        authors,
        record.get("year"),
        normalize_doi(record.get("doi")),
        record["source_type"],
        record.get("venue"),
        record.get("abstract") or "",
        bibtex,
        record["category"],
        citekey,
        record.get("arxiv_id") or "",
        record.get("url") or "",
        record.get("language") or "en",
        int(record.get("citation_count") or 0),
        int(record.get("verified") or 0),
    )


def insert_papers(records: Sequence[dict[str, Any]], *, conn: sqlite3.Connection | None = None) -> int:
    """批量写入文献；自动补 citekey（冲突加 a/b/c 后缀）与 bibtex。返回写入条数。"""
    placeholders = ", ".join("?" for _ in PAPER_COLUMNS)
    sql = f"INSERT OR REPLACE INTO papers ({', '.join(PAPER_COLUMNS)}) VALUES ({placeholders})"

    def _run(connection: sqlite3.Connection) -> int:
        existing = {row["citekey"] for row in connection.execute("SELECT citekey FROM papers")}
        count = 0
        for record in records:
            base = record.get("citekey") or make_citekey(record)
            citekey, suffix = base, ""
            alphabet = "abcdefghijklmnopqrstuvwxyz"
            index = 0
            while citekey in existing and citekey != base:
                index += 1
                suffix = alphabet[index % 26]
                citekey = f"{base}{suffix}"
            existing.add(citekey)
            enriched = {**record, "citekey": citekey}
            bibtex = record.get("bibtex") or make_bibtex(enriched)
            connection.execute(sql, _paper_params(enriched, citekey=citekey, bibtex=bibtex))
            count += 1
        return count

    if conn is not None:
        return _run(conn)
    with connect() as connection:
        return _run(connection)


def load_seed_records() -> list[dict[str, Any]]:
    """读取种子文献 JSON。

    TODO: mock data, replace in step 3 —— 换成 LiteratureSearchAgent 的真实检索结果
    （OpenAlex/Crossref/arXiv），本函数退化为「导入缓存」而非唯一数据源。
    """
    if not SEED_PATH.exists():
        return []
    payload = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    return list(payload.get("records", []))


def seed_if_empty(*, force: bool = False) -> int:
    """空库时灌入种子文献；``force=True`` 时先清空（开发期重置用）。"""
    init_db()
    with connect() as conn:
        if force:
            conn.execute("DELETE FROM papers")
        current = conn.execute("SELECT COUNT(*) AS n FROM papers").fetchone()["n"]
        if current and not force:
            return 0
        return insert_papers(load_seed_records(), conn=conn)


def reset_db() -> int:
    """删表重建 + 重新灌种子（供 ``python -m backend.db --reset``）。"""
    init_db()
    return seed_if_empty(force=True)


# --------------------------------------------------------------------------- 读取
def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    record = dict(row)
    raw_authors = record.get("authors") or "[]"
    try:
        record["authors"] = json.loads(raw_authors)
    except json.JSONDecodeError:
        record["authors"] = [part.strip() for part in str(raw_authors).split(";") if part.strip()]
    record["verified"] = bool(record.get("verified"))
    return record


def count_papers() -> int:
    with connect() as conn:
        return int(conn.execute("SELECT COUNT(*) AS n FROM papers").fetchone()["n"])


def list_papers(limit: int = 200) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM papers ORDER BY ref_no IS NULL, ref_no, id LIMIT ?", (limit,)
        ).fetchall()
    return [_row_to_dict(row) for row in rows]


def get_paper(identifier: str | int) -> dict[str, Any] | None:
    """按 ``id`` / ``citekey`` / ``ref_no`` / ``doi`` 查单条文献。"""
    text = str(identifier).strip()
    if not text:
        return None
    with connect() as conn:
        if text.isdigit():
            row = conn.execute("SELECT * FROM papers WHERE ref_no = ?", (int(text),)).fetchone()
            if row:
                return _row_to_dict(row)
        for column in ("id", "citekey", "doi"):
            value = normalize_doi(text) if column == "doi" else text
            row = conn.execute(f"SELECT * FROM papers WHERE {column} = ?", (value,)).fetchone()
            if row:
                return _row_to_dict(row)
    return None


def search_papers(
    *,
    seed_dois: Sequence[str] | None = None,
    keywords: Sequence[str] | None = None,
    limit: int = 200,
) -> tuple[list[dict[str, Any]], int]:
    """两种模式可组合：``seed_dois``（滚雪球起点）∪ ``keywords``（批量检索），取并集。

    并集而非交集：种子文献与关键词命中各自都可能带来新文献，交集会把「只由种子
    扩展出来的长尾文献」过滤掉，与 200 篇覆盖目标相悖。
    返回 ``(命中记录, 命中总数)``；总数用于前端显示「已返回 n / 命中 m」。
    """
    clauses: list[str] = []
    params: list[Any] = []

    dois = [normalize_doi(d) for d in (seed_dois or []) if normalize_doi(d)]
    if dois:
        clauses.append(f"doi IN ({', '.join('?' for _ in dois)})")
        params.extend(dois)

    keyword_clauses: list[str] = []
    for keyword in keywords or []:
        needle = f"%{keyword.strip()}%"
        if not keyword.strip():
            continue
        keyword_clauses.append("(title LIKE ? OR abstract LIKE ? OR venue LIKE ? OR category LIKE ?)")
        params.extend([needle, needle, needle, needle])
    if keyword_clauses:
        clauses.append("(" + " OR ".join(keyword_clauses) + ")")

    where = f"WHERE ({' OR '.join(clauses)})" if clauses else ""
    limit = max(1, min(int(limit), 1000))
    with connect() as conn:
        total = int(conn.execute(f"SELECT COUNT(*) AS n FROM papers {where}", params).fetchone()["n"])
        rows = conn.execute(
            f"SELECT * FROM papers {where} ORDER BY year DESC, ref_no IS NULL, ref_no LIMIT ?",
            [*params, limit],
        ).fetchall()
    return [_row_to_dict(row) for row in rows], total


def duplicate_dois() -> list[dict[str, Any]]:
    """库内 DOI 重复检查（理论上有唯一索引兜底，仍保留显式检查供报告使用）。"""
    with connect() as conn:
        rows = conn.execute(
            "SELECT doi, COUNT(*) AS n, GROUP_CONCAT(id) AS ids FROM papers "
            "WHERE doi IS NOT NULL AND doi <> '' GROUP BY doi HAVING COUNT(*) > 1"
        ).fetchall()
    return [dict(row) for row in rows]


if __name__ == "__main__":  # 手动重置：python -m backend.db --reset
    import sys

    if "--reset" in sys.argv:
        print(f"reset {db_path()} -> {reset_db()} records")
    else:
        print(f"init {init_db()} -> {seed_if_empty()} new records, total {count_papers()}")
```

### `backend/main.py`

```python
"""FastAPI 最小可运行骨架 / Minimal runnable backend (step 2).

五个接口 + 健康检查，全部**不依赖外部网络**（无 OpenAlex、无 LLM 调用）：

====================  ===========================================================
接口                   说明
====================  ===========================================================
``GET  /agents``      6 个智能体（name / type / status / description）
``POST /plan``        Plan-First 固定 5 步计划
``POST /search``      双模式检索（seed_dois 滚雪球 / keywords 批量），读 SQLite
``POST /write``       分节写作，返回带 [1][2] 引用占位的模拟正文
``POST /validate``    引用规则校验（ID 存在性 / DOI 重复 / IEEE 格式）
``GET  /healthz``     存活探针 + 文献表条数
====================  ===========================================================

启动（在仓库根目录）::

    uvicorn backend.main:app --reload --port 8000

数据：``backend/db.py`` 管理的 SQLite（默认 ``data/ai4s.db``），启动时自动建表并灌入
``data/seed_papers.json`` 的 9 篇种子文献（9 篇均从你提供的 PDF 抽取真实元数据）。

本文件所有模拟数据处均标注 ``# TODO: mock data, replace in step N``。
"""

from __future__ import annotations

import sys
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

# 允许从任意工作目录启动（uvicorn 的 import 路径以 cwd 为准，这里兜底）
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents import agent_cards
from agents.citation_validation_agent import RULE_VERSION, validate_citations
from backend import db

API_VERSION = "0.2.0-step2"
SERVICE_NAME = "ai4s-survey-workbench-backend"


# --------------------------------------------------------------------------- 生命周期
@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时建表并确保种子数据存在；关闭时无资源需要释放（SQLite 每请求短连接）。"""
    db.init_db()
    inserted = db.seed_if_empty()
    app.state.seeded = inserted
    app.state.papers = db.count_papers()
    yield


app = FastAPI(
    title="AI4S Survey Workbench API",
    version=API_VERSION,
    description="作业2 step 2：后端最小可运行骨架（模拟数据，不接真实外部 API）",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------------------------------- 模型
class AgentOut(BaseModel):
    """严格四字段，作为前后端契约（细化信息走 /agents/{name}，step 3 再开）。"""

    name: str
    type: Literal["master", "sub"]
    status: Literal["core", "placeholder"]
    description: str


class PlanRequest(BaseModel):
    topic: str = Field(default="智能体思维链压缩综述", min_length=1, max_length=200)


class PlanStepOut(BaseModel):
    step_id: str
    agent_name: str
    status: str
    description: str
    depends_on: list[str] = Field(default_factory=list)


class PlanResponse(BaseModel):
    plan_id: str
    topic: str
    created_at: str
    steps: list[PlanStepOut]


class SearchRequest(BaseModel):
    """两种模式可组合：seed_dois（滚雪球）+ keywords（批量检索）。"""

    seed_dois: list[str] = Field(default_factory=list, description="种子 DOI 列表")
    keywords: list[str] = Field(default_factory=list, description="关键词列表")
    limit: int = Field(default=200, ge=1, le=1000, description="目标数量")


class PaperOut(BaseModel):
    id: str
    title: str
    authors: list[str]
    year: int | None = None
    doi: str = ""
    source_type: str
    abstract: str = ""
    # 以下为契约的附加字段（不破坏四必填，便于前端直接渲染）
    venue: str | None = None
    category: str | None = None
    citekey: str | None = None
    ref_no: int | None = None
    bibtex: str | None = None


class SearchResponse(BaseModel):
    papers: list[PaperOut]
    count: int
    total_matched: int
    limit: int
    modes: list[str]
    note: str


class WriteRequest(BaseModel):
    outline: list[Any] = Field(default_factory=list, description="提纲条目，字符串或 {title: ...} 对象")
    section: str = Field(default="研究现状", min_length=1, max_length=100)


class WriteResponse(BaseModel):
    section: str
    content: str
    citations: list[str]          # 正文中的占位标记，如 ["[1]", "[2]"]
    citation_ids: list[str]       # 对应的文献 id，便于 /validate 直接使用
    word_count: int
    generator: str


class ValidateRequest(BaseModel):
    citations: list[Any] = Field(
        default_factory=list,
        description='引用列表，支持 "[3]" / "P0003" / "citekey" / {"id": ...} / 完整 IEEE 串',
    )


# --------------------------------------------------------------------------- 接口
@app.get("/", tags=["meta"])
async def root() -> dict[str, Any]:
    """服务自述，方便 curl 一眼确认版本与数据量。"""
    return {
        "service": SERVICE_NAME,
        "version": API_VERSION,
        "papers": db.count_papers(),
        "endpoints": ["/agents", "/plan", "/search", "/write", "/validate", "/healthz"],
    }


@app.get("/healthz", tags=["meta"])
async def healthz() -> dict[str, Any]:
    """存活探针；``papers`` 便于确认 SQLite 已初始化。"""
    return {
        "status": "ok",
        "service": SERVICE_NAME,
        "version": API_VERSION,
        "papers": db.count_papers(),
        "db": str(db.db_path()),
    }


@app.get("/agents", response_model=list[AgentOut], tags=["agents"])
async def list_agents() -> list[AgentOut]:
    """从注册表读取 6 个智能体（不实例化工具、不产生副作用）。"""
    return [AgentOut(**card.to_dict()) for card in agent_cards()]


# --------------------------------------------------------------------------- 计划
def _plan_steps(topic: str) -> list[PlanStepOut]:
    """作业2 图4 的固定 5 步（step 2 写死；step 4 改为 LLM 生成 + 人工审批）。

    TODO: mock data, replace in step 4 —— 由 PlanningMasterAgent 生成带依赖的 DAG，
    并支持局部重规划（引用校验失败回退到分节写作）。
    """
    template: list[tuple[str, str, str, str]] = [
        ("step-1", "literature_search", "文献检索",
         f"围绕「{topic}」构造布尔检索式，跨源检索并筛选，目标 ≥200 篇且来源配额达标"),
        ("step-2", "data_analysis", "分类归档",
         "按来源类型与主题分类学（显式压缩/隐式压缩/智能体场景特化/评估基准）归档，输出分类统计"),
        ("step-3", "method_design", "提纲设计",
         "生成三级提纲与每节文献预算，输出方法对比矩阵与论证结构草案"),
        ("step-4", "survey_writing", "分节写作",
         f"按提纲逐节撰写「{topic}」正文，每段绑定 [n] 引用，正文 ≥5 页"),
        ("step-5", "citation_validation", "引用校验",
         "校验 [ID] 是否存在、DOI 是否重复、IEEE 格式是否统一，产出修订报告"),
    ]
    steps: list[PlanStepOut] = []
    previous: str | None = None
    for step_id, agent_name, title, description in template:
        steps.append(
            PlanStepOut(
                step_id=step_id,
                agent_name=agent_name,
                status="pending",
                description=f"{title}：{description}",
                depends_on=[previous] if previous else [],
            )
        )
        previous = step_id
    return steps


@app.post("/plan", response_model=PlanResponse, tags=["plan"])
async def create_plan(payload: PlanRequest) -> PlanResponse:
    """Plan-First：把主题转换成固定 5 步计划（文献检索→分类归档→提纲设计→分节写作→引用校验）。"""
    return PlanResponse(
        plan_id=f"plan-{uuid.uuid4().hex[:12]}",
        topic=payload.topic,
        created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        steps=_plan_steps(payload.topic),
    )


# --------------------------------------------------------------------------- 检索
@app.post("/search", response_model=SearchResponse, tags=["search"])
async def search(payload: SearchRequest) -> SearchResponse:
    """双模式检索：种子 DOI 滚雪球 ∪ 关键词批量检索，结果来自 SQLite 文献表。

    TODO: mock data, replace in step 3 —— 接入 ``tools.academic_search``（OpenAlex /
    Crossref / arXiv）与 ``agents.literature_search``；届时本接口只改数据来源，
    请求/响应结构保持不变（这是 step 2 定契约的目的）。
    """
    modes: list[str] = []
    if payload.seed_dois:
        modes.append("seed_dois")
    if payload.keywords:
        modes.append("keywords")
    if not modes:
        modes.append("all")

    papers, total = db.search_papers(
        seed_dois=payload.seed_dois,
        keywords=payload.keywords,
        limit=payload.limit,
    )
    return SearchResponse(
        papers=[PaperOut(**paper) for paper in papers],
        count=len(papers),
        total_matched=total,
        limit=payload.limit,
        modes=modes,
        note=f"step 2 模拟数据：SQLite 种子表 {db.count_papers()} 条，未接真实检索 API",
    )


# --------------------------------------------------------------------------- 写作
_MOCK_TOPIC = "智能体思维链压缩"

_MOCK_PARAGRAPH = (
    "围绕「{topic}」的{section}，现有工作大体沿三条路线推进。其一是**显式压缩**："
    "在推理轨迹上做步骤级或 token 级的裁剪与合并，代表工作以步骤熵、可学习压缩阀值与"
    "token 级跳读为切入点，在保持任务成功率的同时显著缩短输出长度{cite1}{cite2}。"
    "其二是**隐式压缩**：不再输出完整自然语言推理，而是把中间状态压缩进隐向量或控制变量，"
    "代价是可解释性下降。其三是**智能体场景特化**：面向长程任务做上下文准入与遗忘控制，"
    "把「何时保留、何时压缩、何时丢弃」建模为风险受控的决策问题{cite3}。"
    "此外，关于「更长是否更好」的实证研究提示，长度与精度之间存在任务相关的拐点，"
    "这为压缩策略提供了评估口径。总体而言，该方向仍缺少统一的压缩率-精度-可解释性三维评测协议。"
)


@app.post("/write", response_model=WriteResponse, tags=["write"])
async def write_section(payload: WriteRequest) -> WriteResponse:
    """返回一段带 [1][2][3] 引用占位的模拟正文。

    TODO: mock data, replace in step 5 —— 由 ``SurveyWritingAgent`` 分节生成：
    逐段检索证据、绑定 citekey、控制篇幅，并写入 ``survey.draft`` Artifact。
    """
    # 取 3 篇文献作为引用锚点（按 ref_no 排序，保证 [1][2][3] 与文献表编号一致）
    anchors = db.list_papers(limit=3)
    if not anchors:
        raise HTTPException(status_code=503, detail="文献表为空，请先初始化种子数据（python -m backend.db --reset）")

    cite_marks = [f"[{paper['ref_no']}]" for paper in anchors if paper.get("ref_no") is not None]
    content = _MOCK_PARAGRAPH.format(
        topic=_MOCK_TOPIC,
        section=payload.section,
        cite1=cite_marks[0] if len(cite_marks) > 0 else "[1]",
        cite2=cite_marks[1] if len(cite_marks) > 1 else "[2]",
        cite3=cite_marks[2] if len(cite_marks) > 2 else "[3]",
    )
    outline_titles = [str(item.get("title") if isinstance(item, dict) else item) for item in payload.outline]
    if outline_titles:
        content += f"\n\n（本节对应提纲：{'；'.join(outline_titles[:5])}）"

    return WriteResponse(
        section=payload.section,
        content=content,
        citations=cite_marks,
        citation_ids=[str(paper["id"]) for paper in anchors],
        word_count=len(content),
        generator="mock-template (step 2, 无 LLM 调用)",
    )


# --------------------------------------------------------------------------- 校验
@app.post("/validate", tags=["validate"])
async def validate(payload: ValidateRequest) -> dict[str, Any]:
    """执行三条引用规则并返回报告。

    规则与文献数量无关：3 条引用和 200 条引用走同一套代码（见
    ``agents/citation_validation_agent.py``）。

    TODO: mock data, replace in step 5 —— 增加 DOI 在线解析、元数据比对与
    论断支撑性判定；当前只做「ID 存在性 / DOI 重复 / IEEE 格式」三条硬规则。
    """
    if not payload.citations:
        raise HTTPException(status_code=400, detail="citations 不能为空")

    papers = db.list_papers(limit=1000)
    report = validate_citations(payload.citations, papers)
    return {
        "ok": report.ok,
        "total": report.total,
        "resolved": report.resolved,
        "rule_version": RULE_VERSION,
        "counts_by_code": report.counts_by_code,
        "issues": [issue.to_dict() for issue in report.issues],
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


if __name__ == "__main__":  # 便于 python backend/main.py 直接调试
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)
```

### `frontend/Dockerfile`

```
# 前端镜像 / Frontend image（开发期用 Vite dev server；P6 改为 nginx 静态托管）
FROM node:20-alpine

WORKDIR /app

COPY frontend/package.json ./
RUN npm install

COPY frontend ./

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

### `frontend/index.html`

```html
<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="color-scheme" content="light" />
    <title>AI4S Survey Workbench · 智能体思维链压缩综述</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

### `frontend/package.json`

```json
{
  "name": "ai4s-survey-workbench-frontend",
  "private": true,
  "version": "0.3.0-step3",
  "type": "module",
  "description": "WorkBuddy-style three-column workspace (static mock, no backend calls)",
  "scripts": {
    "dev": "vite",
    "build": "tsc --noEmit && vite build",
    "preview": "vite preview",
    "typecheck": "tsc --noEmit"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@types/node": "^20.14.10",
    "@types/react": "^18.3.3",
    "@types/react-dom": "^18.3.0",
    "@vitejs/plugin-react": "^4.3.1",
    "autoprefixer": "^10.4.19",
    "postcss": "^8.4.39",
    "tailwindcss": "^3.4.6",
    "typescript": "^5.5.3",
    "vite": "^5.4.8"
  }
}
```

### `frontend/pnpm-workspace.yaml`

```yaml
# pnpm 11 起，settings 从 package.json 的 "pnpm" 字段迁移到本文件。
# esbuild 需要执行安装脚本（否则 vite 会报找不到 esbuild 二进制）。
# 注意：v11 的键名是 allowBuilds，且必须是「包名 → true」的对象（旧版是 package.json 里的 onlyBuiltDependencies 数组）。
allowBuilds:
  esbuild: true

# 关掉「运行脚本前先校验依赖」，避免 CI 里 pnpm run dev 因安装脚本被跳过而中断。
verifyDepsBeforeRun: false
```

### `frontend/postcss.config.js`

```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
```

### `frontend/src/App.tsx`

```tsx
import { WorkspaceLayout } from "./layout/WorkspaceLayout";

/**
 * 应用入口（step 3）。
 *
 * 当前只有「工作台」一个视图，且全部数据来自 `src/data/mock.ts`，
 * 不发任何网络请求。P4 起在这里挂路由：/workspace、/runs/:id、/library。
 */
export default function App() {
  return <WorkspaceLayout />;
}
```

### `frontend/src/README.md`

```markdown
# 前端源码（step 3：三栏工作台静态布局）

React 18 + TypeScript + TailwindCSS + Vite。**当前全部数据来自 `data/mock.ts`，不发任何网络请求。**

## 目录

```text
src/
├── main.tsx                  # 挂载入口
├── App.tsx                   # 目前只有工作台一个视图
├── types.ts                  # 与后端契约对齐的类型（Agent/Paper/PlanStep/Artifact/TimelineEvent）
├── data/mock.ts              # 唯一 mock 数据源：9 篇种子文献、5 步计划、消息、产物、事件、Skills
├── components/
│   ├── Icon.tsx              # 内联 SVG 图标 + StatusIcon（状态→图标/颜色）
│   ├── Badge.tsx             # 分类/来源/状态标签，含深色 rail 变体
│   └── Resizer.tsx           # 三栏拖拽分隔条（Pointer Events + 键盘 ←/→）
├── layout/
│   ├── TopBar.tsx            # 顶栏：模型下拉 / 计划审批 / 分支恢复 / 布局复位
│   └── WorkspaceLayout.tsx   # CSS Grid 三栏 + 宽度状态 + localStorage 持久化
├── panels/
│   ├── LeftPanel.tsx         # 深色 rail：项目树 / 文献库表格（9 条）/ Skills
│   ├── CenterPanel.tsx       # 对话区（消息流 + 输入）+ Plan-First 计划卡片
│   └── RightPanel.tsx        # Artifact / Notebook / Timeline 三个 Tab
├── styles/index.css          # Tailwind 指令 + 组件类（panel/card/chip/btn/mono）
├── api/                      # 空：P4 接 REST/WS
├── stores/                   # 空：P4 接状态管理
└── views/                    # 空：P4 挂路由
```

## 布局与交互

- 三栏：`grid-template-columns: 左栏 | 8px | minmax(420px,1fr) | 8px | 右栏`，拖拽只改左右两栏 px，
  中间列始终吃掉剩余空间；窗口 < 900px 时整体横向滚动而不是压扁中栏。
- 宽度写入 `localStorage["ai4s.workspace.widths"]`，刷新保持；顶栏「布局复位」或双击分隔条回默认。
- 键盘可达：分隔条 `role="separator"` + `tabIndex`，←/→ 每次 16px。

## 与后端的对齐点（P4 替换）

| UI 位置 | 现在 | 之后 |
|---|---|---|
| 左栏文献库 | `data/mock.ts` 的 `PAPERS`（9 条，来自 `data/seed_papers.json`） | `POST /search` |
| 中栏计划卡片 | `PLAN_STEPS`（5 步 mock） | `POST /plan` |
| 中栏消息 | `MESSAGES` + 本地 setTimeout 回执 | WebSocket 事件流 |
| 右栏 Artifact/Timeline | `ARTIFACTS` / `TIMELINE` | 账本 `artifact.*` / `event.*` |

两篇 ACL/EMNLP 论文（CoT-Valve、TokenSkip）DOI 暂缺，UI 显示「DOI 待补」而不是假 DOI，避免被误抄进终稿。
```

### `frontend/src/api/.gitkeep`

（空占位文件）

### `frontend/src/components/Badge.tsx`

```tsx
import type { ReactNode } from "react";
import type { Category, SourceType } from "../types";

export type Tone = "blue" | "violet" | "emerald" | "amber" | "slate" | "rose";

const TONE_LIGHT: Record<Tone, string> = {
  blue: "bg-blue-50 text-blue-700 ring-blue-200",
  violet: "bg-violet-50 text-violet-700 ring-violet-200",
  emerald: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  amber: "bg-amber-50 text-amber-700 ring-amber-200",
  slate: "bg-slate-100 text-slate-600 ring-slate-200",
  rose: "bg-rose-50 text-rose-700 ring-rose-200",
};

const TONE_DARK = "bg-white/[0.07] text-slate-200 ring-white/10";

const DOT: Record<Tone, string> = {
  blue: "bg-blue-400",
  violet: "bg-violet-400",
  emerald: "bg-emerald-400",
  amber: "bg-amber-400",
  slate: "bg-slate-400",
  rose: "bg-rose-400",
};

export const CATEGORY_TONE: Record<Category, Tone> = {
  显式压缩: "blue",
  隐式压缩: "violet",
  智能体场景特化: "amber",
  评估基准: "emerald",
};

export const SOURCE_TONE: Record<SourceType, Tone> = {
  期刊会议: "blue",
  预印本: "violet",
  综述: "emerald",
  中文核心: "amber",
  标准: "slate",
  白皮书: "slate",
  专著: "rose",
};

interface BadgeProps {
  tone?: Tone;
  /** 深色左栏用 true：半透明底 + 彩色圆点，避免亮色块刺眼 */
  dark?: boolean;
  dot?: boolean;
  className?: string;
  children: ReactNode;
}

export function Badge({ tone = "slate", dark = false, dot = false, className = "", children }: BadgeProps) {
  return (
    <span className={`chip ${dark ? TONE_DARK : TONE_LIGHT[tone]} ${className}`}>
      {dot && <span className={`h-1.5 w-1.5 shrink-0 rounded-full ${DOT[tone]}`} />}
      {children}
    </span>
  );
}
```

### `frontend/src/components/Icon.tsx`

```tsx
import type { ReactNode } from "react";

/** 内联 SVG 图标集（无外部字体/图标包依赖，离线可用）。 */
export type IconName =
  | "check"
  | "spinner"
  | "circle"
  | "alert"
  | "shield"
  | "send"
  | "chevron"
  | "folder"
  | "file"
  | "workflow"
  | "book"
  | "sparkles"
  | "search"
  | "code"
  | "branch"
  | "play"
  | "layers"
  | "plus"
  | "clock";

const PATHS: Record<IconName, ReactNode> = {
  check: <path d="M20 6 9 17l-5-5" />,
  spinner: <path d="M21 12a9 9 0 1 1-6.2-8.56" />,
  circle: <circle cx="12" cy="12" r="8" />,
  alert: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 8v4" />
      <path d="M12 16h.01" />
    </>
  ),
  shield: <path d="M12 3.5 19 6v5.5c0 4.3-3 7.4-7 9-4-1.6-7-4.7-7-9V6l7-2.5Z" />,
  send: (
    <>
      <path d="M22 2 11 13" />
      <path d="M22 2l-7 20-4-9-9-4 20-7Z" />
    </>
  ),
  chevron: <path d="m6 9 6 6 6-6" />,
  folder: <path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z" />,
  file: (
    <>
      <path d="M14 3v5h5" />
      <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9l5 5v11a2 2 0 0 1-2 2Z" />
    </>
  ),
  workflow: (
    <>
      <rect x="3" y="4" width="6" height="5" rx="1.5" />
      <rect x="15" y="15" width="6" height="5" rx="1.5" />
      <path d="M6 9v4a2 2 0 0 0 2 2h7" />
    </>
  ),
  book: (
    <>
      <path d="M4 5a2 2 0 0 1 2-2h13v18H6a2 2 0 0 1-2-2V5Z" />
      <path d="M8 3v18" />
    </>
  ),
  sparkles: (
    <>
      <path d="M12 4l1.7 4.3L18 10l-4.3 1.7L12 16l-1.7-4.3L6 10l4.3-1.7L12 4Z" />
      <path d="M18.5 15.5l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8.8-2Z" />
    </>
  ),
  search: (
    <>
      <circle cx="11" cy="11" r="7" />
      <path d="m20 20-3.6-3.6" />
    </>
  ),
  code: <path d="m9 8-4 4 4 4M15 8l4 4-4 4" />,
  branch: (
    <>
      <circle cx="6.5" cy="6" r="2.5" />
      <circle cx="6.5" cy="18" r="2.5" />
      <circle cx="17.5" cy="8" r="2.5" />
      <path d="M6.5 8.5v7M17.5 10.5c0 3.5-5 3.5-8.5 5" />
    </>
  ),
  play: <path d="m8 5 11 7-11 7V5Z" />,
  layers: (
    <>
      <path d="m12 3 9 5-9 5-9-5 9-5Z" />
      <path d="m3 13 9 5 9-5" />
    </>
  ),
  plus: <path d="M12 5v14M5 12h14" />,
  clock: (
    <>
      <circle cx="12" cy="12" r="8.5" />
      <path d="M12 7.5V12l3 2" />
    </>
  ),
};

interface IconProps {
  name: IconName;
  className?: string;
}

export function Icon({ name, className = "h-4 w-4" }: IconProps) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.7}
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
      focusable="false"
    >
      {PATHS[name]}
    </svg>
  );
}

/** 状态图标：把 PlanStep/EventLevel 映射到「图标 + 颜色 + 文案」。 */
export function StatusIcon({ status, className = "h-4 w-4" }: { status: string; className?: string }) {
  switch (status) {
    case "done":
    case "success":
      return <Icon name="check" className={`${className} text-emerald-600`} />;
    case "running":
      return <Icon name="spinner" className={`${className} animate-spin text-blue-600`} />;
    case "failed":
    case "error":
      return <Icon name="alert" className={`${className} text-rose-600`} />;
    case "blocked":
    case "warn":
      return <Icon name="shield" className={`${className} text-amber-600`} />;
    default:
      return <Icon name="circle" className={`${className} text-slate-300`} />;
  }
}
```

### `frontend/src/components/Resizer.tsx`

```tsx
import { useRef, useState } from "react";

interface ResizerProps {
  /** 拖拽增量（px），正值 = 向右 */
  onResize: (deltaX: number) => void;
  /** 无障碍名称，如「调整左栏宽度」 */
  label: string;
  /** 双击复位 */
  onReset?: () => void;
}

/**
 * 三栏之间的拖拽分隔条。
 *
 * 用 Pointer Events + `setPointerCapture`：鼠标拖出 8px 热区也不会丢事件，
 * 触屏/触控板同样可用；键盘 ←/→ 每次微调 16px，便于无鼠标验收。
 */
export function Resizer({ onResize, label, onReset }: ResizerProps) {
  const lastX = useRef(0);
  const [active, setActive] = useState(false);

  return (
    <div
      role="separator"
      aria-orientation="vertical"
      aria-label={label}
      tabIndex={0}
      title={`${label}（拖拽调整，双击复位，←/→ 微调）`}
      onPointerDown={(event) => {
        event.currentTarget.setPointerCapture(event.pointerId);
        lastX.current = event.clientX;
        setActive(true);
      }}
      onPointerMove={(event) => {
        if (!active) return;
        const delta = event.clientX - lastX.current;
        if (delta === 0) return;
        lastX.current = event.clientX;
        onResize(delta);
      }}
      onPointerUp={(event) => {
        setActive(false);
        if (event.currentTarget.hasPointerCapture(event.pointerId)) {
          event.currentTarget.releasePointerCapture(event.pointerId);
        }
      }}
      onPointerCancel={() => setActive(false)}
      onDoubleClick={() => onReset?.()}
      onKeyDown={(event) => {
        if (event.key === "ArrowLeft") {
          event.preventDefault();
          onResize(-16);
        } else if (event.key === "ArrowRight") {
          event.preventDefault();
          onResize(16);
        }
      }}
      className={[
        "group relative flex w-2 shrink-0 cursor-col-resize touch-none select-none items-center justify-center",
        "focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500",
        active ? "bg-blue-100" : "bg-transparent hover:bg-slate-200/70",
      ].join(" ")}
    >
      <span
        className={[
          "h-10 w-px rounded-full transition-all",
          active ? "bg-blue-500" : "bg-slate-300 group-hover:bg-slate-400",
        ].join(" ")}
      />
    </div>
  );
}
```

### `frontend/src/data/mock.ts`

```typescript
/**
 * 静态 mock 数据（step 3）。
 *
 * 文献 9 条来自 `data/seed_papers.json`（从 PDF 抽取的真实元数据），
 * 未编造标题/作者/年份；两篇 ACL/EMNLP 论文的 DOI 暂缺，`doi` 留空由 UI 显示「DOI 待补」，
 * 不使用假 DOI，避免后续被误抄进综述参考文献表。
 *
 * TODO(step 4): 换成 `POST /search` 与 `GET /agents` 的真实响应；
 * TODO(step 5): 计划/Artifact/Timeline 换成账本事件流（WebSocket）。
 */

import type {
  Agent,
  Artifact,
  ChatMessage,
  Paper,
  PlanStep,
  Skill,
  TimelineEvent,
  TreeNode,
} from "../types";

export const PROJECT = {
  id: "proj-cot-compression",
  name: "智能体思维链压缩综述",
  branch: "plan/v1",
  runId: "run-20261205-01",
  owner: "本地工作区",
} as const;

export const MODELS = [
  { id: "deepseek-chat", label: "DeepSeek-Chat", note: "默认" },
  { id: "deepseek-reasoner", label: "DeepSeek-Reasoner", note: "长思考" },
  { id: "gpt-4o", label: "GPT-4o", note: "多模态" },
  { id: "qwen-max", label: "Qwen-Max", note: "中文" },
] as const;

export type ModelId = (typeof MODELS)[number]["id"];

/** 与后端 `GET /agents` 同构（step 2 实测返回） */
export const AGENTS: Agent[] = [
  {
    name: "planning_master",
    type: "master",
    status: "core",
    description: "将自然语言研究请求转化为带依赖关系的执行计划，并调度 5 个子智能体协同完成综述。",
  },
  {
    name: "literature_search",
    type: "sub",
    status: "core",
    description: "构造检索式，跨源检索并筛选文献，输出满足 200 篇与来源配额的候选集合。",
  },
  {
    name: "method_design",
    type: "sub",
    status: "core",
    description: "从筛选后的文献中归纳分类学、生成三级提纲与章节文献预算，并输出方法对比矩阵。",
  },
  {
    name: "data_analysis",
    type: "sub",
    status: "placeholder",
    description: "统计文献来源与年份分布、聚类主题、生成综述所需图表（占位，P5 实现）。",
  },
  {
    name: "survey_writing",
    type: "sub",
    status: "core",
    description: "按提纲分节撰写综述，逐段绑定引用证据，消费校验报告完成修订并导出终稿。",
  },
  {
    name: "citation_validation",
    type: "sub",
    status: "core",
    description: "校验每条引用的真实性与格式一致性，并判定论断是否被原文支持，输出可执行的修订报告。",
  },
];

export const AGENT_LABELS: Record<string, string> = {
  planning_master: "规划主智能体",
  literature_search: "文献检索智能体",
  method_design: "方法设计智能体",
  data_analysis: "数据分析智能体",
  survey_writing: "综述写作智能体",
  citation_validation: "引用校验智能体",
};

export const PAPERS: Paper[] = [
  {
    id: "P0001",
    refNo: 1,
    title: "Making Slow Thinking Faster: Compressing LLM Chain-of-Thought via Step Entropy",
    authors: ["Zeju Li", "Jianyuan Zhong", "Ziyang Zheng", "Xiangyu Wen", "Zhijian Xu", "Yingying Cheng", "Fan Zhang", "Qiang Xu"],
    year: 2026,
    doi: "10.48550/arXiv.2508.03346",
    sourceType: "期刊会议",
    venue: "ICLR 2026",
    category: "显式压缩",
    abstract: "LLMs using CoT prompting excel at complex reasoning but generate verbose thought processes with considerable redundancy.",
  },
  {
    id: "P0002",
    refNo: 2,
    title: "CoT-Valve: Length-Compressible Chain-of-Thought Tuning",
    authors: ["Xinyin Ma", "Guangnian Wan", "Runpeng Yu", "Gongfan Fang", "Xinchao Wang"],
    year: 2025,
    doi: "",
    sourceType: "期刊会议",
    venue: "ACL 2025",
    category: "显式压缩",
    abstract: "Reasoning paths compress easily on easy tasks but struggle on hard ones; we explore length-controllable tuning.",
  },
  {
    id: "P0003",
    refNo: 3,
    title: "L1: Controlling How Long A Reasoning Model Thinks With Reinforcement Learning",
    authors: ["Pranjal Aggarwal", "Sean Welleck"],
    year: 2025,
    doi: "10.48550/arXiv.2503.04697",
    sourceType: "期刊会议",
    venue: "COLM 2025",
    category: "显式压缩",
    abstract: "Reasoning LMs improve at test time by thinking longer, but the length is not controllable; we make it a learned budget.",
  },
  {
    id: "P0004",
    refNo: 4,
    title: "SmartThinker: Progressive Chain-of-Thought Length Calibration for Efficient Large Language Model Reasoning",
    authors: ["Chenzhi Hu", "Qinzhe Hu", "Yuhang Xu", "Junyi Chen", "Ruijie Wang", "Shengzhong Liu", "Jianxin Li", "Fan Wu", "Guihai Chen"],
    year: 2026,
    doi: "10.48550/arXiv.2603.08000",
    sourceType: "预印本",
    venue: "arXiv",
    category: "显式压缩",
    abstract: "Progressive length calibration via GRPO to curb redundancy and overthinking in large reasoning models.",
  },
  {
    id: "P0005",
    refNo: 5,
    title: "Think Less, Locally: Local Preference Learning for Reasoning Compression",
    authors: ["Muyao Yuan", "Liyan Xu", "Weizhan Zhang", "Muyan Jiao", "Jiangnan Li", "Jinchao Zhang", "Jie Zhou"],
    year: 2026,
    doi: "10.48550/arXiv.2611.04814",
    sourceType: "预印本",
    venue: "arXiv",
    category: "显式压缩",
    abstract: "Local preference learning compresses reasoning trajectories that keep deliberating after sufficient information.",
  },
  {
    id: "P0006",
    refNo: 6,
    title: "ThinkPrune: Pruning Long Chain-of-Thought of LLMs via Reinforcement Learning",
    authors: ["Bairu Hou", "Yang Zhang", "Jiabao Ji", "Yujian Liu", "Kaizhi Qian", "Jacob Andreas", "Shiyu Chang"],
    year: 2025,
    doi: "10.48550/arXiv.2504.01296",
    sourceType: "预印本",
    venue: "arXiv (under review)",
    category: "显式压缩",
    abstract: "A simple RL recipe for pruning thinking length instead of forcing early exit.",
  },
  {
    id: "P0007",
    refNo: 7,
    title: "TokenSkip: Controllable Chain-of-Thought Compression in LLMs",
    authors: ["Heming Xia", "Chak Tou Leong", "Wenjie Wang", "Yongqi Li", "Wenjie Li"],
    year: 2025,
    doi: "",
    sourceType: "期刊会议",
    venue: "EMNLP 2025",
    category: "显式压缩",
    abstract: "Token-level skipping with a controllable compression ratio, backed by importance heuristics.",
  },
  {
    id: "P0008",
    refNo: 8,
    title: "When More Is Less: Understanding Chain-of-Thought Length in LLMs",
    authors: ["Yuyang Wu", "Yifei Wang", "Ziyu Ye", "Tianqi Du", "Stefanie Jegelka", "Yisen Wang"],
    year: 2026,
    doi: "",
    sourceType: "期刊会议",
    venue: "ICLR 2026",
    category: "评估基准",
    abstract: "Longer is not always better: length and accuracy show a task-dependent turning point.",
  },
  {
    id: "P0009",
    refNo: 9,
    title: "When to Forget: Risk-Controlled Context Adaptation for Long-Horizon Agents",
    authors: ["Chenle Chen", "Yangbo Wei", "Zhijie Zheng", "Zhenyu Su", "Qifan Wang", "Junhong Qian", "Chao Yao", "Chen Wu", "Lei He"],
    year: 2026,
    doi: "10.48550/arXiv.2610.22897",
    sourceType: "预印本",
    venue: "arXiv",
    category: "智能体场景特化",
    abstract: "Deciding when to retain, compress or remove history blocks under risk control for long-horizon agents.",
  },
];

export const PLAN_STEPS: PlanStep[] = [
  {
    stepId: "step-1",
    agentName: "literature_search",
    title: "文献检索",
    description: "围绕「智能体思维链压缩」构造布尔检索式，跨源检索并筛选，目标 ≥200 篇且来源配额达标。",
    status: "done",
    dependsOn: [],
    durationMs: 42_000,
    artifactKind: "search.records",
  },
  {
    stepId: "step-2",
    agentName: "data_analysis",
    title: "分类归档",
    description: "按来源类型与分类学（显式压缩/隐式压缩/智能体场景特化/评估基准）归档，输出分类统计。",
    status: "done",
    dependsOn: ["step-1"],
    durationMs: 11_000,
    artifactKind: "stats.tables",
  },
  {
    stepId: "step-3",
    agentName: "method_design",
    title: "提纲设计",
    description: "生成三级提纲与每节文献预算，输出方法对比矩阵与论证结构草案。",
    status: "running",
    dependsOn: ["step-2"],
    artifactKind: "outline",
  },
  {
    stepId: "step-4",
    agentName: "survey_writing",
    title: "分节写作",
    description: "按提纲逐节撰写正文，每段绑定 [n] 引用，正文 ≥5 页。",
    status: "pending",
    dependsOn: ["step-3"],
    artifactKind: "survey.draft",
  },
  {
    stepId: "step-5",
    agentName: "citation_validation",
    title: "引用校验",
    description: "校验 [ID] 是否存在、DOI 是否重复、IEEE 格式是否统一，产出修订报告。",
    status: "pending",
    dependsOn: ["step-4"],
    artifactKind: "validation.report",
  },
];

export const MESSAGES: ChatMessage[] = [
  {
    id: "m1",
    role: "user",
    content: "帮我写一篇「智能体思维链压缩」方向的综述，不少于 5 页、200 篇参考文献。先出计划和提纲，我看过再继续。",
    at: "20:02",
  },
  {
    id: "m2",
    role: "agent",
    agentName: "planning_master",
    content:
      "已生成 5 步计划（v1），等待审批。种子文献 9 篇已入库：显式压缩 7 / 评估基准 1 / 智能体场景特化 1，隐式压缩 0 篇 —— 这类需要用隐空间推理（如 Coconut 路线）定向补检，否则分类学有一类是空的。",
    at: "20:02",
  },
  {
    id: "m3",
    role: "system",
    content: "计划 v1 已提交审批 · 审批人：本地工作区",
    at: "20:03",
  },
  {
    id: "m4",
    role: "agent",
    agentName: "literature_search",
    content:
      "种子集去重后 9 条，命中 7 条与「压缩」相关的记录；已写入 search.records（v1）。ACL/EMNLP 两篇暂无 DOI，已标记待补。",
    at: "20:05",
  },
  {
    id: "m5",
    role: "agent",
    agentName: "method_design",
    content:
      "正在生成三级提纲：摘要 / 1 引言 / 2 理论基础 / 3 相关工作 / 4 关键技术 / 5 挑战与趋势 / 6 结论。第 3 节拟按「压缩对象」再分四小节，文献预算 62 篇。",
    at: "20:11",
  },
];

export const ARTIFACTS: Artifact[] = [
  {
    id: "a1",
    kind: "outline",
    title: "综述提纲 outline.md",
    version: 3,
    agentName: "method_design",
    updatedAt: "20:11",
    size: "3.2 KB",
    status: "review",
  },
  {
    id: "a2",
    kind: "search.records",
    title: "候选文献 search.records.json",
    version: 1,
    agentName: "literature_search",
    updatedAt: "20:05",
    size: "18.4 KB",
    status: "draft",
  },
  {
    id: "a3",
    kind: "stats.tables",
    title: "来源分布 stats.tables.md",
    version: 1,
    agentName: "data_analysis",
    updatedAt: "20:06",
    size: "1.1 KB",
    status: "draft",
  },
  {
    id: "a4",
    kind: "refs.bib",
    title: "参考文献 refs.bib",
    version: 1,
    agentName: "literature_search",
    updatedAt: "20:05",
    size: "6.7 KB",
    status: "draft",
  },
];

export const TIMELINE: TimelineEvent[] = [
  {
    id: "t1",
    at: "20:02:11",
    actor: "planning_master",
    eventType: "plan.created",
    summary: "生成 5 步计划 v1（DAG 校验通过）",
    level: "success",
  },
  {
    id: "t2",
    at: "20:02:12",
    actor: "human",
    eventType: "human.approved",
    summary: "计划 v1 审批通过（本地工作区）",
    level: "info",
  },
  {
    id: "t3",
    at: "20:02:13",
    actor: "planning_master",
    eventType: "plan.step.scheduled",
    summary: "step-1 → literature_search 派发",
    level: "info",
  },
  {
    id: "t4",
    at: "20:05:02",
    actor: "literature_search",
    eventType: "tool.called",
    summary: "academic_search(seed_dois=9, keywords=压缩) → 7 命中",
    level: "info",
  },
  {
    id: "t5",
    at: "20:05:03",
    actor: "literature_search",
    eventType: "artifact.created",
    summary: "search.records v1（9 条，2 条 DOI 待补）",
    level: "warn",
  },
  {
    id: "t6",
    at: "20:06:20",
    actor: "data_analysis",
    eventType: "stats.computed",
    summary: "来源分布：期刊会议 5 / 预印本 4；隐式压缩 0 篇",
    level: "warn",
  },
  {
    id: "t7",
    at: "20:11:40",
    actor: "method_design",
    eventType: "outline.proposed",
    summary: "提纲 v3 生成，第 3 节文献预算 62 篇",
    level: "success",
  },
  {
    id: "t8",
    at: "20:12:02",
    actor: "system",
    eventType: "agent.finished",
    summary: "step-2 完成，step-3 运行中（3/5）",
    level: "info",
  },
];

export const SKILLS: Skill[] = [
  {
    id: "s1",
    name: "academic-search",
    provider: "MCP · OpenAlex/S2/Crossref/arXiv",
    description: "多源检索、去重、引文滚雪球",
    toolCount: 3,
    enabled: true,
  },
  {
    id: "s2",
    name: "pdf-parse",
    provider: "MCP · PyMuPDF",
    description: "章节树、参考文献抽取、引文定位",
    toolCount: 3,
    enabled: true,
  },
  {
    id: "s3",
    name: "reference-manager",
    provider: "MCP · SQLite",
    description: "citekey、BibTeX/RIS、配额核算",
    toolCount: 2,
    enabled: true,
  },
  {
    id: "s4",
    name: "data-visualization",
    provider: "MCP · 未注册",
    description: "文献计量图表（P5 实现）",
    toolCount: 0,
    enabled: false,
  },
];

export const TREE: TreeNode[] = [
  {
    id: "n0",
    label: "智能体思维链压缩综述",
    kind: "project",
    meta: "9 篇 · 1 运行中",
    children: [
      {
        id: "n1",
        label: "工作流",
        kind: "folder",
        children: [
          { id: "n1-1", label: "plan-first v1", kind: "workflow", meta: "3/5" },
          { id: "n1-2", label: "plan-first v0", kind: "workflow", meta: "已归档" },
        ],
      },
      {
        id: "n2",
        label: "文献库",
        kind: "library",
        meta: "9",
        children: [
          { id: "n2-1", label: "种子文献（9）", kind: "file", meta: "PDF" },
          { id: "n2-2", label: "待补 DOI（2）", kind: "file", meta: "TODO" },
        ],
      },
      {
        id: "n3",
        label: "产物",
        kind: "folder",
        children: [
          { id: "n3-1", label: "outline.md", kind: "file", meta: "v3" },
          { id: "n3-2", label: "search.records.json", kind: "file", meta: "v1" },
          { id: "n3-3", label: "refs.bib", kind: "file", meta: "v1" },
        ],
      },
      {
        id: "n4",
        label: "Notebook",
        kind: "file",
        meta: "2 cells",
      },
    ],
  },
];
```

### `frontend/src/layout/TopBar.tsx`

```tsx
import { Icon } from "../components/Icon";
import { MODELS, PROJECT, type ModelId } from "../data/mock";

interface TopBarProps {
  model: ModelId;
  onModelChange: (model: ModelId) => void;
  approvalPending: boolean;
  onApprove: () => void;
  onRestoreBranch: () => void;
  onResetLayout: () => void;
}

/** 顶部栏：项目标识 + 模型选择 + 计划审批 + 分支恢复。全部为本地交互，不请求后端。 */
export function TopBar({ model, onModelChange, approvalPending, onApprove, onRestoreBranch, onResetLayout }: TopBarProps) {
  return (
    <header className="flex h-14 shrink-0 items-center gap-3 border-b border-slate-800 bg-rail-900 px-4 text-slate-100">
      <div className="flex items-center gap-2.5">
        <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 shadow-lg shadow-blue-900/40">
          <Icon name="sparkles" className="h-4 w-4 text-white" />
        </span>
        <div className="leading-tight">
          <div className="text-[13px] font-semibold tracking-tight">AI4S Workbench</div>
          <div className="mono text-[10px] text-slate-500">survey · plan-first</div>
        </div>
      </div>

      <span className="mx-1 h-6 w-px bg-slate-800" />

      <div className="flex min-w-0 items-center gap-2">
        <span className="truncate text-[13px] font-medium text-slate-200">{PROJECT.name}</span>
        <span className="chip bg-slate-800/80 text-slate-300 ring-slate-700">
          <Icon name="branch" className="h-3 w-3" />
          {PROJECT.branch}
        </span>
      </div>

      <div className="ml-auto flex items-center gap-2">
        <button
          type="button"
          onClick={onResetLayout}
          className="mono hidden items-center gap-1 rounded-md px-2 py-1 text-[10px] text-slate-400 hover:bg-slate-800 hover:text-slate-200 md:inline-flex"
          title="恢复三栏默认宽度"
        >
          <Icon name="layers" className="h-3 w-3" />
          布局复位
        </button>

        <span className="mono flex items-center gap-1.5 rounded-md border border-slate-700 bg-slate-800/60 px-2 py-1 text-[10px] text-slate-400">
          <span className="h-1.5 w-1.5 rounded-full bg-amber-400" />
          mock 数据
        </span>

        <label className="relative flex items-center">
          <span className="sr-only">选择模型</span>
          <select
            value={model}
            onChange={(event) => onModelChange(event.target.value as ModelId)}
            className="appearance-none rounded-lg border border-slate-700 bg-slate-800 py-1.5 pl-2.5 pr-7 text-xs text-slate-200 hover:border-slate-600 focus:border-blue-500 focus:outline-none"
          >
            {MODELS.map((item) => (
              <option key={item.id} value={item.id}>
                {item.label} · {item.note}
              </option>
            ))}
          </select>
          <Icon name="chevron" className="pointer-events-none absolute right-2 h-3 w-3 text-slate-400" />
        </label>

        <button
          type="button"
          onClick={onApprove}
          disabled={!approvalPending}
          className={[
            "btn",
            approvalPending
              ? "bg-blue-600 text-white hover:bg-blue-500"
              : "cursor-default border border-slate-700 bg-slate-800 text-slate-400",
          ].join(" ")}
          title="审批当前执行计划（Plan-First 闸门）"
        >
          <Icon name={approvalPending ? "check" : "shield"} className="h-3.5 w-3.5" />
          {approvalPending ? "计划审批" : "已审批"}
          {approvalPending && (
            <span className="ml-0.5 rounded-full bg-amber-400 px-1.5 text-[10px] font-bold text-slate-900">1</span>
          )}
        </button>

        <button type="button" onClick={onRestoreBranch} className="btn btn-dark" title="从历史分支恢复工作区（mock）">
          <Icon name="branch" className="h-3.5 w-3.5" />
          分支恢复
        </button>
      </div>
    </header>
  );
}
```

### `frontend/src/layout/WorkspaceLayout.tsx`

```tsx
import { useCallback, useEffect, useState } from "react";
import { Resizer } from "../components/Resizer";
import { CenterPanel } from "../panels/CenterPanel";
import { LeftPanel } from "../panels/LeftPanel";
import { RightPanel } from "../panels/RightPanel";
import type { ModelId } from "../data/mock";
import { TopBar } from "./TopBar";

const DEFAULT_LEFT = 300;
const DEFAULT_RIGHT = 404;
const LEFT_RANGE = [248, 460] as const;
const RIGHT_RANGE = [320, 560] as const;
const MIN_CENTER = 420;
const STORAGE_KEY = "ai4s.workspace.widths";

const clamp = (value: number, min: number, max: number) => Math.min(Math.max(value, min), max);

function readWidths(): { left: number; right: number } {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as { left?: number; right?: number };
      return {
        left: clamp(Number(parsed.left) || DEFAULT_LEFT, LEFT_RANGE[0], LEFT_RANGE[1]),
        right: clamp(Number(parsed.right) || DEFAULT_RIGHT, RIGHT_RANGE[0], RIGHT_RANGE[1]),
      };
    }
  } catch {
    /* localStorage 不可用（隐私模式）时静默降级为默认宽度 */
  }
  return { left: DEFAULT_LEFT, right: DEFAULT_RIGHT };
}

/**
 * 三栏工作台骨架。
 *
 * 宽度用 CSS Grid 内联列宽控制：`左栏 固定 | 手柄 8px | 中栏 1fr | 手柄 8px | 右栏 固定`。
 * 拖拽只改左右两栏的 px 值，中栏始终吃掉剩余空间，因此窗口缩放时不会挤压内容。
 * 宽度写入 localStorage，刷新后保持；顶部「布局复位」或双击手柄回默认。
 */
export function WorkspaceLayout() {
  const [{ left, right }, setWidths] = useState(readWidths);
  const [model, setModel] = useState<ModelId>("deepseek-chat");
  const [approvalPending, setApprovalPending] = useState(true);

  useEffect(() => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify({ left, right }));
    } catch {
      /* 忽略配额/隐私模式错误 */
    }
  }, [left, right]);

  useEffect(() => {
    const onWindowResize = () => {
      const total = window.innerWidth;
      setWidths((prev) => ({
        left: clamp(prev.left, LEFT_RANGE[0], Math.min(LEFT_RANGE[1], total - MIN_CENTER - RIGHT_RANGE[0])),
        right: clamp(prev.right, RIGHT_RANGE[0], Math.min(RIGHT_RANGE[1], total - MIN_CENTER - LEFT_RANGE[0])),
      }));
    };
    window.addEventListener("resize", onWindowResize);
    return () => window.removeEventListener("resize", onWindowResize);
  }, []);

  const resizeLeft = useCallback((delta: number) => {
    setWidths((prev) => ({ ...prev, left: clamp(prev.left + delta, LEFT_RANGE[0], LEFT_RANGE[1]) }));
  }, []);

  const resizeRight = useCallback((delta: number) => {
    setWidths((prev) => ({ ...prev, right: clamp(prev.right - delta, RIGHT_RANGE[0], RIGHT_RANGE[1]) }));
  }, []);

  const resetLayout = useCallback(() => setWidths({ left: DEFAULT_LEFT, right: DEFAULT_RIGHT }), []);

  // step 3 的全部交互都是本地状态：审批按钮只切换显示，不调用 /plan 或账本接口。
  const handleApprove = useCallback(() => setApprovalPending(false), []);
  const handleRestoreBranch = useCallback(() => {
    window.alert("分支恢复（mock）：P4 接入后将从账本重放 plan/v1 的 8 条事件，重建成当前工作区状态。");
  }, []);

  return (
    <div className="flex h-full flex-col bg-slate-100">
      <TopBar
        model={model}
        onModelChange={setModel}
        approvalPending={approvalPending}
        onApprove={handleApprove}
        onRestoreBranch={handleRestoreBranch}
        onResetLayout={resetLayout}
      />

      <div className="min-h-0 flex-1 overflow-x-auto">
        <div
          className="grid h-full min-w-[900px]"
          style={{ gridTemplateColumns: `${left}px 8px minmax(${MIN_CENTER}px, 1fr) 8px ${right}px` }}
        >
          <LeftPanel />
          <Resizer label="调整左栏宽度" onResize={resizeLeft} onReset={resetLayout} />
          <CenterPanel model={model} />
          <Resizer label="调整右栏宽度" onResize={resizeRight} onReset={resetLayout} />
          <RightPanel />
        </div>
      </div>
    </div>
  );
}
```

### `frontend/src/main.tsx`

```tsx
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "./styles/index.css";

const container = document.getElementById("root");
if (!container) {
  throw new Error("#root 未找到，检查 index.html");
}

createRoot(container).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
```

### `frontend/src/panels/CenterPanel.tsx`

```tsx
import { useMemo, useRef, useState } from "react";
import { Badge } from "../components/Badge";
import { Icon, StatusIcon } from "../components/Icon";
import { AGENT_LABELS, MESSAGES, MODELS, PLAN_STEPS, PROJECT, type ModelId } from "../data/mock";
import type { ChatMessage, PlanStep, StepStatus } from "../types";

const AGENT_TONE: Record<string, string> = {
  planning_master: "bg-indigo-500",
  literature_search: "bg-blue-500",
  method_design: "bg-emerald-500",
  data_analysis: "bg-slate-400",
  survey_writing: "bg-amber-500",
  citation_validation: "bg-rose-500",
};

const STATUS_TEXT: Record<StepStatus, string> = {
  done: "完成",
  running: "执行中",
  pending: "等待",
  failed: "失败",
  blocked: "阻塞",
};

const STATUS_TONE: Record<StepStatus, string> = {
  done: "text-emerald-600",
  running: "text-blue-600",
  pending: "text-slate-400",
  failed: "text-rose-600",
  blocked: "text-amber-600",
};

const QUICK_PROMPTS = ["补检隐式压缩文献", "把提纲第 3 节拆细", "先出一版 500 字摘要"];

function formatDuration(ms?: number): string {
  if (!ms) return "";
  if (ms < 1000) return `${ms}ms`;
  if (ms < 60_000) return `${(ms / 1000).toFixed(1)}s`;
  const minutes = Math.floor(ms / 60_000);
  const seconds = Math.round((ms % 60_000) / 1000);
  return `${minutes}m${seconds.toString().padStart(2, "0")}s`;
}

function MessageBubble({ message }: { message: ChatMessage }) {
  if (message.role === "system") {
    return (
      <div className="flex justify-center">
        <span className="mono flex items-center gap-1.5 rounded-full bg-slate-100 px-2.5 py-1 text-[10px] text-slate-500">
          <Icon name="shield" className="h-3 w-3 text-slate-400" />
          {message.content}
        </span>
      </div>
    );
  }

  if (message.role === "user") {
    return (
      <div className="flex justify-end">
        <div className="max-w-[85%] animate-fade-up rounded-2xl rounded-br-sm bg-blue-600 px-3.5 py-2 text-[12.5px] leading-relaxed text-white shadow-sm">
          {message.content}
          <div className="mono mt-1 text-right text-[10px] text-blue-200">{message.at}</div>
        </div>
      </div>
    );
  }

  const agent = message.agentName ?? "planning_master";
  return (
    <div className="flex gap-2 animate-fade-up">
      <span
        className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold text-white ${
          AGENT_TONE[agent] ?? "bg-slate-400"
        }`}
        title={agent}
      >
        {(AGENT_LABELS[agent] ?? agent).slice(0, 1)}
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-baseline gap-2">
          <span className="text-[12px] font-semibold text-slate-800">{AGENT_LABELS[agent] ?? agent}</span>
          <span className="mono text-[10px] text-slate-400">{agent}</span>
          <span className="mono ml-auto text-[10px] text-slate-400">{message.at}</span>
        </div>
        <div className="mt-1 whitespace-pre-wrap rounded-2xl rounded-tl-sm border border-slate-200 bg-white px-3.5 py-2 text-[12.5px] leading-relaxed text-slate-700 shadow-card">
          {message.content}
        </div>
      </div>
    </div>
  );
}

function PlanCard({ step, index }: { step: PlanStep; index: number }) {
  const isActive = step.status === "running";

  return (
    <div
      className={`card flex gap-2.5 p-2.5 ${isActive ? "border-blue-300 ring-1 ring-blue-100" : ""} ${
        step.status === "pending" ? "opacity-80" : ""
      }`}
    >
      <div className="mono w-5 shrink-0 pt-0.5 text-[11px] font-semibold text-slate-400">
        {String(index + 1).padStart(2, "0")}
      </div>

      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-1.5">
          <StatusIcon status={step.status} className="h-3.5 w-3.5 shrink-0" />
          <span className="text-[12.5px] font-semibold text-slate-800">{step.title}</span>
          <span className="mono truncate text-[10px] text-slate-400">{step.agentName}</span>
          <span className={`mono ml-auto shrink-0 text-[10px] font-medium ${STATUS_TONE[step.status]}`}>
            {STATUS_TEXT[step.status]}
            {step.durationMs ? ` · ${formatDuration(step.durationMs)}` : ""}
          </span>
        </div>

        <p className="mt-1 text-[11.5px] leading-relaxed text-slate-600">{step.description}</p>

        <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
          <span className="chip bg-slate-50 text-slate-600 ring-slate-200">
            <Icon name="layers" className="h-2.5 w-2.5" />
            {step.artifactKind}
          </span>
          {step.dependsOn.length > 0 ? (
            <span className="mono text-[10px] text-slate-400">依赖 {step.dependsOn.join(", ")}</span>
          ) : (
            <span className="mono text-[10px] text-slate-400">无依赖</span>
          )}
          <span className="mono ml-auto text-[10px] text-slate-400">{step.stepId}</span>
        </div>
      </div>
    </div>
  );
}

interface CenterPanelProps {
  model: ModelId;
}

/** 中栏：上方对话区（消息流 + 输入框），下方 Plan-First 执行计划卡片列表。 */
export function CenterPanel({ model }: CenterPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>(MESSAGES);
  const [draft, setDraft] = useState("");
  const listRef = useRef<HTMLDivElement>(null);

  const progress = useMemo(() => {
    const done = PLAN_STEPS.filter((step) => step.status === "done").length;
    return { done, total: PLAN_STEPS.length, percent: Math.round((done / PLAN_STEPS.length) * 100) };
  }, []);

  const modelLabel = MODELS.find((item) => item.id === model)?.label ?? model;

  const send = (text: string) => {
    const content = text.trim();
    if (!content) return;
    const at = new Date().toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });
    const userMessage: ChatMessage = { id: `m-${Date.now()}`, role: "user", content, at };
    setMessages((prev) => [...prev, userMessage]);
    setDraft("");

    // 本地 mock 回执：不请求后端，仅演示消息流形态。
    window.setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        {
          id: `m-${Date.now()}-ack`,
          role: "agent",
          agentName: "planning_master",
          content:
            "已收到（mock 回执）。这一步只验证 UI 与消息流；P4 接入 WebSocket 后，这里会显示真实的 agent.started / artifact.created 事件。",
          at: new Date().toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" }),
        },
      ]);
      listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
    }, 600);
  };

  return (
    <main className="panel bg-panel-center">
      <div className="panel-head border-slate-200">
        <div className="flex min-w-0 items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-md bg-blue-50 text-blue-600">
            <Icon name="workflow" className="h-3.5 w-3.5" />
          </span>
          <div className="min-w-0">
            <div className="flex items-center gap-1.5">
              <span className="truncate text-[12.5px] font-semibold text-slate-800">{PROJECT.name}</span>
              <Badge tone="amber" dot>
                运行中
              </Badge>
            </div>
            <div className="mono truncate text-[10px] text-slate-400">
              {PROJECT.runId} · plan-first v1 · 9 篇种子
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <div className="hidden items-center gap-1.5 sm:flex">
            <div className="h-1.5 w-20 overflow-hidden rounded-full bg-slate-100">
              <div className="h-full rounded-full bg-blue-500 transition-all" style={{ width: `${progress.percent}%` }} />
            </div>
            <span className="mono text-[10px] text-slate-500">
              {progress.done}/{progress.total}
            </span>
          </div>
        </div>
      </div>

      {/* 消息流 */}
      <div ref={listRef} className="min-h-0 flex-1 space-y-3 overflow-y-auto px-4 py-4">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}
      </div>

      {/* 输入区 */}
      <div className="shrink-0 border-t border-slate-200 bg-white px-3 py-2.5">
        <div className="mb-1.5 flex flex-wrap gap-1.5">
          {QUICK_PROMPTS.map((prompt) => (
            <button
              key={prompt}
              type="button"
              onClick={() => setDraft(prompt)}
              className="chip bg-slate-50 text-slate-500 ring-slate-200 hover:bg-slate-100 hover:text-slate-700"
            >
              <Icon name="plus" className="h-2.5 w-2.5" />
              {prompt}
            </button>
          ))}
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-1.5 shadow-card focus-within:border-blue-400 focus-within:ring-2 focus-within:ring-blue-100">
          <textarea
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                send(draft);
              }
            }}
            rows={2}
            placeholder="描述你的需求，例如「补检隐式压缩方向的文献，再重排第 3 节」…"
            className="w-full resize-none bg-transparent px-2 py-1 text-[12.5px] leading-relaxed text-slate-800 placeholder:text-slate-400 focus:outline-none"
          />
          <div className="flex items-center justify-between px-1 pb-0.5">
            <div className="mono flex items-center gap-2 text-[10px] text-slate-400">
              <span className="flex items-center gap-1">
                <Icon name="sparkles" className="h-3 w-3" />
                {modelLabel}
              </span>
              <span className="hidden sm:inline">Enter 发送 / Shift+Enter 换行</span>
            </div>
            <button
              type="button"
              onClick={() => send(draft)}
              disabled={!draft.trim()}
              className="btn btn-primary !px-3 !py-1"
            >
              <Icon name="send" className="h-3.5 w-3.5" />
              发送
            </button>
          </div>
        </div>
      </div>

      {/* 执行计划：Plan-First 的可见载体，位于对话区下方，先于正文生成 */}
      <section className="shrink-0 border-t border-slate-200 bg-slate-50/70">
        <div className="flex items-center justify-between px-3 pb-1 pt-2">
          <div className="flex items-center gap-1.5">
            <Icon name="layers" className="h-3.5 w-3.5 text-slate-500" />
            <span className="section-label text-slate-500">Plan-First 执行计划</span>
            <span className="mono text-[10px] text-slate-400">{progress.total} 步 · 1 步待审批</span>
          </div>
          <span className="mono text-[10px] text-slate-400">按拓扑序派发</span>
        </div>
        <div className="max-h-[34vh] space-y-2 overflow-y-auto px-3 pb-3">
          {PLAN_STEPS.map((step, index) => (
            <PlanCard key={step.stepId} step={step} index={index} />
          ))}
        </div>
      </section>
    </main>
  );
}
```

### `frontend/src/panels/LeftPanel.tsx`

```tsx
import { useState, type ReactNode } from "react";
import { Badge, CATEGORY_TONE } from "../components/Badge";
import { Icon, type IconName } from "../components/Icon";
import { PAPERS, PROJECT, SKILLS, TREE } from "../data/mock";
import type { TreeNode } from "../types";

const KIND_ICON: Record<TreeNode["kind"], IconName> = {
  project: "book",
  workflow: "workflow",
  folder: "folder",
  file: "file",
  library: "layers",
};

function TreeRow({ node, depth }: { node: TreeNode; depth: number }) {
  const [open, setOpen] = useState(depth === 0);
  const hasChildren = Boolean(node.children?.length);

  return (
    <li>
      <div
        className="group flex items-center gap-1.5 rounded-md py-[3px] pr-1 hover:bg-white/[0.06]"
        style={{ paddingLeft: depth * 10 + 2 }}
      >
        <button
          type="button"
          onClick={() => hasChildren && setOpen((value) => !value)}
          className={`flex h-4 w-4 shrink-0 items-center justify-center ${
            hasChildren ? "text-slate-500 hover:text-slate-200" : "cursor-default text-transparent"
          }`}
          aria-label={hasChildren ? (open ? "折叠" : "展开") : ""}
        >
          <Icon name="chevron" className={`h-3 w-3 transition-transform ${open ? "" : "-rotate-90"}`} />
        </button>

        <Icon
          name={KIND_ICON[node.kind]}
          className={`h-3.5 w-3.5 shrink-0 ${
            node.kind === "project" ? "text-blue-400" : node.kind === "library" ? "text-emerald-400" : "text-slate-500"
          }`}
        />

        <span
          className={`min-w-0 flex-1 truncate text-[12px] ${
            node.kind === "project" ? "font-medium text-slate-100" : "text-slate-300"
          }`}
          title={node.label}
        >
          {node.label}
        </span>

        {node.meta && <span className="mono shrink-0 text-[10px] text-slate-500">{node.meta}</span>}
      </div>

      {hasChildren && open && (
        <ul>
          {node.children?.map((child) => (
            <TreeRow key={child.id} node={child} depth={depth + 1} />
          ))}
        </ul>
      )}
    </li>
  );
}

function RailSection({
  title,
  icon,
  count,
  defaultOpen = true,
  children,
}: {
  title: string;
  icon: IconName;
  count?: string;
  defaultOpen?: boolean;
  children: ReactNode;
}) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <section className="rail-section">
      <button type="button" onClick={() => setOpen((value) => !value)} className="rail-title">
        <span className="flex items-center gap-1.5">
          <Icon name={icon} className="h-3.5 w-3.5" />
          {title}
          {count && <span className="mono font-normal normal-case text-slate-500">{count}</span>}
        </span>
        <Icon name="chevron" className={`h-3 w-3 transition-transform ${open ? "" : "-rotate-90"}`} />
      </button>
      {open && <div className="mt-2">{children}</div>}
    </section>
  );
}

/** 左栏：项目树 + 文献库（9 条种子）+ Skills 入口。深色 rail，与中/右栏形成层次。 */
export function LeftPanel() {
  return (
    <aside className="panel border-r border-slate-800 bg-panel-left text-slate-200">
      <div className="panel-head shrink-0 border-slate-800">
        <div className="flex items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-md bg-slate-800 text-[11px] font-bold text-blue-400">
            P
          </span>
          <div className="leading-tight">
            <div className="text-[12px] font-semibold text-slate-100">工作区</div>
            <div className="mono text-[10px] text-slate-500">{PROJECT.owner}</div>
          </div>
        </div>
        <button
          type="button"
          className="rounded-md p-1 text-slate-500 hover:bg-slate-800 hover:text-slate-200"
          title="新建项目（mock）"
        >
          <Icon name="plus" className="h-3.5 w-3.5" />
        </button>
      </div>

      <div className="dark-scroll min-h-0 flex-1 overflow-y-auto">
        <RailSection title="项目" icon="book" count="1">
          <ul className="-ml-1">
            {TREE.map((node) => (
              <TreeRow key={node.id} node={node} depth={0} />
            ))}
          </ul>
        </RailSection>

        <RailSection title="文献库" icon="search" count={`${PAPERS.length} 篇`}>
          <table className="w-full table-fixed border-collapse text-left">
            <thead>
              <tr className="text-[10px] font-medium uppercase tracking-wide text-slate-500">
                <th className="pb-1 pl-0.5 font-medium">标题 / DOI</th>
                <th className="w-9 pb-1 text-right font-medium">年</th>
              </tr>
            </thead>
            <tbody>
              {PAPERS.map((paper) => (
                <tr key={paper.id} className="border-t border-slate-800/70 align-top hover:bg-white/[0.04]">
                  <td className="py-1 pr-1.5">
                    <div className="line-clamp-2 text-[11px] leading-[1.35] text-slate-200" title={paper.title}>
                      {paper.title}
                    </div>
                    <div className="mt-0.5 flex items-center gap-1.5">
                      <Badge dark dot tone={CATEGORY_TONE[paper.category]} className="shrink-0 !px-1 !py-0">
                        {paper.category}
                      </Badge>
                      <span
                        className={`mono min-w-0 truncate ${paper.doi ? "text-slate-500" : "text-amber-500/90"}`}
                        title={paper.doi || "ACL/EMNLP 两篇待补，P3 反查"}
                      >
                        {paper.doi || "DOI 待补"}
                      </span>
                    </div>
                  </td>
                  <td className="mono py-1 pl-1 text-right text-[10.5px] text-slate-400">{paper.year}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="mono mt-1.5 text-[10px] leading-relaxed text-slate-500">
            来源：期刊会议 5 · 预印本 4；隐式压缩 <span className="text-amber-500/90">0 篇待补</span>
          </p>
        </RailSection>

        <RailSection title="Skills" icon="sparkles" count={`${SKILLS.filter((skill) => skill.enabled).length}/4`}>
          <ul className="space-y-1">
            {SKILLS.map((skill) => (
              <li key={skill.id}>
                <button
                  type="button"
                  disabled={!skill.enabled}
                  title={skill.description}
                  className={`flex w-full items-center gap-2 rounded-md px-1.5 py-1 text-left ${
                    skill.enabled ? "hover:bg-white/[0.06]" : "cursor-not-allowed opacity-55"
                  }`}
                >
                  <span
                    className={`h-1.5 w-1.5 shrink-0 rounded-full ${
                      skill.enabled ? "bg-emerald-400" : "bg-slate-600"
                    }`}
                  />
                  <span className="min-w-0 flex-1">
                    <span className="mono block truncate text-[11px] text-slate-200">{skill.name}</span>
                    <span className="block truncate text-[10px] text-slate-500">{skill.provider}</span>
                  </span>
                  <span className="mono shrink-0 text-[10px] text-slate-500">
                    {skill.enabled ? `${skill.toolCount} tools` : "P5"}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </RailSection>
      </div>

      <div className="shrink-0 border-t border-slate-800 px-3 py-2">
        <div className="mono flex items-center justify-between text-[10px] text-slate-500">
          <span className="flex items-center gap-1">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
            MCP 已连接（mock）
          </span>
          <span>step3</span>
        </div>
      </div>
    </aside>
  );
}
```

### `frontend/src/panels/RightPanel.tsx`

```tsx
import { useState } from "react";
import { Badge, type Tone } from "../components/Badge";
import { Icon, StatusIcon, type IconName } from "../components/Icon";
import { ARTIFACTS, TIMELINE } from "../data/mock";
import type { ArtifactStatus, EventLevel } from "../types";

type TabId = "artifact" | "notebook" | "timeline";

const TABS: { id: TabId; label: string; icon: IconName; count: number }[] = [
  { id: "artifact", label: "Artifact", icon: "layers", count: ARTIFACTS.length },
  { id: "notebook", label: "Notebook", icon: "code", count: 3 },
  { id: "timeline", label: "Timeline", icon: "clock", count: TIMELINE.length },
];

const ARTIFACT_STATUS: Record<ArtifactStatus, { tone: Tone; text: string }> = {
  draft: { tone: "slate", text: "草稿" },
  review: { tone: "amber", text: "待审" },
  final: { tone: "emerald", text: "定稿" },
};

const LEVEL_DOT: Record<EventLevel, string> = {
  success: "bg-emerald-500",
  info: "bg-blue-500",
  warn: "bg-amber-500",
  error: "bg-rose-500",
};

const CELLS = [
  {
    lang: "python",
    code: 'import pandas as pd\n\npapers = pd.read_sql(\n    "select id, year, source_type, category from papers",\n    con,\n)',
  },
  {
    lang: "python",
    code: 'papers.groupby(["source_type", "category"]).size().unstack(fill_value=0)',
  },
  {
    lang: "python",
    code: '# TODO(step 4): 换成 POST /search 的真实结果\npapers["category"].value_counts().plot.barh()',
  },
];

function ArtifactTab() {
  return (
    <div className="space-y-2 p-3">
      <div className="flex items-center justify-between">
        <span className="section-label text-slate-500">版本化产物</span>
        <span className="mono text-[10px] text-slate-400">按 artifact.created 排序</span>
      </div>

      {ARTIFACTS.map((artifact) => {
        const status = ARTIFACT_STATUS[artifact.status];
        return (
          <article key={artifact.id} className="card p-2.5">
            <div className="flex items-center gap-1.5">
              <span className="mono rounded bg-slate-900 px-1.5 py-0.5 text-[10px] font-semibold text-white">
                v{artifact.version}
              </span>
              <h3 className="min-w-0 flex-1 truncate text-[12.5px] font-medium text-slate-800" title={artifact.title}>
                {artifact.title}
              </h3>
            </div>

            <div className="mono mt-1.5 flex items-center justify-between text-[10px] text-slate-400">
              <span className="truncate">{artifact.kind}</span>
              <span>
                {artifact.updatedAt} · {artifact.size}
              </span>
            </div>

            <div className="mt-1.5 flex items-center gap-1.5">
              <Badge tone={status.tone} dot>
                {status.text}
              </Badge>
              <span className="mono truncate text-[10px] text-slate-400">{artifact.agentName}</span>
              <button type="button" className="mono ml-auto shrink-0 text-[10px] text-blue-600 hover:underline">
                对比上一版
              </button>
            </div>
          </article>
        );
      })}

      <p className="mono pt-1 text-[10px] leading-relaxed text-slate-400">
        TODO(step 5)：接入账本 artifact.* 事件，支持 diff 与回滚
      </p>
    </div>
  );
}

function NotebookTab() {
  return (
    <div className="space-y-2 p-3">
      <div className="flex items-center justify-between">
        <span className="section-label text-slate-500">Notebook</span>
        <span className="mono text-[10px] text-slate-400">内核未连接（占位）</span>
      </div>

      {CELLS.map((cell, index) => (
        <div key={cell.code} className="overflow-hidden rounded-lg border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-100 bg-slate-50/80 px-2 py-1">
            <span className="mono text-[10px] text-slate-500">[{index + 1}] {cell.lang}</span>
            <button
              type="button"
              disabled
              title="P4 接入 Jupyter 内核后可执行"
              className="mono flex items-center gap-1 rounded px-1 py-0.5 text-[10px] text-slate-400"
            >
              <Icon name="play" className="h-2.5 w-2.5" />
              运行
            </button>
          </div>
          <pre className="overflow-x-auto px-2 py-1.5 font-mono text-[10.5px] leading-relaxed text-slate-700">
            {cell.code}
          </pre>
        </div>
      ))}

      <button type="button" className="btn btn-ghost w-full !justify-center" disabled>
        <Icon name="plus" className="h-3 w-3" />
        新建单元格（P4）
      </button>
    </div>
  );
}

function TimelineTab() {
  return (
    <div className="p-3">
      <div className="mb-2 flex items-center justify-between">
        <span className="section-label text-slate-500">事件流</span>
        <span className="mono text-[10px] text-slate-400">seq 8 · 哈希链（mock）</span>
      </div>

      <ol className="relative">
        {TIMELINE.map((event, index) => (
          <li key={event.id} className="relative pb-3 pl-5 last:pb-0">
            <span className={`absolute left-0 top-[5px] h-2 w-2 rounded-full ${LEVEL_DOT[event.level]}`} />
            {index < TIMELINE.length - 1 && <span className="absolute left-[3px] top-3 h-full w-px bg-slate-200" />}

            <div className="flex items-center gap-1.5">
              <span className="mono text-[10px] text-slate-400">{event.at}</span>
              <span className="mono text-[10px] font-medium text-slate-600">{event.eventType}</span>
            </div>
            <p className="mt-0.5 text-[11.5px] leading-snug text-slate-700">{event.summary}</p>
            <div className="mono mt-0.5 flex items-center gap-1 text-[10px] text-slate-400">
              <StatusIcon status={event.level} className="h-2.5 w-2.5" />
              {event.actor}
            </div>
          </li>
        ))}
      </ol>

      <p className="mono mt-2 border-t border-slate-200 pt-2 text-[10px] leading-relaxed text-slate-400">
        TODO(step 5)：WebSocket 实时追加，sha256 前序哈希可校验
      </p>
    </div>
  );
}

/** 右栏：Artifact / Notebook / Timeline 三个 Tab，均为 mock 数据；Tab 写进 URL hash 便于直接分享。 */
function readsHash(): TabId {
  if (typeof window === "undefined") return "artifact";
  const hash = window.location?.hash.replace("#", "");
  return hash === "notebook" || hash === "timeline" ? hash : "artifact";
}

export function RightPanel() {
  const [tab, setTab] = useState<TabId>(readsHash);

  const select = (id: TabId) => {
    setTab(id);
    if (typeof window !== "undefined") {
      window.history.replaceState(null, "", `#${id}`);
    }
  };

  return (
    <aside className="panel border-l border-slate-200 bg-panel-right">
      <div className="panel-head shrink-0 gap-1 border-slate-200 px-2">
        <div className="flex w-full items-center gap-1">
          {TABS.map((item) => {
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => select(item.id)}
                className={`flex flex-1 items-center justify-center gap-1 rounded-md px-1.5 py-1 text-[11.5px] font-medium transition-colors ${
                  active ? "bg-white text-slate-900 shadow-card" : "text-slate-500 hover:bg-white/60 hover:text-slate-700"
                }`}
              >
                <Icon name={item.icon} className="h-3 w-3" />
                {item.label}
                <span className={`mono text-[10px] ${active ? "text-blue-600" : "text-slate-400"}`}>{item.count}</span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="min-h-0 flex-1 overflow-y-auto">
        {tab === "artifact" && <ArtifactTab />}
        {tab === "notebook" && <NotebookTab />}
        {tab === "timeline" && <TimelineTab />}
      </div>

      <div className="shrink-0 border-t border-slate-200 px-3 py-2">
        <div className="mono flex items-center justify-between text-[10px] text-slate-400">
          <span className="flex items-center gap-1">
            <span className="h-1.5 w-1.5 rounded-full bg-blue-500" />
            run-20261205-01
          </span>
          <span>只读预览</span>
        </div>
      </div>
    </aside>
  );
}
```

### `frontend/src/stores/.gitkeep`

（空占位文件）

### `frontend/src/styles/index.css`

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

/* 三栏工作台基础样式。布局宽度由 WorkspaceLayout 的内联 grid 控制（可拖拽）。 */
@layer base {
  html,
  body,
  #root {
    height: 100%;
  }

  body {
    @apply bg-slate-100 text-slate-900 antialiased;
    font-feature-settings: "cv02", "cv03", "cv04";
  }

  ::-webkit-scrollbar {
    width: 8px;
    height: 8px;
  }
  ::-webkit-scrollbar-track {
    background: transparent;
  }
  ::-webkit-scrollbar-thumb {
    @apply rounded-full bg-slate-300;
  }
  ::-webkit-scrollbar-thumb:hover {
    @apply bg-slate-400;
  }
  .dark-scroll::-webkit-scrollbar-thumb {
    @apply bg-slate-700;
  }
  .dark-scroll::-webkit-scrollbar-thumb:hover {
    @apply bg-slate-600;
  }
}

@layer components {
  /* 面板骨架：固定头 + 可滚动体 */
  .panel {
    @apply flex min-h-0 flex-col overflow-hidden;
  }
  .panel-head {
    @apply flex h-11 shrink-0 items-center justify-between gap-2 border-b px-3;
  }
  .section-label {
    @apply text-[11px] font-semibold uppercase tracking-[0.08em];
  }
  .card {
    @apply rounded-xl border border-slate-200 bg-white p-3 shadow-card;
  }
  .chip {
    @apply inline-flex items-center gap-1 rounded-md px-1.5 py-[3px] text-[11px] font-medium ring-1 ring-inset;
  }
  .btn {
    @apply inline-flex items-center justify-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-50;
  }
  .btn-primary {
    @apply bg-blue-600 text-white hover:bg-blue-700;
  }
  .btn-ghost {
    @apply border border-slate-200 bg-white text-slate-700 hover:bg-slate-50;
  }
  .btn-dark {
    @apply border border-slate-700 bg-slate-800 text-slate-200 hover:bg-slate-700;
  }
  .mono {
    @apply font-mono text-[11px];
  }
  .rail-section {
    @apply border-b border-slate-800/80 px-3 py-3;
  }
  .rail-title {
    @apply flex w-full items-center justify-between gap-2 text-[11px] font-semibold uppercase tracking-[0.08em] text-slate-400 hover:text-slate-200;
  }
}
```

### `frontend/src/types.ts`

```typescript
/**
 * 前端类型定义（step 3 只服务静态 mock）。
 *
 * 与后端契约的对齐关系：
 * - `Agent` 对应 `GET /agents` 的四字段（name/type/status/description）
 * - `Paper` 对应 `POST /search` 的 `papers[]`
 * - `PlanStep` 对应 `POST /plan` 的 `steps[]`（step 3 多了 durationMs 等展示字段）
 * - `Artifact` / `TimelineEvent` 对应 P4 的产物与账本接口（尚未实现）
 */

export type AgentType = "master" | "sub";
export type AgentStatus = "core" | "placeholder";

export interface Agent {
  name: string;
  type: AgentType;
  status: AgentStatus;
  description: string;
}

export type SourceType = "期刊会议" | "综述" | "标准" | "中文核心" | "白皮书" | "专著" | "预印本";
export type Category = "显式压缩" | "隐式压缩" | "智能体场景特化" | "评估基准";

export interface Paper {
  id: string;
  refNo: number;
  title: string;
  authors: string[];
  year: number;
  /** 空串表示暂无 DOI（ACL/EMNLP 两篇待补，P3 反查），UI 显示「DOI 待补」 */
  doi: string;
  sourceType: SourceType;
  venue: string;
  category: Category;
  abstract: string;
}

export type StepStatus = "pending" | "running" | "done" | "failed" | "blocked";

export interface PlanStep {
  stepId: string;
  agentName: string;
  title: string;
  description: string;
  status: StepStatus;
  dependsOn: string[];
  durationMs?: number;
  artifactKind?: string;
}

export type MessageRole = "user" | "agent" | "system";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  agentName?: string;
  content: string;
  at: string;
}

export type ArtifactStatus = "draft" | "review" | "final";

export interface Artifact {
  id: string;
  kind: string;
  title: string;
  version: number;
  agentName: string;
  updatedAt: string;
  size: string;
  status: ArtifactStatus;
}

export type EventLevel = "info" | "success" | "warn" | "error";

export interface TimelineEvent {
  id: string;
  at: string;
  actor: string;
  eventType: string;
  summary: string;
  level: EventLevel;
}

export interface Skill {
  id: string;
  name: string;
  provider: string;
  description: string;
  toolCount: number;
  enabled: boolean;
}

export type TreeNodeKind = "project" | "workflow" | "folder" | "file" | "library";

export interface TreeNode {
  id: string;
  label: string;
  kind: TreeNodeKind;
  meta?: string;
  children?: TreeNode[];
}
```

### `frontend/src/views/.gitkeep`

（空占位文件）

### `frontend/tailwind.config.ts`

```typescript
import type { Config } from "tailwindcss";

// 三栏工作台设计令牌：左栏深色导航 / 中栏白色对话 / 右栏浅灰产物。
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        rail: {
          900: "#0b1220",
          800: "#111a2e",
          700: "#1a2540",
        },
        panel: {
          left: "#0b1220",
          center: "#ffffff",
          right: "#f6f7f9",
        },
        accent: {
          DEFAULT: "#2563eb",
          soft: "#dbeafe",
        },
      },
      fontFamily: {
        sans: ["Inter", "Noto Sans SC", "system-ui", "-apple-system", "Segoe UI", "sans-serif"],
        mono: ["JetBrains Mono", "SFMono-Regular", "Consolas", "ui-monospace", "monospace"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(15, 23, 42, 0.06), 0 1px 3px rgba(15, 23, 42, 0.04)",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(4px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "fade-up": "fade-up 160ms ease-out",
      },
    },
  },
  plugins: [],
} satisfies Config;
```

### `frontend/tsconfig.json`

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "isolatedModules": true,
    "skipLibCheck": true,
    "noEmit": true,
    "resolveJsonModule": true,
    "useDefineForClassFields": true,
    "types": ["vite/client", "node"],
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    }
  },
  "include": ["src", "vite.config.ts", "tailwind.config.ts"]
}
```

### `frontend/vite.config.ts`

```typescript
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { fileURLToPath, URL } from "node:url";

// step 3 只做静态布局，不请求后端；P4 起再启用 /api、/ws 代理。
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
    },
  },
  server: {
    port: 5173,
    host: true,
  },
  build: {
    outDir: "dist",
    sourcemap: true,
  },
});
```

### `data/seed_papers.json`

```json
{
  "schema_version": 1,
  "description": "10 篇种子文献中的 9 篇（PDF 抽取，摘要为原文片段，待 P3 补全）；第 10 篇待补。",
  "records": [
    {
      "id": "P0001",
      "ref_no": 1,
      "title": "Making Slow Thinking Faster: Compressing LLM Chain-of-Thought via Step Entropy",
      "authors": [
        "Zeju Li",
        "Jianyuan Zhong",
        "Ziyang Zheng",
        "Xiangyu Wen",
        "Zhijian Xu",
        "Yingying Cheng",
        "Fan Zhang",
        "Qiang Xu"
      ],
      "year": 2026,
      "venue": "ICLR 2026",
      "source_type": "期刊会议",
      "category": "显式压缩",
      "doi": "10.48550/arXiv.2508.03346",
      "arxiv_id": "2508.03346",
      "abstract": "Large Language Models (LLMs) using Chain-of-Thought (CoT) prompting excel at complex reasoning but generate verbose thought processes with considerable redundancy, leading to increased inference costs and reduced efficiency.",
      "language": "en",
      "citation_count": 0,
      "verified": 0,
      "source_note": "pdf:Compressing Chain-of-Thought in LLMs via Step Entropy.pdf",
      "url": "https://arxiv.org/abs/2508.03346"
    },
    {
      "id": "P0002",
      "ref_no": 2,
      "title": "CoT-Valve: Length-Compressible Chain-of-Thought Tuning",
      "authors": [
        "Xinyin Ma",
        "Guangnian Wan",
        "Runpeng Yu",
        "Gongfan Fang",
        "Xinchao Wang"
      ],
      "year": 2025,
      "venue": "ACL 2025 (Long Papers, pp. 6025-6035)",
      "source_type": "期刊会议",
      "category": "显式压缩",
      "doi": "",
      "arxiv_id": "",
      "abstract": "Chain-of-Thought signiﬁcantly enhances a model’s reasoning capability, but it also comes with a considerable increase in inference costs due to long chains. With the observation that the reasoning path can be easily compressed under easy tasks but struggles on hard tasks, we explore the feasibility of elastically con- trolling the length of reasoning paths with only one model, thereby reducing the inference over- head of reasoning models dynamically based on task difﬁculty.",
      "language": "en",
      "citation_count": 0,
      "verified": 0,
      "source_note": "pdf:CoT-Valve Length-Compressible Chain-of-Thought Tuning.pdf",
      "url": ""
    },
    {
      "id": "P0003",
      "ref_no": 3,
      "title": "L1: Controlling How Long A Reasoning Model Thinks With Reinforcement Learning",
      "authors": [
        "Pranjal Aggarwal",
        "Sean Welleck"
      ],
      "year": 2025,
      "venue": "COLM 2025",
      "source_type": "期刊会议",
      "category": "显式压缩",
      "doi": "10.48550/arXiv.2503.04697",
      "arxiv_id": "2503.04697",
      "abstract": "Reasoning language models have shown an uncanny ability to improve per- formance at test-time by “thinking longer”—that is, by generating longer chain-of-thought sequences and hence using more compute.",
      "language": "en",
      "citation_count": 0,
      "verified": 0,
      "source_note": "pdf:L1 Controlling How Long a Reasoning Model Thinks with Reinforcement Learning.pdf",
      "url": "https://arxiv.org/abs/2503.04697"
    },
    {
      "id": "P0004",
      "ref_no": 4,
      "title": "SmartThinker: Progressive Chain-of-Thought Length Calibration for Efficient Large Language Model Reasoning",
      "authors": [
        "Chenzhi Hu",
        "Qinzhe Hu",
        "Yuhang Xu",
        "Junyi Chen",
        "Ruijie Wang",
        "Shengzhong Liu",
        "Jianxin Li",
        "Fan Wu",
        "Guihai Chen"
      ],
      "year": 2026,
      "venue": "arXiv preprint",
      "source_type": "预印本",
      "category": "显式压缩",
      "doi": "10.48550/arXiv.2603.08000",
      "arxiv_id": "2603.08000",
      "abstract": "Large reasoning models (LRMs) like OpenAI o1 and DeepSeek-R1 achieve high accuracy on complex tasks by adopting long chain-of-thought (CoT) reasoning paths. However, the inherent verbosity of these processes frequently results in redundancy and overthinking.",
      "language": "en",
      "citation_count": 0,
      "verified": 0,
      "source_note": "pdf:smartthinker.pdf",
      "url": "https://arxiv.org/abs/2603.08000"
    },
    {
      "id": "P0005",
      "ref_no": 5,
      "title": "Think Less, Locally: Local Preference Learning for Reasoning Compression",
      "authors": [
        "Muyao Yuan",
        "Liyan Xu",
        "Weizhan Zhang",
        "Muyan Jiao",
        "Jiangnan Li",
        "Jinchao Zhang",
        "Jie Zhou"
      ],
      "year": 2026,
      "venue": "arXiv preprint",
      "source_type": "预印本",
      "category": "显式压缩",
      "doi": "10.48550/arXiv.2611.04814",
      "arxiv_id": "2611.04814",
      "abstract": "Large reasoning models achieve strong performance on challenging tasks, but their long chain-of-thought often incurs substantial inference costs by continuing to deliberate after sufficient information has been obtained.",
      "language": "en",
      "citation_count": 0,
      "verified": 0,
      "source_note": "pdf:Think Less, Locally Local Preference Learning for Reasoning Compression.pdf",
      "url": "https://arxiv.org/abs/2611.04814"
    },
    {
      "id": "P0006",
      "ref_no": 6,
      "title": "ThinkPrune: Pruning Long Chain-of-Thought of LLMs via Reinforcement Learning",
      "authors": [
        "Bairu Hou",
        "Yang Zhang",
        "Jiabao Ji",
        "Yujian Liu",
        "Kaizhi Qian",
        "Jacob Andreas",
        "Shiyu Chang"
      ],
      "year": 2025,
      "venue": "arXiv preprint (under review)",
      "source_type": "预印本",
      "category": "显式压缩",
      "doi": "10.48550/arXiv.2504.01296",
      "arxiv_id": "2504.01296",
      "abstract": "We present THINKPRUNE, a simple yet effective method for pruning the thinking length for long-thinking LLMs, which have been found to often produce inefficient and redundant thinking processes. Existing preliminary explorations of reducing thinking length primarily focus on forcing the thinking process to early exit, rather than adapting the LLM to optimize and consolidate the thinking process, and therefore the length-performance tradeoff observed so far is sub-optimal.",
      "language": "en",
      "citation_count": 0,
      "verified": 0,
      "source_note": "pdf:ThinkPrune Pruning Long Chain-of-Thought of LLMs via Reinforcement Learning.pdf",
      "url": "https://arxiv.org/abs/2504.01296"
    },
    {
      "id": "P0007",
      "ref_no": 7,
      "title": "TokenSkip: Controllable Chain-of-Thought Compression in LLMs",
      "authors": [
        "Heming Xia",
        "Chak Tou Leong",
        "Wenjie Wang",
        "Yongqi Li",
        "Wenjie Li"
      ],
      "year": 2025,
      "venue": "EMNLP 2025 (pp. 3351-3363)",
      "source_type": "期刊会议",
      "category": "显式压缩",
      "doi": "",
      "arxiv_id": "",
      "abstract": "Chain-of-Thought (CoT) has been proven ef- fective in enhancing the reasoning capabili- ties of large language models (LLMs). Re- cent advancements, such as OpenAI’s o1 and DeepSeek-R1, suggest that scaling up the length of CoT sequences during inference could further boost LLM reasoning perfor- mance.",
      "language": "en",
      "citation_count": 0,
      "verified": 0,
      "source_note": "pdf:TokenSkip Controllable Chain-of-Thought Compression in LLMs.pdf",
      "url": ""
    },
    {
      "id": "P0008",
      "ref_no": 8,
      "title": "When More Is Less: Understanding Chain-of-Thought Length in LLMs",
      "authors": [
        "Yuyang Wu",
        "Yifei Wang",
        "Ziyu Ye",
        "Tianqi Du",
        "Stefanie Jegelka",
        "Yisen Wang"
      ],
      "year": 2026,
      "venue": "ICLR 2026",
      "source_type": "期刊会议",
      "category": "评估基准",
      "doi": "",
      "arxiv_id": "",
      "abstract": "Large Language Models (LLMs) increasingly rely on Chain-of-Thought (CoT) reasoning to solve complex problems. Contrary to the common belief that longer CoTs always improve performance, we demonstrate that longer is not always better.",
      "language": "en",
      "citation_count": 0,
      "verified": 0,
      "source_note": "pdf:When More Is Less Understanding Chain-of-Thought Length in LLMs.pdf",
      "url": ""
    },
    {
      "id": "P0009",
      "ref_no": 9,
      "title": "When to Forget: Risk-Controlled Context Adaptation for Long-Horizon Agents",
      "authors": [
        "Chenle Chen",
        "Yangbo Wei",
        "Zhijie Zheng",
        "Zhenyu Su",
        "Qifan Wang",
        "Junhong Qian",
        "Chao Yao",
        "Chen Wu",
        "Lei He"
      ],
      "year": 2026,
      "venue": "arXiv preprint",
      "source_type": "预印本",
      "category": "智能体场景特化",
      "doi": "10.48550/arXiv.2610.22897",
      "arxiv_id": "2610.22897",
      "abstract": "Long-horizon agents learn from failure, but the value of a failure record can change as execution progresses. We study when retaining, compressing, or removing the same history block improves subsequent execution relative to full-history KEEP.",
      "language": "en",
      "citation_count": 0,
      "verified": 0,
      "source_note": "pdf:WHEN TO FORGET RISK-CONTROLLED CONTEXT.pdf",
      "url": "https://arxiv.org/abs/2610.22897"
    }
  ]
}
```

### `docs/README.md`

```markdown
# 文档 / Docs

本目录存放设计与过程文档（P1 起逐步补齐）：

- `architecture.md`：四层架构（UI / 编排 / 工具 / 基础设施）与部署视图
- `agent-contract.md`：智能体契约与账本事件字典
- `plan-first.md`：Plan-First 编排、重规划规则、审批流
- `survey-outline.md`：综述提纲与文献配额分配
- `ledger.sql`：轨迹账本表结构（P4）

当前内容以根目录 `README.md` 为准。

`skeleton-snapshot.md`：脚本生成的快照，内含完整目录树与全部文件内容，
用于一次性审阅或作业提交附件（改代码后重新生成即可，勿手工编辑）。

## 截图（step 3 验收）

用 Chrome headless 对 `pnpm build` 产物（`vite preview`）实拍的 1680×1000 截图：

- `frontend-step3.png`：三栏工作台主视图（左：项目树/文献库/Skills；中：对话 + 5 步计划；右：Artifact）
- `frontend-step3-notebook.png`：右栏 Notebook Tab（3 个代码单元格占位）
- `frontend-step3-timeline.png`：右栏 Timeline Tab（8 条事件流，按 level 着色）

重新生成：`pnpm build && pnpm preview --port 5199`，然后
`chrome --headless=new --window-size=1680,1000 --screenshot=../docs/frontend-step3.png http://127.0.0.1:5199/`。
```

### `.env.example`

```ini
# ---------------------------------------------------------------------------
# AI4S Survey Workbench — 环境变量样例
# 复制为 .env 后按需修改：cp .env.example .env
# 后端通过 pydantic-settings 读取（前缀 AI4S_），不要提交真实密钥。
# ---------------------------------------------------------------------------

# 基础
AI4S_ENV=dev
AI4S_DEBUG=true
AI4S_CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173"]

# 存储
AI4S_DATABASE_URL=postgresql+asyncpg://ai4s:ai4s@postgres:5432/ai4s
AI4S_REDIS_URL=redis://redis:6379/0
AI4S_MINIO_ENDPOINT=minio:9000
AI4S_MINIO_ACCESS_KEY=minioadmin
AI4S_MINIO_SECRET_KEY=minioadmin
AI4S_MINIO_BUCKET=ai4s-artifacts
AI4S_QDRANT_URL=http://qdrant:6333

# 模型接入（LiteLLM 统一接口，多模型切换不改进程）
AI4S_LITELLM_BASE_URL=http://litellm:4000
AI4S_LITELLM_API_KEY=
AI4S_DEFAULT_MODEL=deepseek-chat

# 编排与账本
AI4S_LEDGER_BACKEND=memory
AI4S_REQUIRE_PLAN_APPROVAL=true
AI4S_MAX_PARALLEL_STEPS=3

# 综述硬指标（作业2：不少于 5 页、不少于 200 篇）
AI4S_SURVEY_MIN_PAGES=5
AI4S_SURVEY_MIN_REFERENCES=200

# 学术数据源（P3 用；部分接口需要邮箱/密钥）
OPENALEX_MAILTO=
SEMANTIC_SCHOLAR_API_KEY=
CROSSREF_MAILTO=
```

### `.gitignore`

```
# Python
__pycache__/
*.py[cod]
.venv/
venv/
*.egg-info/
.pytest_cache/
.ruff_cache/
.mypy_cache/
.coverage
htmlcov/

# Node
node_modules/
dist/
.vite/
pnpm-lock.yaml.bak

# 环境与密钥
.env
.env.local

# 数据与产物（本地运行生成，不入库）
data/artifacts/
data/cache/
data/refs/*.bib
data/*.db
data/*.db-wal
data/*.db-shm
*.log

# 编辑器
.vscode/
.idea/
.DS_Store
```

### `README.md`

```markdown
# AI4S Survey Workbench

> 面向《软件需求工程》作业2 的 **AI for Science (AI4S) 系统**：WorkBuddy 风格三栏工作台 +
> Plan-First 智能体编排 + MCP 工具层 + 轨迹账本，用于产出「**智能体思维链压缩
> （Agent Chain-of-Thought Compression）**」方向的综述（≥ 5 页正文、≥ 200 篇参考文献）。

**当前进度：step 3 完成（前端三栏工作台静态布局，React 18 + TS + Tailwind，mock 数据）。**
已实测：`pnpm dev` 起服务、`pnpm build` 通过（tsc 无错，dist 179 kB）、组件树 SSR 渲染冒烟 10 项全 PASS。
后端 step 2 保持可用（`uvicorn backend.main:app`，5 接口已验证），但前端**尚未接任何 API**。
尚未开始：真实 OpenAlex/LLM 调用、账本落库、K8s 部署。

---

## 1. 目录结构

```text
requirement_homework/
├── README.md                     # 本文件
├── pyproject.toml                # Python 项目与工具链（ruff / pytest / mypy）
├── docker-compose.yml            # 本地编排（未改动）
├── .env.example                  # 环境变量样例
├── .gitignore
│
├── agents/                       # 编排层
│   ├── base.py                   # 接口基类：AgentSpec / AgentTask / AgentContext / AgentResult / BaseAgent
│   ├── plan.py                   # PlanStep / ExecutionPlan（拓扑序、环检测、默认 9 步工作流）
│   ├── registry.py               # 类注册表 + 预览实例 + 卡片（/agents 的数据源）
│   ├── planning_master.py        # 规划主智能体        [CORE]
│   ├── literature_search.py      # 文献检索智能体      [CORE]
│   ├── method_design.py          # 方法设计智能体      [SUPPORTING]
│   ├── data_analysis.py          # 数据分析智能体      [PLACEHOLDER]
│   ├── survey_writing.py         # 综述写作智能体      [CORE]
│   └── citation_validation_agent.py  # 引用校验智能体 + 规则引擎 [CORE]
│
├── backend/                      # 服务层
│   ├── __init__.py
│   ├── main.py                   # FastAPI：/agents /plan /search /write /validate + /healthz
│   ├── db.py                     # SQLite 数据层（文献表，200 篇规模字段已定稿）
│   ├── Dockerfile
│   └── app/                      # P1–P4 分层预留（api/services/schemas/ws/core），step 2 未使用
│
├── tools/                        # 工具层（MCP 封装，契约就绪，P3 实现）
│   ├── base.py                   # MCPTool / ToolSpec / ToolResult / ToolRegistry
│   ├── mcp_server.py             # tools/list、tools/call
│   ├── academic_search.py        # 学术搜索（OpenAlex / S2 / Crossref / arXiv）
│   ├── pdf_parsing.py            # PDF 解析
│   └── reference_manager.py      # 引用管理（去重、citekey、BibTeX/RIS、配额）
│
├── ledger/                       # 轨迹账本（哈希链 + 版本化 Artifact）
│   ├── models.py
│   ├── store.py
│   └── recorder.py
│
├── data/
│   ├── seed_papers.json          # 9 篇种子文献（从你提供的 PDF 抽取的真实元数据）
│   └── ai4s.db                   # SQLite（运行期生成，已 gitignore）
│
├── frontend/                     # 表现层（step 3：三栏工作台静态布局）
│   ├── index.html                # Vite 入口
│   ├── package.json              # React 18 + Vite 5 + Tailwind 3
│   ├── pnpm-workspace.yaml       # pnpm 11 的 allowBuilds（esbuild）
│   ├── vite.config.ts / tsconfig.json / tailwind.config.ts / postcss.config.js
│   ├── Dockerfile
│   └── src/
│       ├── main.tsx              # 挂载入口
│       ├── App.tsx               # 目前只有工作台一个视图
│       ├── types.ts              # 与后端契约对齐的类型
│       ├── data/mock.ts          # 唯一 mock 数据源（9 篇种子 / 5 步计划 / 产物 / 事件 / Skills）
│       ├── components/           # Icon / Badge / Resizer
│       ├── layout/               # TopBar / WorkspaceLayout（三栏 grid + 拖拽）
│       ├── panels/               # LeftPanel / CenterPanel / RightPanel
│       ├── styles/index.css      # Tailwind 指令 + 组件类
│       └── api/ stores/ views/   # 空目录，P4 接路由与状态管理
│
└── docs/
    ├── README.md                 # 设计文档索引
    └── skeleton-snapshot.md      # 自动生成的全量快照（目录树 + 全部文件内容）
```

`frontend/` 已从 step 1 的 Preact 骨架切到 **React 18**（原 `package.json` 里 preact 与 react 混装、
`jsxImportSource: preact`，与 React 组件库不兼容，必须切换）。`docker-compose.yml` 未改动。

---

## 2. 模块职责

| 模块 | 架构层（图3） | 职责 | 不做什么 |
|---|---|---|---|
| `frontend/` | 表现层 | 三栏工作台、事件流、Artifact 版本、Timeline | 不直接调外部学术 API |
| `backend/main.py` | 服务层 | HTTP 入口、参数校验、把数据层与规则引擎串起来 | 不写业务规则（规则在 agents） |
| `backend/db.py` | 服务层 | 文献表 schema、检索查询、citekey/BibTeX 生成 | 不含 HTTP、不含规则判定 |
| `agents/` | 编排层 | Plan-First 计划、6 个子智能体、引用规则引擎 | 不直接发网络请求（一律经 tools） |
| `tools/` | 工具层 | MCP 工具封装、统一参数校验与错误语义 | 不写账本（由调用方写） |
| `ledger/` | 基础设施层 | append-only 事件、哈希链、Artifact 登记 | 不做业务判断 |

依赖方向（单向）：

```text
frontend ──HTTP/WS──> backend/main.py ──> agents/ ──> tools/
                            │                 │
                            └──> backend/db.py └──> ledger/
```

`agents/citation_validation_agent.py` 的规则引擎是**纯函数**（不 import db、不联网），
因此 `backend/main.py` 把 `db.list_papers()` 的结果传进去即可；测试时可直接传内存列表。

---

## 3. 智能体注册表（`GET /agents`）

| name | type | status | 细分级 | 输入 → 输出 | 依赖工具 |
|---|---|---|---|---|---|
| `planning_master` | master | core | CORE | `request` → `plan.execution` | — |
| `literature_search` | sub | core | CORE | `topic` → `search.records` / `search.screened` / `search.coverage` | academic_search, pdf_parse, reference_manager |
| `method_design` | sub | core | SUPPORTING | `screened` → `taxonomy` / `outline` / `method.matrix` | pdf_parse, reference_manager |
| `data_analysis` | sub | **placeholder** | PLACEHOLDER | `records` → `stats.tables` / `stats.figures` | data_visualization（待注册） |
| `survey_writing` | sub | core | CORE | `outline` → `survey.draft` / `survey.final` / `refs.bib` | pdf_parse, reference_manager |
| `citation_validation` | sub | core | CORE | `draft`+`refs` → `validation.report` | academic_search, pdf_parse, reference_manager |

**映射规则**（`agents/registry.py::_status_of`）：接口只暴露 `core` / `placeholder` 两值，
`SUPPORTING` 也算 `core`（已实现，只是轻量）；细分级 `implementation` 保留在
`AgentCard.to_detail()` 里，供文档与答辩展示，不进入 `/agents` 契约。

`/agents` 的响应**严格四字段**，不多不少：

```json
{"name":"literature_search","type":"sub","status":"core","description":"构造检索式，跨源检索并筛选文献，输出满足 200 篇与来源配额的候选集合。"}
```

---

## 4. 数据契约（200 篇规模，后续不改结构）

### 4.1 文献表 `papers`

```sql
CREATE TABLE papers (
    id             TEXT PRIMARY KEY,      -- P0001…P0200
    ref_no         INTEGER UNIQUE,        -- 参考文献编号（正文 [1][2]），step 2 由插入序生成
    title          TEXT NOT NULL,
    authors        TEXT NOT NULL,         -- JSON 数组字符串
    year           INTEGER,
    doi            TEXT,                  -- 小写归一；允许空（预印本/中文文献）
    source_type    TEXT NOT NULL,         -- 7 类枚举，见下
    venue          TEXT,
    abstract       TEXT,
    bibtex         TEXT,                  -- 由字段自动生成，不手写
    category       TEXT NOT NULL,         -- 4 类枚举，见下
    citekey        TEXT UNIQUE,           -- 自动生成：firstauthor+year+keyword
    arxiv_id       TEXT,
    url            TEXT,
    language       TEXT DEFAULT 'en',
    citation_count INTEGER DEFAULT 0,
    verified       INTEGER DEFAULT 0,     -- 0 未核验 / 1 已核验（P5 回填）
    created_at     TEXT DEFAULT (datetime('now'))
);
```

索引：`year` / `source_type` / `category` / `citekey` 普通索引；
`doi` 唯一索引（仅作用于非空 DOI）；`ref_no` 唯一。

**枚举（CHECK 约束 + Python 常量双保险）**

| 字段 | 取值 |
|---|---|
| `source_type` | 期刊会议 / 综述 / 标准 / 中文核心 / 白皮书 / 专著 / 预印本 |
| `category` | 显式压缩 / 隐式压缩 / 智能体场景特化 / 评估基准 |

三条生成规则（都在 `db.py`，避免 200 条引用格式漂移）：

1. `citekey` = 第一作者姓 + 年份 + 题名首个实词，如 `li2026making`；冲突自动加 `a/b/c`。
2. `bibtex` 由字段拼装：预印本 → `@misc`（含 `eprint`），专著 → `@book`，其余 → `@inproceedings`；
   **缺 DOI 就不写 `doi` 字段**，不臆造。
3. `doi` 统一小写并剥离 `https://doi.org/` 前缀（DOI 大小写不敏感，统一后便于去重）。

### 4.2 种子文献（9 篇，全部来自你提供的 PDF）

`data/seed_papers.json` 的元数据是**从 PDF 首页抽取的真实值**（标题、作者、年份、venue、arXiv id、
摘要原文片段），没有编造。两点如实标注：

- `CoT-Valve`（ACL 2025）与 `TokenSkip`（EMNLP 2025）的 ACL Anthology DOI 尚未录入，
  `doi` 为空 —— 需要你从 ACL Anthology 补，或 P3 由 Crossref 按题名反查。
- 摘要为首页原文截断（两栏 PDF 可能残留断词，如 `ef- fective`），P3 由 `pdf_parse` 重解析补全。

分类结果：显式压缩 7 篇、评估基准 1 篇、智能体场景特化 1 篇、**隐式压缩 0 篇**
（种子集缺隐式压缩/隐空间推理一类，P3 检索时必须定向补，否则分类学会偏）。

---

## 5. 引用校验规则（`POST /validate`）

规则在 `agents/citation_validation_agent.py`，**与文献数量无关**：3 条引用和 200 条引用同一套代码。
输入支持混合形态：`"[3]"`、`"P0003"`、`"ma2025cotvalve"`、`"10.48550/arXiv.2508.03346"`、
完整 IEEE 串、或 `{"id": ...}` / `{"ref_no": 3}` / `{"text": ...}` 对象。

| code | 严重度 | 触发条件 |
|---|---|---|
| `CITE_NOT_FOUND` | error | 按 id / citekey / DOI / 编号都找不到该文献 |
| `DOI_DUPLICATE` | error | 同一 DOI 被 ≥2 条引用使用（应合并为一条编号） |
| `CITE_DUPLICATE_ID` | error | 无 DOI 的文献被 ≥2 条引用使用（按 id 判重） |
| `DOI_DUPLICATE_IN_DB` | error | 文献表内部 DOI 重复（唯一索引之外的第二道防线） |
| `IEEE_FORMAT_MISSING_INDEX` | error | 不以 `[n]` 开头 |
| `IEEE_FORMAT_MISSING_YEAR` | error | 无 19xx/20xx 年份 |
| `IEEE_FORMAT_INDEX_MISMATCH` | warning | `[n]` 与文献表 `ref_no` 不一致 |
| `IEEE_FORMAT_MISSING_TERMINATOR` | warning | 不以句号结尾 |
| `IEEE_FORMAT_AUTHOR` | warning | 作者段既非 `A. B. Surname` 也非 `Surname, A. B.` |
| `IEEE_FORMAT_TITLE_QUOTES` | warning | 题名未加引号（中文模板常见，故降为 warning） |
| `IEEE_FORMAT_PAGES` | info | 未给页码 |
| `IEEE_FORMAT_UNVERIFIABLE` | info | 只给了标识符，没给引用串，无法校验格式 |

`ok = true` 仅当没有 error 级问题。规则版本 `RULE_VERSION = ieee-2024.1`，改判定逻辑必须升版本，
否则历史报告不可比。

---

## 6. 启动与测试（step 2 / step 3 均已实测）

### 6.1 安装依赖

```bash
python -m venv .venv
source .venv/Scripts/activate          # Windows Git Bash
# PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
# 只想跑后端：pip install fastapi uvicorn
```

前端：`cd frontend && pnpm install`（或 `npm install`）。仓库内附 `pnpm-lock.yaml`，
pnpm 用户可 `pnpm install --frozen-lockfile` 复现完全一致的版本。
`pnpm-workspace.yaml` 里的 `allowBuilds: {esbuild: true}` 是必须的——pnpm 10+ 默认不执行依赖的
安装脚本，缺了它 vite 会报找不到 esbuild。

### 6.2 启动后端

```bash
# 必须在仓库根目录执行（模块名是 backend.main:app）
uvicorn backend.main:app --reload --port 8000
```

启动时自动建表并灌入 9 篇种子文献（`lifespan` 内 `init_db()` + `seed_if_empty()`），
无需手动初始化。验证：

```bash
curl -s http://127.0.0.1:8000/healthz
# {"status":"ok","service":"ai4s-survey-workbench-backend","version":"0.2.0-step2","papers":9,"db":"...data/ai4s.db"}
```

重置数据：`python -m backend.db --reset`（或删掉 `data/ai4s.db` 后重启）。

### 6.3 五条 curl 示例

```bash
BASE=http://127.0.0.1:8000

# 1) GET /agents —— 6 个智能体
curl -s $BASE/agents

# 2) POST /plan —— Plan-First 固定 5 步
curl -s -X POST $BASE/plan \
  -H "Content-Type: application/json" \
  -d '{"topic":"智能体思维链压缩综述"}'

# 3) POST /search —— 双模式可组合（seed_dois ∪ keywords）
curl -s -X POST $BASE/search \
  -H "Content-Type: application/json" \
  -d '{"seed_dois":["10.48550/arXiv.2508.03346"],"keywords":["压缩","preference"],"limit":200}'

# 4) POST /write —— 带 [1][2][3] 引用占位的模拟正文
curl -s -X POST $BASE/write \
  -H "Content-Type: application/json" \
  -d '{"outline":["引言","研究现状","关键技术"],"section":"研究现状"}'

# 5) POST /validate —— 引用规则校验（含一条坏引用）
curl -s -X POST $BASE/validate \
  -H "Content-Type: application/json" \
  -d '{"citations":["[1] Z. Li, J. Zhong, \"Making Slow Thinking Faster,\" in Proc. ICLR, 2026, pp. 1-12.","P0001","[99]"]}'
```

> **PowerShell 注意**：`curl.exe` 会把 JSON 里的双引号吃掉，导致 422。
> 用文件传参：`curl.exe -s -X POST $BASE/validate -H "Content-Type: application/json" --data-binary "@body.json"`。
> 上面的示例在 Git Bash / WSL / Linux 下可直接用。

### 6.4 接口契约

| 方法 | 路径 | 请求体 | 响应要点 |
|---|---|---|---|
| GET | `/agents` | — | 6 条 `{name,type,status,description}` |
| POST | `/plan` | `{"topic": str}` | `{plan_id, topic, created_at, steps[5]}`，每步含 `step_id/agent_name/status/description`（附 `depends_on`） |
| POST | `/search` | `{"seed_dois":[...],"keywords":[...],"limit":200}` | `{papers[], count, total_matched, limit, modes, note}` |
| POST | `/write` | `{"outline":[...],"section":"研究现状"}` | `{section, content, citations[], citation_ids[], word_count, generator}` |
| POST | `/validate` | `{"citations":[...]}` | `{ok, total, resolved, rule_version, counts_by_code, issues[], checked_at}` |
| GET | `/healthz` | — | `{status, service, version, papers, db}` |

`/search` 返回**对象而非裸数组**：`papers` 是列表，`total_matched` 用于「已返回 n / 命中 m」，
`modes` 标明本次走了哪种模式。裸数组在加分页时无法向后兼容，故 step 2 就定成对象。

固定 5 步计划（`/plan`）：文献检索 → 分类归档 → 提纲设计 → 分节写作 → 引用校验，
分别对应 `literature_search` / `data_analysis` / `method_design` / `survey_writing` / `citation_validation`。

### 6.5 启动前端（step 3）

```bash
cd frontend
pnpm dev                 # 等价 npm run dev
# VITE v5.4.21  ready in 400 ms
# ➜  Local:   http://localhost:5173/
```

浏览器打开 <http://localhost:5173> 即可看到三栏工作台。**此时不连后端**：页面数据全部来自
`src/data/mock.ts`，关掉 uvicorn 也不影响显示。

其他命令：

| 命令 | 作用 | 实测 |
|---|---|---|
| `pnpm dev` | Vite dev server（HMR） | 200 OK，模块正常转译 |
| `pnpm build` | `tsc --noEmit && vite build` | 通过，dist 179 kB（gzip 58 kB） |
| `pnpm typecheck` | 只做类型检查 | 0 error |
| `pnpm preview` | 预览 dist 产物 | — |

---

## 7. 三栏工作台布局（step 3）

三栏用 CSS Grid，宽度可拖拽（不是写死的比例）：

```text
grid-template-columns: 左栏(px) | 8px | minmax(420px, 1fr) | 8px | 右栏(px)
                          ↑拖拽          中栏吃掉剩余空间        ↑拖拽
```

- **左栏（深色 rail）**：项目树（「智能体思维链压缩综述」→ 工作流/文献库/产物/Notebook）、
  文献库表格（9 条种子，标题 + 年份 + DOI + 分类标签；两篇缺 DOI 显示「DOI 待补」）、Skills 入口（4 个 MCP 技能）。
- **中栏（白色）**：上方对话区（消息流 + 输入框 + 快捷提示），下方 Plan-First 执行计划 5 张卡片
  （智能体名、状态图标、耗时、依赖、产物 kind）。
- **右栏（浅灰）**：三个 Tab —— Artifact（版本化产物 v1–v3，含草稿/待审/定稿状态）、
  Notebook（3 个代码单元格占位，运行按钮禁用）、Timeline（8 条事件流，按 level 着色）。
- **顶栏**：模型下拉（4 个）、计划审批（带待审批角标，点完变「已审批」）、分支恢复、布局复位。

实拍截图（Chrome headless，1680×1000，对 `pnpm build` 产物）：

![三栏工作台](docs/frontend-step3.png)

| Tab | 截图 |
|---|---|
| Artifact | 上图右栏（版本化产物 v1–v3，含草稿/待审状态） |
| Notebook | [frontend-step3-notebook.png](docs/frontend-step3-notebook.png) |
| Timeline | [frontend-step3-timeline.png](docs/frontend-step3-timeline.png) |

交互细节：

| 行为 | 说明 |
|---|---|
| 拖拽分隔条 | Pointer Events + `setPointerCapture`，鼠标拖出热区也跟手；双击回默认宽度 |
| 键盘 | 分隔条 `tabIndex=0`，←/→ 每次 16px |
| 宽度持久化 | 写入 `localStorage["ai4s.workspace.widths"]`，刷新保持 |
| 窄屏 | 窗口 < 约 1000px 时整页横向滚动，中栏不会被挤没 |
| 消息发送 | 本地追加 + 600ms 后的 mock 回执，不走网络 |

`data/mock.ts` 是唯一的假数据入口，P4 只需把 `PAPERS`→`POST /search`、`PLAN_STEPS`→`POST /plan`、
`MESSAGES`→WebSocket、`ARTIFACTS`/`TIMELINE`→账本事件替换掉，组件不用改。

---

## 8. 编排与账本约定（P2 实现，接口已定）

Plan-First 流程：

```text
用户请求 → planning_master 生成 ExecutionPlan(DAG) → 人工审批 → 按拓扑序派发 AgentTask
        → 子智能体执行（工具调用落账本）→ 引用校验失败则 replan 回退到写作/检索
```

账本事件字典：`run.* / plan.* / agent.* / tool.* / model.* / artifact.* / human.*`；
`seq` 单调递增，`hash = sha256(prev_hash | 规范序列化字段)`，`InMemoryLedgerStore.verify_chain()` 可验篡改。
Artifact kind：`plan.execution` / `search.records` / `search.screened` / `taxonomy` / `outline` /
`method.matrix` / `survey.draft` / `survey.final` / `refs.bib` / `validation.report` …

---

## 9. 开发约定

1. **Python**：3.11+，`ruff`（line-length 120）+ `mypy`；docstring 中文、术语英文。
2. **命名**：智能体名 snake_case，与 `AgentSpec.name` 一致（同时是账本 `actor`）；Artifact kind 用 `域.对象`。
3. **错误语义**：工具失败返回 `ToolResult(ok=False)`；智能体失败返回 `AgentResult.failed`；
   编程错误才让异常冒到 `invoke()` 兜底。
4. **可复现**：任何联网/模型调用先写 `tool.called` / `model.called`，含请求参数与响应摘要。
5. **禁止**：智能体直接 `import httpx`；`tools` 里写账本；前端硬编码后端地址；提交真实 PDF。
6. **引用真实性**：进入综述的文献必须能通过真实性校验；生成式补全的标题/DOI 一律视为 `not_found`。

---

## 10. 参考文献策略（≥ 200 篇）

来源配额已编码为 `tools/reference_manager.py::REQUIRED_QUOTA`：
期刊会议 80+、综述 30+、标准 20+、中文核心 30+、白皮书 20+、专著 10+、预印本 10+。

检索路径：9 篇种子 → 引文滚雪球（前向/后向）→ 主题词扩展 → 配额缺口定向补检。
**已知缺口**：隐式压缩（隐空间推理）一类目前 0 篇；中文核心 30 篇依赖 CNKI/万方机构权限，
需提前确认（无权限则把缺口摊到期刊会议与预印本，并调整配额表）。

---

## 11. 与作业要求的对应关系

| 作业2 要求 | 落点 | 状态 |
|---|---|---|
| WorkBuddy 三栏工作台 | `frontend/src/{layout,panels}` | **step 3 完成**（静态布局 + 拖拽） |
| 智能体编排、调度、协作 | `agents/`（Plan-First + DAG） | 契约 + 计划接口就绪；调度 P4 |
| 6 个智能体 | `agents/` 6 个类 + 注册表 | **step 2 完成**（/agents 可读） |
| MCP 工具层 | `tools/` | 契约就绪，P3 |
| 轨迹账本 | `ledger/`（哈希链 + Artifact） | 内存实现可用；前端 Timeline 已占位 |
| 文献表 200 篇规模 | `backend/db.py` | **step 2 完成**（9 条种子） |
| 引用校验（真实/格式/可追溯） | `agents/citation_validation_agent.py` | **step 2 完成**（3 条硬规则） |
| 综述 ≥5 页、≥200 引用 | `survey_writing` + 配额表 | P5 |
| 技术栈（FastAPI / React / Docker） | `pyproject.toml`、`frontend/`、`docker-compose.yml` | **step 3 完成**（前端已可构建） |

---

## 12. 下一步

| step | 内容 | 替换点（代码中的 TODO 标记） |
|---|---|---|
| step 4 | 前后端联调：`/agents`、`/plan`、`/search` 接进 UI + WebSocket 进度 | `data/mock.ts` → `src/api/`；`WorkspaceLayout` 的本地状态 |
| step 5 | 真实检索：OpenAlex/Crossref/arXiv + 滚雪球 + 去重 | `db.load_seed_records`、`/search` 的数据来源 |
| step 6 | 编排引擎落库：LLM 生成计划、审批、账本写入、Timeline 实时追加 | `_plan_steps`、`planning_master.run` |
| step 7 | 写作 + 校验闭环：证据绑定、DOI 在线核验、支撑性判定 | `_MOCK_PARAGRAPH`、`CitationValidationAgent.run` |
```

### `docker-compose.yml`

```yaml
# ---------------------------------------------------------------------------
# AI4S Survey Workbench — 本地开发编排
# 用法：docker compose up -d postgres redis minio qdrant   # 只起基础设施
#       docker compose --profile app up -d                # 连前后端一起起
# 生产部署走 Kubernetes（作业2 里程碑 P6），本文件不用于生产。
# ---------------------------------------------------------------------------
name: ai4s-workbench

services:
  # ---------------------------------------------------------------- 基础设施
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: ai4s
      POSTGRES_PASSWORD: ai4s
      POSTGRES_DB: ai4s
    ports: ["5432:5432"]
    volumes: ["pgdata:/var/lib/postgresql/data"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ai4s"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    command: ["redis-server", "--appendonly", "yes"]
    ports: ["6379:6379"]
    volumes: ["redisdata:/data"]

  minio:
    image: minio/minio:latest
    command: ["server", "/data", "--console-address", ":9001"]
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    ports: ["9000:9000", "9001:9001"]
    volumes: ["miniodata:/data"]

  qdrant:
    image: qdrant/qdrant:latest
    ports: ["6333:6333", "6334:6334"]
    volumes: ["qdrantdata:/qdrant/storage"]

  # ---------------------------------------------------------------- 应用
  backend:
    build:
      context: .
      dockerfile: backend/Dockerfile
    profiles: ["app"]
    env_file: [.env]
    environment:
      AI4S_DATABASE_URL: postgresql+asyncpg://ai4s:ai4s@postgres:5432/ai4s
      AI4S_REDIS_URL: redis://redis:6379/0
      AI4S_MINIO_ENDPOINT: minio:9000
      AI4S_QDRANT_URL: http://qdrant:6333
    ports: ["8000:8000"]
    depends_on:
      postgres: { condition: service_healthy }
      redis: { condition: service_started }
      minio: { condition: service_started }

  frontend:
    build:
      context: .
      dockerfile: frontend/Dockerfile
    profiles: ["app"]
    environment:
      VITE_API_BASE: http://localhost:8000
    ports: ["5173:5173"]
    depends_on: [backend]

  # MCP 工具服务：默认 stdio 由后端进程内直连；需要独立进程时用 sse 传输
  mcp-server:
    build:
      context: .
      dockerfile: backend/Dockerfile
    profiles: ["app", "tools"]
    command: ["python", "-m", "tools.mcp_server", "--transport", "sse", "--port", "8765"]
    ports: ["8765:8765"]

volumes:
  pgdata:
  redisdata:
  miniodata:
  qdrantdata:
```

### `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=69", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "ai4s-survey-workbench"
version = "0.1.0"
description = "WorkBuddy-style AI4S system for agent-orchestrated survey writing (Agent Chain-of-Thought Compression)"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.111",
    "uvicorn[standard]>=0.30",
    "pydantic>=2.7",
    "pydantic-settings>=2.3",
    "httpx>=0.27",
    "python-docx>=1.1",
    "pymupdf>=1.24",
    "bibtexparser>=1.4",
    "pandas>=2.2",
    "websockets>=12.0",
    "mcp>=1.2",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.2",
    "pytest-asyncio>=0.23",
    "ruff>=0.5",
    "mypy>=1.10",
]

[tool.setuptools]
packages = ["agents", "tools", "ledger", "backend", "backend.app"]

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
addopts = "-q"

[tool.ruff]
line-length = 120
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "ASYNC"]
ignore = ["E501"]

[tool.mypy]
python_version = "3.11"
warn_unused_ignores = true
ignore_missing_imports = true
```
