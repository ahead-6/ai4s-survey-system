# 文档 / Docs

本目录存放设计与过程文档（P1 起逐步补齐）：

- `architecture.md`：四层架构（UI / 编排 / 工具 / 基础设施）与部署视图
- `agent-contract.md`：智能体契约与账本事件字典
- `plan-first.md`：Plan-First 编排、重规划规则、审批流
- `survey-outline.md`：综述提纲与文献配额分配
- `ledger.sql`：轨迹账本表结构（P4）

当前内容以根目录 `README.md` 为准。

`skeleton-snapshot.md`：脚本生成的快照，内含完整目录树与全部文件内容，
用于一次性审阅或作业提交附件（改代码后重新生成即可，勿手工编辑）。

## 截图（step 3 验收）

用 Chrome headless 对 `pnpm build` 产物（`vite preview`）实拍的 1680×1000 截图：

- `frontend-step3.png`：三栏工作台主视图（左：项目树/文献库/Skills；中：对话 + 5 步计划；右：Artifact）
- `frontend-step3-notebook.png`：右栏 Notebook Tab（3 个代码单元格占位）
- `frontend-step3-timeline.png`：右栏 Timeline Tab（8 条事件流，按 level 着色）

重新生成：`pnpm build && pnpm preview --port 5199`，然后
`chrome --headless=new --window-size=1680,1000 --screenshot=../docs/frontend-step3.png http://127.0.0.1:5199/`。
