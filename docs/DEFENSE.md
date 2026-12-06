# 答辩与交付说明 / Defense & Handover Guide

> 《软件需求工程》作业 2 —— WorkBuddy 式 AI4S 系统（Plan-First 编排 + 哈希链账本 + 200 篇真实文献综述）
> 版本：`0.7.0-step7`（最终交付版）　·　代码仓库：`requirement_homework/`

---

## 0. 一分钟版

| 你要什么 | 一条命令 / 一个入口 |
| --- | --- |
| 一键起系统（评审现场） | `docker compose up -d --build` → <http://localhost:8080> |
| 本地开发（改代码） | 后端 `uvicorn backend.main:app --port 8000` + 前端 `cd frontend && pnpm dev` → <http://localhost:5173> |
| 证明「时间线不是演出来的」 | `python -m ledger.verify --run <run_id>` 与 `python -m ledger.verify --tamper-demo` |
| 拿交付物（正文 + BibTeX + 清单） | 界面右上角「导出综述」，或 `curl -o survey.zip localhost:8000/export` |
| 配额报表 | `python scripts/quota_report.py --write` → `docs/quota-report.md` |

---

## 1. Docker 一键启动演示（推荐）

### 1.1 起服务

```bash
cd requirement_homework
docker compose up -d --build          # 首次构建约 3–6 分钟（装依赖 + 打包前端）
docker compose ps                     # 两个容器都应为 healthy
```

| 容器 | 端口 | 说明 |
| --- | --- | --- |
| `ai4s-frontend` | **8080 → 80** | Nginx 托管前端，`/api/*` 反代到后端，`/api/ws/*` 升级为 WebSocket |
| `ai4s-backend` | 8000 | FastAPI + SQLite，`./data` 挂载为 `/app/data` |

打开 <http://localhost:8080>，顶栏出现「事件流已连接 / live 数据」即成功。

> 端口被占用（本机 8080 被别的服务占了）：`AI4S_WEB_PORT=8090 docker compose up -d`，浏览器改 8090；
> 后端直连端口同理可用 `AI4S_API_PORT=8010` 覆盖。

### 1.2 三行自检

```bash
curl -s localhost:8080/api/healthz          # 经 Nginx 反代，应返回 version=0.7.0-step7, papers=260
curl -s localhost:8000/healthz | python -m json.tool | head -6   # 直连后端（调试用）
curl -s -o /dev/null -w "%{http_code} %{content_type} %{size_download}\n" \
     localhost:8080/api/export              # 应看到 200 application/zip 6xxxx
# 或者一条命令跑完整链路（约 5 秒，含导出与链校验）
python scripts/smoke_check.py               # 默认打 http://127.0.0.1:8080（换端口用 AI4S_BASE=…）
```

### 1.3 数据不丢

- `./data:/app/data` 挂载：`ai4s.db`（文献库 + **哈希链账本**）、`artifacts/`（版本化产物）、`inbox/`（知网 CSV）都在宿主机；
- `docker compose down` 再 `up -d`，账本与产物仍在；只有 `docker compose down -v`（删卷）才会丢基础设施卷，`./data` 依然安全。

### 1.4 其它 profile

```bash
docker compose --profile infra up -d     # Postgres / Redis / MinIO / Qdrant（后续里程碑用，演示不需要）
docker compose --profile tools up -d     # 独立 MCP 工具进程（SSE :8765），默认由后端进程内直连
```

> 说明：本机（答辩笔记本）实测 Docker Hub 拉取受限时，可把 `backend/Dockerfile` 的 `FROM` 与
> `frontend/Dockerfile` 的 `node/nginx` 镜像改成机器上已有的 tag（如 `python:3.14-slim`、
> `node:24-alpine`、`nginx:1.28-alpine`），`docker compose build` 即可离线完成。

---

## 2. 演示动线（6 分钟）

| # | 操作 | 屏幕上应该看到 | 对应的真实行为 |
| --- | --- | --- | --- |
| 1 | 打开 <http://localhost:8080> | 左栏 260 篇文献、中栏「还没有执行计划」引导、顶栏按钮「等待需求」禁用 | `GET /search` 读 SQLite；`/timeline` 回放上次账本 |
| 2 | 点 **⚙️ 模型设置**，填 Base URL / Key / 模型，保存 | 顶栏徽标从「模板模式」变「LLM · deepseek-chat」 | 只写 `localStorage`，**不发请求、不落库** |
| 3 | 在输入框写「帮我写一篇《智能体思维链压缩》方向的综述，不少于 5 页、200 篇参考文献」，回车 | 用户消息 → 规划智能体回「已生成 5 步计划」；按钮变 **计划审批** | `POST /plan`（带 llm 配置）；无 Key 时后端毫秒级返回模板 |
| 4 | 点 **计划审批** | 按钮变「停止运行」，进度 `0/5 → 5/5`，右栏 Timeline 连续滚出 ~60 条 | `POST /run/start` → `PlanningMasterAgent` 派发 5 个子智能体，每条事件先落账本再推 WS |
| 5 | 看右栏 **Artifact** | 11 张卡：`plan.execution`→`search.records`→`stats.tables`→`taxonomy`→`outline`→`survey.draft`（**v1→v2**）→`refs.bib`→`validation.report`（**v1→v2**） | 每张卡都对应 `data/artifacts/<run_id>/xxx-vN.ext` 的真实文件 |
| 6 | 点 **导出综述** | 下载 `ai4s-survey-run-xxxxxxxx.zip` | `GET /export` 打包正文 + BibTeX + 校验报告 + `manifest.json`（含链头哈希） |
| 7 | 终端跑 `python -m ledger.verify --run <run_id>` | 「哈希链校验：OK（无篡改）」+ 逐条 `seq/actor/hash` | 从 SQLite 复算 60 条事件的 SHA-256 链 |

> 没有 Key 也能走完 1–7 步（第 3 步退回规则模板，正文变成模板句 + 真实 `[n]` 引用），
> 这正是答辩机断网时的兜底路径。

---

## 3. 大模型接入（三种模式）

| 模式 | 触发条件 | 计划 | 正文 | 账本事件 |
| --- | --- | --- | --- | --- |
| **A. 真实模型** | 模型设置里填了 Key（DeepSeek / 任意 OpenAI 兼容端点） | LLM 重写 5 步的 title/objective/acceptance | 逐节 400–600 字，引用 `[n]` 只能取自该节给定文献 | 每次调用写 `model.called`（token/耗时/模型/`key_fingerprint`） |
| **B. 离线假模型** | 先跑 `python scripts/mock_llm_server.py --port 9911`，Base URL 填 `http://127.0.0.1:9911/v1`、Key 填 `mock` | 同上（确定性 JSON） | 同上（确定性段落） | 同上（`backend=http`） |
| **C. 规则模板** | 没填 Key，或调用失败/超时 | 代码固定的 5 步计划 | 规则句 + 真实 `[n]` 引用 + 分类文献索引 | `model.failed` / `agent.degraded`，账本照常 |

**三条设计红线**（可在答辩时讲）：

1. **结构不由模型决定**：`llm/planner.py` 只让模型写「这一步做什么」，5 步与依赖关系写死在 `agents/plan.py::SURVEY_PIPELINE`——否则用户审批的可能是漏步/带环的计划；
2. **引用不由模型编**：`SurveyWritingAgent._clean_llm_body()` 会剔除所有不在本节候选 `ref_no` 集合里的 `[n]`；某节清洗后没有有效引用，该节**整节回退模板**并发 `agent.degraded`；
3. **Key 不进账本**：`LLMConfig.public()` 只暴露 `api_base/model/key_fingerprint`；错误信息再做一次 `_redact()`。可以用
   `grep -c "sk-" data/ai4s.db` 或直接看 `GET /ledger/<run_id>` 的 `model.called` 事件验证（只见 8 位指纹）。

依赖实现：优先 `openai` SDK → 其次 `litellm` → 都没有则用标准库 `urllib` 直连 OpenAI 兼容接口（`llm/client.py`）。
**任何一档都能跑**，所以镜像里不需要额外装 SDK（想用 SDK 时 `pip install openai` 即自动切换；
本机装的是裸环境，走的就是第 3 档，截图里的 `backend` 字段可作证明）。

**怎么在答辩时当场证明「模型真的被调用了」**：

```bash
curl -s localhost:8000/ledger/<run_id> | python -c "
import sys,json; d=json.load(sys.stdin)
calls=[e for e in d['events'] if e['event_type']=='model.called']
print(len(calls), '次调用'); print(json.dumps(calls[0]['payload'], ensure_ascii=False, indent=2))"
# 输出示例：11 次调用
# {"model":"mock-gpt","purpose":"plan","backend":"http","total_tokens":493,"elapsed_ms":12,
#  "api_base":"http://host.docker.internal:9911/v1","key_fingerprint":"deadbeef"}
```

没有 Key 时同一位置只会看到 `model.failed`（含 `error`），以及一条 `agent.degraded`（`fallback: template-plan`）——
两种路径都能在账本里查到，不存在「悄悄降级」。容器里连宿主机 mock 服务要用 `host.docker.internal`。

---

## 4. 哈希链防篡改演示（核心答辩点）

### 4.1 链是怎么算的

```
hash_n = sha256( prev_hash ‖ sha256( canonical_json({run_id, seq, ts, actor, event_type, payload}) ) )
```

- 每个 run 从 `seq=1` 开始，`prev_hash` 取上一条的 `hash`（首条为 `"0"*64`）；
- `UNIQUE(run_id, seq)` 让「插队/重放」在数据库层就失败；
- 时间线（WS）的每条事件都带 `payload.ledger_seq` 与 16 位 `hash` 前缀 —— **屏幕上那一行与账本里那一行是同一条**。

### 4.2 三条命令

```bash
# ① 正常校验（跑完一次运行后）
python -m ledger.verify --list                 # 最近几次 run 概览
python -m ledger.verify --run run-xxxxxxxx     # 逐条打印 seq/actor/hash，末尾「哈希链校验：OK（无篡改）」

# ② 篡改演示（只改临时副本，不动真账本）
python -m ledger.verify --tamper-demo          # 打印「哈希链校验：FAILED」并指出第一处断裂的 seq

# ③ 与 HTTP 视图对照
curl -s localhost:8000/ledger/run-xxxxxxxx | python -c "import sys,json; d=json.load(sys.stdin); print(d['chain'])"
```

预期输出（实测）：

```text
run run-xxxxxxxx：64 条事件，seq 1–64
链头哈希：8d1cc36d1f4c…
哈希链校验：OK（无篡改）
```

篡改后：

```text
哈希链校验：FAILED
  ! seq 1 run.started：存储 7e0342b9be9d4bda，重算 d12cdbdec4824662
```

### 4.3 为什么「改了就能发现」

- 改任意一条的 `payload` → 该条 `hash` 变 → 下一条的 `prev_hash` 对不上 → 从这里开始全链断裂；
- 删掉中间一条 → `seq` 出现空洞 + 后续 `prev_hash` 对不上；
- 想整体重算 → 必须按顺序重写全部后续 `hash` 并绕过 `UNIQUE` 约束，而这会留下 `updated_at` 与新文件 mtime；
  答辩时不用讲这么细，**一句「链是单向的，改一条就要改全部，而全部都在库里」**即可。

---

## 5. 参考文献配额报表（260 篇，缺口 0）

数据源：`data/ai4s.db`，当前 **260 篇**（自动生成：`python scripts/quota_report.py --write`）。

| 来源类型 | 建议篇数 | 实际 | 缺口 | 超配 |
| --- | --- | --- | --- | --- |
| 期刊会议 | 80 | 136 | — | 56 |
| 综述 | 30 | 30 | — | — |
| 标准 | 20 | 20 | — | — |
| 中文核心 | 30 | 30 | — | — |
| 白皮书 | 20 | 20 | — | — |
| 专著 | 10 | 10 | — | — |
| 预印本 | 10 | 14 | — | 4 |
| **合计** | **200** | **260** | **0** | — |

主题分布：显式压缩 151 / 隐式压缩 18 / 智能体场景特化 39 / 评估基准 52。

### 5.1 这 260 篇是怎么来的（四步，都能现场复跑）

1. **中文核心 30 篇**：知网导出的 `data/inbox/zhiwang30.csv`（双语表头 `Title-题名` 形式）→
   `python -m tools.manual_import --dry-run`（解析 30 / 跳过 0，3 行重复表头自动忽略）→
   `python -m tools.manual_import` 写库，`source_type=中文核心`、`origin=manual`。
2. **综述 16 篇**：`python scripts/curate_from_crossref.py --target 16` 走 Crossref 真实记录，
   DOI/年份/期刊全部可解析，检索式与命中数写在 `data/curated/surveys.json::query_log`（可复算）。
3. **标准 +5 / 白皮书 +2**：策展 JSON 新增 ISO/IEC 24030、5259-1、TR 5469、IEEE 7000、GB/T 41867，
   以及 AI Index 2025、信通院白皮书；`verified=0` 明示「编号/年份待人工核对」，不谎称已核验。
4. **写库与核对**：`python scripts/seed_curated.py`（按 DOI/标题幂等去重）→
   `python scripts/quota_report.py --write` 生成上面的表。

> 为什么「期刊会议 136 / 预印本 14」超配：那是真实检索结果，为了对齐建议值去删文献等于丢证据。
> 综述正文实际引用 200 个编号（`survey.draft.md` 末尾有「正文引用标记 200 处」统计）。

### 5.2 前端在哪看

左栏文献库底部「200 / 260」是已筛/总量；检索报告（`search.coverage` 产物）里逐类列出目标/实际/缺口，
Timeline 的 `tool.called(library_stats)` 事件也可点开看原始 JSON。导出 zip 里同时含
`references.bib` 与 `references.ris`（各 200 条），可直接进 Zotero/EndNote 复核引用真实性。

---

## 6. 系统架构（答辩画这张图）

```
浏览器 (Nginx 同源)
  ├─ 左栏 文献库 / 工作区树 ──────── GET /search, /agents
  ├─ 中栏 对话 + Plan-First 计划 ── POST /plan ─┐        POST /run/start ─┐
  ├─ 右栏 Timeline / Artifact ──── WS /ws/timeline ◀────── LedgerRecorder.emit()
  └─ 顶栏 模型设置 / 导出 ──────── GET /export ◀──────────── ArtifactStore
                                                          │
                            ┌─────────────────────────────┴──────────────────────┐
                            │ RunOrchestrator（agents/orchestrator.py）           │
                            │  PlanningMasterAgent                                │
                            │   ├─ literature_search  → library_query             │
                            │   ├─ data_analysis      → library_stats（占位标注） │
                            │   ├─ method_design      → 提纲/分类/矩阵            │
                            │   ├─ survey_writing     → 正文 v1（可接 LLM）       │
                            │   └─ citation_validation→ citation_rules → 报告     │
                            │  收敛回路：error→修订 v2；覆盖<200→补索引 v2       │
                            └─────────────────────────────┬──────────────────────┘
                                                          │ 追加式写
                                        data/ai4s.db::ledger_events（哈希链）
                                        data/artifacts/<run>/<kind>-vN.ext
```

**三个关键决策**（评审常问）：

1. **发布点是账本，不是前端**：`LedgerRecorder.emit()` 先 `store.append()` 成功，再回调监听器（`backend/bridge.py`）；
   没有「先推前端再落库」的路径，所以时间线天然不可领先事实；
2. **数据只走产物**：智能体之间不直接互调，上游结果一律 `save_artifact()`，下游由主智能体注入
   `AgentTask.inputs`（可审计、可重放、可版本对比）；
3. **没有 LLM 也必须能跑**：这是答辩电脑的现实约束，也是需求工程里「降级策略」的正经设计。

---

## 7. 验收对照（作业要求 → 实现）

| 作业要求 | 实现位置 | 证据 |
| --- | --- | --- |
| 三栏工作台 / Plan-First | `frontend/src/panels/*`、`agents/plan.py` | `docs/frontend-step7.png` |
| 6 个智能体 + 4 字段契约 | `agents/registry.py`、`GET /agents` | `curl /agents` 返回 6 条、键恰为 `name/type/status/description` |
| 主智能体调度 4 个子智能体 | `agents/planning_master.py::dispatch` | `/ledger` 事件里 `plan.step.scheduled` 依次出现 |
| 工具调用（MCP） | `tools/library.py`、`tools/base.py` | `tool.called` 事件（`library_query`/`library_stats`/`citation_rules`） |
| 哈希链账本不可篡改 | `ledger/sqlite_store.py`、`ledger/verify.py` | §4 三条命令 |
| 时间线来自账本 | `ledger/recorder.py` + `backend/bridge.py` | 每条事件有 `ledger_seq` / `hash` |
| 260 篇真实文献 + 引用 | `data/ai4s.db`、`agents/literature_search.py` | §5 报表；正文 200 个 `[n]`；导出含 BibTeX + RIS |
| 版本化产物 | `ledger/artifacts.py` | `survey-draft-v1.md → v2.md`，卡上显示 `v1→v2` |
| LLM 接入（P7） | `llm/client.py`、`llm/planner.py`、`agents/*` | `model.called` 事件（token/耗时） |
| 导出交付 | `backend/main.py::export_survey` | zip 内 `manifest.json` 带链头哈希 |
| 一键部署 | `docker-compose.yml`、两个 Dockerfile、`frontend/nginx.conf` | `docker compose up -d --build` |

---

## 8. 已知限制（如实交代）

1. **中文核心 0/30**：等你把知网 CSV 放进 `data/inbox/` 后按 §5.1 导入；本仓库不内置这批数据；
2. **图表是静态占位**：`data_analysis` 用真实元数据做规则统计（年份分布柱状图在前端由 `papers.year` 聚合），
   LLM 解读与可视化渲染标注为「图表生成（待接入 LLM）」；
3. **没有 Key 时正文质量有限**：模板句能保证「引用真实、可核对」，但不保证学术文采——这正是接 LLM 的理由；
4. **单进程内存总线**：多 worker 部署需要换 Redis pub/sub（`backend/events.py` 注释已标注）；
5. **Postgres 账本后端未实现**：`ledger/store.py::PostgresLedgerStore` 是里程碑 P4 的占位，当前用 SQLite（足够单机答辩）；
6. **`pdf_parse` / `reference_manager` 工具仍是 P3 占位**：运行链路不调用它们，误调时 `ToolRegistry.call` 返回 `ok=false`，不会击穿编排。

---

## 9. 接口速查

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/healthz` | 存活 + 版本 + 文献数 + 事件数 |
| GET | `/agents` | 6 个智能体（严格 4 字段） |
| POST | `/plan` | `{topic, llm?}` → 5 步计划（`generator: llm｜template`） |
| POST | `/run/start` | `{topic, interval_ms, llm?}` → 真实编排 |
| POST | `/run/stop` | 取消当前运行 |
| GET | `/runs` / `/ledger/{run_id}` | 账本概览 / 全量事件 + 链校验 |
| GET | `/artifacts/{run_id}/{kind}` | 单个产物最新版本原文 |
| GET | `/export?run_id=` | 打包下载（zip） |
| GET | `/timeline` + WS `/ws/timeline` | 事件流（历史 + 增量） |
| POST | `/search` `/write` `/validate` | 检索 / 分节写作 / 引用校验（单点调试用） |

---

## 10. 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 顶栏「mock 兜底」 | 前端连不上后端 | 确认 8000 端口在跑；Docker 场景确认 `ai4s-backend` healthy |
| 8080 打不开 | 端口被占 | 换端口起：`AI4S_WEB_PORT=8090 docker compose up -d`；或改 `docker-compose.yml` 的 `${AI4S_WEB_PORT:-8080}` |
| 规划一直「规划中…」 | Key 错/超时 | 后端日志有 `model.failed`；`model.called` 事件里看 `error`；改正后自动回退模板 |
| 导出 404 | 还没跑过任何 run | 先点一次「计划审批」；或 `GET /export?run_id=...` 指定 |
| 账本校验 FAILED | 有人改了库 | 这正是设计目的；用 `--run` 定位第一处断裂的 `seq` |
| 容器重建后文献库为空 | 未挂载 `./data` | 确认 `volumes: - ./data:/app/data` |
