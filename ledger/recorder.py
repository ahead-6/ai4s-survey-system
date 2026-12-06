"""账本记录器 / Ledger recorder.

智能体不直接碰存储，只通过 ``LedgerRecorder`` 写事件。这样：
1. 所有事件自动带上 run_id / actor / 统一字段，前端 Timeline 可以直接渲染；
2. 换存储（内存 → PostgreSQL）时智能体代码零改动；
3. 便于统一加采样、脱敏（如 DOI、API key）与体积截断。

事件命名规范（点分两级）::

    run.started | run.finished | run.failed
    plan.created | plan.step.scheduled | plan.step.finished
    agent.started | agent.finished | agent.blocked
    tool.called | tool.failed
    model.called
    artifact.created
    human.approved | human.rejected
"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any, Callable, Mapping

from .models import Artifact, TraceEvent, canonical_json
from .store import LedgerStore

#: 单条事件 payload 的落库上限（字符），超出部分截断并标记 truncated。
MAX_PAYLOAD_CHARS = 8_000

#: 事件监听器签名：账本写成功后回调（前端 Timeline / 日志 / 监控都挂在这里）。
EventListener = Callable[[TraceEvent], None]


class LedgerRecorder:
    """某个 run 下、某个 actor 视角的事件写入器。

    step 6 起 ``emit()`` 是**唯一写入口**：事件落库成功后再通知监听器
    （``backend/bridge.py`` 用它把事件推给 WebSocket），因此时间线的每一条
    都能在账本里逐条核对 ``seq`` / ``hash`` —— 这是「Timeline 不可伪造」的来源。
    """

    def __init__(
        self,
        store: LedgerStore,
        run_id: str,
        actor: str = "system",
        listeners: list[EventListener] | None = None,
    ) -> None:
        self.store = store
        self.run_id = run_id
        self.actor = actor
        self._listeners: list[EventListener] = list(listeners or ())

    # ------------------------------------------------------------------ 监听器
    def add_listener(self, listener: EventListener) -> None:
        """注册事件监听器（账本写成功后按注册顺序回调）。"""
        self._listeners.append(listener)

    # ------------------------------------------------------------------ 事件
    def emit(self, event_type: str, payload: Mapping[str, Any] | None = None, *, actor: str | None = None) -> TraceEvent:
        """写入一条事件，通知监听器，返回账本事件（含 seq / hash）。"""
        event = self.store.append(
            run_id=self.run_id,
            actor=actor or self.actor,
            event_type=event_type,
            payload=_shrink(dict(payload or {})),
        )
        for listener in self._listeners:
            try:
                listener(event)
            except Exception:  # noqa: BLE001 - 监听器故障绝不能影响账本写入
                continue
        return event

    def for_agent(self, agent_name: str) -> "LedgerRecorder":
        """派生一个以子智能体为 actor 的记录器（共享同一 run 与监听器）。"""
        return LedgerRecorder(self.store, self.run_id, actor=agent_name, listeners=self._listeners)

    # ------------------------------------------------------------------ 产物
    def register_artifact(
        self,
        *,
        kind: str,
        content: Mapping[str, Any] | str,
        produced_by: str,
        version: int = 1,
        content_ref: str | None = None,
        metadata: Mapping[str, Any] | None = None,
    ) -> Artifact:
        """登记一个版本化产物，并自动写 ``artifact.created`` 事件。

        TODO(P4): ``content_ref`` 改为写入 MinIO 后返回的 object key；
        当前用 ``inline:sha256`` 表示内容未外置。
        """
        body = content if isinstance(content, str) else canonical_json(content)
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        artifact = Artifact(
            artifact_id=str(uuid.uuid4()),
            kind=kind,
            version=version,
            produced_by=produced_by,
            run_id=self.run_id,
            content_hash=digest,
            content_ref=content_ref or f"inline:{digest[:16]}",
            metadata=metadata or {},
        )
        self.emit(
            "artifact.created",
            {
                "artifact_id": artifact.artifact_id,
                "kind": artifact.kind,
                "version": artifact.version,
                "produced_by": artifact.produced_by,
                "content_hash": artifact.content_hash,
                "path": artifact.content_ref,
                "size": int((metadata or {}).get("size") or len(body.encode("utf-8"))),
                "ext": str((metadata or {}).get("ext") or ""),
            },
            actor=produced_by,
        )
        return artifact


def _shrink(payload: dict[str, Any]) -> dict[str, Any]:
    """把过大的字段替换为摘要，保证账本可读且体积可控。"""
    for key, value in list(payload.items()):
        if isinstance(value, str) and len(value) > MAX_PAYLOAD_CHARS:
            payload[key] = value[:MAX_PAYLOAD_CHARS] + f"...[truncated,{len(value)} chars]"
        elif isinstance(value, (list, dict)):
            text = canonical_json(value) if isinstance(value, dict) else str(value)
            if len(text) > MAX_PAYLOAD_CHARS:
                payload[key] = {"_truncated": True, "_chars": len(text)}
    return payload
