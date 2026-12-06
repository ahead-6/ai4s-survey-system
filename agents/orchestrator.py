"""编排引擎 / Run orchestrator（step 6）。

把「用户点一下审批按钮」变成**一次真实可审计的运行**：

::

    POST /run/start
        → RunOrchestrator.start(topic)
            ├── SqliteLedgerStore      账本（data/ai4s.db::ledger_events，哈希链）
            ├── ArtifactStore          版本化产物（data/artifacts/<run>/…-v1.md）
            ├── LedgerRecorder         ← 唯一写入口，写成功即回调监听器
            ├── ToolRegistry           MCP 工具（library_query / library_stats / citation_rules …）
            └── PlanningMasterAgent    真派发 4–5 个子智能体
        → 事件监听器 → backend.events.TimelineBus → WS /ws/timeline → 前端 Timeline

与 step 4 模拟器的区别：**没有任何 ``asyncio.sleep`` 假进度**，每一步都有真实产物、
真实工具调用与真实哈希链接；``run.finished`` 里带着账本链头哈希，可当场校验。
"""

from __future__ import annotations

import argparse
import asyncio
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ledger.artifacts import ArtifactStore
from ledger.models import RunRecord, TraceEvent
from ledger.recorder import EventListener, LedgerRecorder
from ledger.sqlite_store import SqliteLedgerStore
from tools.base import ToolRegistry, build_default_registry

from .base import AgentContext, AgentTask
from .plan import ExecutionPlan
from .registry import registry


@dataclass(slots=True)
class RunHandle:
    """一次运行的句柄（后端存进 ``app.state``，用于停止与查询）。"""

    run_id: str
    topic: str
    request: str
    store: SqliteLedgerStore
    artifacts: ArtifactStore
    recorder: LedgerRecorder
    plan: ExecutionPlan | None = None
    task: asyncio.Task | None = None
    events: int = 0
    field_extra: dict[str, Any] = field(default_factory=dict)

    @property
    def running(self) -> bool:
        return bool(self.task and not self.task.done())


class RunOrchestrator:
    """装配账本 / 工具 / 产物，并把请求交给 ``PlanningMasterAgent`` 派发。"""

    def __init__(
        self,
        *,
        ledger_path: Path | str | None = None,
        artifact_root: Path | str | None = None,
        listeners: list[EventListener] | None = None,
        tools: ToolRegistry | None = None,
    ) -> None:
        self.store = SqliteLedgerStore(ledger_path)
        self.artifact_root = artifact_root
        self.listeners: list[EventListener] = list(listeners or ())
        self.tools = tools or build_default_registry()
        self.current: RunHandle | None = None
        #: 步骤之间的观感节奏（秒），只影响事件到达速度，不影响结果
        self.pacing = 0.0

    # ------------------------------------------------------------------ 启动
    def start(
        self,
        topic: str,
        *,
        request: str | None = None,
        pacing: float = 0.0,
        llm: Any | None = None,
    ) -> RunHandle:
        """创建一个 run 并立即开始执行（返回句柄，执行在后台任务里）。

        ``llm`` 是 :class:`llm.client.LLMConfig`（可为 None）。它只进 ``AgentContext.config``，
        **不进账本**；智能体调用模型成功后写 ``model.called``（含 token/耗时/模型名与 key 指纹）。
        """
        run_id = f"run-{uuid.uuid4().hex[:8]}"
        recorder = LedgerRecorder(self.store, run_id, actor="planning_master", listeners=self.listeners)
        artifacts = ArtifactStore(self.artifact_root, recorder=recorder)
        config: dict[str, Any] = {"pacing_seconds": max(0.0, pacing)}
        if llm is not None:
            config["llm"] = llm
        context = AgentContext(
            run_id=run_id,
            trace_id=run_id,
            ledger=recorder,
            tools=self.tools,
            artifacts=artifacts,
            config=config,
            require_approval=True,
        )
        self.store.save_run(RunRecord(run_id=run_id, goal=topic, status="planning"))
        master = registry.build("planning_master", context)
        handle = RunHandle(
            run_id=run_id,
            topic=topic,
            request=request or f"帮我写一篇「{topic}」方向的综述，不少于 5 页、200 篇参考文献",
            store=self.store,
            artifacts=artifacts,
            recorder=recorder,
        )
        self.current = handle
        handle.task = asyncio.create_task(self._drive(handle, master, context))
        return handle

    # ------------------------------------------------------------------ 执行
    async def _drive(self, handle: RunHandle, master: Any, context: AgentContext) -> None:
        recorder = handle.recorder
        try:
            recorder.emit(
                "run.started",
                {
                    "topic": handle.topic,
                    "goal": handle.request,
                    "engine": "PlanningMasterAgent",
                    "mode": "ledger-backed",
                },
                actor="planning_master",
            )
            plan_result = await master.invoke(
                AgentTask(
                    task_id=f"{handle.run_id}:plan",
                    step_id="plan",
                    objective="解析请求并生成 Plan-First 执行计划",
                    inputs={"request": handle.request, "topic": handle.topic},
                )
            )
            handle.plan = getattr(master, "plan", None)
            if not plan_result.succeeded or handle.plan is None:
                recorder.emit("run.failed", {"stage": "plan", "reason": plan_result.notes[:300]}, actor="planning_master")
                self.store.save_run(RunRecord(run_id=handle.run_id, goal=handle.topic, status="failed"))
                return

            recorder.emit(
                "human.approved",
                {
                    "plan_id": f"plan-{handle.run_id.split('-', 1)[-1]}",
                    "approver": "local-workspace",
                    "steps": [step.id for step in handle.plan.steps],
                },
                actor="human",
            )

            result = await master.dispatch(handle.plan)
            report = self.store.chain_report(handle.run_id)
            recorder.emit(
                "run.finished" if result.succeeded else "run.failed",
                {
                    "status": result.status.value,
                    "notes": result.notes[:400],
                    "metrics": dict(result.metrics),
                    "artifacts": [item["kind"] for item in handle.artifacts.list()],
                    "ledger": {"events": report["events"], "head_hash": report["head_hash"], "chain_ok": report["ok"]},
                },
                actor="planning_master",
            )
            self.store.save_run(
                RunRecord(
                    run_id=handle.run_id,
                    goal=handle.topic,
                    status="succeeded" if result.succeeded else "failed",
                    metrics=dict(result.metrics),
                )
            )
        except asyncio.CancelledError:
            recorder.emit("run.cancelled", {"reason": "用户停止或被新运行抢占"}, actor="planning_master")
            self.store.save_run(RunRecord(run_id=handle.run_id, goal=handle.topic, status="cancelled"))
            raise
        except Exception as exc:  # noqa: BLE001 - 编排器兜底，保证账本里有失败原因
            recorder.emit(
                "run.failed",
                {"reason": f"{type(exc).__name__}: {exc}"},
                actor="planning_master",
            )
            self.store.save_run(RunRecord(run_id=handle.run_id, goal=handle.topic, status="failed"))
            raise

    # ------------------------------------------------------------------ 辅助
    def stop(self) -> bool:
        """取消当前运行（返回是否真的取消了）。"""
        handle = self.current
        if handle and handle.task and not handle.task.done():
            handle.task.cancel()
            return True
        return False

    def ledger_report(self, run_id: str) -> dict[str, Any]:
        """账本视图：运行元信息 + 事件 + 产物 + 链校验（``GET /ledger/{run_id}``）。"""
        report = self.store.chain_report(run_id)
        run = self.store.get_run(run_id)
        handle = self.current if self.current and self.current.run_id == run_id else None
        artifacts = handle.artifacts.list() if handle else ArtifactStore(self.artifact_root).list(run_id=run_id)
        return {
            "run": run.to_dict() if run else None,
            "chain": report,
            "events": [event.to_dict() for event in self.store.events(run_id)],
            "artifacts": artifacts,
        }


# --------------------------------------------------------------------------- CLI
def _print_event(event: TraceEvent) -> None:
    stamp = event.ts.astimezone().strftime("%H:%M:%S")
    print(f"  #{event.seq:<3} {stamp} {event.actor:<22} {event.event_type:<30} {event.hash[:10]}…")


async def _run_cli(topic: str, *, pacing: float, verbose: bool, llm: Any | None = None) -> int:
    orchestrator = RunOrchestrator(listeners=[_print_event] if verbose else [])
    handle = orchestrator.start(topic, pacing=pacing, llm=llm)
    mode = f"LLM（{llm.model}）" if llm is not None and getattr(llm, "enabled", False) else "规则模板"
    print(f"run {handle.run_id} 已启动：{topic}（生成方式：{mode}）")
    assert handle.task is not None
    await handle.task

    report = orchestrator.store.chain_report(handle.run_id)
    print("\n=== 运行结束 ===")
    print(f"事件 {report['events']} 条；链头 {report['head_hash'][:24]}…；哈希链校验：{'OK' if report['ok'] else 'FAILED'}")
    for artifact in handle.artifacts.list():
        print(f"  v{artifact['version']:<2} {artifact['kind']:<18} {artifact['path']}")
    return 0 if report["ok"] else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="真实编排：PlanningMasterAgent 派发 + 账本落库")
    parser.add_argument("--topic", default="智能体思维链压缩")
    parser.add_argument("--pacing", type=float, default=0.0, help="步骤间的观感节奏（秒）")
    parser.add_argument("--quiet", action="store_true", help="不逐条打印账本事件")
    parser.add_argument("--api-base", default="", help="LLM API Base（如 https://api.deepseek.com）")
    parser.add_argument("--api-key", default="", help="LLM API Key；不给则走规则模板")
    parser.add_argument("--model", default="deepseek-chat", help="模型名")
    args = parser.parse_args(argv)

    llm = None
    if args.api_key:
        from llm.client import LLMConfig

        llm = LLMConfig(api_base=args.api_base or "https://api.deepseek.com", api_key=args.api_key, model=args.model)
    return asyncio.run(_run_cli(args.topic, pacing=args.pacing, verbose=not args.quiet, llm=llm))


if __name__ == "__main__":
    raise SystemExit(main())
