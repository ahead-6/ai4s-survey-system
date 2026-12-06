# 作业2 需求核对与补齐计划

> 对照文件：`E:\homework\yan1\软件需求管理\大作业\作业2.docx`（2026-12-06 抽取，35 段 + 6 张表）
> 当前版本：`0.7.0-step7`　　·　核对时间：2026-12-06 14:40
> 结论：**9 项达标 / 6 项部分达标 / 20 项未实现**（另有 1 项 GPU/NPU 调度属于"无法真实实现，只能声明"）

---

## 0. 判定口径

| 标记 | 含义 |
| --- | --- |
| ✅ 达标 | 已实现且可现场演示/可复算 |
| ⚠️ 部分 | 有骨架或替代实现，但不满足原文表述（如"流式"只做到整块插入） |
| ❌ 缺失 | 没有实现，或只有 mock/占位（`NotImplementedError`） |
| ⛔ 不可行 | 客观条件不具备（无 GPU/NPU 集群），只能给出资源声明与调度策略说明 |

---

## 1. 逐条核对表

### 1.1 一、项目概述

| 编号 | 要求原文 | 现状 | 判定 |
| --- | --- | --- | --- |
| R1 | WorkBuddy 风格三栏工作台 | 左/中/右三栏 + 可拖拽分栏 + 顶栏，截图 `docs/frontend-step7.png` | ✅ |
| R2 | 综述 ≥5 页、≥200 参考文献、主题=学生研究方向 | 正文 15638 字符（≈14 页）、200 篇全覆盖、主题「智能体思维链压缩」 | ✅ |

### 1.2 二、总体架构图（四层）

| 编号 | 架构图元素 | 现状 | 判定 |
| --- | --- | --- | --- |
| R3 | UI：三栏 / 实时事件流 / 版本化 Artifact / Notebook & Timeline | 四者都有；但 Notebook 是**静态文案**（`RightPanel.tsx` 里写死 3 个 cell），不能执行 | ⚠️ |
| R4 | 编排层：主智能体 + 5 子智能体 | 6 个类齐全，`/agents` 严格 4 字段 | ✅ |
| R5 | 工具层：MCP Server + 学术搜索 / PDF 解析 / 代码执行 / 数据可视化 / 引用管理 / 技能市场 | 只有 `academic_search`、`library_query`、`library_stats`、`citation_rules` 可用；`pdf_parse`、`reference_manager` 是 `NotImplementedError`；**代码执行 / 数据可视化 / 技能市场 三个工具不存在** | ❌ |
| R6 | 基础设施：K8s / GPU-NPU / 关系数据库 / 向量数据库 / 轨迹账本 | 账本 ✅（SQLite 哈希链）；关系库是 SQLite 而非 PG；K8s、向量库缺；GPU/NPU 无 | ⚠️ |

### 1.3 三、WorkBuddy 风格界面（含交互表）

| 编号 | 要求 | 现状 | 判定 |
| --- | --- | --- | --- |
| R7 | 左栏：项目 / 工作流 / 文件 / **Skills**，树形导航 + 拖拽 | 项目树 ✅、工作流 ✅、文献库列表 ✅（不是文件树、无上传/拖拽）；**Skills 只是 `data/mock.ts` 的 4 条静态数据**，不能安装/启用/调用 | ❌ |
| R8 | 中栏：对话 + 计划 + 进度，**流式消息 / Markdown / 代码高亮** | 对话/计划/进度 ✅；消息是整块插入（无 token 级流式）、`whiteSpace: pre-wrap` 纯文本（无 Markdown）、无代码高亮 | ❌ |
| R9 | 右栏：**工具面板** / Artifact / Notebook / Timeline，**Tab 切换、图表、3D 预览** | Artifact/Notebook/Timeline 三 Tab ✅、年份柱状图 ✅；**没有"工具面板"Tab**、无 3D 预览 | ❌ |
| R10 | 顶栏：**模型选择** / 审批 / **安全** / **分支恢复** | 模型选择 ✅（⚙️ 模型设置弹窗 + 徽标）；审批 ✅；**安全状态无任何指示**；**分支恢复是 mock**（`WorkspaceLayout.tsx:103` 自己写着 "mock"） | ⚠️ |
| R11 | 支持 **Dashboard 与对话 Workspace 两种视图** | 只有工作台单视图（`App.tsx` 注释也说明未挂路由） | ❌ |

### 1.4 四、智能体编排机制

| 编号 | 要求 | 现状 | 判定 |
| --- | --- | --- | --- |
| R12 | Plan-First：自然语言 → 带依赖的执行计划 → 调度子智能体 | `agents/plan.py::SURVEY_PIPELINE` + DAG 拓扑 + 审批后派发 | ✅ |
| R13 | 全部执行写入轨迹账本（可追溯/复现/审计） | `ledger/sqlite_store.py` 哈希链 + `ledger/verify.py` | ✅ |
| R14 | 图4 工作流**9 步**：选题需求→检索→筛选→分类归档→提纲→初稿→校验→**交叉引用与修订**→**终稿提交** | 实现 5 步（检索→分类归档→提纲→写作→校验）；"筛选"合并在检索里、"修订"靠收敛回路隐式产出 v2、"终稿提交"没有对应动作与产物 | ⚠️ |

### 1.5 五、综述报告方案

| 编号 | 要求 | 现状 | 判定 |
| --- | --- | --- | --- |
| R15 | 结构：摘要+关键词 / 1 引言 / 2 理论基础 / 3 国内外研究现状 / 4 关键技术 / 5 挑战与趋势 / 6 结论 / 参考文献 | 10 节：摘要、1 引言、2 理论基础、3 分类学、4 显式压缩、5 隐式压缩、6 智能体场景、7 评测、8 挑战、9 结论 + 参考文献；**缺"关键词"**，章节编号与建议表不一致（内容能覆盖，形式不对齐） | ⚠️ |
| R16 | 来源配额 7 类（80+/30+/20+/30+/20+/10+/10+） | 配额结构与代码同源 ✅；**实际缺口 51**：中文核心 0/30、综述 16/30、标准 15/20、白皮书 18/20 | ⚠️ |
| R17 | 中文核心 30 篇（知网） | `data/inbox/zhiwang30.csv` **已在**（98 KB / 33 行真实知网导出），但 `manual_import --dry-run` 实测：**0 篇解析、33 行缺题名**——列名是知网双语表头 `Title-题名`，导入器只认 `题名` | ❌ |
| R18 | 质量保证：检索 / **PDF 解析** / 引用校验三个智能体；引用进引用管理工具，导出 **BibTeX 或 RIS** | 检索 ✅、校验 ✅、BibTeX ✅；**PDF 解析未实现**（`NotImplementedError`）、**引用管理工具未实现**、**无 RIS** | ❌ |

### 1.6 六、技术栈与里程碑

| 编号 | 要求 | 现状 | 判定 |
| --- | --- | --- | --- |
| R19 | 前端 React/TS/Tailwind | ✅ | ✅ |
| R20 | 后端 **FastAPI + Go** | 只有 FastAPI，**无任何 Go 代码**（无 `go.mod`/`*.go`） | ❌ |
| R21 | 智能体框架：LangChain / **自研编排引擎** | 自研 `agents/` 编排引擎 | ✅ |
| R22 | 通信：MCP / WebSocket | `tools/mcp_server.py` + `/ws/timeline` | ✅ |
| R23 | 存储：**PostgreSQL + Redis + MinIO + 向量数据库** | 全部 SQLite 单文件；`docker-compose.yml` 里写了 pg/redis/minio/qdrant 但**代码一个都没连** | ❌ |
| R24 | 部署：Docker + **Kubernetes** | Docker 一键起 ✅（8090 实测）；**无 k8s/ 清单、无 helm** | ⚠️ |
| R25 | 模型接入：**LiteLLM** 多模型统一接口 | 自研 OpenAI 兼容层（openai SDK → litellm → urllib 三级），**未安装 litellm、无 provider 路由/多模型下拉** | ⚠️ |
| R26 | P6 里程碑：K8s 部署 + **端到端测试** | 有 `tests/test_ledger.py`（7 例）+ `scripts/smoke_check.py`；**无 UI 级 E2E 断言**，K8s 缺 | ⚠️ |
| R27 | P1–P5 交付物（需求规格/三栏 UI/编排/MCP/Artifact/综述） | 均已有对应物；但**本次作业没有独立的"AI4S 系统需求规格说明"文档**（作业2 的 §7 能力映射要求体现"AI4S 系统需求规格"） | ⚠️ |

### 1.7 七、能力映射

| 编号 | 能力 | 现状 | 判定 |
| --- | --- | --- | --- |
| R28 | 需求管理：计划审批、**分支恢复** | 审批 ✅；分支恢复 mock | ❌ |
| R29 | 需求追踪：轨迹账本、Artifact 版本 | ✅ | ✅ |

---

## 2. 差距汇总（按"是否影响评分"排序）

| 级别 | 缺口 | 影响 |
| --- | --- | --- |
| **A. 硬性指标** | R17 中文核心 0/30（CSV 已在但导入器不认知网列名） | 综述"200 篇 + 配额"这一条会被扣分，且修复成本最低 |
| **A. 硬性指标** | R16 综述/标准/白皮书缺口 21 篇 | 同上 |
| **B. 架构图逐项对照** | R5 三个工具缺失（代码执行 / 数据可视化 / 技能市场）+ R5 两个工具占位（PDF 解析 / 引用管理） | 架构图是作业正文，评审会逐格对照 |
| **B. 架构图逐项对照** | R23 四种存储都没接（PG/Redis/MinIO/向量库） | 同上 |
| **B. 架构图逐项对照** | R24 K8s 缺、R20 Go 缺 | 技术栈表逐格对照 |
| **C. 界面交互表** | R8 流式/Markdown/代码高亮、R9 工具面板/3D、R10 安全/分支恢复、R11 Dashboard、R7 Skills | 界面表也是正文 |
| **C. 界面交互表** | R3 Notebook 静态 | 同上 |
| **D. 编排与报告** | R14 9 步工作流 → 现有 5 步、R15 缺关键词与章节编号、R18 无 RIS | 影响"工作流图"与"综述质量"叙述 |
| **E. 不可行** | GPU/NPU 调度 | 只能给资源声明 + 说明 |

---

## 3. 开发计划

### 阶段 0：数据达标（0.5 天，最先做，收益最高）

| 任务 | 改动点 | 验收 |
| --- | --- | --- |
| 0.1 导入器支持知网原始列名 | `tools/manual_import.py`：列名映射表加 `Title-题名 / Author-作者 / Source-文献来源 / Year-年 / DOI-DOI / Summary-摘要 / Keyword-关键词 / Organ-单位 / SrcDatabase-来源库`；兼容 GBK/UTF-8-BOM；`-` 与 `—` 两种分隔符 | `python -m tools.manual_import --dry-run` → 解析 30 篇，报告 0 行跳过 |
| 0.2 真导入 + 补配额 | `manual_import` → 补 21 篇综述/标准/白皮书（`data/curated/*.json` 人工策展，不编造）→ `literature_search --limit 220` | `python scripts/quota_report.py` 缺口 ≤5，`中文核心 30/30` |
| 0.3 关键词 + 章节编号对齐 | `agents/method_design.py::SECTION_TEMPLATE` 增「关键词」、编号与作业建议表一一对应；`survey_writing` 输出 RIS 索引块 | 导出 zip 里 `references.ris` 存在且 200 条 |

### 阶段 1：工具层补齐（2–3 天）

| 任务 | 改动点 | 验收 |
| --- | --- | --- |
| 1.1 `code_execution` 工具 | `tools/code_execution.py`：白名单 + 超时 + 输出截断 + 无网络；沙箱内跑 `pandas` 统计片段；事件 `tool.called` 记录代码哈希 | `POST /tools/call` 跑一段统计脚本，返回 stdout 且写账本 |
| 1.2 `data_visualization` 工具 | `tools/data_visualization.py`：matplotlib 出 PNG（年份分布、来源分布、压缩率对比），存为 artifact `charts/*.png` | 前端右栏出现真实 PNG 图表卡（不再靠 CSS 柱状图） |
| 1.3 `pdf_parse` 真实现 | `tools/pdf_parsing.py`：pymupdf 抽文本 → 分节 → 引用上下文切片；`NotImplementedError` 全部替换 | 给一篇 seed PDF，返回 `{pages, sections, contexts[]}` |
| 1.4 `reference_manager` 真实现 | `tools/reference_manager.py`：去重（DOI/标题相似）、citekey、BibTeX + **RIS** 导出、配额核算 | `POST /validate` 与 `/export` 都能拿到 RIS |
| 1.5 技能市场 | 后端 `skills/` 注册表（json 清单：名称/描述/所需工具/启用态）+ `GET/POST /skills`；前端左栏 Skills 面板可启用/禁用、显示依赖 | 前端启用「semantic-cluster」技能后，运行里 `skill.enabled` 事件出现 |
| 1.6 工具面板 Tab | `RightPanel` 增第 4 个 Tab「工具」：MCP 工具清单 + 最近调用（来自 `tool.called` 事件）+ 手动试跑 | 点开能看到 6+ 个工具与调用记录 |

### 阶段 2：界面达标（2 天）

| 任务 | 改动点 | 验收 |
| --- | --- | --- |
| 2.1 Markdown + 代码高亮 + 流式 | 自研轻量渲染器（不新增 npm 依赖）：段落/标题/列表/表格/行内代码/围栏代码 + 关键字高亮；后端加 `POST /write/stream`（SSE）或按事件增量推 `agent.delta` | 中栏消息渲染成排版文本，代码块有颜色，生成过程逐段出现 |
| 2.2 Dashboard 视图 | `App.tsx` 挂 hash 路由（`#/dashboard`、`#/workspace`）；Dashboard = 运行总览卡（最近 run、链状态、产物版本、配额环形图、事件速率） | 顶栏切换两个视图，Dashboard 数据全部来自 `/runs`、`/ledger` |
| 2.3 安全指示 + 分支恢复真实化 | 顶栏「安全」徽标（Key 是否本地、账本链状态、制品完整性）；`POST /runs/{id}/restore?seq=N` 从账本重放到指定 seq 并回填前端快照 | 改 `data/ai4s.db` 一条 payload → 徽标变红；点「分支恢复」后工作区回到该 seq 的状态 |
| 2.4 3D 预览 | `ArtifactTab` 增 3D 视图：纯 canvas 旋转的"证据网络"（论文-引用图），无第三方库 | 切换 3D 能看到可旋转图 |
| 2.5 文件树 + 技能节点 | 左栏补「文件」树（`data/artifacts/<run>/` 真实目录）与拖拽上传（inbox CSV） | 拖 CSV 进 inbox 区后可一键导入 |

### 阶段 3：基础设施（2–3 天）

| 任务 | 改动点 | 验收 |
| --- | --- | --- |
| 3.1 Redis 事件总线 | `backend/events.py` 抽象出 `Bus` 接口，`RedisBus`（pub/sub）与 `MemoryBus` 双实现，`AI4S_BUS=redis` 切换 | 起两个 uvicorn worker，前端仍能收到同一条事件 |
| 3.2 MinIO 产物存储 | `ledger/artifacts.py` 抽象 `ArtifactBackend`：Local / S3(MinIO) 双实现 | 产物写进 MinIO，`GET /artifacts/...` 仍可读 |
| 3.3 PostgreSQL 账本 | `ledger/store.py::PostgresLedgerStore` 落地（`asyncpg`），相同哈希链语义；`docs/ledger.sql` | `AI4S_LEDGER=postgres` 跑一次，`verify` 通过 |
| 3.4 向量库 + 语义聚类 | Qdrant：`tools/vector_index.py`（embedding 可用本地 hash-trick 或 DeepSeek embedding），`data_analysis` 改真聚类 | `agent.degraded` 消失，taxonomy 由聚类产出 |
| 3.5 LiteLLM 多模型 | 安装 `litellm`，`llm/client.py` 首选 litellm；模型下拉支持 `deepseek/deepseek-chat`、`qwen/qwen-max`、`openai/gpt-4o-mini` | 设置弹窗切换模型后 `model.called` 的 `backend=litellm` |
| 3.6 Go 组件 | 新增 `gateway/`（Go 1.22）：MCP 工具网关（转发 `/tools/call`、限流、审计日志），FastAPI 侧可选用 | `docker compose --profile go up` 后 `/tools/call` 经 Go 转发，日志有请求 id |
| 3.7 K8s 部署 | `deploy/k8s/`：namespace、backend/frontend Deployment+Service、Ingress、ConfigMap、PVC（data）、HPA；`deploy/README.md` 讲 kind 上跑通 | `kubectl apply -k deploy/k8s` 后 pod ready，`/healthz` 通过（本机无集群则用 kind 演示或录屏/日志） |

### 阶段 4：验收与材料（1 天）

| 任务 | 改动点 | 验收 |
| --- | --- | --- |
| 4.1 UI 级 E2E | `scripts/e2e_ui.mjs`：CDP 断言（发送需求→审批→5/5→导出→再次运行清空），失败非 0 退出码 | CI 式一键跑通 |
| 4.2 需求规格文档 | `docs/SRS-AI4S.md`：用例图/数据流/领域模型 + 需求追踪矩阵（对应作业2 §7 的能力映射） | 与 §7 表格一一对应 |
| 4.3 材料刷新 | 截图、`DEFENSE.md`、`quota-report.md`、`skeleton-snapshot.md` | 全部重生成，数字一致 |

---

## 4. 建议的排期（按可投入时间二选一）

> **⚠️ 本节已被 §7 取代**：2026-12-06 14:51 已确认采用「阶段 0–2（5 天）」范围，以下两个方案仅作历史记录。

**方案 A：7 天（只做 A/B/C 级 + 存储最小集）**
- D1：阶段 0 全部（数据达标、导入器适配、RIS、关键词）
- D2–D3：阶段 1.1–1.4（四个工具）+ 1.5 技能市场
- D4–D5：阶段 2.1–2.3（Markdown/流式、Dashboard、分支恢复真实化）
- D6：阶段 3.1–3.3（Redis/MinIO/PG）+ 3.5 LiteLLM
- D7：阶段 4（E2E、SRS、材料）

**方案 B：10 天（全量，含 Go/K8s/向量库/3D）**
在方案 A 之上插入：D6 追加 3.4 向量库与真聚类；D8 Go 网关；D9 K8s 清单 + kind 演示；D10 3D 预览与文件树拖拽、全量回归。

---

## 5. 风险与取舍

| 风险 | 说明 | 对策 |
| --- | --- | --- |
| 新增 Python 依赖（pymupdf/matplotlib 已有；litellm/asyncpg/qdrant-client 需装） | 答辩机可能没网 | 全部做成"可选依赖 + 自动降级"，缺库时回落到当前实现并记 `agent.degraded` |
| 前端不新增 npm 依赖的既有约定 | Markdown/高亮/3D 若用库会破约定 | 自研轻量实现（约 200 行），或先征求你同意再装 `marked`/`shiki` |
| K8s 本机无集群 | Docker Desktop K8s 未启用 | 用 `kind` 起单节点（需拉镜像）或只交清单 + `kubectl --dry-run=server` 校验 + 录屏 |
| GPU/NPU | 无硬件 | 在 K8s 清单里写 `resources.limits: nvidia.com/gpu` 占位 + 文档说明调度策略，不谎称跑过 |
| 时间 | 全量约 10 人天 | 先做阶段 0–2（5 天）就能补齐所有"正文表格逐格对照"的缺口；3.x 属技术栈承诺，可按剩余时间取舍 |

---

## 6. 建议的执行顺序（最小可见收益优先）

1. **阶段 0.1**（导入器适配）：30 行代码，直接让配额达标，评审第一眼就看文献数；
2. **阶段 1.5 + 1.6**（技能市场 + 工具面板）：界面表两格补齐，成本低；
3. **阶段 2.1 + 2.2**（Markdown/流式 + Dashboard）：视觉冲击最大；
4. **阶段 1.1–1.4**（四个工具）：架构图工具层补齐；
5. **阶段 2.3**（安全 + 分支恢复）：与账本联动，答辩最有说服力；
6. **阶段 3.1–3.3 + 3.5**（Redis/MinIO/PG/LiteLLM）：技术栈表补齐；
7. **阶段 3.6 + 3.7**（Go/K8s）：按剩余时间决定是否全做；
8. **阶段 4**（E2E + SRS + 材料）。

---

## 7. 已确认实施方案（2026-12-06 14:51 决策记录）

### 7.1 三项决策

| 决策项 | 结论 | 影响 |
| --- | --- | --- |
| 范围 | **阶段 0–2（5 天）** | 只补"正文表格能逐格对照"的缺口；阶段 3（Redis/MinIO/PostgreSQL/Qdrant/LiteLLM/Go）与 K8s **本次不做**，在 README/DEFENSE 里显式标注为「技术栈预留，未接入」 |
| 依赖 | **前后端均可新增** | 前端：`marked`（Markdown）、`highlight.js`（代码高亮）、`three`（3D 预览，若包体超 700 KB 则改 canvas 自研）；后端：`bibtexparser`（.bib 解析/去重）。**均需写好缺库降级**，答辩机断网也能跑 |
| K8s | Docker Desktop 有 K8s 但**未启用** | 属阶段 3，本次只留 `deploy/k8s/` 占位说明；若后续要做，启用 Docker Desktop → Settings → Kubernetes 后 30 分钟可完成验证 |

> 现状环境盘点（`py311`）：`fitz/pymupdf` ✅、`matplotlib` ✅、`PIL` ✅、`pandas/numpy` ✅、`websockets` ✅；
> `bibtexparser` ❌、`mcp` ❌、`httpx` ❌（需按需装）。

### 7.2 五天 WBS（每项含改动文件与验收）

#### D1 —— 数据达标（阶段 0）

| 任务 | 改动文件 | 验收命令/现象 | 估时 |
| --- | --- | --- | --- |
| 0.1 导入器认知网双语列名 | `tools/manual_import.py`（列名映射 + GBK/BOM 探测 + `Title-题名` 形式） | `python -m tools.manual_import --dry-run` → `解析 30 篇 / 跳过 0 行` | 2h |
| 0.2 真导入 + 补 21 篇策展 | `data/curated/surveys.json`、`standards.json`、`whitepapers.json`（人工策展，DOI 可核） | `python scripts/quota_report.py` → 缺口 ≤5、中文核心 30/30 | 2h |
| 0.3 关键词 + 章节编号对齐 | `agents/method_design.py::SECTION_TEMPLATE` | 正文首段出现「关键词：…」，章节编号 1–6 与作业建议表一致 | 1h |
| 0.4 RIS 导出 | `agents/survey_writing.py`（生成 `references.ris`）、`backend/main.py::export_survey`（打包） | 导出 zip 内含 `references.ris`，200 条 `TY  - JOUR/GEN` | 1h |

#### D2 —— 工具（一）+ 工具面板

| 任务 | 改动文件 | 验收 | 估时 |
| --- | --- | --- | --- |
| 1.1 `code_execution` | `tools/code_execution.py`（白名单 import、超时 8s、输出截断、禁网） | `POST /tools/call {name:"code_execution"}` 返回 stdout，账本有 `tool.called` | 3h |
| 1.2 `data_visualization` | `tools/data_visualization.py`（matplotlib 出 PNG → artifact `charts/*.png`） | 运行后产物里出现 `charts-year-distribution-v1.png`，前端能预览 PNG | 2h |
| 1.6 右栏「工具」Tab | `frontend/src/panels/RightPanel.tsx`（第 4 个 Tab：工具清单 + 最近 `tool.called` + 试跑表单） | 点开可见 8 个工具、可试跑一次 | 2h |

#### D3 —— 工具（二）+ 技能市场

| 任务 | 改动文件 | 验收 | 估时 |
| --- | --- | --- | --- |
| 1.3 `pdf_parse` 真实现 | `tools/pdf_parsing.py`（pymupdf 抽文本→分节→引用上下文切片） | 对 `data/seed_papers` 某 PDF 返回 `{pages, sections, contexts[]}` | 3h |
| 1.4 `reference_manager` 真实现 | `tools/reference_manager.py`（DOI/标题去重、citekey、BibTeX+RIS、配额核算） | `POST /validate` 前先去重，重复 DOI 计入 `counts_by_code` | 2h |
| 1.5 技能市场 | `skills/registry.py` + `skills/*.json` + `backend/main.py`（`GET/POST /skills`）+ `frontend/src/panels/LeftPanel.tsx`（启用/禁用） | 启用「semantic-cluster」后运行中出现 `skill.enabled` 事件 | 3h |

#### D4 —— 界面（一）

| 任务 | 改动文件 | 验收 | 估时 |
| --- | --- | --- | --- |
| 2.1 Markdown + 代码高亮 + 流式 | 前端 `components/Markdown.tsx`（marked+highlight.js）、`hooks/useWorkspace.ts`（SSE/增量）；后端 `POST /write/stream`（SSE，逐节 flush） | 中栏消息有标题/列表/表格渲染、代码块着色；生成时逐段出现 | 5h |
| 2.2 Dashboard 视图 | `App.tsx`（hash 路由）、`views/Dashboard.tsx`（运行总览/链状态/配额/事件速率） | 顶栏切换两视图，数据全部来自 `/runs` `/ledger` | 3h |

#### D5 —— 界面（二）+ 回归

| 任务 | 改动文件 | 验收 | 估时 |
| --- | --- | --- | --- |
| 2.3 安全徽标 + 分支恢复真实化 | 后端 `POST /runs/{id}/restore?seq=N`（账本重放→快照）；前端 `TopBar` 安全徽标 | 改库一条 payload → 徽标变红；点「分支恢复」工作区回到该 seq | 3h |
| 2.4 3D 预览 | `RightPanel` Artifact 3D 视图（three.js：论文-引用网络可旋转） | 切换 3D 可见可拖拽旋转的图 | 2h |
| 2.5 文件树 + 拖拽导入 | `LeftPanel`（`data/artifacts/<run>/` 真实目录 + 拖 CSV 到 inbox 触发导入） | 拖 `zhiwang30.csv` → 提示导入 30 篇 | 2h |
| 回归 | 重跑 `pnpm typecheck/build`、`tests/test_ledger.py`、`scripts/smoke_check.py`、`capture-step7.mjs`，重生成截图/报表/DEFENSE | 全绿 + 数字一致 | 2h |

### 7.3 本次范围「完成」的定义

- 35 条核对项：✅ 由 9 条升到 **≥22 条**，⚠️ 收敛到 ≤4 条，剩余 ❌ 只允许是阶段 3 的技术栈项（PostgreSQL/Redis/MinIO/向量库/Go/K8s/LiteLLM）与 GPU/NPU；
- 上述 ❌ 项要在 `README`/`DEFENSE.md` 里**显式写明"预留未接入"**，不能含糊；
- 全部新增能力都要在 UI 上可点、在 `/ledger` 里留痕（`tool.called` / `skill.enabled` / `human.restored`）。

### 7.4 依赖安装清单（本次范围）

```bash
# 后端（可选依赖，缺则降级）
pip install bibtexparser           # .bib 解析/去重（已有 fitz、matplotlib）
# 前端（已获授权新增）
cd frontend && pnpm add marked highlight.js three @types/three
```

> 若 `three` 让首屏体积超预算（当前 203 KB → 预计 +600 KB），则只对 3D Tab 做动态 `import()`，
> 或退回 canvas 自研实现（约 120 行，无依赖）。

### 7.5 执行进度

| 批次 | 任务 | 状态 | 证据 |
| --- | --- | --- | --- |
| **D1** | 0.1 导入器适配知网双语表头 | ✅ 2026-12-06 | `--dry-run` → 解析 30 / 跳过 0 / 重复表头 3 行自动忽略 |
| **D1** | 0.2 中文核心入库 + 策展补齐 | ✅ | 库 **260 篇**；综述 16 篇由 `scripts/curate_from_crossref.py` 从 Crossref 采集，标准 +5、白皮书 +2 入 `data/curated/*.json`；`scripts/seed_curated.py` 幂等写库（+21 篇） |
| **D1** | 0.3 摘要关键词 + 六章编号 | ✅ | 正文 `## 摘要与关键词` + `**关键词：** 思维链压缩；大语言模型；推理；思维链；压缩；智能体`；章节 `1 引言 / 2 理论基础与概念界定 / 3 国内外研究现状(3.1–3.3) / 4 关键技术 / 5 挑战与趋势 / 6 结论` |
| **D1** | 0.4 RIS 导出 | ✅ | 导出 zip **13 个文件**，含 `references.ris` **200 条**（RIS 规范 `TY`/`ER` 行齐全） |
| **D1** | 回归 | ✅ | `scripts/smoke_check.py` 全绿（运行成功 / 链 OK / 导出哈希一致 / 关键词与 6 章齐全）；`tests/test_ledger.py` 7 例 OK；配额报表缺口 **0** |
| D2 | 代码执行 / 数据可视化 / 工具面板 | ⏳ 未开始 | — |
| D3 | PDF 解析 / 引用管理 / 技能市场 | ⏳ 未开始 | — |
| D4 | Markdown + 高亮 + 流式 / Dashboard | ⏳ 未开始 | — |
| D5 | 安全徽标 + 分支恢复 / 3D / 文件树 | ⏳ 未开始 | — |

> 注：`scripts/smoke_check.py` 已升级为**断言式**（任一项不达标退出码 1），并支持
> `AI4S_BASE` / `AI4S_PREFIX` 环境变量直连本地 uvicorn（`AI4S_PREFIX=none` 去掉 `/api` 前缀）。

