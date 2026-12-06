# 文档 / Docs

本目录存放设计与过程文档（P1 起逐步补齐）：

- `architecture.md`：四层架构（UI / 编排 / 工具 / 基础设施）与部署视图
- `agent-contract.md`：智能体契约与账本事件字典
- `plan-first.md`：Plan-First 编排、重规划规则、审批流
- `survey-outline.md`：综述提纲与文献配额分配
- `PLAN-作业2差距与开发计划.md`：与 `作业2.docx` 的 **35 条逐项核对表 + 补齐计划（D1–D5）+ 执行进度**
- `ledger.sql`：轨迹账本表结构（P4）

当前内容以根目录 `README.md` 为准（§8 编排与哈希链、§13 LLM 接入、§14 Docker、§15 导出）。
答辩请直接看 **[DEFENSE.md](DEFENSE.md)**（一键启动 / 防篡改演示命令 / 配额报表 / 演示动线）。
全量快照不再入库（打包用 `git archive`）。

## 截图（step 7，最终交付）

`frontend-step7.png`（主图）：**LLM 模式**全链路 —— 用户在输入框写下需求，规划智能体回
「已生成 5 步计划（LLM 生成 · mock-gpt）」，点审批后 **5 步全部完成（5/5）**；
右栏 **Artifact 11**（`survey.draft` 显示 **v1→v2**）、**Timeline 149**；顶栏徽标「LLM · mock-gpt」
与「⚙️ 模型设置 / 导出综述 / 再次运行」；计划第 02 步下方标注「图表生成（待接入 LLM）」。

| 图 | 内容 |
| --- | --- |
| `frontend-step7-idle.png` | 初始空态：主按钮「等待需求」disabled，中栏是引导卡片（**刷新不会自动 /plan**） |
| `frontend-step7-settings.png` | 「⚙️ 模型设置」弹窗：API Base URL / API Key（password，可显示）/ 模型（可选可手填）+ 当前模式提示 |
| `frontend-step7-running.png` | 运行中：按钮「停止运行」，进度 `n/5`，Timeline 持续增长 |
| `frontend-step7-docker.png` | **Docker 版**（Nginx 同源 `/api`，端口 8090）：模板模式（未填 Key）跑完 5/5 |
| `frontend-step6*.png` | step 6 历史对照（那时还没有模型设置与导出按钮） |
| `frontend-step4.png` | step 4 模拟调度版（`_simulate_run`），**只作对比** |

真实产物样例：`sample-survey-draft.md` —— `SurveyWritingAgent` 输出的 `survey.draft` v2
（15800+ 字、200 个 `[n]` 引用标记 + 摘要关键词 + 六章编号 + 分类文献索引）。
配额报表：`quota-report.md`（`python scripts/quota_report.py --write` 生成；当前 260 篇、缺口 0）。
端到端自检：`python scripts/smoke_check.py`（断言式：运行成功 / 链完整 / 导出含 `references.bib` 与
`references.ris` / 正文含关键词与六章标题）。

重新生成（前后端都在运行时）：

```bash
node scripts/capture-step7.mjs                       # 默认注入 mock LLM 配置，走 LLM 模式
MOCK_LLM=0 APP_URL=http://127.0.0.1:8090/ node scripts/capture-step7.mjs   # Docker 版 + 模板模式
```

脚本会自动启动 `chrome --headless=new --remote-debugging-port=9333`，跑完关闭；
可用 `APP_URL`、`CDP_PORT`、`OUT_DIR`、`CHROME_PATH`、`MOCK_LLM`、`RUN_TIMEOUT_MS` 覆盖默认值。
（`MOCK_LLM=1` 需要先起 `python scripts/mock_llm_server.py --port 9911`。）

## 离线联调：假模型

没有 Key、又想在答辩机上验证「LLM 链路真的通了」时：

```bash
python scripts/mock_llm_server.py --port 9911        # 标准库实现的 OpenAI 兼容服务
# 前端「模型设置」：Base URL = http://127.0.0.1:9911/v1，Key = 任意，模型 = mock-gpt
```

它会按提示词返回固定结构的计划 JSON 或引用合法 `[n]` 的中文段落 —— 用于验证
`model.called` 事件、token 统计、分节写作与账本记录，**不产生任何学术内容**。

## 一次运行的账本证据（可直接复制进报告）

```bash
python -m ledger.verify --list           # 最近的 run 及事件数
python -m ledger.verify --run <run_id>   # 逐条打印 seq / actor / event_type / hash
python -m ledger.verify --tamper-demo    # 改一条 payload → 校验 FAILED（只动临时副本）
curl -s http://127.0.0.1:8000/ledger/<run_id> | python -m json.tool | head -30
```
