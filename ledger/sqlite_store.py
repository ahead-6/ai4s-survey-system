"""SQLite 账本存储 / Persistent ledger store.

``InMemoryLedgerStore`` 适合单元测试与预览，但**进程一重启哈希链就没了**，
这跟「不可篡改、可追溯」的要求不符。本模块把账本落到与文献表同一个 SQLite
文件（``data/ai4s.db``）的两张表里：

=====================  ============================================================
表                     作用
=====================  ============================================================
``ledger_runs``        一次运行的元信息（goal / status / started_at / metrics）
``ledger_events``      append-only 事件流，``(run_id, seq)`` 唯一，含 ``prev_hash``/``hash``
=====================  ============================================================

写入约定（与 ``InMemoryLedgerStore`` 完全同语义）：

1. ``seq`` 在同一个 ``run_id`` 内从 1 单调递增，取 ``MAX(seq)+1``，靠唯一索引兜底；
2. ``prev_hash`` 取该 run 上一条事件的 ``hash``，首条为 ``""``；
3. ``hash = sha256(prev_hash | 规范化 JSON(seq/ts/actor/event_type/payload))``；
4. 只追加，不更新、不删除 —— 想"改数据"只能新增一条更正事件（校验时哈希链会暴露篡改）。

并发：进程内用 ``threading.Lock`` 串行化写入；多进程/多 worker 部署需换成
``BEGIN IMMEDIATE`` 事务或 Postgres（见 ``store.py::PostgresLedgerStore`` 的 TODO）。
"""

from __future__ import annotations

import contextlib
import json
import sqlite3
import threading
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Iterable, Sequence

from .models import RunRecord, TraceEvent, canonical_json, utcnow
from .store import LedgerStore

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEDGER_DB = REPO_ROOT / "data" / "ai4s.db"

LEDGER_SCHEMA = """
CREATE TABLE IF NOT EXISTS ledger_runs (
    run_id      TEXT PRIMARY KEY,
    goal        TEXT NOT NULL,
    status      TEXT NOT NULL,
    plan_ref    TEXT,
    started_at  TEXT NOT NULL,
    ended_at    TEXT,
    metrics     TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS ledger_events (
    event_id    TEXT PRIMARY KEY,
    run_id      TEXT NOT NULL,
    seq         INTEGER NOT NULL,
    ts          TEXT NOT NULL,
    actor       TEXT NOT NULL,
    event_type  TEXT NOT NULL,
    payload     TEXT NOT NULL DEFAULT '{}',
    prev_hash   TEXT NOT NULL DEFAULT '',
    hash        TEXT NOT NULL,
    UNIQUE (run_id, seq)
);

CREATE INDEX IF NOT EXISTS idx_ledger_events_run ON ledger_events(run_id, seq);
CREATE INDEX IF NOT EXISTS idx_ledger_events_type ON ledger_events(event_type);
"""


class SqliteLedgerStore:
    """把 ``TraceEvent`` 追加进 SQLite，并支持链校验与历史回放。"""

    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path else DEFAULT_LEDGER_DB
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        with self._session() as conn:
            conn.executescript(LEDGER_SCHEMA)

    # ------------------------------------------------------------------ 连接
    @contextlib.contextmanager
    def _session(self) -> Iterator[sqlite3.Connection]:
        """短连接会话：退出时关闭连接（``with conn`` 只提交不关闭，会漏句柄）。"""
        conn = self._connect()
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    # ------------------------------------------------------------------ 写入
    def append(
        self,
        *,
        run_id: str,
        actor: str,
        event_type: str,
        payload: dict | None = None,
    ) -> TraceEvent:
        """追加一条事件并返回带 ``seq`` / ``hash`` 的完整事件。"""
        with self._lock, self._session() as conn:
            row = conn.execute(
                "SELECT seq, hash FROM ledger_events WHERE run_id = ? ORDER BY seq DESC LIMIT 1",
                (run_id,),
            ).fetchone()
            seq = int(row["seq"]) + 1 if row else 1
            prev_hash = str(row["hash"]) if row else ""

            draft = TraceEvent(
                event_id=str(uuid.uuid4()),
                run_id=run_id,
                seq=seq,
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
            conn.execute(
                """
                INSERT INTO ledger_events
                    (event_id, run_id, seq, ts, actor, event_type, payload, prev_hash, hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_id,
                    event.run_id,
                    event.seq,
                    event.ts.isoformat(),
                    event.actor,
                    event.event_type,
                    canonical_json(dict(event.payload)),
                    event.prev_hash,
                    event.hash,
                ),
            )
            conn.commit()
            return event

    # ------------------------------------------------------------------ 读取
    def events(self, run_id: str, *, since_seq: int = 0) -> Sequence[TraceEvent]:
        with self._session() as conn:
            rows = conn.execute(
                "SELECT * FROM ledger_events WHERE run_id = ? AND seq > ? ORDER BY seq",
                (run_id, since_seq),
            ).fetchall()
        return [_row_to_event(row) for row in rows]

    def count(self, run_id: str | None = None) -> int:
        with self._session() as conn:
            if run_id:
                row = conn.execute("SELECT COUNT(*) AS n FROM ledger_events WHERE run_id = ?", (run_id,)).fetchone()
            else:
                row = conn.execute("SELECT COUNT(*) AS n FROM ledger_events").fetchone()
        return int(row["n"]) if row else 0

    def last_run_id(self) -> str | None:
        """最近一次有事件的 run（用于服务重启后回填 Timeline）。"""
        with self._session() as conn:
            row = conn.execute(
                "SELECT run_id FROM ledger_events ORDER BY rowid DESC LIMIT 1"
            ).fetchone()
        return str(row["run_id"]) if row else None

    def iter_all_events(self) -> Iterable[TraceEvent]:
        with self._session() as conn:
            rows = conn.execute("SELECT * FROM ledger_events ORDER BY run_id, seq").fetchall()
        return [_row_to_event(row) for row in rows]

    # ------------------------------------------------------------------ 校验
    def verify_chain(self, run_id: str) -> bool:
        """重算整条链：任何一行被改、被删、被插队都会返回 False。"""
        prev = ""
        for event in self.events(run_id):
            if event.prev_hash != prev:
                return False
            if event.compute_hash() != event.hash:
                return False
            prev = event.hash
        return True

    def chain_report(self, run_id: str) -> dict[str, Any]:
        """给 ``/ledger/{run_id}`` 与 ``python -m ledger.verify`` 用的详细报告。"""
        events = list(self.events(run_id))
        prev = ""
        broken: list[dict[str, Any]] = []
        for event in events:
            recomputed = event.compute_hash()
            if event.prev_hash != prev or recomputed != event.hash:
                broken.append(
                    {
                        "seq": event.seq,
                        "event_type": event.event_type,
                        "stored_hash": event.hash,
                        "recomputed_hash": recomputed,
                        "prev_hash_ok": event.prev_hash == prev,
                    }
                )
            prev = event.hash
        first = events[0] if events else None
        last = events[-1] if events else None
        return {
            "run_id": run_id,
            "events": len(events),
            "ok": not broken,
            "first_seq": first.seq if first else 0,
            "last_seq": last.seq if last else 0,
            "head_hash": last.hash if last else "",
            "broken": broken,
        }

    # ------------------------------------------------------------------ 运行元信息
    def save_run(self, record: RunRecord) -> None:
        with self._lock, self._session() as conn:
            conn.execute(
                """
                INSERT INTO ledger_runs (run_id, goal, status, plan_ref, started_at, ended_at, metrics)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(run_id) DO UPDATE SET
                    status = excluded.status,
                    plan_ref = excluded.plan_ref,
                    ended_at = excluded.ended_at,
                    metrics = excluded.metrics
                """,
                (
                    record.run_id,
                    record.goal,
                    record.status,
                    record.plan_ref,
                    record.started_at.isoformat(),
                    record.ended_at.isoformat() if record.ended_at else None,
                    canonical_json(dict(record.metrics)),
                ),
            )
            conn.commit()

    def get_run(self, run_id: str) -> RunRecord | None:
        with self._session() as conn:
            row = conn.execute("SELECT * FROM ledger_runs WHERE run_id = ?", (run_id,)).fetchone()
        if row is None:
            return None
        from datetime import datetime

        return RunRecord(
            run_id=str(row["run_id"]),
            goal=str(row["goal"]),
            status=str(row["status"]),
            plan_ref=row["plan_ref"],
            started_at=datetime.fromisoformat(str(row["started_at"])),
            ended_at=datetime.fromisoformat(str(row["ended_at"])) if row["ended_at"] else None,
            metrics=json.loads(row["metrics"] or "{}"),
        )

    def list_runs(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._session() as conn:
            rows = conn.execute(
                """
                SELECT r.*, (SELECT COUNT(*) FROM ledger_events e WHERE e.run_id = r.run_id) AS events
                FROM ledger_runs r ORDER BY r.started_at DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            {
                "run_id": row["run_id"],
                "goal": row["goal"],
                "status": row["status"],
                "started_at": row["started_at"],
                "ended_at": row["ended_at"],
                "events": int(row["events"] or 0),
                "metrics": json.loads(row["metrics"] or "{}"),
            }
            for row in rows
        ]


def _row_to_event(row: sqlite3.Row) -> TraceEvent:
    from datetime import datetime

    return TraceEvent(
        event_id=str(row["event_id"]),
        run_id=str(row["run_id"]),
        seq=int(row["seq"]),
        ts=datetime.fromisoformat(str(row["ts"])),
        actor=str(row["actor"]),
        event_type=str(row["event_type"]),
        payload=json.loads(row["payload"] or "{}"),
        prev_hash=str(row["prev_hash"]),
        hash=str(row["hash"]),
    )


def open_store(path: Path | str | None = None) -> LedgerStore:
    """工厂：默认返回 SQLite 存储（可用 ``AI4S_LEDGER_DB`` 覆盖路径）。"""
    import os

    return SqliteLedgerStore(Path(os.getenv("AI4S_LEDGER_DB")) if os.getenv("AI4S_LEDGER_DB") else path)
