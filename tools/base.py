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
    """装配默认工具集：检索 / 解析 / 引用管理 / 本地库 / 规则引擎。

    TODO(P7): 注册 code_execution / data_visualization / skills_marketplace。
    """
    from .academic_search import AcademicSearchTool
    from .library import CitationRulesTool, LibraryQueryTool, LibraryStatsTool
    from .pdf_parsing import PdfParsingTool
    from .reference_manager import ReferenceManagerTool

    registry = ToolRegistry()
    registry.register(AcademicSearchTool())
    registry.register(PdfParsingTool())
    registry.register(ReferenceManagerTool())
    registry.register(LibraryQueryTool())
    registry.register(LibraryStatsTool())
    registry.register(CitationRulesTool())
    return registry
