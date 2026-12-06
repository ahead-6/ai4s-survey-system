# 中文核心期刊导入目录 / data/inbox

把知网导出的 30 篇中文核心文献元数据放到这个目录，然后运行：

```bash
# 只校验格式，不写库
python -m tools.manual_import --dry-run
# 解析并写入 SQLite（source_type 固定为「中文核心」）
python -m tools.manual_import
```

## 支持的格式

| 格式 | 后缀 | 说明 |
| --- | --- | --- |
| CSV / TSV | `.csv` `.tsv` `.txt` | 知网「导出/参考文献」→ Excel/CSV；自动识别逗号或制表符分隔，自动尝试 UTF-8 / GBK 解码 |
| BibTeX | `.bib` | 知网、Zotero、EndNote 均可导出 |

## CSV 列名（中英文都认）

`题名`（或 标题/篇名/title）、`作者`、`来源`（期刊名）、`发表时间`（年）、`DOI`、`被引`、`网址`、`摘要`。
缺 `DOI` 不影响导入（UI 显示「DOI 待补」）；缺 `题名` 的行会被跳过并在报告里列出行号。

## 约定

- 文件名以下划线开头的（如 `_template-cnki.csv`）会被跳过，避免把模板当成真数据导入；
- 不会静默编造字段：缺失即留空；
- 导入的条目 `source_type="中文核心"`、`origin="manual"`，在检索报告里单独计数。
