"""账本与编排引擎的回归测试 / Ledger & orchestrator tests（step 6）。

不需要 pytest：直接 ``python -m unittest discover tests -v`` 或
``python tests/test_ledger.py``（stdlib ``unittest`` 即可跑，答辩现场也能演示）。

覆盖四件事：

1. **哈希链自洽**：追加事件 → ``seq`` 连续、``prev_hash`` 串得上、``head_hash`` 可复算；
2. **篡改必被发现**：直接改 SQLite 里某条事件的 payload → ``verify_chain`` 返回 broken；
3. **产物版本号**：同 kind 连续保存 → v1/v2/v3；换进程（新 store 实例）不覆盖旧版本；
4. **端到端真实编排**：``RunOrchestrator`` 跑完整链路 → 账本 OK + 5 个 step 产物齐全
   + ``survey.draft`` 真的有 v1→v2 + 时间线回调收到的 seq 与账本一致。
"""

from __future__ import annotations

import asyncio
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

# ``python tests/test_ledger.py`` 时把仓库根目录加进 sys.path（免设置 PYTHONPATH）
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ledger.artifacts import ArtifactStore
from ledger.recorder import LedgerRecorder
from ledger.sqlite_store import SqliteLedgerStore


class LedgerChainTest(unittest.TestCase):
    """哈希链的构造与校验。"""

    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="ai4s-ledger-")
        self.store = SqliteLedgerStore(Path(self.tmp) / "ledger.db")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_seq_prev_hash_and_verify(self) -> None:
        """seq 连续、prev_hash 首尾相连、verify_chain 通过。"""
        events = [self.store.append(run_id="run-test", actor="master", event_type="run.started", payload={"i": i}) for i in range(5)]
        self.assertEqual([event.seq for event in events], [1, 2, 3, 4, 5])
        self.assertEqual(events[0].prev_hash, "")
        for previous, current in zip(events, events[1:]):
            self.assertEqual(current.prev_hash, previous.hash, "prev_hash 必须等于上一条的 hash")

        report = self.store.chain_report("run-test")
        self.assertTrue(report["ok"], f"链校验应通过：{report['broken']}")
        self.assertEqual(report["events"], 5)
        self.assertEqual(report["head_hash"], events[-1].hash)

    def test_same_payload_differs_by_seq(self) -> None:
        """同样的 payload 在不同 seq 下哈希必须不同（防「复制粘贴伪造」）。"""
        first = self.store.append(run_id="run-test", actor="a", event_type="agent.started", payload={"x": 1})
        second = self.store.append(run_id="run-test", actor="a", event_type="agent.started", payload={"x": 1})
        self.assertNotEqual(first.hash, second.hash)

    def test_tamper_is_detected(self) -> None:
        """改掉一条事件 → 校验必须报 broken，且给出存储哈希与重算哈希。"""
        for i in range(4):
            self.store.append(run_id="run-tamper", actor="a", event_type="tool.called", payload={"i": i})

        conn = sqlite3.connect(self.store.path)
        try:
            conn.execute(
                "UPDATE ledger_events SET payload = ? WHERE run_id = ? AND seq = 2",
                (json.dumps({"i": 999}), "run-tamper"),
            )
            conn.commit()
        finally:
            conn.close()

        report = self.store.chain_report("run-tamper")
        self.assertFalse(report["ok"], "被改动的账本不能通过校验")
        self.assertEqual(len(report["broken"]), 1)
        self.assertEqual(report["broken"][0]["seq"], 2)
        self.assertNotEqual(report["broken"][0]["stored_hash"], report["broken"][0]["recomputed_hash"])

    def test_delete_event_is_detected(self) -> None:
        """删掉中间一条事件 → seq 断档，后续 prev_hash 对不上。"""
        for i in range(4):
            self.store.append(run_id="run-gap", actor="a", event_type="agent.finished", payload={"i": i})
        conn = sqlite3.connect(self.store.path)
        try:
            conn.execute("DELETE FROM ledger_events WHERE run_id = ? AND seq = 2", ("run-gap",))
            conn.commit()
        finally:
            conn.close()
        report = self.store.chain_report("run-gap")
        self.assertFalse(report["ok"])


class ArtifactVersionTest(unittest.TestCase):
    """产物版本号与落盘。"""

    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="ai4s-artifact-")
        self.root = Path(self.tmp) / "artifacts"
        self.store = SqliteLedgerStore(Path(self.tmp) / "ledger.db")
        self.recorder = LedgerRecorder(self.store, "run-art", actor="survey_writing")
        self.artifacts = ArtifactStore(self.root, recorder=self.recorder)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_versions_increment_and_persist(self) -> None:
        """同 kind 三次保存 → v1/v2/v3；新实例（模拟重启）继续 v4，不覆盖旧文件。"""
        first = self.artifacts.save(kind="survey.draft", content="第一版", produced_by="survey_writing")
        second = self.artifacts.save(kind="survey.draft", content="第二版", produced_by="survey_writing")
        third = self.artifacts.save(kind="survey.draft", content="第三版", produced_by="survey_writing")
        self.assertEqual([first.version, second.version, third.version], [1, 2, 3])
        self.assertNotEqual(first.content_hash, second.content_hash)

        restarted = ArtifactStore(self.root, recorder=self.recorder)
        fourth = restarted.save(kind="survey.draft", content="第四版", produced_by="survey_writing")
        self.assertEqual(fourth.version, 4)
        self.assertEqual(restarted.latest("survey.draft").version, 4)
        self.assertTrue(Path(fourth.rel_path).exists())
        # 旧版本文件仍在（可追溯）
        self.assertTrue(Path(first.rel_path).exists())

    def test_artifact_event_has_kind_and_version(self) -> None:
        """``artifact.created`` 事件必须带 kind/version/path，前端据此渲染产物卡。"""
        self.artifacts.save(kind="outline", content={"sections": []}, produced_by="method_design")
        created = [event for event in self.store.events("run-art") if event.event_type == "artifact.created"]
        self.assertEqual(len(created), 1)
        payload = created[0].payload
        self.assertEqual(payload["kind"], "outline")
        self.assertEqual(payload["version"], 1)
        self.assertTrue(payload["path"].endswith(".json"))


class OrchestratorEndToEndTest(unittest.TestCase):
    """真实链路：一条 ``POST /run/start`` 背后发生的事。"""

    def test_full_run(self) -> None:
        from agents.orchestrator import RunOrchestrator

        tmp = tempfile.mkdtemp(prefix="ai4s-e2e-")
        root = Path(tmp) / "artifacts"
        seen: list[tuple[int, str, str]] = []

        def listener(event) -> None:
            seen.append((event.seq, event.event_type, event.hash))

        orchestrator = RunOrchestrator(
            ledger_path=Path(tmp) / "ledger.db",
            artifact_root=root,
            listeners=[listener],
        )

        async def _drive() -> None:
            handle_async = orchestrator.start("智能体思维链压缩")
            self.assertIsNotNone(handle_async.task)
            await asyncio.shield(handle_async.task)

        asyncio.run(_drive())
        handle = orchestrator.current
        assert handle is not None

        report = orchestrator.store.chain_report(handle.run_id)
        self.assertTrue(report["ok"], f"链校验应通过：{report['broken']}")
        self.assertGreater(report["events"], 30, "一次完整运行应产生 30 条以上事件")

        kinds = {event.event_type for event in orchestrator.store.events(handle.run_id)}
        for required in (
            "run.started",
            "plan.created",
            "human.approved",
            "plan.step.scheduled",
            "agent.started",
            "tool.called",
            "artifact.created",
            "agent.finished",
            "run.finished",
        ):
            self.assertIn(required, kinds, f"缺少事件类型：{required}")

        saved = {item["kind"]: item for item in handle.artifacts.list()}
        for kind in ("plan.execution", "search.records", "stats.tables", "outline", "survey.draft", "validation.report"):
            self.assertIn(kind, saved, f"缺少产物：{kind}")
        self.assertEqual(saved["survey.draft"]["version"], 2, "草稿应经历 v1 → v2（引用覆盖补全）")

        draft_path = Path(saved["survey.draft"]["path"])
        draft = draft_path.read_text(encoding="utf-8")
        self.assertIn("[", draft, "草稿里应有 [n] 引用标记")
        self.assertGreater(len(draft), 3000, "草稿应有实质内容（≥3000 字符）")

        stats = json.loads(Path(saved["validation.stats"]["path"]).read_text(encoding="utf-8"))
        self.assertGreater(stats["cited"], 100, "引用校验应覆盖绝大部分文献")
        self.assertEqual(stats["errors"], 0, "真实文献不应产生 error 级引用问题")

        # 监听器（= WebSocket 发布点）收到的 seq 必须与账本完全一致
        ledger_seqs = [event.seq for event in orchestrator.store.events(handle.run_id)]
        self.assertEqual([seq for seq, _, _ in seen], ledger_seqs, "时间线事件必须与账本一一对应")

        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
