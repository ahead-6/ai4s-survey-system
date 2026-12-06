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
        """注册一个智能体类，可作为装饰器使用。

        同一模块被重复导入（例如 ``python -m agents.xxx`` 时模块已由包 ``__init__``
        加载过一次）会重复执行装饰器：同名且同类的重复注册视为幂等，只有**不同类**
        抢占同一个名字才报错。
        """
        spec = getattr(agent_cls, "spec", None)
        if spec is None:
            raise TypeError(f"{agent_cls.__name__} 缺少类属性 spec")
        existing = self._classes.get(spec.name)
        same_module = existing is not None and (
            getattr(existing, "__module__", "") == agent_cls.__module__
            or agent_cls.__module__ == "__main__"   # python -m agents.xxx 时模块被当成 __main__ 再执行一次
        )
        if existing is not None and existing is not agent_cls and not same_module:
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
