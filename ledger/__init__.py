"""轨迹账本模块 / Audit ledger.

职责：为 AI4S 系统提供 append-only、可校验哈希链的执行轨迹，
支撑作业2要求的「可追溯、可复现、可审计」。

分层：

=======  ============================================================
模块      作用
=======  ============================================================
models    ``TraceEvent`` / ``Artifact`` / ``RunRecord`` 纯数据结构
store     存储协议 + 内存实现 + Postgres 占位
sqlite_store  真正落库的实现（``data/ai4s.db`` 的 ``ledger_events`` 表）
recorder  唯一写入口，写成功后回调监听器（Timeline 发布点）
artifacts 版本化产物：落盘 + 账本登记 + 读取
verify    CLI：链校验与篡改演示
=======  ============================================================
"""

from .artifacts import ArtifactStore, StoredArtifact
from .models import Artifact, RunRecord, TraceEvent, canonical_json, utcnow
from .recorder import EventListener, LedgerRecorder
from .sqlite_store import SqliteLedgerStore, open_store
from .store import InMemoryLedgerStore, LedgerStore, PostgresLedgerStore

__all__ = [
    "Artifact",
    "TraceEvent",
    "RunRecord",
    "canonical_json",
    "utcnow",
    "LedgerRecorder",
    "EventListener",
    "LedgerStore",
    "InMemoryLedgerStore",
    "PostgresLedgerStore",
    "SqliteLedgerStore",
    "open_store",
    "ArtifactStore",
    "StoredArtifact",
]
