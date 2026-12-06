"""把 ``data/curated/*.json`` 里的人工策展记录写入 SQLite（幂等：按 DOI/标题去重）。

为什么单独提供这个入口：``agents.literature_search`` 只有在联网检索跑通时才会顺带插入策展记录，
答辩机断网时策展数据就进不了库。本脚本只读本地 JSON、不访问网络，用于「离线补配额」。

用法::

    python scripts/seed_curated.py --dry-run     # 只看会写哪几类、几条
    python scripts/seed_curated.py               # 真正写库（幂等，可重复执行）
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend import db  # noqa: E402
from tools.academic_search import load_curated  # noqa: E402

CURATED_DIR = ROOT / "data" / "curated"
FILES = ("surveys.json", "standards.json", "whitepapers.json")


def _norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", (title or "").lower())


def existing_keys() -> tuple[set[str], set[str]]:
    with db.connect() as connection:
        rows = connection.execute("SELECT lower(doi) AS doi, title FROM papers").fetchall()
    dois = {row["doi"] for row in rows if row["doi"]}
    titles = {_norm_title(row["title"]) for row in rows if row["title"]}
    return dois, titles


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="写入策展文献（综述/标准/白皮书）")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    db.init_db()
    dois, titles = existing_keys()
    print(f"库内现有 {db.count_papers()} 篇")

    pending: list[dict] = []
    for name in FILES:
        path = CURATED_DIR / name
        papers = load_curated(path)
        added = 0
        for paper in papers:
            record = paper.to_record()
            source = json.loads(path.read_text(encoding="utf-8"))
            raw = next(
                (item for item in source.get("records", []) if (item.get("id") or "") == paper.external_id),
                {},
            )
            if raw.get("verified") is not None:
                record["verified"] = int(raw["verified"])
            doi = db.normalize_doi(record.get("doi") or "")
            title_key = _norm_title(record["title"])
            if (doi and doi in dois) or title_key in titles:
                continue
            if doi:
                dois.add(doi)
            titles.add(title_key)
            record["note"] = record.get("note") or f"策展来源：{name}"
            pending.append(record)
            added += 1
        print(f"  - {name}: {len(papers)} 条，待写入 {added} 条（其余已存在）")

    if not pending:
        print("没有需要写入的记录")
        return 0
    for record in pending[:3]:
        print(f"    待写入样例：{record['source_type']} | {record['title'][:60]}")
    if args.dry_run:
        return 0

    next_ref = db.next_ref_no()
    for offset, record in enumerate(pending):
        record["ref_no"] = next_ref + offset
    inserted = db.insert_papers(pending)
    print(f"已写入 {inserted} 篇；当前库内 {db.count_papers()} 篇")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
