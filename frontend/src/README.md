# 前端源码（step 3：三栏工作台静态布局）

React 18 + TypeScript + TailwindCSS + Vite。**当前全部数据来自 `data/mock.ts`，不发任何网络请求。**

## 目录

```text
src/
├── main.tsx                  # 挂载入口
├── App.tsx                   # 目前只有工作台一个视图
├── types.ts                  # 与后端契约对齐的类型（Agent/Paper/PlanStep/Artifact/TimelineEvent）
├── data/mock.ts              # 唯一 mock 数据源：9 篇种子文献、5 步计划、消息、产物、事件、Skills
├── components/
│   ├── Icon.tsx              # 内联 SVG 图标 + StatusIcon（状态→图标/颜色）
│   ├── Badge.tsx             # 分类/来源/状态标签，含深色 rail 变体
│   └── Resizer.tsx           # 三栏拖拽分隔条（Pointer Events + 键盘 ←/→）
├── layout/
│   ├── TopBar.tsx            # 顶栏：模型下拉 / 计划审批 / 分支恢复 / 布局复位
│   └── WorkspaceLayout.tsx   # CSS Grid 三栏 + 宽度状态 + localStorage 持久化
├── panels/
│   ├── LeftPanel.tsx         # 深色 rail：项目树 / 文献库表格（9 条）/ Skills
│   ├── CenterPanel.tsx       # 对话区（消息流 + 输入）+ Plan-First 计划卡片
│   └── RightPanel.tsx        # Artifact / Notebook / Timeline 三个 Tab
├── styles/index.css          # Tailwind 指令 + 组件类（panel/card/chip/btn/mono）
├── api/                      # 空：P4 接 REST/WS
├── stores/                   # 空：P4 接状态管理
└── views/                    # 空：P4 挂路由
```

## 布局与交互

- 三栏：`grid-template-columns: 左栏 | 8px | minmax(420px,1fr) | 8px | 右栏`，拖拽只改左右两栏 px，
  中间列始终吃掉剩余空间；窗口 < 900px 时整体横向滚动而不是压扁中栏。
- 宽度写入 `localStorage["ai4s.workspace.widths"]`，刷新保持；顶栏「布局复位」或双击分隔条回默认。
- 键盘可达：分隔条 `role="separator"` + `tabIndex`，←/→ 每次 16px。

## 与后端的对齐点（P4 替换）

| UI 位置 | 现在 | 之后 |
|---|---|---|
| 左栏文献库 | `data/mock.ts` 的 `PAPERS`（9 条，来自 `data/seed_papers.json`） | `POST /search` |
| 中栏计划卡片 | `PLAN_STEPS`（5 步 mock） | `POST /plan` |
| 中栏消息 | `MESSAGES` + 本地 setTimeout 回执 | WebSocket 事件流 |
| 右栏 Artifact/Timeline | `ARTIFACTS` / `TIMELINE` | 账本 `artifact.*` / `event.*` |

两篇 ACL/EMNLP 论文（CoT-Valve、TokenSkip）DOI 暂缺，UI 显示「DOI 待补」而不是假 DOI，避免被误抄进终稿。
