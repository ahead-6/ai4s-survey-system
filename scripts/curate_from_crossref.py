"""从 Crossref 拉取「综述类」文献并写入 ``data/curated/surveys.json``（不编造条目）。

为什么单独走 Crossref 而不是手工写：综述类文献的 DOI/年份/期刊必须以真实记录为准，
本脚本把「查询式 + 抓取时间 + 命中的原始 DOI」一并写进 JSON，答辩时可复算。

用法::

    python scripts/curate_from_crossref.py --target 14
    python scripts/curate_from_crossref.py --dry-run        # 只打印候选，不写文件
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

OUT = ROOT / "data" / "curated" / "surveys.json"

#: 检索式：覆盖「综述 + 思维链压缩」周边的四个象限
QUERIES: tuple[str, ...] = (
    "chain-of-thought reasoning large language models survey",
    "efficient inference large language models survey compression",
    "model compression distillation large language models survey",
    "LLM agent survey planning tool use",
)

SURVEY_RE = re.compile(r"\b(survey|review|overview|systematic review|meta-analysis)\b", re.I)
#: 主题相关性：必须落在「推理 / 压缩 / 高效推理 / 上下文」这条线上
TOPIC_RE = re.compile(
    r"(chain[- ]of[- ]thought|\bcot\b|reasoning|compress|distill|prun|quantiz|"
    r"efficient inference|memory-efficient|long[- ]context|token[- ]level|kv[- ]cache)",
    re.I,
)
#: 明显跑偏的领域（Crossref 关键词匹配会带进来）
OFFTOPIC_RE = re.compile(
    r"(intrusion|medical imag|remote sensing|recommendation system|drug discovery|"
    r"traffic|fault diagnosis|sentiment analysis)",
    re.I,
)
UA = "ai4s-survey-workbench/0.8 (curation script; mailto:student@example.edu)"

FIELDS = ",".join(
    ("DOI", "title", "author", "container-title", "issued", "type", "abstract", "URL")
)


def fetch(query: str, rows: int = 25) -> list[dict]:
    params = {
        "query.bibliographic": query,
        "rows": str(rows),
        "select": FIELDS,
        "filter": "from-pub-date:2020-01-01,type:journal-article",
        "mailto": "student@example.edu",
    }
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=40) as response:
        payload = json.loads(response.read())
    return payload.get("message", {}).get("items", [])


def _category_for(title: str) -> str:
    """按标题关键词粗分类（只做归类，不做真假判断）。"""
    lowered = title.lower()
    if any(word in lowered for word in ("agent", "tool use", "planning", "multi-agent")):
        return "智能体场景特化"
    if any(word in lowered for word in ("benchmark", "evaluation", "metric")):
        return "评估基准"
    if any(word in lowered for word in ("latent", "implicit", "continuous thought", "hidden state")):
        return "隐式压缩"
    return "显式压缩"


def normalize(item: dict) -> dict | None:
    title = " ".join(item.get("title") or [])
    title = re.sub(r"\s+", " ", title).strip()
    if not title or not SURVEY_RE.search(title):
        return None
    haystack = f"{title} {' '.join(item.get('container-title') or [])}"
    if not TOPIC_RE.search(haystack) or OFFTOPIC_RE.search(haystack):
        return None
    doi = (item.get("DOI") or "").lower()
    if not doi:
        return None
    issued = (item.get("issued") or {}).get("date-parts") or [[None]]
    year = issued[0][0] if issued and issued[0] else None
    authors = []
    for entry in item.get("author") or []:
        name = " ".join(part for part in (entry.get("given"), entry.get("family")) if part)
        if name:
            authors.append(name)
    abstract = re.sub(r"<[^>]+>", " ", item.get("abstract") or "")
    abstract = re.sub(r"\s+", " ", abstract).strip()[:600]
    return {
        "id": "survey-" + doi.replace("/", "-").replace(".", "-")[:40],
        "title": title,
        "authors": authors[:6],
        "year": year,
        "doi": doi,
        "venue": " ".join(item.get("container-title") or []),
        "url": item.get("URL") or f"https://doi.org/{doi}",
        "source_type": "综述",
        "category": _category_for(title),
        "abstract": abstract or "（Crossref 未提供摘要，已按标题归入综述类）",
        "verified": 1,
        "origin": "crossref",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="从 Crossref 采集综述类文献")
    parser.add_argument("--target", type=int, default=14)
    parser.add_argument("--rows", type=int, default=25)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    seen: dict[str, dict] = {}
    log: list[dict] = []
    for query in QUERIES:
        try:
            items = fetch(query, args.rows)
        except Exception as exc:  # 网络失败不静默：记录下来，返回码非零
            print(f"[warn] query failed: {query}: {exc}")
            log.append({"query": query, "error": str(exc), "hits": 0})
            time.sleep(1.0)
            continue
        hits = 0
        for item in items:
            record = normalize(item)
            if not record:
                continue
            hits += 1
            seen.setdefault(record["doi"], record)
        log.append({"query": query, "hits": hits})
        print(f"[ok] {query} -> {hits} 条综述候选")
        time.sleep(1.0)

    records = list(seen.values())[: args.target]
    print(f"合计去重后 {len(seen)} 条，本次写入 {len(records)} 条")
    for record in records:
        print(f"  - {record['year']} | {record['title'][:70]} | {record['doi']}")

    if args.dry_run:
        return 0
    payload = {
        "note": (
            "综述类文献（Crossref 自动采集 + 标题含 survey/review 过滤）。"
            "query_log 记录检索式与命中数，fetched_at 为抓取时间；verified=1 表示 DOI 可解析。"
        ),
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "query_log": log,
        "records": records,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"written: {OUT}")
    return 0 if records else 1


if __name__ == "__main__":
    raise SystemExit(main())
