"""中文文献手动导入 / Manual import for Chinese-core journals（step 5）。

**为什么不做爬取**：知网/万方的元数据受机构授权与反爬策略约束，脚本化抓取既不合规也不稳定。
本模块只做「格式解析 + 字段校验 + 入库」，由你从学校图书馆导出后放进来。

支持两种导出格式（放在 ``data/inbox/``）：

1. **CSV / TSV**（知网「导出/参考文献」→ Excel/CSV）：列名可用中文或英文，见 ``CSV_ALIASES``；
2. **BibTeX**（``.bib``，知网、Zotero、EndNote 都能导出）。

用法::

    python -m tools.manual_import --file data/inbox/cnki-30.csv --dry-run   # 只校验不写库
    python -m tools.manual_import --file data/inbox/cnki-30.bib            # 解析并写入 SQLite

字段缺失时不会静默填充：缺标题直接跳过并记入 ``report.skipped``，缺 DOI 保留空串
（UI 显示「DOI 待补」），缺年份允许为空（不编造）。
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable

from .academic_search import RetrievedPaper, classify_category

REPO_ROOT = Path(__file__).resolve().parents[1]
INBOX_DIR = REPO_ROOT / "data" / "inbox"

#: 列名别名（知网 / 万方 / Zotero 导出的常见写法）
#:
#: 知网「导出/参考文献」直接给出的表头是**双语**形式：``Title-题名``、``Author-作者``、
#: ``Source-文献来源``、``Year-年``、``DOI-DOI``、``Summary-摘要``、``Keyword-关键词``、
#: ``Organ-单位``、``SrcDatabase-来源库``。``_header_variants()`` 会把 ``-`` 两侧拆开分别登记，
#: 因此下面这些别名对双语表头和纯中文表头都成立。
CSV_ALIASES: dict[str, tuple[str, ...]] = {
    "title": ("题名", "标题", "篇名", "title", "Title"),
    "authors": ("作者", "责任者", "author", "authors", "Author"),
    "venue": ("来源", "期刊", "刊名", "文献来源", "journal", "venue", "source", "Source"),
    "year": ("年", "年份", "发表时间", "出版年", "year", "Year"),
    "doi": ("DOI", "doi", "Doi"),
    "url": ("网址", "链接", "url", "URL"),
    "abstract": ("摘要", "abstract", "Abstract", "Summary"),
    "citation_count": ("被引", "被引频次", "引用频次", "cited", "citation_count"),
    "category": ("分类", "category", "主题"),
    "keywords": ("关键词", "关键字", "keyword", "keywords", "Keyword"),
    "database": ("来源库", "数据库", "SrcDatabase", "database", "DB"),
}


def _header_variants(key: str) -> list[str]:
    """``Title-题名`` → ``['Title-题名', 'Title', '题名']``（双语表头拆开登记）。"""
    key = (key or "").strip()
    if not key:
        return []
    variants = [key]
    if "-" in key:
        for part in key.split("-"):
            part = part.strip()
            if part and part not in variants:
                variants.append(part)
    return variants


def _normalize_row(row: dict[str, Any]) -> dict[str, Any]:
    """把一行数据摊平成 ``{小写列名: 值}``，让双语表头与大小写差异都能命中。"""
    normalized: dict[str, Any] = {}
    for key, value in (row or {}).items():
        if key is None:
            continue
        for variant in _header_variants(str(key)):
            normalized.setdefault(variant.strip().lower(), value)
    return normalized


def _is_repeated_header(title: str, row: dict[str, Any]) -> bool:
    """知网 CSV 每隔若干行会重复一次表头，这类行不是文献。"""
    if title.endswith("-题名") or title.lower() == "title":
        return True
    return any(str(value).strip() == "Year-年" for value in (row or {}).values())


def _pick(row: dict[str, Any], field: str) -> str:
    for alias in CSV_ALIASES[field]:
        for variant in _header_variants(alias):
            value = row.get(variant.lower())
            if value is not None and str(value).strip():
                return str(value).strip()
    return ""


def _split_authors(raw: str) -> list[str]:
    """知网作者常用「;」或「，」分隔；英文用 " and " 或逗号。"""
    if not raw:
        return []
    for separator in ("；", ";", "，", " and ", "、"):
        if separator in raw:
            return [part.strip() for part in raw.split(separator) if part.strip()]
    return [raw.strip()] if raw.strip() else []


def _extract_year(raw: str) -> int | None:
    match = re.search(r"(19|20)\d{2}", raw or "")
    return int(match.group(0)) if match else None


def parse_csv(path: Path) -> tuple[list[RetrievedPaper], list[str]]:
    """解析 CSV/TSV（自动判断分隔符，兼容 UTF-8 与 GBK 导出）。"""
    text = ""
    for encoding in ("utf-8-sig", "utf-8", "gbk"):
        try:
            text = path.read_text(encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    if not text:
        return [], ["文件无法按 utf-8/gbk 解码"]

    sample = text[:2048]
    delimiter = "\t" if sample.count("\t") > sample.count(",") else ","
    reader = csv.DictReader(text.splitlines(), delimiter=delimiter)
    papers: list[RetrievedPaper] = []
    skipped: list[str] = []
    repeated_headers = 0

    for line_no, raw_row in enumerate(reader, start=2):
        row = _normalize_row(raw_row)
        title = _pick(row, "title")
        if _is_repeated_header(title, raw_row):
            repeated_headers += 1
            continue
        if not title:
            skipped.append(f"第 {line_no} 行缺标题")
            continue
        venue = _pick(row, "venue")
        abstract = _pick(row, "abstract")
        doi = _pick(row, "doi").replace("https://doi.org/", "").lower()
        keywords = _pick(row, "keywords").replace(";;", ";").replace("；", ";").strip(" ;")
        database = _pick(row, "database")
        external_id = "cnki-" + hashlib.sha1(title.encode()).hexdigest()[:10]
        notes = ["知网/万方手动导入"]
        if database:
            notes.append(f"来源库={database}")
        if keywords:
            notes.append(f"关键词={keywords}")
        papers.append(
            RetrievedPaper(
                external_id=external_id,
                title=title,
                authors=_split_authors(_pick(row, "authors")),
                year=_extract_year(_pick(row, "year")),
                doi=doi,
                venue=venue,
                source_type="中文核心",
                category=_pick(row, "category") or classify_category(title, abstract, venue),
                abstract=abstract,
                url=_pick(row, "url"),
                language="zh",
                citation_count=int(re.sub(r"\D", "", _pick(row, "citation_count")) or 0),
                origin="manual",
                note="；".join(notes),
            )
        )
    if repeated_headers:
        skipped.append(f"重复表头行 {repeated_headers} 行（已忽略，不计入跳过）")
    return papers, skipped


BIB_FIELD_RE = re.compile(r"(\w+)\s*=\s*\{(.*?)\}\s*,?", re.DOTALL)
BIB_ENTRY_RE = re.compile(r"@(\w+)\s*\{\s*([^,]+)\s*,(.*?)\n\}", re.DOTALL)


def parse_bibtex(path: Path) -> tuple[list[RetrievedPaper], list[str]]:
    """解析 BibTeX（字段用花括号；``author`` 用 " and " 分隔）。"""
    text = path.read_text(encoding="utf-8", errors="replace")
    papers: list[RetrievedPaper] = []
    skipped: list[str] = []

    for kind, key, body in BIB_ENTRY_RE.findall(text):
        if kind.lower() in ("comment", "string", "preamble"):
            continue
        fields = {name.lower(): value.strip() for name, value in BIB_FIELD_RE.findall(body)}
        title = re.sub(r"[{}]", "", fields.get("title", "")).strip()
        if not title:
            skipped.append(f"{key}: 缺 title")
            continue
        venue = fields.get("journal") or fields.get("booktitle") or fields.get("publisher") or ""
        abstract = fields.get("abstract", "")
        papers.append(
            RetrievedPaper(
                external_id=(fields.get("citekey") or "cnki-" + hashlib.sha1(title.encode()).hexdigest()[:10]),
                title=title,
                authors=[name.strip() for name in re.split(r"\s+and\s+", fields.get("author", "")) if name.strip()],
                year=_extract_year(fields.get("year", "")),
                doi=fields.get("doi", "").replace("https://doi.org/", "").lower(),
                venue=re.sub(r"[{}]", "", venue),
                source_type="中文核心",
                category=classify_category(title, abstract, venue),
                abstract=abstract,
                url=fields.get("url", ""),
                language="zh",
                origin="manual",
                note=f"BibTeX 手动导入（{key}）",
            )
        )
    return papers, skipped


def load_manual_files(paths: Iterable[Path] | None = None) -> tuple[list[RetrievedPaper], dict[str, Any]]:
    """批量解析 ``data/inbox`` 下所有 ``.csv/.tsv/.txt/.bib``；返回文献与解析报告。"""
    files = list(paths) if paths else sorted(
        item
        for item in INBOX_DIR.glob("*")
        if item.suffix.lower() in (".csv", ".tsv", ".txt", ".bib") and not item.name.startswith("_")
    )
    papers: list[RetrievedPaper] = []
    report: dict[str, Any] = {"files": [], "skipped": []}

    for path in files:
        if path.suffix.lower() == ".bib":
            parsed, skipped = parse_bibtex(path)
        else:
            parsed, skipped = parse_csv(path)
        papers.extend(parsed)
        report["files"].append({"file": path.name, "parsed": len(parsed), "skipped": len(skipped)})
        report["skipped"].extend(f"{path.name}: {item}" for item in skipped)

    return papers, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="中文核心期刊手动导入（CSV / BibTeX）")
    parser.add_argument("--file", action="append", help="指定文件；缺省则扫描 data/inbox/")
    parser.add_argument("--dry-run", action="store_true", help="只解析校验，不写库")
    parser.add_argument("--json", dest="json_out", help="把解析结果写成 JSON（便于人工检查）")
    args = parser.parse_args(argv)

    paths = [Path(item) for item in args.file] if args.file else None
    papers, report = load_manual_files(paths)
    print(f"解析到 {len(papers)} 篇；文件 {len(report['files'])} 个；跳过 {len(report['skipped'])} 条")
    for item in report["files"]:
        print(f"  - {item['file']}: {item['parsed']} 篇（跳过 {item['skipped']}）")
    for item in report["skipped"][:5]:
        print(f"  ! {item}")

    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps([paper.to_record() for paper in papers], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"已写出 {args.json_out}")

    if args.dry_run:
        return 0
    if not papers:
        print("没有可写入的文献（先用 --dry-run 检查格式）")
        return 1

    from backend import db

    db.init_db()
    inserted = db.insert_papers([paper.to_record() for paper in papers])
    print(f"已写入 SQLite：{inserted} 篇；当前库内 {db.count_papers()} 篇")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
