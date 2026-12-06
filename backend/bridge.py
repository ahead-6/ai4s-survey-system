"""账本 → 时间线 桥接 / Ledger-to-timeline bridge（step 6）。

这是「Timeline 事件流的发布点」唯一来源：``LedgerRecorder.emit()`` 落库成功后会回调
本模块，由它把 ``TraceEvent`` 翻译成前端需要的 ``TimelineEvent``（含中文摘要与 level）。

这样做的好处（答辩可以直接讲）：

1. **时间线不可伪造** —— 屏幕上看到的每条事件都能在 ``ledger_events`` 表里按 ``seq``
   找到，并可用 ``python -m ledger.verify`` 复算哈希；
2. **表现与事实解耦** —— 账本只存事实（actor / event_type / payload），
   中文摘要、颜色等级属于展示层，换 UI 不影响账本；
3. **回放免费** —— 服务重启后 ``replay_into_bus()`` 能把上一次 run 的事件重新灌进时间线。
"""

from __future__ import annotations

from typing import Any, Callable, Mapping

from agents.registry import registry
from backend.events import TimelineBus
from ledger.models import TraceEvent
from ledger.sqlite_store import SqliteLedgerStore

#: 事件类型 → 前端颜色等级（info / success / warn / error）
_LEVEL: dict[str, str] = {
    "run.started": "info",
    "run.finished": "success",
    "run.failed": "error",
    "run.cancelled": "warn",
    "plan.created": "success",
    "plan.revised": "warn",
    "plan.blocked": "error",
    "human.approved": "info",
    "plan.step.scheduled": "info",
    "plan.step.finished": "success",
    "agent.started": "info",
    "agent.finished": "success",
    "agent.failed": "error",
    "agent.blocked": "warn",
    "agent.degraded": "warn",
    "tool.called": "info",
    "artifact.created": "success",
    "model.called": "info",
    "model.failed": "warn",
}


def _display(agent_name: str) -> str:
    """智能体中文名（找不到就退回英文名，不抛异常）。"""
    try:
        for spec in registry.specs():
            if spec.name == agent_name:
                return spec.display_name.split(" / ")[0]
    except Exception:  # noqa: BLE001 - 展示层降级
        pass
    return agent_name


class LedgerTimelineBridge:
    """把账本事件转成时间线事件（可注册为 ``LedgerRecorder`` 的监听器）。"""

    def __init__(self, bus: TimelineBus) -> None:
        self.bus = bus

    # ------------------------------------------------------------------ 监听器入口
    def __call__(self, event: TraceEvent) -> None:
        self.publish(event)

    def publish(self, event: TraceEvent, *, replay: bool = False) -> None:
        payload = dict(event.payload)
        if replay:
            payload["replay"] = True
        payload.setdefault("ledger_seq", event.seq)
        payload.setdefault("hash", event.hash[:16])
        self.bus.publish(
            actor=event.actor,
            event_type=event.event_type,
            summary=self.summarize(event),
            run_id=event.run_id,
            level=_LEVEL.get(event.event_type, "info"),
            payload=payload,
        )

    # ------------------------------------------------------------------ 摘要
    def summarize(self, event: TraceEvent) -> str:
        """中文摘要（信息量适中：前端 Timeline 一行能读完）。"""
        p: Mapping[str, Any] = event.payload
        kind = event.event_type

        if kind == "run.started":
            return f"开始执行「{p.get('topic', '')}」· 引擎 {p.get('engine', 'PlanningMasterAgent')}"
        if kind == "plan.created":
            steps = p.get("steps") or []
            return f"生成 {len(steps)} 步计划（DAG 校验通过，已登记产物 v{p.get('version', 1)}）"
        if kind == "human.approved":
            return "计划审批通过（用户点击「计划审批」，事件由 human 写入账本）"
        if kind == "plan.step.scheduled":
            return f"{p.get('step_id')} → {p.get('agent')}（{p.get('index')}/{p.get('total')}）{p.get('title', '')}"
        if kind == "plan.step.finished":
            notes = str(p.get("notes") or "").strip()
            return f"{p.get('step_id')} {p.get('status')}" + (f"：{notes[:70]}" if notes else "")
        if kind == "plan.blocked":
            return f"{p.get('step_id')} 阻塞：{str(p.get('reason', ''))[:80]}"
        if kind == "plan.revised":
            return f"计划重规划 v{p.get('version')}：重置 {', '.join(p.get('reset') or [])}"
        if kind == "agent.started":
            return f"{_display(event.actor)}开始：{str(p.get('objective', ''))[:70]}"
        if kind == "agent.finished":
            return f"{_display(event.actor)}完成（{p.get('status', 'succeeded')}）"
        if kind == "agent.failed":
            return f"{_display(event.actor)}失败：{str(p.get('error', ''))[:100]}"
        if kind == "agent.blocked":
            return f"{_display(event.actor)}被阻塞：{str(p.get('problems') or p.get('reason') or '')[:90]}"
        if kind == "agent.degraded":
            return f"{_display(event.actor)}降级：{str(p.get('reason', ''))[:90]}"
        if kind == "agent.unimplemented":
            return f"{_display(event.actor)}未实现：{str(p.get('reason', ''))[:80]}"
        if kind == "tool.called":
            return f"{p.get('tool')}（{_args_brief(p.get('args'))}）→ {'成功' if p.get('ok', True) else '失败'}"
        if kind == "model.called":
            tokens = p.get("total_tokens")
            detail = f"{tokens} tokens" if tokens else f"{p.get('chars', '?')} 字"
            return (
                f"模型调用 {p.get('model', 'LLM')}（{p.get('purpose', '')}）"
                f"→ {detail}，{p.get('elapsed_ms', '?')}ms，backend={p.get('backend', '?')}"
            )
        if kind == "model.failed":
            return f"模型调用失败（{p.get('purpose', '')}）：{str(p.get('error', ''))[:90]}"
        if kind == "artifact.created":
            return f"{p.get('kind')} v{p.get('version')} 已产出：{p.get('path') or p.get('content_hash', '')[:12]}"
        if kind == "run.finished":
            ledger = p.get("ledger") or {}
            return (
                f"运行完成：{str(p.get('notes', ''))[:80]}"
                f"｜账本 {ledger.get('events', '?')} 条，链校验 {'OK' if ledger.get('chain_ok') else 'FAILED'}"
            )
        if kind == "run.failed":
            return f"运行失败：{str(p.get('reason') or p.get('notes') or '')[:100]}"
        if kind == "run.cancelled":
            return f"运行已取消：{str(p.get('reason', ''))[:60]}"

        # 智能体私有事件（如 agent.method_design.taxonomy.built）：只显示后缀 + 关键计数
        tail = kind.split(".", 2)[-1] if kind.startswith("agent.") else kind
        counts = ", ".join(f"{key}={value}" for key, value in list(p.items())[:3] if isinstance(value, (int, str)))
        return f"{_display(event.actor)} · {tail}" + (f"（{counts[:60]}）" if counts else "")


def _args_brief(args: Any) -> str:
    if not isinstance(args, dict):
        return "—"
    parts = [f"{key}={value}" for key, value in list(args.items())[:3]]
    text = ", ".join(str(part) for part in parts)
    return text if len(text) <= 60 else text[:57] + "…"


def replay_into_bus(store: SqliteLedgerStore, bus: TimelineBus, run_id: str | None = None) -> int:
    """服务重启后把上一次 run 的事件回放进时间线（前端刷新不丢历史）。"""
    target = run_id or store.last_run_id()
    if not target:
        return 0
    bridge = LedgerTimelineBridge(bus)
    events = list(store.events(target))
    for event in events:
        bridge.publish(event, replay=True)
    return len(events)


#: 便于在 ``lifespan`` 里一行装配
def make_listener(bus: TimelineBus) -> Callable[[TraceEvent], None]:
    return LedgerTimelineBridge(bus)
