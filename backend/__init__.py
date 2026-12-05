"""后端包 / Backend package.

当前结构（step 4）：

- ``main.py``    FastAPI 应用：``GET /agents``、``POST /plan|/search|/write|/validate``、
                ``GET /timeline``、``POST /run/start|/run/stop``、``WS /ws/timeline``
- ``db.py``      SQLite 数据层（文献表，200 篇规模字段已定稿）
- ``events.py``  进程内事件总线（发布/订阅 + 环形缓冲），供 Timeline 实时推送

``app/`` 下是 P1–P4 的分层预留目录（api/services/schemas/ws/core），step 4 仍未使用：
当前接口数量与人手都不多，过早拆分会增加跳转成本。
"""

__version__ = "0.3.0-step4"
