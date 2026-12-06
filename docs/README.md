# 文档 / Docs

本目录存放设计与过程文档（P1 起逐步补齐）：

- `architecture.md`：四层架构（UI / 编排 / 工具 / 基础设施）与部署视图
- `agent-contract.md`：智能体契约与账本事件字典
- `plan-first.md`：Plan-First 编排、重规划规则、审批流
- `survey-outline.md`：综述提纲与文献配额分配
- `ledger.sql`：轨迹账本表结构（P4）

当前内容以根目录 `README.md` 为准。全量快照不再入库（打包用 `git archive`）。

## 截图

本目录只保留 **一张主图** `frontend-step4.png`（step 3 的静态版已删除，避免与主图混淆）：

- `frontend-step4.png`：三栏工作台主界面 —— 点「计划审批」后 4 秒的状态：顶栏「事件流已连接 / live 数据」，
  中栏计划卡片按 WS 事件推进（文献检索已完成、分类归档执行中），右栏 Timeline 实时滚动。
  左栏文献库计数为 step 5 检索后的真实数据（209 篇），图在 step 5 收尾时按新数据重拍，文件名保持 `step4` 以免多图。

重新生成（前后端都在运行时）：

```bash
node scripts/capture-step4.mjs        # 用 CDP 驱动 headless Chrome，自动点审批并截图到 docs/
```

脚本会自动启动 `chrome --headless=new --remote-debugging-port=9333`，跑完关闭；
可用 `APP_URL`、`CDP_PORT`、`OUT_DIR`、`CHROME_PATH` 覆盖默认值。
