"""SQLite 数据层 / SQLite persistence layer.

Step 2 的唯一数据源：**文献表按 200 篇规模设计**，字段与枚举一次定死，
后续灌 200 篇只增行、不改结构（见 README「文献表契约」）。

设计要点
--------
1. 单文件 SQLite（默认 ``data/ai4s.db``），零外部依赖，便于课程演示与备份；
   P4 迁移 PostgreSQL 时只替换本模块，上层 API 与智能体不受影响。
2. 枚举用 ``CHECK`` 约束 + Python 常量双保险，避免脏值入库。
3. ``citekey`` / ``bibtex`` **由字段自动生成**（``make_citekey`` / ``make_bibtex``），
   不手工拼写，避免 200 条引用格式漂移。
4. ``ref_no`` 是「参考文献编号」（正文里的 [1][2]），step 2 由插入顺序生成；
   P4 改由稿件层分配（同一文献在不同稿件里编号可以不同）。
5. DOI 唯一索引只作用于非空 DOI：预印本/中文文献允许无 DOI，但不能重复。

约定：所有 SQL 只出现在本模块；``backend/main.py`` 与 ``agents/*`` 只调函数。
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = REPO_ROOT / "data" / "ai4s.db"
SEED_PATH = REPO_ROOT / "data" / "seed_papers.json"

#: source_type 枚举（作业2「参考文献来源建议」的 7 类）
SOURCE_TYPES: tuple[str, ...] = ("期刊会议", "综述", "标准", "中文核心", "白皮书", "专著", "预印本")
#: category 枚举（本方向的方法分类学）
CATEGORIES: tuple[str, ...] = ("显式压缩", "隐式压缩", "智能体场景特化", "评估基准")

SCHEMA_VERSION = "2"

#: 列清单：插入与查询共用，避免两处字段漂移。
PAPER_COLUMNS: tuple[str, ...] = (
    "id",
    "ref_no",
    "title",
    "authors",
    "year",
    "doi",
    "source_type",
    "venue",
    "abstract",
    "bibtex",
    "category",
    "citekey",
    "arxiv_id",
    "url",
    "language",
    "citation_count",
    "verified",
)

SCHEMA_SQL = f"""
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS papers (
    id             TEXT    PRIMARY KEY,
    ref_no         INTEGER UNIQUE,
    title          TEXT    NOT NULL,
    authors        TEXT    NOT NULL,              -- JSON 数组字符串
    year           INTEGER,
    doi            TEXT,                          -- 归一化小写；允许为空
    source_type    TEXT    NOT NULL CHECK (source_type IN {SOURCE_TYPES!r}),
    venue          TEXT,
    abstract       TEXT,
    bibtex         TEXT,
    category       TEXT    NOT NULL CHECK (category IN {CATEGORIES!r}),
    citekey        TEXT    UNIQUE,
    arxiv_id       TEXT,
    url            TEXT,
    language       TEXT    NOT NULL DEFAULT 'en',
    citation_count INTEGER NOT NULL DEFAULT 0,
    verified       INTEGER NOT NULL DEFAULT 0,    -- 0 未核验 / 1 已核验
    created_at     TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_papers_year        ON papers(year);
CREATE INDEX IF NOT EXISTS idx_papers_source_type ON papers(source_type);
CREATE INDEX IF NOT EXISTS idx_papers_category    ON papers(category);
CREATE INDEX IF NOT EXISTS idx_papers_citekey     ON papers(citekey);
CREATE UNIQUE INDEX IF NOT EXISTS uq_papers_doi
    ON papers(doi) WHERE doi IS NOT NULL AND doi <> '';

CREATE TABLE IF NOT EXISTS schema_meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


# --------------------------------------------------------------------------- 连接
def db_path() -> Path:
    """数据库位置，可用 ``AI4S_DB_PATH`` 覆盖（测试时指向临时文件）。"""
    return Path(os.getenv("AI4S_DB_PATH", str(DEFAULT_DB_PATH)))


@contextmanager
def connect(path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    """打开连接并保证提交/关闭；``row_factory`` 让查询返回可按列名取值。"""
    target = Path(path) if path else db_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(path: Path | str | None = None) -> Path:
    """建表 + 写入 schema 版本（幂等）。"""
    target = Path(path) if path else db_path()
    with connect(target) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.execute(
            "INSERT INTO schema_meta(key, value) VALUES('schema_version', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (SCHEMA_VERSION,),
        )
    return target


# --------------------------------------------------------------------------- 生成规则
def normalize_doi(doi: str | None) -> str:
    """DOI 归一化：小写、去 URL/前缀、去尾部标点。无 DOI 返回空串。"""
    if not doi:
        return ""
    value = doi.strip().lower()
    value = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", value)
    return value.strip().rstrip(".,;)")


def _ascii_slug(text: str) -> str:
    """取姓氏/关键词的 ASCII 形式（去掉变音符号与非字母字符）。"""
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z]", "", ascii_text.lower())


_STOPWORDS = {
    "the", "a", "an", "of", "for", "and", "on", "in", "to", "with", "via", "by",
    "towards", "toward", "from", "is", "are", "how", "when", "what", "why",
}


def make_citekey(record: dict[str, Any], *, suffix: str = "") -> str:
    """生成稳定 citekey：``firstauthor + year + keyword``，如 ``li2026making``。

    关键词取标题里前两个实词，降低「同作者同年同首词」的碰撞概率。
    """
    authors = record.get("authors") or []
    first = authors[0] if isinstance(authors, list) and authors else str(authors or "anon")
    surname = _ascii_slug(first.split()[-1]) if first.strip() else "anon"
    year = record.get("year") or 0
    words = re.findall(r"[A-Za-z][A-Za-z\-]+", record.get("title") or "")
    keywords = [_ascii_slug(w) for w in words if w.lower() not in _STOPWORDS and len(w) > 3][:2]
    keyword = "".join(keywords) or "paper"
    return f"{surname or 'anon'}{year}{keyword[:16]}{suffix}"


def make_bibtex(record: dict[str, Any]) -> str:
    """按字段生成 BibTeX（不臆造未知字段：缺 DOI 就不写 doi）。"""
    authors = record.get("authors") or []
    author_field = " and ".join(authors) if isinstance(authors, list) else str(authors)
    source_type = record.get("source_type") or ""
    venue = record.get("venue") or ""
    key = record.get("citekey") or make_citekey(record)

    if source_type == "预印本":
        entry_type = "misc"
    elif source_type == "专著":
        entry_type = "book"
    else:
        entry_type = "inproceedings"

    fields: list[tuple[str, str]] = [
        ("author", author_field),
        ("title", "{" + str(record.get("title") or "") + "}"),
        ("year", str(record.get("year") or "")),
    ]
    if entry_type == "inproceedings" and venue:
        fields.append(("booktitle", venue))
    elif entry_type == "book" and venue:
        fields.append(("publisher", venue))
    if record.get("arxiv_id"):
        fields.append(("eprint", str(record["arxiv_id"])))
        fields.append(("archivePrefix", "arXiv"))
    if record.get("doi"):
        fields.append(("doi", str(record["doi"])))
    if record.get("url"):
        fields.append(("url", str(record["url"])))

    body = ",\n  ".join(f"{name} = {{{value}}}" for name, value in fields if value)
    return f"@{entry_type}{{{key},\n  {body}\n}}"


# --------------------------------------------------------------------------- 写入
def _paper_params(record: dict[str, Any], *, citekey: str, bibtex: str) -> tuple[Any, ...]:
    authors = record.get("authors") or []
    if not isinstance(authors, str):
        authors = json.dumps(list(authors), ensure_ascii=False)
    return (
        record["id"],
        record.get("ref_no"),
        record["title"],
        authors,
        record.get("year"),
        normalize_doi(record.get("doi")),
        record["source_type"],
        record.get("venue"),
        record.get("abstract") or "",
        bibtex,
        record["category"],
        citekey,
        record.get("arxiv_id") or "",
        record.get("url") or "",
        record.get("language") or "en",
        int(record.get("citation_count") or 0),
        int(record.get("verified") or 0),
    )


def insert_papers(records: Sequence[dict[str, Any]], *, conn: sqlite3.Connection | None = None) -> int:
    """批量写入文献；自动补 citekey（冲突加 a/b/c 后缀）与 bibtex。返回写入条数。"""
    placeholders = ", ".join("?" for _ in PAPER_COLUMNS)
    sql = f"INSERT OR REPLACE INTO papers ({', '.join(PAPER_COLUMNS)}) VALUES ({placeholders})"

    def _run(connection: sqlite3.Connection) -> int:
        existing = {row["citekey"] for row in connection.execute("SELECT citekey FROM papers")}
        count = 0
        for record in records:
            base = record.get("citekey") or make_citekey(record)
            citekey = base
            if citekey in existing:
                alphabet = "abcdefghijklmnopqrstuvwxyz"
                index = 0
                while citekey in existing:      # 冲突就加 a/b/c… 后缀，绝不覆盖已有行
                    index += 1
                    suffix = alphabet[index - 1] if index <= 26 else str(index)
                    citekey = f"{base}{suffix}"
            existing.add(citekey)
            enriched = {**record, "citekey": citekey}
            bibtex = record.get("bibtex") or make_bibtex(enriched)
            connection.execute(sql, _paper_params(enriched, citekey=citekey, bibtex=bibtex))
            count += 1
        return count

    if conn is not None:
        return _run(conn)
    with connect() as connection:
        return _run(connection)


def load_seed_records() -> list[dict[str, Any]]:
    """读取种子文献 JSON。

    TODO: mock data, replace in step 3 —— 换成 LiteratureSearchAgent 的真实检索结果
    （OpenAlex/Crossref/arXiv），本函数退化为「导入缓存」而非唯一数据源。
    """
    if not SEED_PATH.exists():
        return []
    payload = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    return list(payload.get("records", []))


def seed_if_empty(*, force: bool = False) -> int:
    """空库时灌入种子文献；``force=True`` 时先清空（开发期重置用）。"""
    init_db()
    with connect() as conn:
        if force:
            conn.execute("DELETE FROM papers")
        current = conn.execute("SELECT COUNT(*) AS n FROM papers").fetchone()["n"]
        if current and not force:
            return 0
        return insert_papers(load_seed_records(), conn=conn)


def reset_db() -> int:
    """删表重建 + 重新灌种子（供 ``python -m backend.db --reset``）。"""
    init_db()
    return seed_if_empty(force=True)


# --------------------------------------------------------------------------- 读取
def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    record = dict(row)
    raw_authors = record.get("authors") or "[]"
    try:
        record["authors"] = json.loads(raw_authors)
    except json.JSONDecodeError:
        record["authors"] = [part.strip() for part in str(raw_authors).split(";") if part.strip()]
    record["verified"] = bool(record.get("verified"))
    return record


def count_papers() -> int:
    with connect() as conn:
        return int(conn.execute("SELECT COUNT(*) AS n FROM papers").fetchone()["n"])


# --------------------------------------------------------------------------- 检索编排辅助
def existing_dois() -> set[str]:
    """库内已有 DOI（小写归一），供检索时跳过重复条目。"""
    with connect() as conn:
        rows = conn.execute("SELECT doi FROM papers WHERE doi IS NOT NULL AND doi <> ''").fetchall()
    return {str(row["doi"]).lower() for row in rows}


def existing_ids() -> set[str]:
    """库内已有主键（种子用 P000x，OpenAlex 用 W 号）。"""
    with connect() as conn:
        rows = conn.execute("SELECT id FROM papers").fetchall()
    return {str(row["id"]) for row in rows}


def next_ref_no() -> int:
    """下一个参考文献编号；空库从 1 开始。"""
    with connect() as conn:
        row = conn.execute("SELECT MAX(ref_no) AS n FROM papers").fetchone()
    return int(row["n"] or 0) + 1


def count_by_source_type() -> dict[str, int]:
    """按来源类型统计，供配额核算与 UI 展示。"""
    with connect() as conn:
        rows = conn.execute("SELECT source_type, COUNT(*) AS n FROM papers GROUP BY source_type").fetchall()
    return {str(row["source_type"]): int(row["n"]) for row in rows}


def count_by_category() -> dict[str, int]:
    """按方法分类学（4 类）统计。"""
    with connect() as conn:
        rows = conn.execute("SELECT category, COUNT(*) AS n FROM papers GROUP BY category").fetchall()
    return {str(row["category"]): int(row["n"]) for row in rows}


def list_papers(limit: int = 200) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM papers ORDER BY ref_no IS NULL, ref_no, id LIMIT ?", (limit,)
        ).fetchall()
    return [_row_to_dict(row) for row in rows]


def get_paper(identifier: str | int) -> dict[str, Any] | None:
    """按 ``id`` / ``citekey`` / ``ref_no`` / ``doi`` 查单条文献。"""
    text = str(identifier).strip()
    if not text:
        return None
    with connect() as conn:
        if text.isdigit():
            row = conn.execute("SELECT * FROM papers WHERE ref_no = ?", (int(text),)).fetchone()
            if row:
                return _row_to_dict(row)
        for column in ("id", "citekey", "doi"):
            value = normalize_doi(text) if column == "doi" else text
            row = conn.execute(f"SELECT * FROM papers WHERE {column} = ?", (value,)).fetchone()
            if row:
                return _row_to_dict(row)
    return None


def search_papers(
    *,
    seed_dois: Sequence[str] | None = None,
    keywords: Sequence[str] | None = None,
    limit: int = 200,
) -> tuple[list[dict[str, Any]], int]:
    """两种模式可组合：``seed_dois``（滚雪球起点）∪ ``keywords``（批量检索），取并集。

    并集而非交集：种子文献与关键词命中各自都可能带来新文献，交集会把「只由种子
    扩展出来的长尾文献」过滤掉，与 200 篇覆盖目标相悖。
    返回 ``(命中记录, 命中总数)``；总数用于前端显示「已返回 n / 命中 m」。
    """
    clauses: list[str] = []
    params: list[Any] = []

    dois = [normalize_doi(d) for d in (seed_dois or []) if normalize_doi(d)]
    if dois:
        clauses.append(f"doi IN ({', '.join('?' for _ in dois)})")
        params.extend(dois)

    keyword_clauses: list[str] = []
    for keyword in keywords or []:
        needle = f"%{keyword.strip()}%"
        if not keyword.strip():
            continue
        keyword_clauses.append("(title LIKE ? OR abstract LIKE ? OR venue LIKE ? OR category LIKE ?)")
        params.extend([needle, needle, needle, needle])
    if keyword_clauses:
        clauses.append("(" + " OR ".join(keyword_clauses) + ")")

    where = f"WHERE ({' OR '.join(clauses)})" if clauses else ""
    limit = max(1, min(int(limit), 1000))
    with connect() as conn:
        total = int(conn.execute(f"SELECT COUNT(*) AS n FROM papers {where}", params).fetchone()["n"])
        rows = conn.execute(
            f"SELECT * FROM papers {where} ORDER BY year DESC, ref_no IS NULL, ref_no LIMIT ?",
            [*params, limit],
        ).fetchall()
    return [_row_to_dict(row) for row in rows], total


def duplicate_dois() -> list[dict[str, Any]]:
    """库内 DOI 重复检查（理论上有唯一索引兜底，仍保留显式检查供报告使用）。"""
    with connect() as conn:
        rows = conn.execute(
            "SELECT doi, COUNT(*) AS n, GROUP_CONCAT(id) AS ids FROM papers "
            "WHERE doi IS NOT NULL AND doi <> '' GROUP BY doi HAVING COUNT(*) > 1"
        ).fetchall()
    return [dict(row) for row in rows]


if __name__ == "__main__":  # 手动重置：python -m backend.db --reset
    import sys

    if "--reset" in sys.argv:
        print(f"reset {db_path()} -> {reset_db()} records")
    else:
        print(f"init {init_db()} -> {seed_if_empty()} new records, total {count_papers()}")
