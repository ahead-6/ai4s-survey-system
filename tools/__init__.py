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
