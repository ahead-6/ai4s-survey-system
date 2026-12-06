# AI4S Survey Workbench

> 面向《软件需求工程》作业2 的 **AI for Science (AI4S) 系统**：WorkBuddy 风格三栏工作台 +
> Plan-First 智能体编排 + MCP 工具层 + 轨迹账本，用于产出「**智能体思维链压缩
> （Agent Chain-of-Thought Compression）**」方向的综述（≥ 5 页正文、≥ 200 篇参考文献）。

**当前进度：step 7 完成（最终交付版）。**
点前端「**计划审批**」后不再有任何模拟器：`PlanningMasterAgent` 真的按 Plan-First 派发
`literature_search → data_analysis → method_design → survey_writing → citation_validation`，
每一步的 `agent.* / tool.* / artifact.*` 事件都先写进 SQLite 账本（追加式哈希链），
写成功后才由监听器推给 `GET /timeline` 与 `WS /ws/timeline`，因此**时间线上的每一条都能在账本里核对**。
一次运行约 **53 条事件 / 14 个版本化产物**（含 `survey.draft` v1→v2、`validation.report` v1→v2），
`python -m ledger.verify` 复算链头哈希 OK，篡改演示 FAILED。

step 7 新增（都在本文件后续章节有细节）：

| 能力 | 入口 | 章节 |
| --- | --- | --- |
| 模型设置（Base URL / Key / 模型，存 localStorage） | 顶栏「⚙️ 模型设置」 | [§13](#13-llm-接入与模型设置step-7) |
| 真·大模型生成计划与正文（无 Key 自动退回模板） | `POST /plan`、`POST /run/start` 带 `llm` 字段 | [§13](#13-llm-接入与模型设置step-7) |
| 状态机：输入需求 → 计划 → 审批 → 运行 → 再次运行（清空） | 中栏对话 / 顶栏主按钮 | [§13.3](#133-前端状态机) |
| 导出综述（正文 + BibTeX + 报告 + 清单 打 zip） | 顶栏「导出综述」或 `GET /export` | [§15](#15-导出与答辩材料) |
| Docker 一键部署（Nginx 托管 + /api /ws 反代） | `docker compose up -d --build` | [§14](#14-docker-一键部署step-7) |
| 文献年份分布柱状图 + 「图表生成（待接入 LLM）」占位 | 右栏 Notebook | [§13.4](#134-dataanalysis-占位与前端图表) |

step 5 用真实检索把文献表从 9 篇扩到 **209 篇**（9 种子 + 200 篇真实元数据），
step 8 再补 30 篇知网中文核心 + 30 篇策展（综述/标准/白皮书）→ **260 篇、七类配额缺口 0**；
来源配额与缺口见 [§10](#10-参考文献策略260-篇与配额达成) 与 `docs/quota-report.md`。
答辩材料：**[docs/DEFENSE.md](docs/DEFENSE.md)**（一键启动 / 防篡改演示 / 配额报表）。

> **数据源现状（2026-12-05 实测）**：OpenAlex 免费额度（同 IP 共享 $0.10/天）当日已耗尽、
> Semantic Scholar 无 key 返回 429，**最终连通 Crossref（748 条候选）+ arXiv（53 条）+ OpenCitations（引文）**。
> 代码按 OpenAlex → S2 → arXiv → Crossref 的顺序自动降级，三个在线源全不可用时才启用
> `local_mock`（只读本地 9 篇种子）兜底。

---

## 1. 目录结构

```text
requirement_homework/
├── README.md                     # 本文件
├── pyproject.toml                # Python 项目与工具链（ruff / pytest / mypy）
├── docker-compose.yml            # step 7：一键起前后端（infra/tools 走 profile）
├── .dockerignore                 # 构建上下文瘦身
├── .env.example                  # 环境变量样例
├── .gitignore
│
├── llm/                          # step 7：模型接入层 ★
│   ├── client.py                 # OpenAI 兼容客户端（openai SDK → litellm → 标准库 HTTP 三级降级）
│   └── planner.py                # 让 LLM 写计划措辞，但**结构由代码定死**（校验不过就回退模板）
│
├── agents/                       # 编排层
│   ├── base.py                   # 接口基类：AgentSpec / AgentTask / AgentContext / AgentResult / BaseAgent
│   ├── plan.py                   # PlanStep / ExecutionPlan（拓扑序、环检测）+ 5 步综述流水线模板
│   ├── registry.py               # 类注册表 + 预览实例 + 卡片（/agents 的数据源）
│   ├── orchestrator.py           # step 6：RunOrchestrator（账本 + 产物 + 工具 + 派发 + 收敛）★
│   ├── planning_master.py        # 规划主智能体        [CORE]
│   ├── literature_search.py      # 文献检索智能体      [CORE]
│   ├── method_design.py          # 方法设计智能体      [SUPPORTING]
│   ├── data_analysis.py          # 数据分析智能体      [PLACEHOLDER]
│   ├── survey_writing.py         # 综述写作智能体      [CORE]
│   └── citation_validation_agent.py  # 引用校验智能体 + 规则引擎 [CORE]
│
├── backend/                      # 服务层
│   ├── __init__.py
│   ├── main.py                   # FastAPI：/agents /plan /search /write /validate /timeline /run/* /ledger/* + WS
│   ├── bridge.py                 # step 6：账本事件 → 时间线事件（中文摘要 + level）★
│   ├── events.py                 # 进程内事件总线（发布/订阅 + 环形缓冲），/ws/timeline 的数据源
│   ├── db.py                     # SQLite 数据层（文献表，200 篇规模字段已定稿）
│   ├── Dockerfile
│   └── app/                      # P1–P4 分层预留（api/services/schemas/ws/core），step 4 未使用
│
├── tools/                        # 工具层（MCP 封装 + 真实检索客户端）
│   ├── base.py                   # MCPTool / ToolSpec / ToolResult / ToolRegistry
│   ├── mcp_server.py             # tools/list、tools/call
│   ├── library.py                # step 6：library_query / library_stats / citation_rules 三个 MCP 工具 ★
│   ├── academic_search.py        # 学术搜索：OpenAlex / S2 / arXiv / Crossref / OpenCitations 五源 + 磁盘缓存
│   ├── manual_import.py          # 中文核心手动导入（CSV / BibTeX 解析，不爬知网）
│   ├── pdf_parsing.py            # PDF 解析
│   └── reference_manager.py      # 引用管理（去重、citekey、BibTeX/RIS、配额）
│
├── ledger/                       # 轨迹账本（哈希链 + 版本化 Artifact）
│   ├── models.py                 # TraceEvent / Artifact / RunRecord / canonical_json
│   ├── store.py                  # 内存实现（测试/预览用）
│   ├── sqlite_store.py           # step 6：SQLite 追加式哈希链（ledger_runs + ledger_events）★
│   ├── artifacts.py              # step 6：ArtifactStore（data/artifacts/<run>/…-v1.md，版本号永不复用）★
│   ├── recorder.py               # LedgerRecorder：唯一写入口 + 事件监听器（Timeline 发布点）
│   └── verify.py                 # 命令行校验：--list / --run / --tamper-demo ★
│
├── data/
│   ├── seed_papers.json          # 9 篇种子文献（从你提供的 PDF 抽取的真实元数据）
│   ├── curated/                  # 人工策展：standards.json(20) / whitepapers.json(18) / surveys.json(16)
│   ├── inbox/                    # 中文核心导入目录（zhiwang30.csv 30 篇已导入 + 格式说明）
│   ├── retrieval/                # 每次检索的报告 report-<时间>.json（可审计）
│   ├── artifacts/<run_id>/       # step 6：版本化产物（survey-draft-v1.md / -v2.md、refs-bib-v1.bib …）
│   ├── cache/                    # 各数据源响应缓存（openalex/crossref/arxiv/opencitations）
│   └── ai4s.db                   # SQLite（文献表 + 账本表；运行期生成，已 gitignore）
│
├── frontend/                     # 表现层（step 4：接后端 REST + WebSocket）
│   ├── index.html                # Vite 入口
│   ├── package.json              # React 18 + Vite 5 + Tailwind 3（无额外运行时依赖）
│   ├── pnpm-workspace.yaml       # pnpm 11 的 allowBuilds（esbuild）
│   ├── vite.config.ts / tsconfig.json / tailwind.config.ts / postcss.config.js
│   ├── Dockerfile
│   └── src/
│       ├── main.tsx              # 挂载入口
│       ├── App.tsx               # 目前只有工作台一个视图
│       ├── types.ts              # 与后端契约一一对齐（wire 字段用 snake_case）
│       ├── api/client.ts         # fetch / WebSocket 客户端（自动重连，无第三方库）
│       ├── hooks/useWorkspace.ts # 数据编排：拉 4 个端点 + 常连 WS + 事件→步骤状态映射
│       ├── data/mock.ts          # 仅在后端未启动时兜底
│       ├── components/           # Icon / Badge / Resizer
│       ├── layout/               # TopBar / WorkspaceLayout（三栏 grid + 拖拽）
│       ├── panels/               # LeftPanel / CenterPanel / RightPanel
│       ├── styles/index.css      # Tailwind 指令 + 组件类
│       └── stores/ views/        # 空目录，P6 接路由与持久化
│
├── scripts/
│   ├── capture-step4.mjs         # step 4 验收截图（模拟调度版，历史对照）
│   ├── capture-step6.mjs         # step 6 验收：CDP 真点「计划审批」，轮询进度后截两张图
│   ├── capture-step7.mjs         # step 7 验收：输入需求→/plan→审批→/run/start 全链路截图 ★
│   ├── mock_llm_server.py        # 离线联调用的假模型（OpenAI 兼容，无 Key 也能验 LLM 链路）★
│   ├── quota_report.py           # 生成 docs/quota-report.md（配额报表，与代码同源）
│   ├── curate_from_crossref.py   # step 8：Crossref 采集综述类文献 → data/curated/surveys.json ★
│   ├── seed_curated.py           # step 8：策展 JSON 幂等写库（按 DOI/标题去重，离线可跑）★
│   ├── smoke_check.py            # 端到端自检：健康检查→/plan→/run/start→账本→导出+断言 ★
│   └── make_skeleton.py          # 生成 docs/skeleton-snapshot.md（目录树 + 全量源码）
│
├── tests/
│   └── test_ledger.py            # step 6 回归：链自洽 / 篡改 / 删事件 / 版本号 / 端到端（stdlib unittest）
│
└── docs/
    ├── README.md                 # 文档索引与截图说明
    ├── DEFENSE.md                # 《答辩与交付说明》：启动 / 防篡改 / 配额 / 演示动线 ★
    ├── quota-report.md           # 配额报表（scripts/quota_report.py 生成）
    ├── sample-survey-draft.md    # SurveyWritingAgent 真实产物样例（v2 正文）
    ├── frontend-step7.png        # 主图：输入需求→LLM 计划→审批→5/5 完成（LLM 模式）
    ├── frontend-step7-idle.png   # 初始状态：等待需求（按钮 disabled）
    ├── frontend-step7-settings.png # 模型设置弹窗（Base URL / Key / 模型）
    ├── frontend-step7-running.png # 运行中（2–4/5）
    ├── frontend-step7-docker.png # Docker 版（Nginx 同源 /api，模板模式）
    ├── frontend-step6.png        # step 6 主图（真实编排 + 23 个产物版本，历史对照）
    └── frontend-step6-running.png
```

`frontend/` 已从 step 1 的 Preact 骨架切到 **React 18**（原 `package.json` 里 preact 与 react 混装、
`jsxImportSource: preact`，与 React 组件库不兼容，必须切换）。`docker-compose.yml` 未改动。

---

## 2. 模块职责

| 模块 | 架构层（图3） | 职责 | 不做什么 |
|---|---|---|---|
| `frontend/` | 表现层 | 三栏工作台、事件流、Artifact 版本、Timeline | 不直接调外部学术 API |
| `backend/main.py` | 服务层 | HTTP 入口、参数校验、把数据层与规则引擎串起来 | 不写业务规则（规则在 agents） |
| `backend/bridge.py` | 服务层 | 账本事件 → 时间线事件（中文摘要 + level） | 不产生事实（只翻译账本） |
| `backend/db.py` | 服务层 | 文献表 schema、检索查询、citekey/BibTeX 生成 | 不含 HTTP、不含规则判定 |
| `agents/` | 编排层 | Plan-First 计划、6 个子智能体、引用规则引擎、RunOrchestrator | 不直接发网络请求（一律经 tools） |
| `tools/` | 工具层 | MCP 工具封装、统一参数校验与错误语义 | 不写账本（由调用方写） |
| `ledger/` | 基础设施层 | append-only 事件、SQLite 哈希链、Artifact 版本落盘、CLI 校验 | 不做业务判断 |

依赖方向（单向）：

```text
frontend ──HTTP/WS──> backend/main.py ──> agents/orchestrator.py ──> agents/ ──> tools/
                            │                      │
                            └──> backend/db.py     └──> ledger/（sqlite_store + artifacts）
                                                    └──> listeners ──> backend/bridge.py ──> 总线 ──> WS
```

`agents/citation_validation_agent.py` 的规则引擎是**纯函数**（不 import db、不联网），
因此 `backend/main.py` 把 `db.list_papers()` 的结果传进去即可；测试时可直接传内存列表。

---

## 3. 智能体注册表（`GET /agents`）

| name | type | status | 细分级 | 输入 → 输出 | 依赖工具 |
|---|---|---|---|---|---|
| `planning_master` | master | core | CORE | `request` → `plan.execution` | — |
| `literature_search` | sub | core | CORE | `topic` → `search.records` / `search.screened` / `search.coverage` | academic_search, **library_query**, pdf_parse, reference_manager |
| `method_design` | sub | core | SUPPORTING | `screened` → `taxonomy` / `outline` / `method.matrix` | pdf_parse, reference_manager |
| `data_analysis` | sub | **placeholder** | PLACEHOLDER | `records` → `stats.tables` / `stats.figures` | **library_stats** |
| `survey_writing` | sub | core | CORE | `outline` → `survey.draft` / `survey.final` / `refs.bib` | pdf_parse, reference_manager, **library_query** |
| `citation_validation` | sub | core | CORE | `draft`+`refs` → `validation.report` | **citation_rules**, academic_search, pdf_parse, reference_manager |

**映射规则**（`agents/registry.py::_status_of`）：接口只暴露 `core` / `placeholder` 两值，
`SUPPORTING` 也算 `core`（已实现，只是轻量）；细分级 `implementation` 保留在
`AgentCard.to_detail()` 里，供文档与答辩展示，不进入 `/agents` 契约。

`/agents` 的响应**严格四字段**，不多不少：

```json
{"name":"literature_search","type":"sub","status":"core","description":"构造检索式，跨源检索并筛选文献，输出满足 200 篇与来源配额的候选集合。"}
```

---

## 4. 数据契约（200 篇规模，后续不改结构）

### 4.1 文献表 `papers`

```sql
CREATE TABLE papers (
    id             TEXT PRIMARY KEY,      -- P0001…P0200
    ref_no         INTEGER UNIQUE,        -- 参考文献编号（正文 [1][2]），step 2 由插入序生成
    title          TEXT NOT NULL,
    authors        TEXT NOT NULL,         -- JSON 数组字符串
    year           INTEGER,
    doi            TEXT,                  -- 小写归一；允许空（预印本/中文文献）
    source_type    TEXT NOT NULL,         -- 7 类枚举，见下
    venue          TEXT,
    abstract       TEXT,
    bibtex         TEXT,                  -- 由字段自动生成，不手写
    category       TEXT NOT NULL,         -- 4 类枚举，见下
    citekey        TEXT UNIQUE,           -- 自动生成：firstauthor+year+keyword
    arxiv_id       TEXT,
    url            TEXT,
    language       TEXT DEFAULT 'en',
    citation_count INTEGER DEFAULT 0,
    verified       INTEGER DEFAULT 0,     -- 0 未核验 / 1 已核验（P5 回填）
    created_at     TEXT DEFAULT (datetime('now'))
);
```

索引：`year` / `source_type` / `category` / `citekey` 普通索引；
`doi` 唯一索引（仅作用于非空 DOI）；`ref_no` 唯一。

**枚举（CHECK 约束 + Python 常量双保险）**

| 字段 | 取值 |
|---|---|
| `source_type` | 期刊会议 / 综述 / 标准 / 中文核心 / 白皮书 / 专著 / 预印本 |
| `category` | 显式压缩 / 隐式压缩 / 智能体场景特化 / 评估基准 |

三条生成规则（都在 `db.py`，避免 200 条引用格式漂移）：

1. `citekey` = 第一作者姓 + 年份 + 题名首个实词，如 `li2026making`；冲突自动加 `a/b/c`。
2. `bibtex` 由字段拼装：预印本 → `@misc`（含 `eprint`），专著 → `@book`，其余 → `@inproceedings`；
   **缺 DOI 就不写 `doi` 字段**，不臆造。
3. `doi` 统一小写并剥离 `https://doi.org/` 前缀（DOI 大小写不敏感，统一后便于去重）。

### 4.2 种子文献（9 篇，全部来自你提供的 PDF）

`data/seed_papers.json` 的元数据是**从 PDF 首页抽取的真实值**（标题、作者、年份、venue、arXiv id、
摘要原文片段），没有编造。两点如实标注：

- `CoT-Valve`（ACL 2025）与 `TokenSkip`（EMNLP 2025）的 ACL Anthology DOI 尚未录入，
  `doi` 为空 —— 需要你从 ACL Anthology 补，或 P3 由 Crossref 按题名反查。
- 摘要为首页原文截断（两栏 PDF 可能残留断词，如 `ef- fective`），P3 由 `pdf_parse` 重解析补全。

分类结果：显式压缩 7 篇、评估基准 1 篇、智能体场景特化 1 篇、**隐式压缩 0 篇**
（种子集缺隐式压缩/隐空间推理一类，P3 检索时必须定向补，否则分类学会偏）。

---

## 5. 引用校验规则（`POST /validate`）

规则在 `agents/citation_validation_agent.py`，**与文献数量无关**：3 条引用和 200 条引用同一套代码。
输入支持混合形态：`"[3]"`、`"P0003"`、`"ma2025cotvalve"`、`"10.48550/arXiv.2508.03346"`、
完整 IEEE 串、或 `{"id": ...}` / `{"ref_no": 3}` / `{"text": ...}` 对象。

| code | 严重度 | 触发条件 |
|---|---|---|
| `CITE_NOT_FOUND` | error | 按 id / citekey / DOI / 编号都找不到该文献 |
| `DOI_DUPLICATE` | error | 同一 DOI 被 ≥2 条引用使用（应合并为一条编号） |
| `CITE_DUPLICATE_ID` | error | 无 DOI 的文献被 ≥2 条引用使用（按 id 判重） |
| `DOI_DUPLICATE_IN_DB` | error | 文献表内部 DOI 重复（唯一索引之外的第二道防线） |
| `IEEE_FORMAT_MISSING_INDEX` | error | 不以 `[n]` 开头 |
| `IEEE_FORMAT_MISSING_YEAR` | error | 无 19xx/20xx 年份 |
| `IEEE_FORMAT_INDEX_MISMATCH` | warning | `[n]` 与文献表 `ref_no` 不一致 |
| `IEEE_FORMAT_MISSING_TERMINATOR` | warning | 不以句号结尾 |
| `IEEE_FORMAT_AUTHOR` | warning | 作者段既非 `A. B. Surname` 也非 `Surname, A. B.` |
| `IEEE_FORMAT_TITLE_QUOTES` | warning | 题名未加引号（中文模板常见，故降为 warning） |
| `IEEE_FORMAT_PAGES` | info | 未给页码 |
| `IEEE_FORMAT_UNVERIFIABLE` | info | 只给了标识符，没给引用串，无法校验格式 |

`ok = true` 仅当没有 error 级问题。规则版本 `RULE_VERSION = ieee-2024.1`，改判定逻辑必须升版本，
否则历史报告不可比。

---

## 6. 启动与测试（step 2 / step 3 均已实测）

### 6.1 安装依赖

```bash
python -m venv .venv
source .venv/Scripts/activate          # Windows Git Bash
# PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
# 只想跑后端：pip install fastapi uvicorn
```

前端：`cd frontend && pnpm install`（或 `npm install`）。仓库内附 `pnpm-lock.yaml`，
pnpm 用户可 `pnpm install --frozen-lockfile` 复现完全一致的版本。
`pnpm-workspace.yaml` 里的 `allowBuilds: {esbuild: true}` 是必须的——pnpm 10+ 默认不执行依赖的
安装脚本，缺了它 vite 会报找不到 esbuild。

### 6.2 启动后端

```bash
# 必须在仓库根目录执行（模块名是 backend.main:app）
uvicorn backend.main:app --reload --port 8000
```

启动时自动建表：文献表（灌 9 篇种子）+ 账本表 `ledger_runs` / `ledger_events`（`lifespan` 内
`init_db()` + `seed_if_empty()`），并把上一次运行的账本事件回放进时间线，无需手动初始化。验证：

```bash
curl -s http://127.0.0.1:8000/healthz
# {"status":"ok","service":"ai4s-survey-workbench-backend","version":"0.7.0-step7","papers":260,"events":54,...}
```

重置数据：`python -m backend.db --reset`（或删掉 `data/ai4s.db` 后重启；**会同时清空账本**）。

### 6.3 curl 示例（step 7 全链路）

```bash
BASE=http://127.0.0.1:8000

# 1) GET /agents —— 6 个智能体
curl -s $BASE/agents

# 2) POST /plan —— Plan-First 固定 5 步（不带 llm = 规则模板，毫秒返回）
curl -s -X POST $BASE/plan \
  -H "Content-Type: application/json" \
  -d '{"topic":"智能体思维链压缩综述"}'
# → {"generator":"template","steps":[{"step_id":"step-1","agent_name":"literature_search",...}],...}

# 2b) POST /plan 带模型配置 —— 计划措辞由大模型生成（结构仍固定 5 步）
curl -s -X POST $BASE/plan \
  -H "Content-Type: application/json" \
  -d '{"topic":"智能体思维链压缩综述","llm":{"api_base":"https://api.deepseek.com","api_key":"sk-xxx","model":"deepseek-chat"}}'
# → {"generator":"llm","model":"deepseek-chat","note":"deepseek-chat 生成计划措辞…"}
# 没有 Key / 网络不通时自动回退 template，note 里写明原因，不会 500。

# 3) POST /search —— 双模式可组合（seed_dois ∪ keywords）
curl -s -X POST $BASE/search \
  -H "Content-Type: application/json" \
  -d '{"seed_dois":["10.48550/arXiv.2508.03346"],"keywords":["压缩","preference"],"limit":200}'

# 4) POST /write —— 带 [1][2][3] 引用占位的模拟正文
curl -s -X POST $BASE/write \
  -H "Content-Type: application/json" \
  -d '{"outline":["引言","研究现状","关键技术"],"section":"研究现状"}'

# 5) POST /validate —— 引用规则校验（含一条坏引用）
curl -s -X POST $BASE/validate \
  -H "Content-Type: application/json" \
  -d '{"citations":["[1] Z. Li, J. Zhong, \"Making Slow Thinking Faster,\" in Proc. ICLR, 2026, pp. 1-12.","P0001","[99]"]}'

# 6) GET /timeline —— 事件流回填（刷新页面先拿历史）
curl -s "$BASE/timeline?limit=20"

# 7) POST /run/start —— 真实编排（interval_ms 只是观感节奏，不是假进度）
curl -s -X POST $BASE/run/start \
  -H "Content-Type: application/json" \
  -d '{"topic":"智能体思维链压缩综述","interval_ms":450}'
# → {"run_id":"run-1a2b3c4d","steps":5,...}

# 8) GET /ledger/{run_id} —— 账本视图：事件 + 产物 + 哈希链校验（答辩核验用）
curl -s $BASE/ledger/run-1a2b3c4d | python -m json.tool | head -40

# 9) GET /artifacts/{run_id}/{kind} —— 读产物原文（Markdown / JSON / BibTeX）
curl -s $BASE/artifacts/run-1a2b3c4d/survey.draft | python -m json.tool | head -20

# 10) POST /run/stop —— 取消当前运行（已写账本的事件保留）
curl -s -X POST $BASE/run/stop
```

账本校验（命令行，不依赖服务进程）：

```bash
python -m ledger.verify --list                 # 列出最近的 run
python -m ledger.verify                        # 校验最近一次 run（逐条打印 seq/hash）
python -m ledger.verify --run run-1a2b3c4d --quiet
python -m ledger.verify --tamper-demo          # 复制库→改一条 payload→再校验（FAILED）
```

回归测试（stdlib `unittest`，无需 pytest）：

```bash
python tests/test_ledger.py         # 7 个用例：链自洽 / 篡改检测 / 删事件检测 / 版本号 / 端到端
```

看实时事件流（任选其一）：

```bash
# 浏览器控制台
new WebSocket("ws://127.0.0.1:8000/ws/timeline").onmessage = (e) => console.log(JSON.parse(e.data));

# 或 npx wscat
npx wscat -c ws://127.0.0.1:8000/ws/timeline
# < {"type":"snapshot","events":[...],"count":1}
# < {"type":"event","event":{"seq":6,"event_type":"agent.started","summary":"文献检索开始",...}}
```

> **PowerShell 注意**：`curl.exe` 会把 JSON 里的双引号吃掉，导致 422。
> 用文件传参：`curl.exe -s -X POST $BASE/validate -H "Content-Type: application/json" --data-binary "@body.json"`。
> 上面的示例在 Git Bash / WSL / Linux 下可直接用。

### 6.4 接口契约

| 方法 | 路径 | 请求体 | 响应要点 |
|---|---|---|---|
| GET | `/agents` | — | 6 条 `{name,type,status,description}` |
| POST | `/plan` | `{"topic": str, "llm"?: {api_base,api_key,model}}` | `{plan_id, topic, created_at, steps[5], generator: llm｜template, model, note}` |
| POST | `/search` | `{"seed_dois":[...],"keywords":[...],"limit":200}` | `{papers[], count, total_matched, limit, modes, note}` |
| POST | `/write` | `{"outline":[...],"section":"研究现状"}` | `{section, content, citations[], citation_ids[], word_count, generator}` |
| POST | `/validate` | `{"citations":[...]}` | `{ok, total, resolved, rule_version, counts_by_code, issues[], checked_at}` |
| GET | `/timeline` | `?limit=80` | `{events[], count, subscribers, note}`，事件按 `seq` 升序 |
| POST | `/run/start` | `{"topic": str, "interval_ms": 450, "llm"?: {...}}` | `{run_id, topic, steps, interval_ms, note}`；**真实编排**，5 步派发 + 写账本 |
| POST | `/run/stop` | — | `{stopped, run_id}` |
| GET | `/runs` | `?limit=10` | `{runs[]}`，来自 `ledger_runs`（重启不丢） |
| GET | `/ledger/{run_id}` | — | `{run, chain{events,ok,head_hash,broken[]}, events[], artifacts[]}` |
| GET | `/artifacts/{run_id}/{kind}` | — | `{kind, version, path, content_hash, content}` |
| GET | `/export` | `?run_id=`（缺省取最近一次） | `application/zip`：正文 + BibTeX + 校验报告 + 统计 + `manifest.json`（含链头哈希） |
| WS | `/ws/timeline` | — | 先 `{"type":"snapshot",...}`，后逐条 `{"type":"event",...}`，空闲 `{"type":"ping"}` |
| GET | `/healthz` | — | `{status, service, version, papers, db, events, ws_subscribers}` |

事件对象：`{seq, at, ts, run_id, actor, event_type, level, summary, payload}`，
`event_type ∈ {run.*, plan.*, plan.step.scheduled, plan.step.finished, human.approved, agent.started/finished/failed/degraded, tool.called, artifact.created, model.called/model.failed, system.ready, system.replay}`。
step 6 起每条 `payload` 额外带 `ledger_seq` 与 16 位 `hash` 前缀——**时间线上的每一行都能在账本里定位**。
step 7 的 `model.called` 只记 `model/backend/purpose/total_tokens/elapsed_ms/api_base/key_fingerprint(8 位)`——**没有 api_key**。

`/search` 返回**对象而非裸数组**：`papers` 是列表，`total_matched` 用于「已返回 n / 命中 m」，
`modes` 标明本次走了哪种模式。裸数组在加分页时无法向后兼容，故 step 2 就定成对象。

固定 5 步计划（`/plan`）：文献检索 → 分类归档 → 提纲设计 → 分节写作 → 引用校验，
分别对应 `literature_search` / `data_analysis` / `method_design` / `survey_writing` / `citation_validation`。

### 6.5 启动前后端 + 点按钮跑通链路（step 7，两个终端）

```bash
# 终端 1 —— 后端（必须先起，前端要连它）
uvicorn backend.main:app --port 8000

# 终端 2 —— 前端
cd frontend
pnpm dev                 # 等价 npm run dev
# VITE v5.4.21  ready in 400 ms
# ➜  Local:   http://localhost:5173/
```

浏览器打开 <http://localhost:5173>，顶栏显示「事件流已连接 / live 数据」后：

0. （可选）**⚙️ 模型设置**：填 `https://api.deepseek.com` + Key + `deepseek-chat`。不填也能走完全流程，
   只是计划与正文退回规则模板（顶栏徽标显示「模板模式」）；
1. 中栏初始是空态「还没有执行计划」，顶栏主按钮为 **等待需求**（disabled）——**不会自动发 `/plan`**；
2. 在输入框写需求（例：`帮我写一篇《智能体思维链压缩》方向的综述，不少于 5 页、200 篇参考文献`）并回车
   → `POST /plan`（带 llm 配置）→ 规划智能体回复「已生成 5 步计划」，主按钮变 **计划审批**；
   计划头部徽标会显示「LLM 生成 · deepseek-chat」或「规则模板 · 5 步」；
3. 点 **计划审批**（蓝底）→ `POST /run/start` → 真实编排；按钮变「停止运行」，进度 `0/5 → 5/5`
   （约 5–6 秒；配了 LLM 时正文分节要多次调用，视网络快慢可能到 1–2 分钟）；
4. 右栏 **Timeline** 逐条滚动（模板模式约 53 条；LLM 模式每条 `model.called` 也会进账本，约 64 条），
   点开任一条能看到 `payload.ledger_seq` 与哈希前缀；
5. 右栏 **Artifact** 实时长出 11 张卡：`plan.execution` → `search.records` → `stats.tables` →
   `taxonomy` → `outline` → `survey.draft`（**v1→v2**）→ `refs.bib` → `validation.report`（**v1→v2**）；
6. 点 **导出综述** 下载 zip；跑完想核对「不是演出来的」：`curl -s 127.0.0.1:8000/ledger/<run_id>` 看
   `chain.ok=true`，或 `python -m ledger.verify --run <run_id>`（详见 [§6.3](#63-curl-示例step-7-全链路)）；
7. 点 **再次运行**：先**清空本次计划与步骤状态**，回到「等待需求」，需要重新输入需求才会再次 `/plan`
   （Timeline 与产物属于账本历史，不回滚）。

> WebSocket 依赖：`pyproject.toml` 里显式声明了 `websockets`。若环境里只装了裸 `uvicorn` 且没有
> `websockets`，`/ws/timeline` 会返回 `Unsupported upgrade request`，补装即可：`pip install websockets`。

前端命令（step 7 实测）：

| 命令 | 作用 | 实测 |
|---|---|---|
| `pnpm dev` | Vite dev server（HMR） | 200 OK |
| `pnpm build` | `tsc --noEmit && vite build` | 45 模块通过，dist 203 kB（gzip 66 kB） |
| `pnpm typecheck` | 只做类型检查 | 0 error |
| `pnpm preview` | 预览 dist 产物 | — |
| `node scripts/capture-step7.mjs` | CDP 走「输入需求→审批→完成」并截 4 张图 | 见 `docs/frontend-step7*.png` |

### 6.6 真实检索与中文核心导入（step 5 / step 7 补齐）

```bash
# 1) 跑一轮真实检索（默认 200 篇上限；--reset 会清库重灌 9 篇种子）
python -m agents.literature_search --limit 200 --reset
#   数据源健康度：
#     OpenAlex           限流   贡献 0 条
#     Semantic Scholar   限流   贡献 0 条
#     arXiv              可用   贡献 53 条
#     Crossref           可用   贡献 748 条
#   候选 833 条 → 剔除已存在 2 条 → 选中 200 条（limit=200）

# 2) 只看检索结果、不写库（含配额核算）
python -m agents.literature_search --limit 20 --dry-run

# 3) 中文核心手动导入（step 8 已完成：知网 CSV 已在 data/inbox/zhiwang30.csv）
python -m tools.manual_import --dry-run    # 先校验格式（会列出被跳过的行号）
python -m tools.manual_import              # 再写库（source_type=中文核心, origin=manual）

# 4) 补齐策展数据：综述（Crossref 采集）+ 标准/白皮书（编辑 JSON）+ 幂等写库
python scripts/curate_from_crossref.py --target 16
python scripts/seed_curated.py

# 5) 复查配额（生成 docs/quota-report.md；当前 260 篇、缺口 0）
python scripts/quota_report.py --write

# 6) 可选：配置 key 恢复被限流的源（不配也能跑，只是少了 OpenAlex 的前向引文）
#   OPENALEX_API_KEY=xxx  S2_API_KEY=yyy（写入 .env 或环境变量即可）
```

导入格式见 `data/inbox/README.md`：列名认 `题名/作者/来源/发表时间/DOI/被引/摘要`（中英文表头都行），
以下划线开头的文件（如 `_template-cnki.csv`）会被跳过，缺 `题名` 的行跳过并报告行号——**不编造字段**。

每次运行都会生成 `data/retrieval/report-<时间>.json`（数据源健康度、候选/选中数、配额缺口与调配明细），
答辩时可直接作为「检索过程可追溯」的证据。

---

## 7. 工作台与实时事件流（step 4）

三栏用 CSS Grid，宽度可拖拽（不是写死的比例）：

```text
grid-template-columns: 左栏(px) | 8px | minmax(420px, 1fr) | 8px | 右栏(px)
                          ↑拖拽          中栏吃掉剩余空间        ↑拖拽
```

实拍截图（step 6：点「计划审批」跑完一次真实运行后，`docs/frontend-step6.png`）：

![三栏工作台 + 真实编排 + 版本化产物](docs/frontend-step6.png)

> 截图里可对照三处证据：计划卡片 **5/5 全部完成**（状态来自 `agent.finished` 事件）、
> 右栏 **Artifact 23**（`survey.draft` v1→v2、`validation.report` v1→v2 都在）、
> 右下角落 **run-f2a835d7 / 实时推送**（事件带账本 `seq` 与哈希前缀）。

### 7.1 每个面板的数据来源

| 面板 | 数据来源 | 刷新方式 |
|---|---|---|
| 左栏 · 文献库 | `POST /search`（默认返回全部 260 篇，step 5 起为真实检索结果，step 8 补齐中文核心与策展） | 首次加载 + 输入关键词回车 |
| 左栏 · 文献库计数 | `count / total_matched / modes` | 同 `/search` |
| 中栏 · 计划卡片 | `POST /plan` 的 `steps[]` | 首次加载 |
| 中栏 · 卡片状态 | `plan.step.scheduled` / `agent.finished` 事件 | WS 实时 |
| 中栏 · 「占位」标签 | `GET /agents` 里 `status=placeholder` | 首次加载 |
| 右栏 · Timeline | `GET /timeline` 回填 + `/ws/timeline` 增量 | 实时，自动贴底 |
| 右栏 · Artifact | 由 `artifact.created` 事件派生版本 | 实时 |
| 顶栏 · 进度与运行态 | `runId` + `doneCount/total` | 实时 |
| 顶栏 · 「计划审批」 | `POST /run/start` | 点击 |

对话区仍为本地状态（P5 接 LLM 后端）；产物正文与 Notebook 执行也在后续步骤。

### 7.2 事件流是怎么走通的（step 6：发布点在账本里）

```text
点「计划审批」 → POST /run/start → RunOrchestrator.start()
      → PlanningMasterAgent.run()  生成 plan → artifact(plan.execution) → plan.created
      → 写 human.approved（审批动作也入账）
      → dispatch(): 按拓扑序 5 步，每步  plan.step.scheduled → agent.invoke()
            agent.started → tool.called… → artifact.created… → agent.finished
      → 收敛回路：校验 error 则 revise(v2)；覆盖不足则 expand(v2) + 重新校验(v2)
      → run.finished（payload 里带 chain_ok 与链头哈希）

每条事件：LedgerRecorder.emit() → SqliteLedgerStore.append()（算 hash、落库）
      → append 成功后才回调监听器 → backend/bridge.py 译成中文摘要 + level
      → TimelineBus.publish → 订阅者队列 → ws.send_json → 前端 mergeEvents/reduceSteps
```

- **发布点只有一处**：`LedgerRecorder.emit()`。没有「先推前端再补账本」的路径，
  所以**屏幕上出现的事件一定已经入账**；监听器抛异常也不会阻断账本写入（异常被吞并记录）。
- **连接即回填**：连上先收 `snapshot`（最近 80 条），刷新页面事件不丢；再收 `event` 增量；
  15 秒无事件时服务端发 `ping` 保活。重启服务时 `replay_into_bus()` 会把上一次 run 重新灌进总线。
- **刷新后状态还原**：`useWorkspace` 把 `/timeline` 历史再跑一遍 `reduceSteps`，
  所以刷新后计划卡片仍是「全部完成」，不会和右栏产物矛盾。
- **重连**：前端按 0.5s→1s→2s→4s→8s 退避重连，顶栏状态灯同步（绿/黄/红）。
- **事件 → 步骤状态**：`plan.step.scheduled` → 执行中，`agent.finished` → 完成，
  `agent.failed` → 失败，`run.started` → 全部重置为等待。映射函数在
  `frontend/src/hooks/useWorkspace.ts::reduceSteps`，一处可改。
- **慢消费者隔离**：每个订阅者一个队列，满了丢自己最旧的一条（`bus.dropped` 计数），
  不会拖住发布方。

一次真实运行会产生 **53 条事件 / 14 个产物版本**（5 步 × 6~7 条 + 运行首尾 + 收敛回路），
`interval_ms` 只控制事件到达节奏（`pacing`），不影响结果；实测 450ms 时约 20 秒跑完。

### 7.3 交互细节

| 行为 | 说明 |
|---|---|
| 拖拽分隔条 | Pointer Events + `setPointerCapture`，鼠标拖出热区也跟手；双击回默认宽度 |
| 键盘 | 分隔条 `tabIndex=0`，←/→ 每次 16px |
| 宽度持久化 | 写入 `localStorage["ai4s.workspace.widths"]`，刷新保持 |
| 窄屏 | 窗口 < 约 1000px 时整页横向滚动，中栏不会被挤没 |
| 左栏检索 | 输入关键词回车 → `POST /search`，标题/摘要/场地模糊匹配 |
| 运行控制 | 未运行显示「计划审批」，运行中变「停止运行」（红），完成后变「再次运行」 |
| 深链接 | 右栏 Tab 写进 URL hash（`#artifact` / `#notebook` / `#timeline`），可直接分享 |
| 后端未启动 | 回落 mock + 黄条提示，不白屏 |

---

## 8. 编排与账本（step 6 已实现，非约定稿）

Plan-First 流程（全部走代码，不是文档里的设想）：

```text
POST /run/start
  → RunOrchestrator.start()                       agents/orchestrator.py
      ├─ SqliteLedgerStore(data/ai4s.db)          账本：ledger_runs + ledger_events
      ├─ ArtifactStore(data/artifacts/<run>/)     版本化产物 v1/v2/…
      ├─ LedgerRecorder(run_id, listeners=[bridge])   唯一写入口
      ├─ ToolRegistry                              MCP 工具：library_query / library_stats / citation_rules …
      └─ PlanningMasterAgent.run() → plan → plan.created → human.approved
         dispatch(): 拓扑序派发 AgentTask，每步 agent.invoke()
             step-1 literature_search   ← library_query（真实读 260 篇库）→ search.records/screened/coverage
             step-2 data_analysis       ← library_stats → stats.tables（PLACEHOLDER，发 agent.degraded）
             step-3 method_design       → taxonomy / outline / method.matrix
             step-4 survey_writing      → survey.draft v1（[n] 引用占位，读真实文献元数据）+ refs.bib
             step-5 citation_validation ← citation_rules → validation.report
         收敛回路：report.ok=False → survey_writing.revise（v2）；
                   覆盖 < 200 → survey_writing.expand（v2）→ 重新校验（report v2）
         run.finished（payload 含 chain_ok / head_hash / metrics）
```

**哈希链**（`ledger/sqlite_store.py`）：

```text
hash_n = sha256( hex(prev_hash) | sha256(canonical_json({run_id, seq, ts, actor, event_type, payload})) )
seq 在每个 run 内从 1 单调递增，UNIQUE(run_id, seq)；prev_hash 串前一条，首条为 ""
verify_chain(run_id) 逐条重算 → {events, ok, first_seq, last_seq, head_hash, broken[]}
```

| 表 | 关键列 | 用途 |
|---|---|---|
| `ledger_runs` | `run_id` PK, `goal`, `status`, `started_at`, `ended_at`, `metrics` | `/runs` 列表、重启后仍可查 |
| `ledger_events` | `event_id` PK, `run_id`, `seq`, `ts`, `actor`, `event_type`, `payload`, `prev_hash`, `hash` | 轨迹主表，只追加不更新（`UNIQUE(run_id, seq)` 防重放） |

事件字典：`run.* / plan.* / plan.step.* / human.* / agent.* / tool.* / artifact.*`；
命名空间规则见 `agents/base.py::emit()`——公共命名空间（`agent.` `tool.` `artifact.` `plan.` `run.` `human.`）
不加前缀，智能体私有事件才会变成 `agent.<name>.<事件>`（例：`agent.method_design.taxonomy.built`）。
Artifact kind：`plan.execution` / `search.records` / `search.coverage` / `stats.tables` / `taxonomy` /
`outline` / `method.matrix` / `survey.draft` / `survey.final` / `refs.bib` / `validation.report` / `validation.stats`。

---

## 9. 开发约定

1. **Python**：3.11+，`ruff`（line-length 120）+ `mypy`；docstring 中文、术语英文。
2. **命名**：智能体名 snake_case，与 `AgentSpec.name` 一致（同时是账本 `actor`）；Artifact kind 用 `域.对象`。
3. **错误语义**：工具失败返回 `ToolResult(ok=False)`；智能体失败返回 `AgentResult.failed`；
   编程错误才让异常冒到 `invoke()` 兜底。
4. **可复现**：任何联网/模型调用先写 `tool.called` / `model.called`，含请求参数与响应摘要。
5. **禁止**：智能体直接 `import httpx`；`tools` 里写账本；前端硬编码后端地址；提交真实 PDF。
6. **引用真实性**：进入综述的文献必须能通过真实性校验；生成式补全的标题/DOI 一律视为 `not_found`。

---

## 10. 参考文献策略（260 篇与配额达成）

目标 ≥200 篇，7 类来源配额（作业「参考文献来源建议」）编码在 `tools/reference_manager.py::REQUIRED_QUOTA`
与 `agents/literature_search.py::QUOTA` 两处，数值一致。2026-12-06 完成数据补齐后，**七类缺口全部为 0**：

| 来源类型 | 目标 | **实际入库** | 说明 |
|---|---|---|---|
| 期刊会议 | 80 | **136** | 承接其他类的历史缺口（+56），保留真实检索结果不删除 |
| 综述 | 30 | **30** | 原 14 + Crossref 综述采集 16（口径见 `data/curated/surveys.json` 的 `query_log`） |
| 标准 | 20 | **20** | ISO/IEC SC 42 系列 + NIST AI RMF/600-1 + IEEE + GB/T 41867，共 20 条 |
| 中文核心 | 30 | **30** | 知网 CSV 导入（`data/inbox/zhiwang30.csv`，`origin=manual`） |
| 白皮书 | 20 | **20** | 策展 18 + 新增 2（AI Index 2025、信通院《人工智能白皮书（2022年）》） |
| 专著 | 10 | **10** | Crossref `type:book-chapter` 定向补检 |
| 预印本 | 10 | **14** | arXiv（超配 4，不删真实结果） |
| **合计** | **200** | **260** | 缺口 **0** |

### 10.1 补齐路径（四步，可离线复现）

| 步骤 | 命令 | 结果 |
|---|---|---|
| 1. 中文核心 | `python -m tools.manual_import` | 30 篇；知网双语表头 `Title-题名` 直接可读，重复表头行自动跳过 |
| 2. 综述类 | `python scripts/curate_from_crossref.py --target 16` | 16 条 Crossref 真实记录 → `data/curated/surveys.json`（含检索式与命中数，可复算） |
| 3. 标准/白皮书 | 编辑 `data/curated/{standards,whitepapers}.json` | 标准 +5、白皮书 +2（`verified=0` 表示编号/年份待答辩前人工核对） |
| 4. 写库 + 报表 | `python scripts/seed_curated.py && python scripts/quota_report.py --write` | 幂等写库（按 DOI/标题去重），重生成 `docs/quota-report.md` |

> 为什么不为了对齐建议值删文献：期刊会议/预印本的「超配」来自真实检索结果，删掉等于丢证据；
> 综述正文实际引用 200 个编号，配额表如实展示「超配」列（见 §15.2）。

### 10.2 检索链路与数据源降级（step 5 实测）

```text
18 条检索式 ─┬─ OpenAlex（主）──── 429/额度 $0 → 标记「限流」，本轮不再请求
             ├─ Semantic Scholar ─ 429（无 key）→ 同上限流
             ├─ arXiv（预印本）─── ✅ 53 条
             └─ Crossref（补充主力）✅ 748 条
9 篇种子 ─── OpenCitations 前向/后向引用 DOI（12 + 3）→ arXiv id_list 批量 + Crossref 逐条解析
策展目录 ─── data/curated/standards.json(20) + whitepapers.json(18) + surveys.json(16)
中文导入 ─── data/inbox/zhiwang30.csv（30 篇已导入，origin=manual）
      ↓ 去重（DOI/标题，策展与手动优先）
      ↓ 配额选片 → 分配 ref_no（种子 1–9，step 5 新增 10–209，step 8 补齐 210–260）→ 写 SQLite
      ↓ data/retrieval/report-<时间>.json（候选 833 → 选中 200；本次 56 次响应全部命中磁盘缓存）
```

- **全挂兜底**：三个在线源都不可用时启用 `local_mock`（只读本地 9 篇种子，`origin="mock"`），
  报告里明确写「不代表本轮检索结果」——宁可少，不造假。
- **可复现**：每个源的原始响应都缓存在 `data/cache/<source>/`，重跑不再发请求（首次运行 56 次网络请求，
  本次复跑 56 次全部命中缓存、0 次外网调用）。
- **扩量只需一个参数**：`python -m agents.literature_search --limit 400`；`--dry-run` 只检索不写库。
- **DOI 补全**：Crossref 核验回填了种子里 TokenSkip（`10.18653/v1/2025.emnlp-main.165`）与
  CoT-Valve（`10.18653/v1/2025.acl-long.300`）的 DOI；`When More Is Less`（ICLR 2026）在 Crossref 无记录，保留空值并注明原因。

---

## 11. 与作业要求的对应关系

| 作业2 要求 | 落点 | 状态 |
|---|---|---|
| WorkBuddy 三栏工作台 | `frontend/src/{layout,panels}` | **step 4 完成**（拖拽 + 真实数据 + 实时事件流） |
| 智能体编排、调度、协作 | `agents/planning_master.py` + `agents/plan.py` + `agents/orchestrator.py` | **step 6 完成**（Plan-First + DAG + 真派发 5 步 + 收敛回路） |
| 6 个智能体 | `agents/` 6 个类 + 注册表 | **step 2 完成**；step 6 起其中 5 个参与真实运行（`data_analysis` 仍是占位并显式发 `agent.degraded`） |
| 实时事件流（架构图硬性要求） | `LedgerRecorder.emit → backend/bridge.py → WS /ws/timeline` | **step 6 完成**（发布点搬进账本，事件带 seq/hash） |
| MCP 工具层 | `tools/`（6 个工具：`academic_search` `pdf_parse` `reference_manager` `library_query` `library_stats` `citation_rules`） | **step 6 完成**（运行中真实调用 `library_query`/`library_stats`/`citation_rules`，落 `tool.called`） |
| 轨迹账本（不可篡改、可追溯） | `ledger/sqlite_store.py` + `ledger/recorder.py` + `ledger/verify.py` | **step 6 完成**（SQLite 追加式哈希链 + CLI 校验 + 篡改演示） |
| 版本化产物 | `ledger/artifacts.py` + `data/artifacts/<run>/` | **step 6 完成**（14 个产物版本/次，`survey.draft` 与 `validation.report` 均 v1→v2） |
| 文献表 260 篇规模 | `backend/db.py` + `agents/literature_search.py` | **step 5 完成** 200 篇检索 + **step 8 完成** 补齐 60 篇（见 §10） |
| 引用校验（真实/格式/可追溯） | `agents/citation_validation_agent.py` | **step 6 完成**（`citation_rules` 规则引擎 + 报告产物） |
| 综述 ≥5 页、≥200 引用 | `agents/survey_writing.py` + 配额表 | **step 6 达成下限 / step 7 可接 LLM**：模板模式 14000+ 字（≈14 页）、200/200 篇覆盖；配 Key 后逐节生成（`llm_sections` 标注哪几节真的用了模型） |
| LLM 接入（模型设置 → 计划/正文） | `llm/client.py`、`llm/planner.py`、`agents/base.py::ask_llm` | **step 7 完成**（无 Key 自动退回模板；`model.called` 只记指纹） |
| 导出交付（正文 + BibTeX + 清单） | `backend/main.py::export_survey` | **step 7 完成**（zip + `manifest.json` 带链头哈希） |
| 技术栈（FastAPI / React / Docker） | `pyproject.toml`、`frontend/`、`docker-compose.yml` | **step 7 完成**（`docker compose up -d --build` 一键起，Nginx 同源反代） |

---

## 12. 下一步

| step | 内容 | 替换点（代码中的 TODO 标记） |
|---|---|---|
| ~~step 4~~ | ~~前后端联调 + WebSocket 事件流~~ | **已完成**：`src/api/client.ts`、`hooks/useWorkspace.ts`、`backend/events.py` |
| ~~step 5~~ | ~~真实检索：多源降级 + 滚雪球 + 去重，补 200 篇与来源配额~~ | **已完成**：`tools/academic_search.py`、`tools/manual_import.py`、`agents/literature_search.py`、`data/curated/` |
| ~~step 6~~ | ~~编排落库：真派发 + 哈希链账本 + Timeline 接账本 + 版本化产物~~ | **已完成**：`agents/orchestrator.py`、`ledger/sqlite_store.py`、`ledger/artifacts.py`、`backend/bridge.py`、`tests/test_ledger.py` |
| ~~step 5b~~ | ~~导入 30 篇中文核心后重跑检索~~ | **已由 step 8 完成**：`python -m tools.manual_import` + `scripts/seed_curated.py`（中文核心 30/30、缺口 0） |
| ~~step 7~~ | ~~接 LLM + 模型设置弹窗 + 导出 + Docker 一键部署~~ | **已完成**：`llm/`、`llm/planner.py`、`agents/base.py::ask_llm`、`survey_writing._compose_with_llm`、`frontend/src/components/LLMSettingsDialog.tsx`、`backend/main.py::export_survey`、`docker-compose.yml` + 两个 Dockerfile + `frontend/nginx.conf` |
| ~~step 8~~ | ~~数据补齐：知网中文核心 30 + 综述 16 + 标准 5 + 白皮书 2；摘要关键词 + 六章编号 + RIS 导出~~ | **已完成**：`tools/manual_import.py`（双语表头）、`scripts/curate_from_crossref.py`、`scripts/seed_curated.py`、`agents/method_design.py::SECTION_TEMPLATE`、`agents/survey_writing.py::_keywords/_ris`、`backend/main.py::export_survey` |
| 后续（未开始） | DOCX/PDF 排版、`data_analysis` 真聚类与图表、`method_design` 抽取式改造、K8s、Skills/工具面板/Markdown 渲染（见 `docs/PLAN-作业2差距与开发计划.md` D2–D5） | `data_analysis.py::run`（`PLACEHOLDER`）、`frontend/src/panels/RightPanel.tsx` |

### 12.1 step 6 验收清单（本地已逐项实测）

| # | 操作 | 期望 |
|---|---|---|
| 1 | `uvicorn backend.main:app --port 8000` + `cd frontend && pnpm dev` | 顶栏「事件流已连接 / live 数据」，左栏 260 篇 |
| 2 | 浏览器点顶栏 **「计划审批」** | 计划卡片从「待审批」变「运行中」，5 步依次 运行中 → 完成；顶栏进度 0/5 → 5/5 |
| 3 | 看右栏 Timeline | 约 53 条事件滚动，`plan.step.scheduled → agent.started → tool.called → artifact.created → agent.finished`，末尾 `run.finished` 摘要含「链校验 OK」 |
| 4 | 看右栏 Artifact | 14 个版本化产物，`survey.draft` v1→v2、`validation.report` v1→v2、`refs.bib` 等 |
| 5 | 刷新页面 | 状态不丢：计划卡片仍「全部完成」（来自 `/timeline` 历史折叠），产物仍在 |
| 6 | `curl /ledger/<run_id>` | `chain.ok=true` + `head_hash`，事件数与 Timeline 一致 |
| 7 | `python -m ledger.verify --run <run_id>` | 「哈希链校验：OK（无篡改）」 |
| 8 | `python -m ledger.verify --tamper-demo` | 「哈希链校验：FAILED」并指出哪条 seq 对不上（只改临时副本） |

---

## 13. LLM 接入与模型设置（step 7）

### 13.1 三级后端，任选其一都能跑

`llm/client.py` 按顺序挑实现，**不需要你装任何 SDK**：

| 顺序 | 后端 | 触发条件 | 说明 |
| --- | --- | --- | --- |
| 1 | `openai` SDK | `pip install openai` | 走 `OpenAI(base_url=...)`，最省心 |
| 2 | `litellm` | `pip install litellm` | 多供应商统一入口 |
| 3 | 标准库 `urllib` | 默认（当前机器就是这档） | 直连 `/chat/completions`，零依赖；`AI4S_LLM_BACKEND=urllib` 可强制 |

`POST /plan` 与 `POST /run/start` 都接受同一个可选的 `llm` 字段：

```json
{"api_base": "https://api.deepseek.com", "api_key": "sk-...", "model": "deepseek-chat"}
```

- `api_base` 缺省 `https://api.deepseek.com`，`model` 缺省 `deepseek-chat`；
- 自动补 `/chat/completions`；若 404 再试 `/v1/chat/completions`（兼容只暴露 v1 的网关）；
- **没有 `api_key` 就直接走规则模板**，连请求都不发（毫秒级返回，答辩断网也不卡）。

### 13.2 三条红线（评审会问）

1. **计划结构不由模型决定**：模型只重写每步 `title/objective/acceptance`；
   `step_id / agent_name / depends_on` 全部来自 `agents/plan.py::SURVEY_PIPELINE`。
   LLM 返回缺步、多步、带环、写错智能体名 → `merge_plan` 拒绝整体回退模板（`generator=template` + `note` 写明原因）。
2. **引用不由模型编**：`SurveyWritingAgent` 给每节只喂 10 篇候选文献（含 `ref_no`），
   `_clean_llm_body()` 把不在候选集合里的 `[n]` 全部删掉；若清洗后没有有效引用或正文 < 240 字，**该节整节回退模板**并
   发 `agent.degraded`。所以「200 篇真实引用」这条底线不依赖模型守规矩。
3. **Key 不进账本**：`LLMConfig.public()` 只给 `api_base/model/key_fingerprint`；
   日志与事件里 key 一律 `_redact()`。验证方式：`GET /ledger/<run_id>` 里 `model.called` 事件
   只有 8 位指纹（如 `key=deadbeef`），全文搜不到 `sk-`。

### 13.3 前端状态机

```
idle ──输入需求──▶ planning ──/plan 成功──▶ planned ──点「计划审批」──▶ running ──5/5──▶ done
  ▲                                                                      │
  └────────────────────「再次运行」（清空 plan/steps/进度）─────────────────┘
```

- `idle`：主按钮「等待需求」disabled，中栏是引导卡片；**刷新不会自动发 `/plan`**；
- `planned`：主按钮「计划审批」（蓝），计划头显示来源徽标（LLM/模板）与 `note`；
- `running`：主按钮「停止运行」+ 进度 `n/5`；`/run/stop` 或跑完都进 `done`；
- `done`：主按钮「再次运行」，点击后清空本轮计划与步骤状态（账本历史与产物不回滚）。
- 规划失败（后端不可达）时插入一条 **system 消息**说明原因，并用本地 5 步模板兜底，仍可审批——
  不会因为一次网络抖动就卡死演示。

模型配置只存浏览器：`localStorage["ai4s.llm.config"] = {api_base, api_key, model}`；
「模型设置」弹窗里 Key 是 `type="password"`（可点「显示」），提供「清除 Key」。

### 13.4 data_analysis 占位与前端图表

`DataAnalysisAgent` 仍是 `PLACEHOLDER`：它用真实元数据算来源/年份/主题分布（`library_stats`），
但**不做语义聚类、不画图**，并显式发 `agent.degraded`。前端据此：

- 计划第 02 步下方标注「图表生成（待接入 LLM）」；
- 右栏 Notebook 顶部画一张**文献年份分布柱状图**（纯 `div` + CSS，无新依赖），数据来自 `papers.year`；
- 图表标题右侧也有同一枚 `图表生成（待接入 LLM）` 徽标，卡片副标题写「待接入 LLM：语义聚类与图表解读」。

这样做的好处：界面是完整的，且**没有一处假装 LLM 已经干了活**。

---

## 14. Docker 一键部署（step 7）

```bash
docker compose up -d --build       # 首次 3–6 分钟
docker compose ps                  # ai4s-backend / ai4s-frontend 都应 healthy
open http://localhost:8080
```

| 文件 | 作用 |
| --- | --- |
| `docker-compose.yml` | 默认只起 `backend` + `frontend`；`infra`（pg/redis/minio/qdrant）与 `tools`（独立 MCP）走 `--profile` |
| `backend/Dockerfile` | `python:3.14-slim` → `pip install -e .` → `uvicorn backend.main:app`；带 `/healthz` HEALTHCHECK |
| `frontend/Dockerfile` | 多阶段：`node:24-alpine` 跑 `npm run build`（`VITE_API_BASE=/api`）→ `nginx:1.28-alpine` 托管 |
| `frontend/nginx.conf` | `/api/` → `backend:8000/`；`/api/ws/` 带 `Upgrade` 头 → `backend:8000/ws/`；`/` SPA 回落 |
| `.dockerignore` | 排除 `node_modules`、`dist`、`data/artifacts`、`*.db`、截图 |

要点：

- **同源单端口**：浏览器只访问 8080，REST 走 `/api/*`，WS 走 `ws://localhost:8080/api/ws/timeline`，
  由 `frontend/src/api/client.ts` 的 `window.__AI4S_API_BASE__` / `VITE_API_BASE` 解析（相对基址会自动拼绝对 WS 地址）；
- **数据持久化**：`./data:/app/data`，文献库 + 账本 + 产物都在宿主机，`down` 后 `up` 数据仍在；
- **端口冲突**：`AI4S_WEB_PORT=8090 docker compose up -d`（本机实测 8080 曾被别的服务占用，换 8090 验证通过；
  2026-12-06 重建后 8080 已释放，两条命令都实测过）；
- **离线构建**：`docker compose build` 若因 Docker Hub 限流失败，把两个 Dockerfile 的 `FROM` 换成机器上已有的
  tag（`python:3.14-slim` / `node:24-alpine` / `nginx:1.28-alpine`）即可。

实测结果（`AI4S_WEB_PORT=8090`）：

```
$ docker compose ps
ai4s-backend   Up (healthy)  0.0.0.0:8000->8000/tcp
ai4s-frontend  Up (healthy)  0.0.0.0:8090->80/tcp

$ curl -s localhost:8090/api/healthz
{"status":"ok","version":"0.7.0-step7","papers":260,"db":"/app/data/ai4s.db",...}

$ curl -s -o out.zip -w "%{http_code} %{size_download}\n" "localhost:8090/api/export"
200 63221

$ node scripts/capture-step7.mjs   # APP_URL=http://127.0.0.1:8090/ MOCK_LLM=0
→ docs/frontend-step7-docker.png（Nginx 同源模式，模板模式 5/5 完成）
```

---

## 15. 导出与答辩材料

### 15.1 导出范围（`GET /export`）

`ai4s-survey-<run_id>.zip` 内含：

| 文件 | 内容 |
| --- | --- |
| `survey.draft.md` | 综述正文最新版（含 `[n]` 引用与文献索引） |
| `references.bib` | 200 篇 BibTeX（citekey 唯一，可直接进 LaTeX/Zotero） |
| `references.ris` | 200 篇 RIS（EndNote/Zotero 直接导入；作业 §5 要求「BibTeX **或** RIS」，两份都给） |
| `validation-report.json` | 引用校验报告（通过/未解析/格式问题逐条） |
| `validation-stats.json` | 按规则码的计数 |
| `search-records.json` | 检索中间产物（每篇的来源与筛选依据） |
| `search-coverage.json` | 覆盖度：目标 200 / 实际 / 缺口 |
| `library-stats.md` | 来源与年份分布表 |
| `outline.json` / `taxonomy.json` / `method-matrix.json` | 提纲、分类、方法矩阵 |
| `plan-execution.json` | 5 步计划与执行结果 |
| `manifest.json` | `{run_id, topic, exported_at, ledger{events, head_hash, chain_ok, verify_command}, artifacts{文件 → kind/version/chars}, library{...}}` |

`manifest.json` 的意义：拿到压缩包的人可以只用包内文件核对「正文/参考文献/报告确实来自这次运行，
且这次运行的账本没有被改过」——`ledger.head_hash` 与 `GET /ledger/<run_id>` 的 `chain.head_hash` 一致，
并直接给出复算命令 `python -m ledger.verify --run <run_id>`。

### 15.2 答辩材料清单

| 材料 | 位置 |
| --- | --- |
| 《答辩与交付说明》 | [`docs/DEFENSE.md`](docs/DEFENSE.md) |
| 配额报表 | [`docs/quota-report.md`](docs/quota-report.md)（`python scripts/quota_report.py --write` 重新生成） |
| 主截图（LLM 模式全链路） | `docs/frontend-step7.png`、`frontend-step7-idle/settings/running.png` |
| Docker 版截图 | `docs/frontend-step7-docker.png` |
| 正文样例 | `docs/sample-survey-draft.md` |
| 源码快照 | `docs/skeleton-snapshot.md`（`python scripts/make_skeleton.py`） |
| 运行证据 | `data/retrieval/report-*.json`、`data/artifacts/<run_id>/*`、`data/ai4s.db` |

### 15.3 step 7 验收清单（本地已逐项实测）

| # | 操作 | 期望 | 实测 |
| --- | --- | --- | --- |
| 1 | 顶栏「⚙️ 模型设置」 | 弹窗三项：Base URL（默认 `https://api.deepseek.com`）、Key（password）、模型（默认 `deepseek-chat`） | ✅ `docs/frontend-step7-settings.png` |
| 2 | 不填 Key 直接发需求 | `POST /plan` 返回 `generator=template`，主按钮变「计划审批」 | ✅ |
| 3 | 填 Key（或 mock）再发需求 | `generator=llm`，计划头显示「LLM 生成 · mock-gpt」 | ✅ `docs/frontend-step7.png` |
| 4 | 点「计划审批」 | `POST /run/start` 带 llm；`model.called` 事件 ≥ 6 条（计划 1 + 正文 10 节） | ✅ 11 次调用 / 64 事件 |
| 5 | 点「再次运行」 | 计划与步骤回到 idle，按钮回「等待需求」 | ✅ |
| 6 | 点「导出综述」 | 下载 zip，`manifest.json` 里 `chain_ok=true` | ✅ 59.9 KB / 12 文件 |
| 7 | `docker compose up -d --build` | 8080（或 `AI4S_WEB_PORT`）打开即用，`/api/*` 与 `/api/ws/*` 均通 | ✅ 8090 实测（截图 + WS snapshot） |
| 8 | `python scripts/quota_report.py` | 输出 §10 同款报表，260 篇、七类缺口 0（超配项如实标出） | ✅ |
