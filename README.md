# AI4S Survey Workbench

> 面向《软件需求工程》作业2 的 **AI for Science (AI4S) 系统**：WorkBuddy 风格三栏工作台 +
> Plan-First 智能体编排 + MCP 工具层 + 轨迹账本，用于产出「**智能体思维链压缩
> （Agent Chain-of-Thought Compression）**」方向的综述（≥ 5 页正文、≥ 200 篇参考文献）。

**当前进度：step 5 完成（真实检索：多源降级 + 引文滚雪球 + 配额核算）。**
已实测：`/agents`、`/plan`、`/search`、`/timeline`、`/run/start` 全部接通，`/ws/timeline` 推送 28 条
agent 生命周期事件（快照 + 增量 + 心跳），前端三栏在运行中实时更新（计划卡片状态、Timeline 自动滚动、
Artifact 由事件派生）；`pnpm build` 42 模块通过、`tsc` 0 error。
step 5 已用真实检索把文献表从 9 篇扩到 **209 篇**（9 种子 + 200 篇真实元数据），
来源配额与缺口见 [§10](#10-参考文献策略200-篇与配额调整)。
尚未开始：账本落库与哈希链（step 6）、综述正文写作与排版（step 7）、K8s 部署。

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
├── docker-compose.yml            # 本地编排（未改动）
├── .env.example                  # 环境变量样例
├── .gitignore
│
├── agents/                       # 编排层
│   ├── base.py                   # 接口基类：AgentSpec / AgentTask / AgentContext / AgentResult / BaseAgent
│   ├── plan.py                   # PlanStep / ExecutionPlan（拓扑序、环检测、默认 9 步工作流）
│   ├── registry.py               # 类注册表 + 预览实例 + 卡片（/agents 的数据源）
│   ├── planning_master.py        # 规划主智能体        [CORE]
│   ├── literature_search.py      # 文献检索智能体      [CORE]
│   ├── method_design.py          # 方法设计智能体      [SUPPORTING]
│   ├── data_analysis.py          # 数据分析智能体      [PLACEHOLDER]
│   ├── survey_writing.py         # 综述写作智能体      [CORE]
│   └── citation_validation_agent.py  # 引用校验智能体 + 规则引擎 [CORE]
│
├── backend/                      # 服务层
│   ├── __init__.py
│   ├── main.py                   # FastAPI：/agents /plan /search /write /validate /timeline /run/* + WS
│   ├── events.py                 # 进程内事件总线（发布/订阅 + 环形缓冲），/ws/timeline 的数据源
│   ├── db.py                     # SQLite 数据层（文献表，200 篇规模字段已定稿）
│   ├── Dockerfile
│   └── app/                      # P1–P4 分层预留（api/services/schemas/ws/core），step 4 未使用
│
├── tools/                        # 工具层（MCP 封装 + 真实检索客户端）
│   ├── base.py                   # MCPTool / ToolSpec / ToolResult / ToolRegistry
│   ├── mcp_server.py             # tools/list、tools/call
│   ├── academic_search.py        # 学术搜索：OpenAlex / S2 / arXiv / Crossref / OpenCitations 五源 + 磁盘缓存
│   ├── manual_import.py          # 中文核心手动导入（CSV / BibTeX 解析，不爬知网）
│   ├── pdf_parsing.py            # PDF 解析
│   └── reference_manager.py      # 引用管理（去重、citekey、BibTeX/RIS、配额）
│
├── ledger/                       # 轨迹账本（哈希链 + 版本化 Artifact）
│   ├── models.py
│   ├── store.py
│   └── recorder.py
│
├── data/
│   ├── seed_papers.json          # 9 篇种子文献（从你提供的 PDF 抽取的真实元数据）
│   ├── curated/                  # 人工策展目录：standards.json（15 条）/ whitepapers.json（16 条）
│   ├── inbox/                    # 中文核心导入目录（放知网导出的 CSV/BibTeX + 格式说明）
│   ├── retrieval/                # 每次检索的报告 report-<时间>.json（可审计）
│   ├── cache/                    # 各数据源响应缓存（openalex/crossref/arxiv/opencitations）
│   └── ai4s.db                   # SQLite（运行期生成，已 gitignore）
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
│   └── capture-step4.mjs         # 验收截图脚本（CDP 驱动 headless Chrome，自动点审批并截图）
│
└── docs/
    ├── README.md                 # 文档索引与截图说明
    └── frontend-step4.png        # 唯一主图：三栏工作台 + 实时事件流（step 5 后按 209 篇数据重拍）
```

`frontend/` 已从 step 1 的 Preact 骨架切到 **React 18**（原 `package.json` 里 preact 与 react 混装、
`jsxImportSource: preact`，与 React 组件库不兼容，必须切换）。`docker-compose.yml` 未改动。

---

## 2. 模块职责

| 模块 | 架构层（图3） | 职责 | 不做什么 |
|---|---|---|---|
| `frontend/` | 表现层 | 三栏工作台、事件流、Artifact 版本、Timeline | 不直接调外部学术 API |
| `backend/main.py` | 服务层 | HTTP 入口、参数校验、把数据层与规则引擎串起来 | 不写业务规则（规则在 agents） |
| `backend/db.py` | 服务层 | 文献表 schema、检索查询、citekey/BibTeX 生成 | 不含 HTTP、不含规则判定 |
| `agents/` | 编排层 | Plan-First 计划、6 个子智能体、引用规则引擎 | 不直接发网络请求（一律经 tools） |
| `tools/` | 工具层 | MCP 工具封装、统一参数校验与错误语义 | 不写账本（由调用方写） |
| `ledger/` | 基础设施层 | append-only 事件、哈希链、Artifact 登记 | 不做业务判断 |

依赖方向（单向）：

```text
frontend ──HTTP/WS──> backend/main.py ──> agents/ ──> tools/
                            │                 │
                            └──> backend/db.py └──> ledger/
```

`agents/citation_validation_agent.py` 的规则引擎是**纯函数**（不 import db、不联网），
因此 `backend/main.py` 把 `db.list_papers()` 的结果传进去即可；测试时可直接传内存列表。

---

## 3. 智能体注册表（`GET /agents`）

| name | type | status | 细分级 | 输入 → 输出 | 依赖工具 |
|---|---|---|---|---|---|
| `planning_master` | master | core | CORE | `request` → `plan.execution` | — |
| `literature_search` | sub | core | CORE | `topic` → `search.records` / `search.screened` / `search.coverage` | academic_search, pdf_parse, reference_manager |
| `method_design` | sub | core | SUPPORTING | `screened` → `taxonomy` / `outline` / `method.matrix` | pdf_parse, reference_manager |
| `data_analysis` | sub | **placeholder** | PLACEHOLDER | `records` → `stats.tables` / `stats.figures` | data_visualization（待注册） |
| `survey_writing` | sub | core | CORE | `outline` → `survey.draft` / `survey.final` / `refs.bib` | pdf_parse, reference_manager |
| `citation_validation` | sub | core | CORE | `draft`+`refs` → `validation.report` | academic_search, pdf_parse, reference_manager |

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

启动时自动建表并灌入 9 篇种子文献（`lifespan` 内 `init_db()` + `seed_if_empty()`），
无需手动初始化。验证：

```bash
curl -s http://127.0.0.1:8000/healthz
# {"status":"ok","service":"ai4s-survey-workbench-backend","version":"0.3.0-step4","papers":9,"events":1,"ws_subscribers":0,...}
```

重置数据：`python -m backend.db --reset`（或删掉 `data/ai4s.db` 后重启）。

### 6.3 八条 curl 示例

```bash
BASE=http://127.0.0.1:8000

# 1) GET /agents —— 6 个智能体
curl -s $BASE/agents

# 2) POST /plan —— Plan-First 固定 5 步
curl -s -X POST $BASE/plan \
  -H "Content-Type: application/json" \
  -d '{"topic":"智能体思维链压缩综述"}'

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

# 7) POST /run/start —— 启动演示调度（200ms 一步，便于肉眼观察）
curl -s -X POST $BASE/run/start \
  -H "Content-Type: application/json" \
  -d '{"topic":"智能体思维链压缩综述","interval_ms":200}'

# 8) POST /run/stop —— 取消当前运行
curl -s -X POST $BASE/run/stop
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
| POST | `/plan` | `{"topic": str}` | `{plan_id, topic, created_at, steps[5]}`，每步含 `step_id/agent_name/status/description`（附 `depends_on`） |
| POST | `/search` | `{"seed_dois":[...],"keywords":[...],"limit":200}` | `{papers[], count, total_matched, limit, modes, note}` |
| POST | `/write` | `{"outline":[...],"section":"研究现状"}` | `{section, content, citations[], citation_ids[], word_count, generator}` |
| POST | `/validate` | `{"citations":[...]}` | `{ok, total, resolved, rule_version, counts_by_code, issues[], checked_at}` |
| GET | `/timeline` | `?limit=80` | `{events[], count, subscribers, note}`，事件按 `seq` 升序 |
| POST | `/run/start` | `{"topic": str, "interval_ms": 450}` | `{run_id, topic, steps, interval_ms, note}`；后台逐条 publish |
| POST | `/run/stop` | — | `{stopped, run_id}` |
| WS | `/ws/timeline` | — | 先 `{"type":"snapshot",...}`，后逐条 `{"type":"event",...}`，空闲 `{"type":"ping"}` |
| GET | `/healthz` | — | `{status, service, version, papers, db, events, ws_subscribers}` |

事件对象：`{seq, at, ts, run_id, actor, event_type, level, summary, payload}`，
`event_type ∈ {run.*, plan.*, plan.step.scheduled, agent.started/finished/degraded, tool.called, artifact.created, system.ready}`。

`/search` 返回**对象而非裸数组**：`papers` 是列表，`total_matched` 用于「已返回 n / 命中 m」，
`modes` 标明本次走了哪种模式。裸数组在加分页时无法向后兼容，故 step 2 就定成对象。

固定 5 步计划（`/plan`）：文献检索 → 分类归档 → 提纲设计 → 分节写作 → 引用校验，
分别对应 `literature_search` / `data_analysis` / `method_design` / `survey_writing` / `citation_validation`。

### 6.5 启动前后端（step 4，两个终端）

```bash
# 终端 1 —— 后端（必须先起，前端要连它）
uvicorn backend.main:app --reload --port 8000

# 终端 2 —— 前端
cd frontend
pnpm dev                 # 等价 npm run dev
# VITE v5.4.21  ready in 400 ms
# ➜  Local:   http://localhost:5173/
```

浏览器打开 <http://localhost:5173>，顶栏会显示「事件流已连接 / live 数据」。
只起前端时不会报错：接口失败自动回落 `src/data/mock.ts`，顶栏变「mock 兜底」并给出可关闭的黄色提示条。

> WebSocket 依赖：`uvicorn[standard]`（`pyproject.toml` 已声明）。若环境里只装了裸 `uvicorn`，
> `/ws/timeline` 会返回 `Unsupported upgrade request`，补装即可：`pip install "uvicorn[standard]"`。

前端命令（实测）：

| 命令 | 作用 | 实测 |
|---|---|---|
| `pnpm dev` | Vite dev server（HMR） | 200 OK，`/src/hooks/useWorkspace.ts` 正常转译 |
| `pnpm build` | `tsc --noEmit && vite build` | 42 模块通过，dist 187 kB（gzip 61 kB） |
| `pnpm typecheck` | 只做类型检查 | 0 error |
| `pnpm preview` | 预览 dist 产物 | — |
| `node scripts/capture-step4.mjs` | CDP 驱动 Chrome 跑一遍并截图 | 生成 `docs/frontend-step4.png` |

### 6.6 真实检索与中文导入（step 5）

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

# 3) 中文核心手动导入（把知网导出的 CSV/BibTeX 放进 data/inbox/）
python -m tools.manual_import --dry-run    # 先校验格式
python -m tools.manual_import              # 再写库

# 4) 可选：配置 key 恢复被限流的源（不配也能跑，只是少了 OpenAlex 的前向引文）
#   OPENALEX_API_KEY=xxx  S2_API_KEY=yyy（写入 .env 或环境变量即可）
```

每次运行都会生成 `data/retrieval/report-<时间>.json`（数据源健康度、候选/选中数、配额缺口与调配明细），
答辩时可直接作为「检索过程可追溯」的证据。

---

## 7. 工作台与实时事件流（step 4）

三栏用 CSS Grid，宽度可拖拽（不是写死的比例）：

```text
grid-template-columns: 左栏(px) | 8px | minmax(420px, 1fr) | 8px | 右栏(px)
                          ↑拖拽          中栏吃掉剩余空间        ↑拖拽
```

实拍截图（点「计划审批」后 4 秒，`docs/frontend-step4.png`）：

![三栏工作台 + 实时事件流](docs/frontend-step4.png)

### 7.1 每个面板的数据来源

| 面板 | 数据来源 | 刷新方式 |
|---|---|---|
| 左栏 · 文献库 | `POST /search`（默认返回全部 209 篇，step 5 起为真实检索结果） | 首次加载 + 输入关键词回车 |
| 左栏 · 文献库计数 | `count / total_matched / modes` | 同 `/search` |
| 中栏 · 计划卡片 | `POST /plan` 的 `steps[]` | 首次加载 |
| 中栏 · 卡片状态 | `plan.step.scheduled` / `agent.finished` 事件 | WS 实时 |
| 中栏 · 「占位」标签 | `GET /agents` 里 `status=placeholder` | 首次加载 |
| 右栏 · Timeline | `GET /timeline` 回填 + `/ws/timeline` 增量 | 实时，自动贴底 |
| 右栏 · Artifact | 由 `artifact.created` 事件派生版本 | 实时 |
| 顶栏 · 进度与运行态 | `runId` + `doneCount/total` | 实时 |
| 顶栏 · 「计划审批」 | `POST /run/start` | 点击 |

对话区仍为本地状态（P5 接 LLM 后端）；产物正文与 Notebook 执行也在后续步骤。

### 7.2 事件流是怎么走通的

```text
点「计划审批」 → POST /run/start → asyncio 后台任务 _simulate_run
      → TimelineBus.publish(每条事件) → 环形缓冲(recent 500)
      → 每个 WebSocket 订阅者各自的 asyncio.Queue → ws.send_json
      → 前端 connectTimeline → mergeEvents(按 seq 去重) → setSteps / setEvents
```

- **连接即回填**：连上先收 `snapshot`（最近 80 条），所以刷新页面事件不丢；
  再收 `event` 增量；15 秒无事件时服务端发 `ping` 保活，也让断线能被及时发现。
- **重连**：前端按 0.5s→1s→2s→4s→8s 退避重连，顶栏状态灯同步（绿/黄/红）。
- **事件 → 步骤状态**：`plan.step.scheduled` → 执行中，`agent.finished` → 完成，
  `agent.failed` → 失败，`run.started` → 全部重置为等待。映射函数在
  `frontend/src/hooks/useWorkspace.ts::reduceSteps`，一处可改。
- **慢消费者隔离**：每个订阅者一个队列，满了丢自己最旧的一条（`bus.dropped` 计数），
  不会拖住发布方。
- **换真编排**：把 `_simulate_run` 换成 `PlanningMasterAgent` 派发、`TimelineBus.publish`
  挪到 `LedgerRecorder` 写账本处即可，事件结构与前端代码都不用动（P6）。

一次演示运行会产生 28 条事件（5 步 × 5~6 条 + 运行首尾），默认 450ms 间隔，约 12 秒跑完；
`interval_ms` 可调到 200ms 快速过一遍。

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

## 8. 编排与账本约定（P2 实现，接口已定）

Plan-First 流程：

```text
用户请求 → planning_master 生成 ExecutionPlan(DAG) → 人工审批 → 按拓扑序派发 AgentTask
        → 子智能体执行（工具调用落账本）→ 引用校验失败则 replan 回退到写作/检索
```

账本事件字典：`run.* / plan.* / agent.* / tool.* / model.* / artifact.* / human.*`；
`seq` 单调递增，`hash = sha256(prev_hash | 规范序列化字段)`，`InMemoryLedgerStore.verify_chain()` 可验篡改。
Artifact kind：`plan.execution` / `search.records` / `search.screened` / `taxonomy` / `outline` /
`method.matrix` / `survey.draft` / `survey.final` / `refs.bib` / `validation.report` …

step 4 的 `backend/events.py` 已经把这套字典在**传输层**跑通（`seq` 与账本同义、字段同名）；
P6 要做的是把发布点从 `_simulate_run` 换到 `LedgerRecorder.append()`，让 `hash` 链一起进事件。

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

## 10. 参考文献策略（200 篇与配额调整）

目标 200 篇，7 类来源配额（作业「参考文献来源建议」）编码在 `tools/reference_manager.py::REQUIRED_QUOTA`
与 `agents/literature_search.py::QUOTA` 两处，数值一致：

| 来源类型 | 目标 | **实际入库** | 说明 |
|---|---|---|---|
| 期刊会议 | 80 | **131** | 承接了其他类的缺口（+51） |
| 综述 | 30 | **16** | 不足，缺口 14 已调配 |
| 标准 | 20 | **15** | AI 标准供给有限（ISO/IEC SC 42、NIST、IEEE 共 15 条） |
| 中文核心 | 30 | **0** | **待你手动导入**（`data/inbox/`，见下） |
| 白皮书 | 20 | **18** | 厂商技术报告/系统卡 + 治理框架 16 条 + 检索补 2 条 |
| 专著 | 10 | **10** | Crossref `type:book-chapter` 定向补检 |
| 预印本 | 10 | **10** | arXiv |
| **合计** | **200** | **200**（+9 种子 = 209） | |

### 10.1 配额调整原因（需同步写进综述「文献来源说明」）

1. **中文核心 30 篇 = 0（如实留空）**：知网/万方元数据受机构授权约束，脚本化抓取既不合规也不稳定。
   代码只提供**手动导入接口**：把知网导出的 CSV/BibTeX 放进 `data/inbox/`，运行
   `python -m tools.manual_import`（支持中英文列名、UTF-8/GBK、缺 DOI 不报错）。导入后
   `source_type=中文核心`，配额缺口会自动收窄，重跑检索即可把名额还给其他类。
2. **标准 20 → 15**：ISO/IEC JTC 1/SC 42 系列 + NIST AI RMF/生成式画像 + IEEE 7010 等可核验条目共 15 条，
   不为了凑数编造标准号（策展条目里 `verified=0` 的表示「编号/年份待答辩前人工核对」）。
3. **缺口分摊**：标准缺 5、白皮书缺 2、综述缺 14、中文核心缺 30，合计 51 篇，按约定全部摊到
   **期刊会议（+51）**，若期刊会议供给不足则继续摊到**预印本**（`OVERFLOW_ORDER`）。
   摊派逻辑在 `_select_by_quota()`，每次运行都在报告 `redistribution` 里留痕。

### 10.2 检索链路与数据源降级（step 5 实测）

```text
18 条检索式 ─┬─ OpenAlex（主）──── 429/额度 $0 → 标记「限流」，本轮不再请求
             ├─ Semantic Scholar ─ 429（无 key）→ 同上限流
             ├─ arXiv（预印本）─── ✅ 53 条
             └─ Crossref（补充主力）✅ 748 条
9 篇种子 ─── OpenCitations 前向/后向引用 DOI（12 + 3）→ arXiv id_list 批量 + Crossref 逐条解析
策展目录 ─── data/curated/standards.json(15) + whitepapers.json(16)
中文导入 ─── data/inbox/*.csv|*.bib（当前为空，「中文核心 0 篇」是真实状态）
      ↓ 去重（DOI/标题，策展与手动优先）
      ↓ 配额选片 → 分配 ref_no（种子 1–9，新增 10–209）→ 写 SQLite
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
| 智能体编排、调度、协作 | `agents/`（Plan-First + DAG） | 计划接口 + 事件流就绪；LLM 编排 step 6 |
| 6 个智能体 | `agents/` 6 个类 + 注册表 | **step 2 完成**（/agents 可读，前端已标「占位」） |
| 实时事件流（架构图硬性要求） | `backend/events.py` + `WS /ws/timeline` + 右栏 Timeline | **step 4 完成**（快照/增量/心跳/重连） |
| MCP 工具层 | `tools/academic_search.py`（`academic_search` 工具） | **step 5 完成**（真实网络调用 + 缓存 + 预算） |
| 轨迹账本 | `ledger/`（哈希链 + Artifact） | 内存实现可用；事件结构已对齐，step 6 落库 |
| 文献表 200 篇规模 | `backend/db.py` + `agents/literature_search.py` | **step 5 完成**（209 篇真实元数据，187 篇有 DOI） |
| 引用校验（真实/格式/可追溯） | `agents/citation_validation_agent.py` | **step 2 完成**（3 条硬规则） |
| 综述 ≥5 页、≥200 引用 | `survey_writing` + 配额表 | step 7 |
| 技术栈（FastAPI / React / Docker） | `pyproject.toml`、`frontend/`、`docker-compose.yml` | **step 4 完成**（REST + WS 已联调） |

---

## 12. 下一步

| step | 内容 | 替换点（代码中的 TODO 标记） |
|---|---|---|
| ~~step 4~~ | ~~前后端联调 + WebSocket 事件流~~ | **已完成**：`src/api/client.ts`、`hooks/useWorkspace.ts`、`backend/events.py` |
| ~~step 5~~ | ~~真实检索：多源降级 + 滚雪球 + 去重，补 200 篇与来源配额~~ | **已完成**：`tools/academic_search.py`、`tools/manual_import.py`、`agents/literature_search.py`、`data/curated/` |
| step 5b | 你导入 30 篇中文核心（`data/inbox/`）后重跑 `--limit 220`，中文核心缺口归零 | `python -m tools.manual_import` → `python -m agents.literature_search --limit 220` |
| step 6 | 编排引擎落库：LLM 生成计划、审批、账本写入、Timeline 接账本 | `_plan_steps`、`_simulate_run`、`planning_master.run` |
| step 7 | 写作 + 校验闭环（≥5 页 / ≥200 引用）+ 视觉打磨 + K8s 部署 | `_MOCK_PARAGRAPH`、`CitationValidationAgent.run` |
