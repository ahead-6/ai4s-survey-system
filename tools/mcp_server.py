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
