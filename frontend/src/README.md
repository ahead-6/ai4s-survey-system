# 前端源码（step 7：模型配置 + 状态机 + 导出 + 占位图表）

React 18 + TypeScript + TailwindCSS + Vite，**无额外运行时依赖**（fetch / WebSocket / SVG 都是浏览器原生，
图表用 div+CSS 手写，没有引入 echarts 之类）。数据来自后端 `backend/main.py`；只有后端未启动时才回落
`data/mock.ts`。

## 目录

```text
src/
├── main.tsx                  # 挂载入口
├── App.tsx                   # 目前只有工作台一个视图
├── types.ts                  # 与后端契约一一对齐（wire 字段用 snake_case）+ LLMConfig / 状态机类型
├── api/client.ts             # REST 封装 + /export 二进制下载 + /ws/timeline 连接器
├── hooks/useWorkspace.ts     # 数据编排 + 状态机：idle → planning → planned → running → done
├── lib/llmConfig.ts          # 模型配置（localStorage["ai4s.llm.config"]）读写与默认值
├── data/mock.ts              # 仅兜底（后端不在时仍能演示）
├── components/
│   ├── Icon.tsx              # 内联 SVG 图标 + StatusIcon（状态→图标/颜色）
│   ├── Badge.tsx             # 分类/来源/状态标签，含深色 rail 变体
│   ├── Modal.tsx             # 居中弹窗（遮罩 / ESC / 右上角关闭）
│   ├── LLMSettingsDialog.tsx # 模型设置表单（Base URL / Key / 模型 + 安全提示）
│   └── Resizer.tsx           # 三栏拖拽分隔条（Pointer Events + 键盘 ←/→）
├── layout/
│   ├── TopBar.tsx            # 顶栏：连接状态 / 模型徽标 / 模型设置 / 导出综述 / 状态机主按钮
│   └── WorkspaceLayout.tsx   # CSS Grid 三栏 + 宽度持久化 + 错误提示条
├── panels/
│   ├── LeftPanel.tsx         # 深色 rail：项目树 / 文献库（/search，可过滤）/ Skills
│   ├── CenterPanel.tsx       # 对话区 + Plan-First 卡片（含引导态、生成来源徽标、data_analysis 占位说明）
│   └── RightPanel.tsx        # Artifact（事件派生）/ Notebook（年份分布占位图）/ Timeline
├── styles/index.css          # Tailwind 指令 + 组件类（panel/card/chip/btn/mono）
├── stores/                   # 空：P6 接持久化状态
└── views/                    # 空：P6 挂路由
```

## 状态机（step 7 的核心改动）

```text
idle ──用户发送需求（POST /plan，带 llm）──▶ planning ──成功/降级──▶ planned
  ▲                                                                  │ 点「计划审批」
  │                                                                  ▼
  └────────── 点「再次运行」（清空 plan/steps/runId，保留账本历史）── done ◀── running
                                                                    （run.finished 或步骤全终态）
```

- **不再自动 `/plan`**：初始 `idle`，计划区显示引导文案，顶栏主按钮「等待需求」（disabled）。
- `/plan` 失败 → 回落本地规则模板 5 步计划（`data/mock.ts::MOCK_STEPS`）+ 聊天区 system 消息说明降级原因。
- 「再次运行」只清本次规划（plan / steps / runId / 进度），**不清** Timeline 事件与 Artifact 面板（账本历史）。
- `foldSteps` / `reduceSteps` 保留：WS 快照与增量事件仍按 `step_id` 折叠出步骤状态。

## 数据流

```text
mount ──┬── GET  /agents      → 智能体名/状态（决定卡片上的「占位」标签）
        ├── POST /search      → 文献表（默认全部 9 篇；左栏输入框可再查）
        ├── GET  /timeline    → 事件回填（刷新不丢，run_id 只用于导出目标）
        └── WS   /ws/timeline → snapshot + 增量事件

发送需求 → POST /plan（llm）→ 计划卡片（pending）
计划审批 → POST /run/start（llm, interval_ms=700）→ plan.step.scheduled / agent.finished 改卡片状态
                                                      → Timeline 追加并自动滚动
                                                      → artifact.created 生成 Artifact 卡片
导出综述 → GET /export?run_id=… → blob → <a download>（文件名取 Content-Disposition）
```

任一请求失败：`source.<name> = false` → 顶栏显示「mock 兜底」+ 可关闭黄条，页面继续可用。

## 模型配置

配置只存 `localStorage["ai4s.llm.config"]`（`{ api_base, api_key, model }`），随 `/plan`、`/run/start`
的 `llm` 字段发给**本机**后端，不写账本/日志。`api_key` 为空串时后端走规则模板，顶栏徽标显示「模板模式」
（灰点）；有 Key 时显示 `LLM · <model>`（绿点）。

后端基址解析顺序：`window.__AI4S_API_BASE__`（容器/nginx 注入，如 `/api`）→ `VITE_API_BASE`（构建期）→
`http://127.0.0.1:8000`。相对基址时 WebSocket 会按当前页面拼成 `ws(s)://<host><base>/ws/timeline`。

## 布局与交互

- 三栏：`grid-template-columns: 左栏 | 8px | minmax(420px,1fr) | 8px | 右栏`，拖拽只改左右两栏 px，
  中间列始终吃掉剩余空间；窗口 < 约 1000px 时整体横向滚动而不是压扁中栏。
- 宽度写入 `localStorage["ai4s.workspace.widths"]`，刷新保持；顶栏「布局复位」或双击分隔条回默认。
- 键盘可达：分隔条 `role="separator"` + `tabIndex`，←/→ 每次 16px。
- 右栏 Tab 与 URL hash 双向同步（`hashchange` 监听），可直接分享 `#timeline`。

## 已知边界（诚实标注）

| 位置 | 现状 | 之后 |
|---|---|---|
| 对话区 | 用户输入只用于触发生成计划，没有多轮 LLM 对话 | P8 接 `/chat` 或 WS 消息通道 |
| 图表 | Notebook「文献年份分布」是 div+CSS 柱状图，规则统计真实 `papers.year` | 接 LLM 解读 + 更完整图表（徽标已标注"待接入 LLM"） |
| Notebook | 3 个只读代码单元格，运行按钮禁用 | P6 接 Jupyter 内核 |
| 分支恢复 | `window.alert` 说明 | P6 账本重放 |
| 产物正文 | 只有 kind/version/来源 seq | P5 接 Artifact 存储 |

两篇 ACL/EMNLP 论文（CoT-Valve、TokenSkip）DOI 暂缺，UI 显示「DOI 待补」而不是假 DOI，避免被误抄进终稿。
