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
