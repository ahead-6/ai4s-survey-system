"""让 LLM 生成/润色执行计划，但**结构由代码保证**。

为什么不让模型自由发挥 DAG：计划是审批对象，也是后续派发的依据。若模型给出
「文献检索 → 写作」这种漏步或环状依赖，用户点「计划审批」就是把一个坏计划放进了
账本。所以这里定死三件事：

1. **步骤集合与拓扑序由 :data:`agents.plan.SURVEY_PIPELINE` 决定**（5 步，代码里写死）；
2. 模型只负责写「这一步具体做什么」——``title`` / ``objective`` / ``acceptance``；
3. 模型返回的 JSON 只要有一条不合法（缺步骤、多了未知智能体、objective 为空），
   整份计划就弃用、退回模板（``generator="template"``），并在事件里说明原因。

这样审批的永远是「同一张图、更强的措辞」，不会出现审批 A 却执行 B。
"""

from __future__ import annotations

import json
import re
from typing import Any, Mapping, Sequence

from .client import LLMClient, LLMError, LLMReply

#: 允许出现在计划里的智能体（与 registry 一致，多余的一律丢弃）
ALLOWED_AGENTS = (
    "literature_search",
    "data_analysis",
    "method_design",
    "survey_writing",
    "citation_validation",
)

SYSTEM_PROMPT = """你是文献综述项目里的「规划智能体（PlanningMaster）」。
用户给出一个综述主题与本地文献库现状，你要为固定的 5 个子智能体分别写清楚：
- 这一步要做什么（title，≤12 个汉字）
- 具体的执行要点（objective，40–120 个汉字，要提到数据口径或产出物）
- 可验收的标准（acceptance，2–3 条短句）

固定的 5 个步骤（顺序与智能体不可更改、不可增删）：
1. literature_search  文献检索：从本地文献库按主题筛选，输出检索记录与覆盖度
2. data_analysis      分类归档：按来源类型/主题分类统计，输出统计表（图表待接入）
3. method_design      提纲设计：生成三级提纲、技术路线分类与对比矩阵
4. survey_writing     分节写作：按提纲成文，正文必须用 [编号] 标注引用
5. citation_validation 引用校验：检查编号是否存在、覆盖是否达标

只输出 JSON，形如：
{"steps":[{"agent":"literature_search","title":"...","objective":"...","acceptance":["...","..."]}, ...],
 "rationale":"一句话说明为什么这样安排"}
不要输出 Markdown 代码块、不要解释。"""


def _extract_json(text: str) -> dict[str, Any] | None:
    """容忍 ```json 包裹与前后废话，尽量抠出第一个 JSON 对象。"""
    raw = (text or "").strip()
    if not raw:
        return None
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.S)
    if fence:
        raw = fence.group(1)
    if not raw.startswith("{"):
        start, end = raw.find("{"), raw.rfind("}")
        if start < 0 or end <= start:
            return None
        raw = raw[start : end + 1]
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def _clean(text: Any, limit: int) -> str:
    value = " ".join(str(text or "").split())
    return value[:limit]


def llm_plan_payload(
    reply: LLMReply,
    *,
    pipeline: Sequence[tuple[str, str, str, str]],
    topic: str,
) -> tuple[dict[str, Any] | None, str]:
    """校验模型输出并映射回流水线步骤。

    返回 ``(payload, reason)``：``payload=None`` 表示不可用，``reason`` 是给事件看的说明。
    """
    data = _extract_json(reply.text)
    if data is None:
        return None, "模型返回的不是合法 JSON，已回退模板计划"

    items = data.get("steps")
    if not isinstance(items, list) or not items:
        return None, "模型 JSON 里没有 steps 数组，已回退模板计划"

    by_agent: dict[str, Mapping[str, Any]] = {}
    for item in items:
        if not isinstance(item, Mapping):
            continue
        agent = _clean(item.get("agent"), 40)
        if agent in ALLOWED_AGENTS and agent not in by_agent:
            by_agent[agent] = item

    missing = [agent for _, _, agent, _ in pipeline if agent not in by_agent]
    if missing:
        return None, f"模型漏了步骤（{', '.join(missing)}），已回退模板计划"

    steps: list[dict[str, Any]] = []
    for step_id, default_title, agent, default_objective in pipeline:
        item = by_agent[agent]
        objective = _clean(item.get("objective"), 240)
        if len(objective) < 8:
            return None, f"模型给 {agent} 的 objective 太短（{objective!r}），已回退模板计划"
        acceptance_raw = item.get("acceptance")
        acceptance: list[str] = []
        if isinstance(acceptance_raw, list):
            acceptance = [_clean(value, 80) for value in acceptance_raw if _clean(value, 80)][:3]
        steps.append(
            {
                "step_id": step_id,
                "agent": agent,
                "title": _clean(item.get("title"), 24) or default_title,
                "objective": objective or default_objective,
                "acceptance": acceptance,
            }
        )

    return (
        {
            "steps": steps,
            "rationale": _clean(data.get("rationale"), 200),
            "generator": "llm",
            "model": reply.model,
            "backend": reply.backend,
            "tokens": reply.total_tokens,
            "elapsed_ms": reply.elapsed_ms,
            "topic": topic,
        },
        "",
    )


async def llm_plan(
    client: LLMClient,
    *,
    pipeline: Sequence[tuple[str, str, str, str]],
    topic: str,
    library: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any] | None, str]:
    """调模型生成计划措辞；失败返回 ``(None, reason)``（调用方回退模板）。"""
    library = dict(library or {})
    user = json.dumps(
        {
            "topic": topic,
            "library": library,
            "steps": [
                {"step_id": step_id, "agent": agent, "title": title, "objective": objective}
                for step_id, title, agent, objective in pipeline
            ],
        },
        ensure_ascii=False,
    )
    try:
        reply = await client.chat(
            [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user},
            ],
            json_mode=True,
            max_tokens=1600,
            temperature=0.2,
            purpose="plan",
        )
    except LLMError as exc:
        return None, f"模型调用失败：{str(exc)[:200]}"
    return llm_plan_payload(reply, pipeline=pipeline, topic=topic)


def merge_plan(plan: Any, payload: Mapping[str, Any]) -> Any:
    """把模型措辞合并进（结构固定的）:class:`~agents.plan.ExecutionPlan`。

    只覆盖 title/objective/acceptance，不动 id、agent、depends_on —— 拓扑序因此不可能被改坏。
    """
    steps = {item["step_id"]: item for item in payload.get("steps", []) if isinstance(item, Mapping)}
    for step in plan.steps:
        item = steps.get(step.id)
        if not item:
            continue
        if item.get("title"):
            step.title = str(item["title"])
        if item.get("objective"):
            step.objective = str(item["objective"])
        if item.get("acceptance"):
            step.acceptance = tuple(str(value) for value in item["acceptance"])
    rationale = str(payload.get("rationale") or "").strip()
    if rationale:
        plan.notes = (plan.notes + "；" if plan.notes else "") + f"LLM 规划理由：{rationale}"
    return plan
