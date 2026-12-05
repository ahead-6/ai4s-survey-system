"""FastAPI 最小可运行骨架 / Minimal runnable backend (step 2).

五个接口 + 健康检查，全部**不依赖外部网络**（无 OpenAlex、无 LLM 调用）：

====================  ===========================================================
接口                   说明
====================  ===========================================================
``GET  /agents``      6 个智能体（name / type / status / description）
``POST /plan``        Plan-First 固定 5 步计划
``POST /search``      双模式检索（seed_dois 滚雪球 / keywords 批量），读 SQLite
``POST /write``       分节写作，返回带 [1][2] 引用占位的模拟正文
``POST /validate``    引用规则校验（ID 存在性 / DOI 重复 / IEEE 格式）
``GET  /healthz``     存活探针 + 文献表条数
====================  ===========================================================

启动（在仓库根目录）::

    uvicorn backend.main:app --reload --port 8000

数据：``backend/db.py`` 管理的 SQLite（默认 ``data/ai4s.db``），启动时自动建表并灌入
``data/seed_papers.json`` 的 9 篇种子文献（9 篇均从你提供的 PDF 抽取真实元数据）。

本文件所有模拟数据处均标注 ``# TODO: mock data, replace in step N``。
"""

from __future__ import annotations

import sys
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

# 允许从任意工作目录启动（uvicorn 的 import 路径以 cwd 为准，这里兜底）
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents import agent_cards
from agents.citation_validation_agent import RULE_VERSION, validate_citations
from backend import db

API_VERSION = "0.2.0-step2"
SERVICE_NAME = "ai4s-survey-workbench-backend"


# --------------------------------------------------------------------------- 生命周期
@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时建表并确保种子数据存在；关闭时无资源需要释放（SQLite 每请求短连接）。"""
    db.init_db()
    inserted = db.seed_if_empty()
    app.state.seeded = inserted
    app.state.papers = db.count_papers()
    yield


app = FastAPI(
    title="AI4S Survey Workbench API",
    version=API_VERSION,
    description="作业2 step 2：后端最小可运行骨架（模拟数据，不接真实外部 API）",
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


# --------------------------------------------------------------------------- 接口
@app.get("/", tags=["meta"])
async def root() -> dict[str, Any]:
    """服务自述，方便 curl 一眼确认版本与数据量。"""
    return {
        "service": SERVICE_NAME,
        "version": API_VERSION,
        "papers": db.count_papers(),
        "endpoints": ["/agents", "/plan", "/search", "/write", "/validate", "/healthz"],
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
        note=f"step 2 模拟数据：SQLite 种子表 {db.count_papers()} 条，未接真实检索 API",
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


if __name__ == "__main__":  # 便于 python backend/main.py 直接调试
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)
