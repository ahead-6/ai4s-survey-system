"""轨迹账本的数据模型 / Audit ledger data models.

对应作业2架构图中的 `LEDGER 轨迹账本`（基础设施层）。本模块只放**数据结构**，
不含任何存储实现，便于后续替换为 PostgreSQL / 事件流存储。

三个核心对象：

- ``Artifact``   版本化产物。综述写作工作流中每一份中间结果（检索式、筛选表、
                 分类表、提纲、草稿、校验报告、BibTeX）都是一个 Artifact，
                 每次重写产生新的 ``version``。
- ``TraceEvent`` 追加写（append-only）轨迹事件。一次 run 内的每个动作
                 （计划、工具调用、模型调用、产物写入、人工审批）都落一条事件。
- ``RunRecord``  一次完整编排运行的元信息，供 Timeline 视图与复现使用。

可追溯性设计（对应作业2第4节）：
    同一 run 内 ``seq`` 单调递增；``prev_hash`` 指向上一事件的 ``hash``，
    形成哈希链，任何篡改都会使 ``verify_chain()`` 失败。
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping


def utcnow() -> datetime:
    """统一使用带时区的 UTC 时间，避免账本时间戳歧义。"""
    return datetime.now(timezone.utc)


def canonical_json(payload: Mapping[str, Any] | None) -> str:
    """稳定序列化：键排序 + 紧凑分隔符，保证哈希可复算。"""
    return json.dumps(payload or {}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


@dataclass(frozen=True, slots=True)
class Artifact:
    """版本化产物 / Versioned artifact."""

    artifact_id: str
    kind: str                 # 例："search.query_plan" / "refs.bib" / "survey.draft"
    version: int              # 从 1 开始，每次修订 +1
    produced_by: str          # 产出它的智能体名（AgentSpec.name）
    run_id: str
    content_hash: str         # sha256(canonical_json(content))
    content_ref: str          # 内容存放位置：MinIO object key / DB 行 id / inline:
    created_at: datetime = field(default_factory=utcnow)
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "kind": self.kind,
            "version": self.version,
            "produced_by": self.produced_by,
            "run_id": self.run_id,
            "content_hash": self.content_hash,
            "content_ref": self.content_ref,
            "created_at": self.created_at.isoformat(),
            "metadata": dict(self.metadata),
        }


@dataclass(frozen=True, slots=True)
class TraceEvent:
    """追加写轨迹事件 / Append-only trace event."""

    event_id: str
    run_id: str
    seq: int
    ts: datetime
    actor: str                # 智能体名 / "human" / "system"
    event_type: str           # 例："run.started" / "tool.called" / "artifact.created"
    payload: Mapping[str, Any] = field(default_factory=dict)
    prev_hash: str = ""
    hash: str = ""

    def compute_hash(self) -> str:
        """事件哈希 = sha256(prev_hash + 事件全部字段的规范序列化)。"""
        body = canonical_json(
            {
                "run_id": self.run_id,
                "seq": self.seq,
                "ts": self.ts.isoformat(),
                "actor": self.actor,
                "event_type": self.event_type,
                "payload": dict(self.payload),
            }
        )
        return hashlib.sha256(f"{self.prev_hash}|{body}".encode("utf-8")).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "run_id": self.run_id,
            "seq": self.seq,
            "ts": self.ts.isoformat(),
            "actor": self.actor,
            "event_type": self.event_type,
            "payload": dict(self.payload),
            "prev_hash": self.prev_hash,
            "hash": self.hash,
        }


@dataclass(slots=True)
class RunRecord:
    """一次编排运行的元信息 / One orchestration run."""

    run_id: str
    goal: str                       # 用户自然语言请求
    status: str = "created"         # created / planning / running / succeeded / failed / cancelled
    plan_ref: str | None = None     # 执行计划 Artifact 引用
    started_at: datetime = field(default_factory=utcnow)
    ended_at: datetime | None = None
    metrics: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "goal": self.goal,
            "status": self.status,
            "plan_ref": self.plan_ref,
            "started_at": self.started_at.isoformat(),
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "metrics": dict(self.metrics),
        }
