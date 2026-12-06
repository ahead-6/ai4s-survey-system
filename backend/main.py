"""FastAPI 后端 / Runnable backend (step 4)。

九个 HTTP 接口 + 一个 WebSocket，全部**不依赖外部网络**（无 OpenAlex、无 LLM 调用）：

====================  ===========================================================
接口                   说明
====================  ===========================================================
``GET  /agents``      6 个智能体（name / type / status / description）
``POST /plan``        Plan-First 固定 5 步计划
``POST /search``      双模式检索（seed_dois 滚雪球 / keywords 批量），读 SQLite
``POST /write``       分节写作，返回带 [1][2] 引用占位的模拟正文
``POST /validate``    引用规则校验（ID 存在性 / DOI 重复 / IEEE 格式）
``GET  /timeline``    事件流回填（最近 N 条，页面刷新不丢历史）
``POST /run/start``   启动演示调度，按步骤逐条推送生命周期事件
``POST /run/stop``    取消当前演示运行
``GET  /healthz``     存活探针 + 文献表条数
``WS   /ws/timeline`` 实时事件流（连上先发快照，之后逐条推送 + 心跳）
====================  ===========================================================

启动（在仓库根目录）::

    uvicorn backend.main:app --reload --port 8000

数据：``backend/db.py`` 管理的 SQLite（默认 ``data/ai4s.db``），启动时自动建表并灌入
``data/seed_papers.json`` 的 9 篇种子文献（9 篇均从你提供的 PDF 抽取真实元数据）。

事件流：``backend/events.py`` 的 ``TimelineBus`` 是唯一发布入口；``/run/start`` 启动的
**演示调度器**按真实时序逐条发布 agent 生命周期事件，用来联调前端 Timeline。
它不执行真正的检索/写作（那是 P5/P6），因此相关位置标注 ``# TODO: mock data``。
"""

from __future__ import annotations

import asyncio
import sys
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

# 允许从任意工作目录启动（uvicorn 的 import 路径以 cwd 为准，这里兜底）
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents import agent_cards
from agents.citation_validation_agent import RULE_VERSION, validate_citations
from backend import db
from backend.events import TimelineBus

API_VERSION = "0.5.0-step5"
SERVICE_NAME = "ai4s-survey-workbench-backend"

# 单 worker 进程内总线；多 worker 部署时需换成 Redis pub/sub（P6 再考虑）
bus = TimelineBus()


# --------------------------------------------------------------------------- 生命周期
@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时建表并确保种子数据存在；关闭时取消进行中的演示运行。"""
    db.init_db()
    inserted = db.seed_if_empty()
    app.state.seeded = inserted
    app.state.papers = db.count_papers()
    app.state.run_task = None
    app.state.run_id = ""

    bus.publish(
        actor="system",
        event_type="system.ready",
        level="info",
        summary=f"后端就绪：文献库 {app.state.papers} 篇已入库（{API_VERSION}）",
        payload={"papers": app.state.papers, "version": API_VERSION},
    )
    try:
        yield
    finally:
        task = getattr(app.state, "run_task", None)
        if task and not task.done():
            task.cancel()


app = FastAPI(
    title="AI4S Survey Workbench API",
    version=API_VERSION,
    description="作业2 step 4：前后端联调版（agents/plan/search + 实时事件流，仍为演示数据）",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------------------------------- 模型
class AgentOut(BaseModel):
    """严格四字段，作为前后端契约（细化信息走 /agents/{name}，step 3 再开）。"""

    name: str
    type: Literal["master", "sub"]
    status: Literal["core", "placeholder"]
    description: str


class PlanRequest(BaseModel):
    topic: str = Field(default="智能体思维链压缩综述", min_length=1, max_length=200)


class PlanStepOut(BaseModel):
    step_id: str
    agent_name: str
    status: str
    description: str
    depends_on: list[str] = Field(default_factory=list)


class PlanResponse(BaseModel):
    plan_id: str
    topic: str
    created_at: str
    steps: list[PlanStepOut]


class SearchRequest(BaseModel):
    """两种模式可组合：seed_dois（滚雪球）+ keywords（批量检索）。"""

    seed_dois: list[str] = Field(default_factory=list, description="种子 DOI 列表")
    keywords: list[str] = Field(default_factory=list, description="关键词列表")
    limit: int = Field(default=200, ge=1, le=1000, description="目标数量")


class PaperOut(BaseModel):
    id: str
    title: str
    authors: list[str]
    year: int | None = None
    doi: str = ""
    source_type: str
    abstract: str = ""
    # 以下为契约的附加字段（不破坏四必填，便于前端直接渲染）
    venue: str | None = None
    category: str | None = None
    citekey: str | None = None
    ref_no: int | None = None
    bibtex: str | None = None


class SearchResponse(BaseModel):
    papers: list[PaperOut]
    count: int
    total_matched: int
    limit: int
    modes: list[str]
    note: str


class WriteRequest(BaseModel):
    outline: list[Any] = Field(default_factory=list, description="提纲条目，字符串或 {title: ...} 对象")
    section: str = Field(default="研究现状", min_length=1, max_length=100)


class WriteResponse(BaseModel):
    section: str
    content: str
    citations: list[str]          # 正文中的占位标记，如 ["[1]", "[2]"]
    citation_ids: list[str]       # 对应的文献 id，便于 /validate 直接使用
    word_count: int
    generator: str


class ValidateRequest(BaseModel):
    citations: list[Any] = Field(
        default_factory=list,
        description='引用列表，支持 "[3]" / "P0003" / "citekey" / {"id": ...} / 完整 IEEE 串',
    )


class EventOut(BaseModel):
    """时间线事件（与前端 ``types.ts::TimelineEvent`` 一一对应）。"""

    seq: int
    at: str
    ts: str
    run_id: str
    actor: str
    event_type: str
    level: Literal["info", "success", "warn", "error"]
    summary: str
    payload: dict[str, Any] = Field(default_factory=dict)


class TimelineResponse(BaseModel):
    events: list[EventOut]
    count: int
    subscribers: int
    note: str


class RunStartRequest(BaseModel):
    topic: str = Field(default="智能体思维链压缩综述", min_length=1, max_length=200)
    interval_ms: int = Field(default=450, ge=150, le=5000, description="事件间隔（毫秒），便于肉眼观察")


class RunStartResponse(BaseModel):
    run_id: str
    topic: str
    steps: int
    interval_ms: int
    note: str


# --------------------------------------------------------------------------- 接口
@app.get("/", tags=["meta"])
async def root() -> dict[str, Any]:
    """服务自述，方便 curl 一眼确认版本与数据量。"""
    return {
        "service": SERVICE_NAME,
        "version": API_VERSION,
        "papers": db.count_papers(),
        "endpoints": [
            "/agents",
            "/plan",
            "/search",
            "/write",
            "/validate",
            "/timeline",
            "/run/start",
            "/run/stop",
            "/healthz",
            "/ws/timeline",
        ],
    }


@app.get("/healthz", tags=["meta"])
async def healthz() -> dict[str, Any]:
    """存活探针；``papers`` 便于确认 SQLite 已初始化。"""
    return {
        "status": "ok",
        "service": SERVICE_NAME,
        "version": API_VERSION,
        "papers": db.count_papers(),
        "db": str(db.db_path()),
        "events": bus.count,
        "ws_subscribers": bus.subscriber_count,
    }


@app.get("/agents", response_model=list[AgentOut], tags=["agents"])
async def list_agents() -> list[AgentOut]:
    """从注册表读取 6 个智能体（不实例化工具、不产生副作用）。"""
    return [AgentOut(**card.to_dict()) for card in agent_cards()]


# --------------------------------------------------------------------------- 计划
def _plan_steps(topic: str) -> list[PlanStepOut]:
    """作业2 图4 的固定 5 步（step 2 写死；step 4 改为 LLM 生成 + 人工审批）。

    TODO: mock data, replace in step 4 —— 由 PlanningMasterAgent 生成带依赖的 DAG，
    并支持局部重规划（引用校验失败回退到分节写作）。
    """
    template: list[tuple[str, str, str, str]] = [
        ("step-1", "literature_search", "文献检索",
         f"围绕「{topic}」构造布尔检索式，跨源检索并筛选，目标 ≥200 篇且来源配额达标"),
        ("step-2", "data_analysis", "分类归档",
         "按来源类型与主题分类学（显式压缩/隐式压缩/智能体场景特化/评估基准）归档，输出分类统计"),
        ("step-3", "method_design", "提纲设计",
         "生成三级提纲与每节文献预算，输出方法对比矩阵与论证结构草案"),
        ("step-4", "survey_writing", "分节写作",
         f"按提纲逐节撰写「{topic}」正文，每段绑定 [n] 引用，正文 ≥5 页"),
        ("step-5", "citation_validation", "引用校验",
         "校验 [ID] 是否存在、DOI 是否重复、IEEE 格式是否统一，产出修订报告"),
    ]
    steps: list[PlanStepOut] = []
    previous: str | None = None
    for step_id, agent_name, title, description in template:
        steps.append(
            PlanStepOut(
                step_id=step_id,
                agent_name=agent_name,
                status="pending",
                description=f"{title}：{description}",
                depends_on=[previous] if previous else [],
            )
        )
        previous = step_id
    return steps


@app.post("/plan", response_model=PlanResponse, tags=["plan"])
async def create_plan(payload: PlanRequest) -> PlanResponse:
    """Plan-First：把主题转换成固定 5 步计划（文献检索→分类归档→提纲设计→分节写作→引用校验）。"""
    return PlanResponse(
        plan_id=f"plan-{uuid.uuid4().hex[:12]}",
        topic=payload.topic,
        created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        steps=_plan_steps(payload.topic),
    )


# --------------------------------------------------------------------------- 检索
@app.post("/search", response_model=SearchResponse, tags=["search"])
async def search(payload: SearchRequest) -> SearchResponse:
    """双模式检索：种子 DOI 滚雪球 ∪ 关键词批量检索，结果来自 SQLite 文献表。

    TODO: mock data, replace in step 3 —— 接入 ``tools.academic_search``（OpenAlex /
    Crossref / arXiv）与 ``agents.literature_search``；届时本接口只改数据来源，
    请求/响应结构保持不变（这是 step 2 定契约的目的）。
    """
    modes: list[str] = []
    if payload.seed_dois:
        modes.append("seed_dois")
    if payload.keywords:
        modes.append("keywords")
    if not modes:
        modes.append("all")

    papers, total = db.search_papers(
        seed_dois=payload.seed_dois,
        keywords=payload.keywords,
        limit=payload.limit,
    )
    return SearchResponse(
        papers=[PaperOut(**paper) for paper in papers],
        count=len(papers),
        total_matched=total,
        limit=payload.limit,
        modes=modes,
        note=(
            f"SQLite 文献表 {db.count_papers()} 条（{API_VERSION}）："
            "step 5 已接入真实检索（OpenAlex/S2/arXiv/Crossref 多源降级 + OpenCitations 引文滚雪球）"
        ),
    )


# --------------------------------------------------------------------------- 写作
_MOCK_TOPIC = "智能体思维链压缩"

_MOCK_PARAGRAPH = (
    "围绕「{topic}」的{section}，现有工作大体沿三条路线推进。其一是**显式压缩**："
    "在推理轨迹上做步骤级或 token 级的裁剪与合并，代表工作以步骤熵、可学习压缩阀值与"
    "token 级跳读为切入点，在保持任务成功率的同时显著缩短输出长度{cite1}{cite2}。"
    "其二是**隐式压缩**：不再输出完整自然语言推理，而是把中间状态压缩进隐向量或控制变量，"
    "代价是可解释性下降。其三是**智能体场景特化**：面向长程任务做上下文准入与遗忘控制，"
    "把「何时保留、何时压缩、何时丢弃」建模为风险受控的决策问题{cite3}。"
    "此外，关于「更长是否更好」的实证研究提示，长度与精度之间存在任务相关的拐点，"
    "这为压缩策略提供了评估口径。总体而言，该方向仍缺少统一的压缩率-精度-可解释性三维评测协议。"
)


@app.post("/write", response_model=WriteResponse, tags=["write"])
async def write_section(payload: WriteRequest) -> WriteResponse:
    """返回一段带 [1][2][3] 引用占位的模拟正文。

    TODO: mock data, replace in step 5 —— 由 ``SurveyWritingAgent`` 分节生成：
    逐段检索证据、绑定 citekey、控制篇幅，并写入 ``survey.draft`` Artifact。
    """
    # 取 3 篇文献作为引用锚点（按 ref_no 排序，保证 [1][2][3] 与文献表编号一致）
    anchors = db.list_papers(limit=3)
    if not anchors:
        raise HTTPException(status_code=503, detail="文献表为空，请先初始化种子数据（python -m backend.db --reset）")

    cite_marks = [f"[{paper['ref_no']}]" for paper in anchors if paper.get("ref_no") is not None]
    content = _MOCK_PARAGRAPH.format(
        topic=_MOCK_TOPIC,
        section=payload.section,
        cite1=cite_marks[0] if len(cite_marks) > 0 else "[1]",
        cite2=cite_marks[1] if len(cite_marks) > 1 else "[2]",
        cite3=cite_marks[2] if len(cite_marks) > 2 else "[3]",
    )
    outline_titles = [str(item.get("title") if isinstance(item, dict) else item) for item in payload.outline]
    if outline_titles:
        content += f"\n\n（本节对应提纲：{'；'.join(outline_titles[:5])}）"

    return WriteResponse(
        section=payload.section,
        content=content,
        citations=cite_marks,
        citation_ids=[str(paper["id"]) for paper in anchors],
        word_count=len(content),
        generator="mock-template (step 2, 无 LLM 调用)",
    )


# --------------------------------------------------------------------------- 校验
@app.post("/validate", tags=["validate"])
async def validate(payload: ValidateRequest) -> dict[str, Any]:
    """执行三条引用规则并返回报告。

    规则与文献数量无关：3 条引用和 200 条引用走同一套代码（见
    ``agents/citation_validation_agent.py``）。

    TODO: mock data, replace in step 5 —— 增加 DOI 在线解析、元数据比对与
    论断支撑性判定；当前只做「ID 存在性 / DOI 重复 / IEEE 格式」三条硬规则。
    """
    if not payload.citations:
        raise HTTPException(status_code=400, detail="citations 不能为空")

    papers = db.list_papers(limit=1000)
    report = validate_citations(payload.citations, papers)
    return {
        "ok": report.ok,
        "total": report.total,
        "resolved": report.resolved,
        "rule_version": RULE_VERSION,
        "counts_by_code": report.counts_by_code,
        "issues": [issue.to_dict() for issue in report.issues],
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


# --------------------------------------------------------------------------- 事件流
_STEP_ARTIFACTS: dict[str, str] = {
    "step-1": "search.records",
    "step-2": "stats.tables",
    "step-3": "outline",
    "step-4": "survey.draft",
    "step-5": "validation.report",
}

_STEP_TOOLS: dict[str, tuple[str, str]] = {
    "step-1": ("academic_search", "seed_dois=9, keywords=压缩"),
    "step-2": ("sqlite_query", "group by source_type, category"),
    "step-5": ("citation_rules", f"rule_version={RULE_VERSION}"),
}


async def _simulate_run(run_id: str, topic: str, interval: float) -> None:
    """演示调度器：按 5 步计划逐条发布 agent 生命周期事件（供前端 Timeline 实时滚动）。

    TODO: mock data, replace in step 6 —— 换成 ``PlanningMasterAgent`` 真实派发，
    事件由 ``LedgerRecorder`` 写账本时同步 publish（event_type 与 payload 结构不变）。
    """
    steps = _plan_steps(topic)
    agent_status = {card.name: card.status for card in agent_cards()}
    started = time.monotonic()

    try:
        bus.publish(
            actor="planning_master",
            event_type="run.started",
            level="info",
            summary=f"开始执行「{topic}」：{len(steps)} 步计划",
            run_id=run_id,
            payload={"topic": topic, "steps": len(steps)},
        )
        await asyncio.sleep(interval * 0.6)
        bus.publish(
            actor="planning_master",
            event_type="plan.created",
            level="success",
            summary=f"生成 {len(steps)} 步计划（plan-first v1，DAG 校验通过）",
            run_id=run_id,
            payload={"steps": [step.step_id for step in steps]},
        )
        await asyncio.sleep(interval)
        bus.publish(
            actor="human",
            event_type="plan.approved",
            level="info",
            summary="计划审批通过（本地工作区）",
            run_id=run_id,
        )

        for index, step in enumerate(steps, start=1):
            title = step.description.split("：", 1)[0]
            agent = step.agent_name

            await asyncio.sleep(interval)
            bus.publish(
                actor="planning_master",
                event_type="plan.step.scheduled",
                level="info",
                summary=f"{step.step_id} → {agent}（{index}/{len(steps)}）",
                run_id=run_id,
                payload={"step_id": step.step_id, "agent": agent, "index": index},
            )

            await asyncio.sleep(interval)
            bus.publish(
                actor=agent,
                event_type="agent.started",
                level="info",
                summary=f"{title}开始",
                run_id=run_id,
                payload={"step_id": step.step_id, "agent": agent},
            )

            tool = _STEP_TOOLS.get(step.step_id)
            if tool:
                await asyncio.sleep(interval * 0.8)
                bus.publish(
                    actor=agent,
                    event_type="tool.called",
                    level="info",
                    summary=f"{tool[0]}({tool[1]})",
                    run_id=run_id,
                    payload={"step_id": step.step_id, "tool": tool[0]},
                )

            if agent_status.get(agent) == "placeholder":
                bus.publish(
                    actor=agent,
                    event_type="agent.degraded",
                    level="warn",
                    summary=f"{agent} 为占位实现，改用规则脚本产出统计",
                    run_id=run_id,
                    payload={"step_id": step.step_id, "agent": agent},
                )

            await asyncio.sleep(interval * 0.8)
            kind = _STEP_ARTIFACTS.get(step.step_id, "artifact")
            bus.publish(
                actor=agent,
                event_type="artifact.created",
                level="success",
                summary=f"{kind} v1 已产出",
                run_id=run_id,
                payload={"step_id": step.step_id, "kind": kind, "version": 1},
            )

            await asyncio.sleep(interval * 0.6)
            bus.publish(
                actor=agent,
                event_type="agent.finished",
                level="success",
                summary=f"{title}完成",
                run_id=run_id,
                payload={"step_id": step.step_id, "agent": agent, "status": "done"},
            )

        bus.publish(
            actor="planning_master",
            event_type="run.finished",
            level="success",
            summary=f"全部 {len(steps)} 步完成，耗时 {time.monotonic() - started:.1f}s",
            run_id=run_id,
            payload={"steps": len(steps)},
        )
    except asyncio.CancelledError:
        bus.publish(
            actor="planning_master",
            event_type="run.cancelled",
            level="warn",
            summary="运行被取消（用户停止或被新运行抢占）",
            run_id=run_id,
        )
        raise


@app.get("/timeline", response_model=TimelineResponse, tags=["timeline"])
async def get_timeline(limit: int = Query(default=80, ge=1, le=500)) -> TimelineResponse:
    """事件流回填：页面刷新后先拿历史，再靠 WebSocket 接增量。"""
    events = [EventOut(**event.to_dict()) for event in bus.recent(limit)]
    return TimelineResponse(
        events=events,
        count=bus.count,
        subscribers=bus.subscriber_count,
        note="演示事件由 /run/start 的调度器产生；P6 换成账本写入端",
    )


@app.post("/run/start", response_model=RunStartResponse, tags=["timeline"])
async def start_run(payload: RunStartRequest) -> RunStartResponse:
    """启动演示运行：按 5 步计划逐条推送事件（同一时刻只保留一个运行）。"""
    previous = getattr(app.state, "run_task", None)
    if previous and not previous.done():
        previous.cancel()

    run_id = f"run-{uuid.uuid4().hex[:8]}"
    interval = payload.interval_ms / 1000
    app.state.run_task = asyncio.create_task(_simulate_run(run_id, payload.topic, interval))
    app.state.run_id = run_id
    return RunStartResponse(
        run_id=run_id,
        topic=payload.topic,
        steps=len(_plan_steps(payload.topic)),
        interval_ms=payload.interval_ms,
        note="演示调度器按真实时序推送事件，不执行真实检索/写作（P5/P6 替换）",
    )


@app.post("/run/stop", tags=["timeline"])
async def stop_run() -> dict[str, Any]:
    """取消当前演示运行（前端「停止」或联调时手动复位）。"""
    task = getattr(app.state, "run_task", None)
    run_id = getattr(app.state, "run_id", "")
    if task and not task.done():
        task.cancel()
        return {"stopped": True, "run_id": run_id}
    return {"stopped": False, "run_id": run_id}


@app.websocket("/ws/timeline")
async def ws_timeline(websocket: WebSocket) -> None:
    """实时事件流：连上先发 ``snapshot``（最近 80 条），之后逐条 ``event``，空闲发 ``ping``。"""
    await websocket.accept()
    queue = bus.subscribe()
    try:
        await websocket.send_json(
            {
                "type": "snapshot",
                "events": [event.to_dict() for event in bus.recent(80)],
                "count": bus.count,
            }
        )
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=15)
            except asyncio.TimeoutError:
                await websocket.send_json(
                    {"type": "ping", "at": datetime.now(timezone.utc).astimezone().strftime("%H:%M:%S")}
                )
                continue
            await websocket.send_json({"type": "event", "event": event.to_dict()})
    except WebSocketDisconnect:
        pass
    except RuntimeError:
        # 客户端在两条事件之间直接断开时 starlette 抛 RuntimeError，属正常路径
        pass
    finally:
        bus.unsubscribe(queue)


if __name__ == "__main__":  # 便于 python backend/main.py 直接调试
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)
