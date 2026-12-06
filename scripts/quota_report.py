"""生成配额报表（docs/quota-report.md 的数据源）。

    python scripts/quota_report.py            # 打印 Markdown 表
    python scripts/quota_report.py --write    # 写入 docs/quota-report.md
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.literature_search import QUOTA  # noqa: E402
from backend import db  # noqa: E402


def build() -> str:
    counts = db.count_by_source_type()
    by_category = db.count_by_category()
    rows: list[str] = []
    total_actual = 0
    total_gap = 0
    for name, target in QUOTA.items():
        actual = int(counts.get(name, 0))
        gap = max(0, target - actual)
        over = max(0, actual - target)
        total_actual += actual
        total_gap += gap
        rows.append(
            f"| {name} | {target} | {actual} | {gap if gap else '—'} | {over if over else '—'} |"
        )

    others = {name: value for name, value in counts.items() if name not in QUOTA}
    lines = [
        "# 参考文献配额报表（自动生成）",
        "",
        f"数据源：`data/ai4s.db`（SQLite，`papers` 表），当前共 **{db.count_papers()}** 篇。",
        "",
        "| 来源类型 | 建议篇数 | 实际 | 缺口 | 超配 |",
        "| --- | --- | --- | --- | --- |",
        *rows,
        f"| **合计** | {sum(QUOTA.values())} | {total_actual} | {total_gap} | — |",
        "",
    ]
    if others:
        lines += [
            "未纳入建议配额的其它来源：" + "、".join(f"{name} {value}" for name, value in others.items()),
            "",
        ]
    lines += [
        "## 主题分布",
        "",
        "| 主题分类 | 篇数 |",
        "| --- | --- |",
        *[f"| {name} | {value} |" for name, value in by_category.items()],
        "",
        "## 说明",
        "",
        "- 「建议篇数」来自作业要求的来源结构（期刊会议为主，综述/标准/白皮书/专著/中文核心为辅），"
        "定义在 `agents/literature_search.py::QUOTA`，代码与报表同源，不会两处不一致。",
        "- 缺口项会在检索覆盖度报告里以 `quota` 段落逐项列出，并在前端「文献库 / 覆盖度」中显示。",
        "- 补齐方式（离线可复现）：知网 CSV 放进 `data/inbox/` → `python -m tools.manual_import`；"
        "综述类 `python scripts/curate_from_crossref.py --target 16`；标准/白皮书编辑 `data/curated/*.json`；"
        "最后 `python scripts/seed_curated.py` 写库，再跑本报表核对。",
        "- 期刊会议/预印本出现「超配」是保留了真实检索结果（不为了对齐建议值删文献），"
        "综述正文实际引用 200 个编号，见 `survey.draft.md` 的引用统计。",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="生成配额报表")
    parser.add_argument("--write", action="store_true", help="写入 docs/quota-report.md")
    args = parser.parse_args(argv)
    text = build()
    if args.write:
        out = ROOT / "docs" / "quota-report.md"
        out.write_text(text, encoding="utf-8")
        print(f"written: {out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
