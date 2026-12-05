"""后端应用包 / Backend application package.

分层约定：

- ``api/routes``   HTTP 路由（薄，只做参数校验与调用服务）
- ``services``     用例编排（调用 agents / tools / ledger）
- ``schemas``      Pydantic 请求/响应模型（与前端 types 对齐）
- ``ws``           WebSocket 事件推送（run 进度、账本增量）
- ``core``         配置、日志、安全、依赖注入
"""

__version__ = "0.1.0"
