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
from typing import Any, Mapping

from .models import Artifact, TraceEvent, canonical_json
from .store import LedgerStore

#: 单条事件 payload 的落库上限（字符），超出部分截断并标记 truncated。
MAX_PAYLOAD_CHARS = 8_000


class LedgerRecorder:
    """某个 run 下、某个 actor 视角的事件写入器。"""

    def __init__(self, store: LedgerStore, run_id: str, actor: str = "system") -> None:
        self.store = store
        self.run_id = run_id
        self.actor = actor

    # ------------------------------------------------------------------ 事件
    def emit(self, event_type: str, payload: Mapping[str, Any] | None = None, *, actor: str | None = None) -> TraceEvent:
        """写入一条事件。payload 会被截断以控制存储体积。"""
        return self.store.append(
            run_id=self.run_id,
            actor=actor or self.actor,
            event_type=event_type,
            payload=_shrink(dict(payload or {})),
        )

    def for_agent(self, agent_name: str) -> "LedgerRecorder":
        """派生一个以子智能体为 actor 的记录器（共享同一 run）。"""
        return LedgerRecorder(self.store, self.run_id, actor=agent_name)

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
