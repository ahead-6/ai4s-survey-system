# 中文核心期刊导入目录 / data/inbox

把知网导出的 30 篇中文核心文献元数据放到这个目录，然后运行：

```bash
# 1) 只校验格式，不写库（会列出被跳过的行号）
python -m tools.manual_import --dry-run
# 2) 解析并写入 SQLite（source_type 固定为「中文核心」，origin=manual）
python -m tools.manual_import
# 3) 补齐策展数据（综述/标准/白皮书，离线可跑，幂等）
python scripts/seed_curated.py
# 4) 复查配额（生成 docs/quota-report.md）
python scripts/quota_report.py --write
```

> 当前状态（2026-12-06）：`zhiwang30.csv` 已导入 **30 篇**，文献库 **260 篇**，
> 七类配额 **缺口 0**（中文核心 30/30、综述 30/30、标准 20/20、白皮书 20/20、专著 10/10、
> 期刊会议 136/80、预印本 14/10 —— 后两类为「超配」，保留真实检索结果不删除）。
> 需要联网补总量时才跑 `python -m agents.literature_search --limit 220`；断网环境导入立即计入配额。

## 支持的格式

| 格式 | 后缀 | 说明 |
| --- | --- | --- |
| CSV / TSV | `.csv` `.tsv` `.txt` | 知网「导出/参考文献」→ Excel/CSV；自动识别逗号或制表符分隔，自动尝试 UTF-8 / GBK 解码 |
| BibTeX | `.bib` | 知网、Zotero、EndNote 均可导出 |

## 知网双语表头（默认导出格式）

知网直接导出的 CSV 表头是 **`英文-中文`** 形式，导入器会自动拆开两侧再匹配，无需手工改表头：

`SrcDatabase-来源库`、`Title-题名`、`Author-作者`、`Organ-单位`、`Source-文献来源`、
`Keyword-关键词`、`Summary-摘要`、`Year-年`、`DOI-DOI`。

- `作者` 支持 `;`、`；`、`,`、`，`、`、`、` and ` 分隔；
- `Year-年` 在知网导出里经常为空 → 保留空年份（不编造），UI 显示「年份待补」；
- 知网 CSV 每隔若干行会**重复一次表头**，这类行会被识别并跳过（报告里单独计数，不计入「跳过」）；
- `关键词` 会写进条目的 `note` 字段（`关键词=…`），供综述写作挑选关键词时统计。

## CSV 列名（中英文都认）

`题名`（或 标题/篇名/title）、`作者`、`来源`（期刊名）、`发表时间`（年）、`DOI`、`被引`、`网址`、`摘要`、`关键词`。
缺 `DOI` 不影响导入（UI 显示「DOI 待补」）；缺 `题名` 的行会被跳过并在报告里列出行号。

## 约定

- 文件名以下划线开头的（如 `_template-cnki.csv`）会被跳过，避免把模板当成真数据导入；
- 不会静默编造字段：缺失即留空；
- 导入的条目 `source_type="中文核心"`、`origin="manual"`，在检索报告里单独计数。
