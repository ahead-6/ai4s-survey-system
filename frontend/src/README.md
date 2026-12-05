# 前端源码（step 4：前后端联调 + 实时事件流）

React 18 + TypeScript + TailwindCSS + Vite，**无额外运行时依赖**（fetch / WebSocket 都是浏览器原生）。
数据来自后端 `backend/main.py`；只有后端未启动时才回落 `data/mock.ts`。

## 目录

```text
src/
├── main.tsx                  # 挂载入口
├── App.tsx                   # 目前只有工作台一个视图
├── types.ts                  # 与后端契约一一对齐（wire 字段用 snake_case）
├── api/client.ts             # REST 封装 + /ws/timeline 连接器（0.5→8s 退避重连）
├── hooks/useWorkspace.ts     # 数据编排：4 个端点 + 常连 WS + 事件→步骤状态映射
├── data/mock.ts              # 仅兜底（后端不在时仍能演示）
├── components/
│   ├── Icon.tsx              # 内联 SVG 图标 + StatusIcon（状态→图标/颜色）
│   ├── Badge.tsx             # 分类/来源/状态标签，含深色 rail 变体
│   └── Resizer.tsx           # 三栏拖拽分隔条（Pointer Events + 键盘 ←/→）
├── layout/
│   ├── TopBar.tsx            # 顶栏：连接状态 / live 标识 / 模型 / 计划审批 / 分支恢复
│   └── WorkspaceLayout.tsx   # CSS Grid 三栏 + 宽度持久化 + 错误提示条
├── panels/
│   ├── LeftPanel.tsx         # 深色 rail：项目树 / 文献库（/search，可过滤）/ Skills
│   ├── CenterPanel.tsx       # 对话区 + Plan-First 卡片（状态由事件驱动，「占位」来自 /agents）
│   └── RightPanel.tsx        # Artifact（事件派生）/ Notebook / Timeline（实时，自动贴底）
├── styles/index.css          # Tailwind 指令 + 组件类（panel/card/chip/btn/mono）
├── stores/                   # 空：P6 接持久化状态
└── views/                    # 空：P6 挂路由
```

## 数据流

```text
mount ──┬── GET  /agents      → 智能体名/状态（决定卡片上的「占位」标签）
        ├── POST /plan        → 5 步计划（status 全为 pending）
        ├── POST /search      → 文献表（默认全部 9 篇；左栏输入框可再查）
        ├── GET  /timeline    → 事件回填（刷新不丢）
        └── WS   /ws/timeline → snapshot + 增量事件
                                   │
点击「计划审批」→ POST /run/start ──┘→ plan.step.scheduled / agent.finished 改卡片状态
                                     → Timeline 追加并自动滚动
                                     → artifact.created 生成 Artifact 卡片
```

任一请求失败：`source.<name> = false` → 顶栏显示「mock 兜底」+ 可关闭黄条，页面继续可用。

## 布局与交互

- 三栏：`grid-template-columns: 左栏 | 8px | minmax(420px,1fr) | 8px | 右栏`，拖拽只改左右两栏 px，
  中间列始终吃掉剩余空间；窗口 < 约 1000px 时整体横向滚动而不是压扁中栏。
- 宽度写入 `localStorage["ai4s.workspace.widths"]`，刷新保持；顶栏「布局复位」或双击分隔条回默认。
- 键盘可达：分隔条 `role="separator"` + `tabIndex`，←/→ 每次 16px。
- 右栏 Tab 与 URL hash 双向同步（`hashchange` 监听），可直接分享 `#timeline`。

## 已知边界（诚实标注）

| 位置 | 现状 | 之后 |
|---|---|---|
| 对话区 | 本地消息 + 0.6s 回执（无 LLM 后端） | P5/P6 接 `/chat` 或 WS 消息通道 |
| 运行事件 | `_simulate_run` 演示调度（28 条/次） | P6 换成账本 `append()` 发布 |
| Notebook | 3 个只读代码单元格，运行按钮禁用 | P6 接 Jupyter 内核 |
| 分支恢复 | `window.alert` 说明 | P6 账本重放 |
| 产物正文 | 只有 kind/version/来源 seq | P5 接 Artifact 存储 |

两篇 ACL/EMNLP 论文（CoT-Valve、TokenSkip）DOI 暂缺，UI 显示「DOI 待补」而不是假 DOI，避免被误抄进终稿。
