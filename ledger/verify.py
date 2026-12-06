"""账本校验命令行 / Ledger verification CLI.

答辩时用来证明「哈希链真的能抓篡改」，不需要打开 sqlite 客户端：

::

    python -m ledger.verify --list                      # 列出最近的 run
    python -m ledger.verify                             # 校验最近一次 run
    python -m ledger.verify --run run-1a2b3c4d          # 校验指定 run（逐条打印）
    python -m ledger.verify --tamper-demo               # 复制库→改一条→再校验（演示失败）

``--tamper-demo`` 只在**临时副本**上动手，不会污染真实账本。
"""

from __future__ import annotations

import argparse
import json
import shutil
import sqlite3
import tempfile
from pathlib import Path

from .sqlite_store import SqliteLedgerStore


def _print_report(store: SqliteLedgerStore, run_id: str, *, verbose: bool) -> int:
    report = store.chain_report(run_id)
    if verbose:
        for event in store.events(run_id):
            print(
                f"  #{event.seq:<3} {event.ts.strftime('%H:%M:%S')} "
                f"{event.actor:<22} {event.event_type:<28} {event.hash[:12]}…"
            )
    print(f"run {run_id}：{report['events']} 条事件，seq {report['first_seq']}–{report['last_seq']}")
    print(f"链头哈希：{report['head_hash'][:32]}…")
    if report["ok"]:
        print("哈希链校验：OK（无篡改）")
        return 0
    print("哈希链校验：FAILED")
    for item in report["broken"]:
        print(f"  ! seq {item['seq']} {item['event_type']}：存储 {item['stored_hash'][:16]}… ≠ 重算 {item['recomputed_hash'][:16]}…")
    return 1


def tamper_demo(source: Path) -> int:
    """在数据库副本上改一条既有事件的 payload，证明链校验会失败。"""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "tampered.db"
        shutil.copy2(source, copy)
        conn = sqlite3.connect(copy)
        try:
            row = conn.execute(
                "SELECT run_id, seq, payload FROM ledger_events ORDER BY rowid LIMIT 1"
            ).fetchone()
            if row is None:
                print("账本为空，先跑一次 /run/start 再演示")
                return 1
            run_id, seq, payload = row
            data = json.loads(payload or "{}")
            data["_tampered"] = "攻击者在第 1 条事件里塞了一个字段"
            conn.execute(
                "UPDATE ledger_events SET payload = ? WHERE run_id = ? AND seq = ?",
                (json.dumps(data, ensure_ascii=False, sort_keys=True), run_id, seq),
            )
            conn.commit()
        finally:
            conn.close()

        store = SqliteLedgerStore(copy)
        print(f"[演示] 已把 {run_id} 的 seq={seq} 事件的 payload 改掉一个字段（仅临时副本）")
        return _print_report(store, run_id, verbose=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="校验轨迹账本的哈希链")
    parser.add_argument("--db", help="账本数据库路径（默认 data/ai4s.db）")
    parser.add_argument("--run", help="run_id（默认最近一次）")
    parser.add_argument("--list", action="store_true", help="只列出最近的 run")
    parser.add_argument("--quiet", action="store_true", help="不逐条打印事件")
    parser.add_argument("--tamper-demo", action="store_true", help="在临时副本上演示篡改检测")
    args = parser.parse_args(argv)

    store = SqliteLedgerStore(Path(args.db) if args.db else None)

    if args.list:
        runs = store.list_runs(limit=20)
        if not runs:
            print("账本还没有任何 run：先调用 POST /run/start 或 python -m agents.orchestrator")
            return 0
        for item in runs:
            print(f"{item['run_id']:<20} {item['started_at']} {item['status']:<10} {item['events']:>3} 条  {item['goal']}")
        return 0

    if args.tamper_demo:
        return tamper_demo(store.path)

    run_id = args.run or store.last_run_id()
    if not run_id:
        print("账本还没有任何 run：先调用 POST /run/start 或 python -m agents.orchestrator")
        return 1
    return _print_report(store, run_id, verbose=not args.quiet)


if __name__ == "__main__":
    raise SystemExit(main())
