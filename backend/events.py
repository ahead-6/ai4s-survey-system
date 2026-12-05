"""进程内事件总线（step 4）：把智能体调度事件实时推给前端。

设计意图（对应作业架构图的「实时事件流」）：

- **单一写入口** ``TimelineBus.publish``：现在由演示调度器调用，P6 换成
  ``ledger.LedgerRecorder`` 写账本时，只需在同一处再调用一次，WebSocket 层不用改。
- **环形缓冲**：保留最近 ``MAX_EVENTS`` 条，供 ``GET /timeline`` 回填与
  ``/ws/timeline`` 的连接快照使用（刷新页面不丢历史）。
- **订阅者隔离**：每个 WebSocket 一个 ``asyncio.Queue``，慢消费者只会丢自己的事件，
  不会拖住发布方；队列满时丢弃最旧一条并计数。

本文件只做传输，不含任何业务规则；``seq`` 单调递增，等价于账本的 ``seq``。
"""

from __future__ import annotations

import asyncio
import itertools
from collections import deque
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

MAX_EVENTS = 500
SUBSCRIBER_QUEUE_SIZE = 256


@dataclass(slots=True)
class TimelineEvent:
    """一条时间线事件；字段与前端 ``TimelineEvent`` 类型一一对应。"""

    seq: int
    at: str  # 本地时间 HH:MM:SS，直接给 UI 显示
    ts: str  # ISO8601（带时区），用于排序与回溯
    run_id: str
    actor: str
    event_type: str
    level: str  # info | success | warn | error
    summary: str
    payload: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class TimelineBus:
    """单事件循环内的发布/订阅总线（uvicorn 单 worker 场景足够）。"""

    def __init__(self, capacity: int = MAX_EVENTS) -> None:
        self._events: deque[TimelineEvent] = deque(maxlen=capacity)
        self._subscribers: set[asyncio.Queue[TimelineEvent]] = set()
        self._seq = itertools.count(1)
        self.dropped = 0

    # ------------------------------------------------------------------ 发布
    def publish(
        self,
        *,
        actor: str,
        event_type: str,
        summary: str,
        run_id: str = "",
        level: str = "info",
        payload: dict[str, Any] | None = None,
    ) -> TimelineEvent:
        """写入一条事件并推给所有订阅者。"""
        now = datetime.now(timezone.utc).astimezone()
        event = TimelineEvent(
            seq=next(self._seq),
            at=now.strftime("%H:%M:%S"),
            ts=now.isoformat(timespec="seconds"),
            run_id=run_id,
            actor=actor,
            event_type=event_type,
            level=level,
            summary=summary,
            payload=payload or {},
        )
        self._events.append(event)

        for queue in list(self._subscribers):
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                # 慢消费者：丢掉它自己最旧的一条，保证最新事件能到达
                try:
                    queue.get_nowait()
                    queue.put_nowait(event)
                except (asyncio.QueueEmpty, asyncio.QueueFull):
                    self.dropped += 1
        return event

    # ------------------------------------------------------------------ 读取
    def recent(self, limit: int = 100) -> list[TimelineEvent]:
        """最近 ``limit`` 条（按时间正序，便于前端直接追加）。"""
        if limit <= 0:
            return []
        return list(self._events)[-limit:]

    @property
    def count(self) -> int:
        return len(self._events)

    # ------------------------------------------------------------------ 订阅
    def subscribe(self) -> asyncio.Queue[TimelineEvent]:
        queue: asyncio.Queue[TimelineEvent] = asyncio.Queue(maxsize=SUBSCRIBER_QUEUE_SIZE)
        self._subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue[TimelineEvent]) -> None:
        self._subscribers.discard(queue)

    @property
    def subscriber_count(self) -> int:
        return len(self._subscribers)
