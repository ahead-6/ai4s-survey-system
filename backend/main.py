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
import io
import json
import sys
import time
import uuid
import zipfile
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

# 允许从任意工作目录启动（uvicorn 的 import 路径以 cwd 为准，这里兜底）
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from fastapi import FastAPI, HTTPException, Query, Response, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents import agent_cards
from agents.citation_validation_agent import RULE_VERSION, validate_citations
from agents.orchestrator import RunOrchestrator
from agents.plan import SURVEY_PIPELINE, build_survey_plan
from backend import db
from backend.bridge import LedgerTimelineBridge, replay_into_bus
from backend.events import TimelineBus
from ledger.artifacts import ArtifactStore
from llm import LLMClient, LLMConfig, llm_plan, merge_plan
from llm.planner import ALLOWED_AGENTS

API_VERSION = "0.7.0-step7"
SERVICE_NAME = "ai4s-survey-workbench-backend"

# 单 worker 进程内总线；多 worker 部署时需换成 Redis pub/sub（P7 再考虑）
bus = TimelineBus()


# --------------------------------------------------------------------------- 生命周期
@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时建表、装配「账本 → 时间线」桥接，并把上一次 run 回放进时间线。"""
    db.init_db()
    inserted = db.seed_if_empty()
    app.state.seeded = inserted
    app.state.papers = db.count_papers()

    # 唯一发布点：LedgerRecorder.emit() 落库成功后回调 bridge → bus → WebSocket
    bridge = LedgerTimelineBridge(bus)
    orchestrator = RunOrchestrator(listeners=[bridge])
    app.state.orchestrator = orchestrator
    app.state.bridge = bridge

    bus.publish(
        actor="system",
        event_type="system.ready",
        level="info",
        summary=f"后端就绪：文献库 {app.state.papers} 篇，账本已挂载（{API_VERSION}）",
        payload={"papers": app.state.papers, "version": API_VERSION},
    )
    replayed = replay_into_bus(orchestrator.store, bus)
    if replayed:
        bus.publish(
            actor="system",
            event_type="system.replay",
            level="warn",
            summary=f"已从账本回放上一次运行（{replayed} 条事件），时间线可逐条核对 seq/哈希",
            payload={"events": replayed},
        )
    try:
        yield
    finally:
        handle = getattr(app.state, "run_handle", None)
        if handle and handle.task and not handle.task.done():
            handle.task.cancel()


app = FastAPI(
    title="AI4S Survey Workbench API",
    version=API_VERSION,
    description="作业2 step 6：真实编排版（PlanningMasterAgent 派发 + 哈希链账本 + WebSocket 时间线）",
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


class LLMConfigIn(BaseModel):
    """前端「⚙️ 模型设置」里的配置，随请求体传来（**不落库、不落账本**）。

    ``api_key`` 为空 = 走规则模板；这也是答辩机器上没网/没 key 时的默认形态。
    """

    api_base: str = Field(default="https://api.deepseek.com", max_length=300)
    api_key: str = Field(default="", max_length=400)
    model: str = Field(default="deepseek-chat", max_length=120)

    def to_config(self) -> LLMConfig:
        return LLMConfig.from_payload(self.model_dump())


class PlanRequest(BaseModel):
    topic: str = Field(default="智能体思维链压缩综述", min_length=1, max_length=500)
    llm: LLMConfigIn | None = Field(default=None, description="可选：带 Key 时由大模型生成计划措辞")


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
    generator: str | None = None
    model: str | None = None
    note: str | None = None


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
    topic: str = Field(default="智能体思维链压缩综述", min_length=1, max_length=500)
    interval_ms: int = Field(default=450, ge=150, le=5000, description="事件间隔（毫秒），便于肉眼观察")
    llm: LLMConfigIn | None = Field(default=None, description="可选：带 Key 时计划与正文由大模型生成")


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
            "/runs",
            "/ledger/{run_id}",
            "/artifacts/{run_id}/{kind}",
            "/export",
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
def _preview_plan(topic: str):
    """预览用计划（不写账本、不执行），与编排引擎共用 ``agents.plan.build_survey_plan``。"""
    return build_survey_plan(
        run_id="preview",
        topic=topic,
        papers=db.count_papers(),
        sources=" / ".join(f"{name} {count}" for name, count in db.count_by_source_type().items()),
    )


def _plan_steps_out(plan) -> list[PlanStepOut]:
    return [
        PlanStepOut(
            step_id=step.id,
            agent_name=step.agent,
            status="pending",
            description=f"{step.title}：{step.objective}",
            depends_on=list(step.depends_on),
        )
        for step in plan.steps
    ]


def _plan_steps(topic: str) -> list[PlanStepOut]:
    """作业2 图4 的 5 步计划（模板版）；LLM 可用时由 ``create_plan`` 覆盖措辞。"""
    return _plan_steps_out(_preview_plan(topic))


@app.post("/plan", response_model=PlanResponse, tags=["plan"])
async def create_plan(payload: PlanRequest) -> PlanResponse:
    """Plan-First：把用户需求变成 5 步计划。

    - **没有 API Key**：立刻返回规则模板（毫秒级，答辩机器断网也能演示）；
    - **带 API Key**：让大模型重写 5 步的 title/objective/acceptance（结构仍由代码定死，
      见 ``llm/planner.py``），失败自动回退模板并在 ``note`` 里说明原因。
    """
    topic = payload.topic.strip()
    plan = _preview_plan(topic)
    config = payload.llm.to_config() if payload.llm else LLMConfig()

    generator: str = "template"
    model: str | None = None
    note = "规则模板：5 步结构由代码固定，可直接审批"
    if config.enabled:
        plan_payload, reason = await llm_plan(
            LLMClient(config),
            pipeline=tuple(SURVEY_PIPELINE),
            topic=topic,
            library={"papers": db.count_papers(), "by_source_type": db.count_by_source_type()},
        )
        if plan_payload:
            merge_plan(plan, plan_payload)
            generator = "llm"
            model = str(plan_payload.get("model") or config.model)
            note = f"{model} 生成计划措辞（结构固定 5 步，约 {plan_payload.get('tokens', 0)} tokens）"
        else:
            note = f"{reason}（未使用模型输出）"

    return PlanResponse(
        plan_id=f"plan-{uuid.uuid4().hex[:12]}",
        topic=topic,
        created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        steps=_plan_steps_out(plan),
        generator=generator,
        model=model,
        note=note,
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


# --------------------------------------------------------------------------- 运行与账本
@app.get("/runs", tags=["ledger"])
async def list_runs(limit: int = Query(default=10, ge=1, le=100)) -> dict[str, Any]:
    """最近的运行列表（直接读账本 ``ledger_runs`` 表，重启不丢）。"""
    orchestrator: RunOrchestrator = app.state.orchestrator
    return {"runs": orchestrator.store.list_runs(limit=limit)}


@app.get("/ledger/{run_id}", tags=["ledger"])
async def ledger_report(run_id: str) -> dict[str, Any]:
    """账本视图：运行元信息 + 全部事件 + 产物 + 哈希链校验。

    答辩用法：跑完一次运行后 ``GET /ledger/<run_id>``，把返回的 ``chain.head_hash``
    与 ``python -m ledger.verify --run <run_id>`` 的输出对照，证明时间线不是编的。
    """
    orchestrator: RunOrchestrator = app.state.orchestrator
    report = orchestrator.ledger_report(run_id)
    if report["run"] is None and not report["events"]:
        raise HTTPException(status_code=404, detail=f"账本里没有这个 run：{run_id}")
    return report


@app.get("/artifacts/{run_id}/{kind}", tags=["ledger"])
async def artifact_content(run_id: str, kind: str) -> dict[str, Any]:
    """读取某个产物的最新版本原文（Markdown / JSON / BibTeX），便于前端预览与下载。"""
    orchestrator: RunOrchestrator = app.state.orchestrator
    handle = orchestrator.current
    artifacts = handle.artifacts if handle and handle.run_id == run_id else ArtifactStore(orchestrator.artifact_root)
    item = artifacts.latest(kind, run_id=run_id)
    if item is None:
        raise HTTPException(status_code=404, detail=f"没有产物：{kind}")

    path = REPO_ROOT / item.rel_path
    if path.exists():
        text = path.read_text(encoding="utf-8")
    else:
        text = item.content if isinstance(item.content, str) else ""
    return {
        "run_id": run_id,
        "kind": kind,
        "version": item.version,
        "path": item.rel_path,
        "content_hash": item.content_hash,
        "content": text,
    }


@app.get("/export", tags=["export"])
async def export_survey(run_id: str | None = Query(default=None, description="不传则导出最近一次运行")) -> Response:
    """打包下载：综述正文（Markdown）+ BibTeX + 校验报告 + 统计表 + 哈希链清单。

    这是答辩「交付物」的出口：评审拿到 zip 后，里面的 ``manifest.json`` 记录了
    账本事件数、链头哈希与每个产物版本，可与 ``python -m ledger.verify`` 对照。
    """
    orchestrator: RunOrchestrator = app.state.orchestrator
    target = run_id
    if not target:
        runs = orchestrator.store.list_runs(limit=1)
        if not runs:
            raise HTTPException(status_code=404, detail="还没有任何运行：先在前端点一次「计划审批」")
        target = str(runs[0]["run_id"])

    store = ArtifactStore(orchestrator.artifact_root)
    wanted = [
        ("survey.draft", "survey.draft.md"),
        ("refs.bib", "references.bib"),
        ("refs.ris", "references.ris"),
        ("validation.report", "validation-report.json"),
        ("validation.stats", "validation-stats.json"),
        ("search.records", "search-records.json"),
        ("search.coverage", "search-coverage.json"),
        ("stats.tables", "library-stats.md"),
        ("outline", "outline.json"),
        ("taxonomy", "taxonomy.json"),
        ("method.matrix", "method-matrix.json"),
        ("plan.execution", "plan-execution.json"),
    ]

    buffer = io.BytesIO()
    included: dict[str, dict[str, Any]] = {}
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for kind, filename in wanted:
            item = store.latest(kind, run_id=target)
            if item is None:
                continue
            path = REPO_ROOT / item.rel_path
            text = path.read_text(encoding="utf-8") if path.exists() else str(item.content)
            archive.writestr(filename, text)
            included[filename] = {"kind": kind, "version": item.version, "chars": len(text)}

        report = orchestrator.store.chain_report(target)
        run = orchestrator.store.get_run(target)
        manifest = {
            "run_id": target,
            "topic": run.goal if run else "",
            "exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "ledger": {
                "events": report["events"],
                "head_hash": report["head_hash"],
                "chain_ok": report["ok"],
                "verify_command": f"python -m ledger.verify --run {target}",
            },
            "artifacts": included,
            "library": {
                "papers": db.count_papers(),
                "by_source_type": db.count_by_source_type(),
            },
        }
        archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))

    buffer.seek(0)
    filename = f"ai4s-survey-{target}.zip"
    return Response(
        content=buffer.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/timeline", response_model=TimelineResponse, tags=["timeline"])
async def get_timeline(limit: int = Query(default=80, ge=1, le=500)) -> TimelineResponse:
    """事件流回填：页面刷新后先拿历史，再靠 WebSocket 接增量。

    事件来源已切换到**账本**：``LedgerRecorder.emit()`` → ``backend/bridge.py`` → 总线，
    因此每条事件都带 ``ledger_seq`` 与 16 位哈希前缀，可与 ``/ledger/{run_id}`` 逐条核对。
    """
    events = [EventOut(**event.to_dict()) for event in bus.recent(limit)]
    return TimelineResponse(
        events=events,
        count=bus.count,
        subscribers=bus.subscriber_count,
        note="事件来自账本（LedgerRecorder → WS）；GET /ledger/{run_id} 可校验哈希链",
    )


@app.post("/run/start", response_model=RunStartResponse, tags=["timeline"])
async def start_run(payload: RunStartRequest) -> RunStartResponse:
    """「计划审批」按钮的落点：真正启动一次编排运行。

    ``PlanningMasterAgent`` 会按计划派发文献检索 → 分类归档 → 提纲设计 → 分节写作 →
    引用校验，全程写账本；前端通过 WebSocket 实时看到每一步的真实事件。
    """
    orchestrator: RunOrchestrator = app.state.orchestrator
    previous = getattr(app.state, "run_handle", None)
    if previous and previous.running:
        previous.task.cancel()

    llm_config = payload.llm.to_config() if payload.llm else LLMConfig()
    handle = orchestrator.start(payload.topic, pacing=payload.interval_ms / 1000, llm=llm_config)
    app.state.run_handle = handle
    mode = f"LLM（{llm_config.model}）" if llm_config.enabled else "规则模板"
    return RunStartResponse(
        run_id=handle.run_id,
        topic=payload.topic,
        steps=len(_plan_steps(payload.topic)),
        interval_ms=payload.interval_ms,
        note=f"真实编排：PlanningMasterAgent 派发 5 步；生成方式 {mode}；事件由账本写入端推送（可校验哈希链）",
    )


@app.post("/run/stop", tags=["timeline"])
async def stop_run() -> dict[str, Any]:
    """取消当前运行（前端「停止」或联调时手动复位）。"""
    orchestrator: RunOrchestrator = app.state.orchestrator
    handle = getattr(app.state, "run_handle", None)
    run_id = handle.run_id if handle else ""
    if orchestrator.stop():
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
