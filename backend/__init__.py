"""后端包 / Backend package.

当前结构（step 2）：

- ``main.py``  FastAPI 应用与 5 个接口（``GET /agents``、``POST /plan|/search|/write|/validate``）
- ``db.py``    SQLite 数据层（文献表，200 篇规模字段已定稿）

``app/`` 下是 P1–P4 的分层预留目录（api/services/schemas/ws/core），
step 2 尚未使用，避免过早抽象。
"""

__version__ = "0.2.0-step2"
