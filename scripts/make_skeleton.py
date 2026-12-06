"""生成 docs/skeleton-snapshot.md：目录树 + 文件清单 + 全量源码快照。

用途：答辩/评审时一次性看到整个仓库（不用克隆），也是「代码可核对」的证据。
快照本身不进版本库（`.gitignore` 已忽略），需要时现生成即可。

    python scripts/make_skeleton.py

排除：__pycache__ / node_modules / dist / 数据库与产物（data/artifacts、data/cache）/ 生成文件。
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {
    "__pycache__",
    "node_modules",
    ".git",
    ".venv",
    "dist",
    ".vite",
    ".pytest_cache",
    ".ruff_cache",
    # 运行期生成、且体积大：快照里只保留源码与文档
    "artifacts",
    "cache",
    "retrieval",
}
SKIP_EXT = {".db", ".db-wal", ".db-shm", ".pyc", ".pdf", ".png", ".jpg", ".zip", ".map", ".tmp"}
SKIP_FILES = {"skeleton-snapshot.md", "pnpm-lock.yaml"}
ORDER = ["README.md", "agents", "ledger", "tools", "backend", "frontend", "scripts", "tests", "data", "docs"]
LANG = {
    ".py": "python",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".json": "json",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".css": "css",
    ".js": "javascript",
    ".mjs": "javascript",
    ".toml": "toml",
    ".md": "markdown",
    ".html": "html",
    ".example": "ini",
    ".gitignore": "ini",
}


def visible(path: Path) -> bool:
    if path.name in SKIP_FILES:
        return False
    if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
        return False
    return path.suffix.lower() not in SKIP_EXT


def children(directory: Path) -> list[Path]:
    items = [item for item in directory.iterdir() if visible(item)]
    dirs = sorted([item for item in items if item.is_dir()], key=lambda item: item.name)
    files = sorted([item for item in items if item.is_file()], key=lambda item: item.name)
    return dirs + files


def render(directory: Path, prefix: str = "") -> list[str]:
    lines: list[str] = []
    kids = children(directory)
    for index, item in enumerate(kids):
        last = index == len(kids) - 1
        lines.append(prefix + ("└── " if last else "├── ") + item.name + ("/" if item.is_dir() else ""))
        if item.is_dir():
            lines.extend(render(item, prefix + ("    " if last else "│   ")))
    return lines


def files() -> list[Path]:
    found = [item for item in ROOT.rglob("*") if item.is_file() and visible(item)]

    def key(path: Path) -> tuple[int, str]:
        rel = path.relative_to(ROOT).as_posix()
        top = rel.split("/")[0]
        return (ORDER.index(top) if top in ORDER else len(ORDER), rel)

    return sorted(found, key=key)


def main() -> int:
    tree_lines = ["requirement_homework/"] + render(ROOT)
    inventory = files()
    parts = [
        "# 骨架快照 / Skeleton Snapshot\n\n",
        "> 由脚本从仓库自动生成，用于一次性审阅「目录树 + 各文件完整内容」。\n",
        "> 以仓库源文件为准；改动代码后重新生成即可（`python scripts/make_skeleton.py`）。\n",
        "> 已排除 node_modules / dist / 数据库 / data/artifacts 产物 / 锁文件。\n\n",
        "## 1. 目录树\n\n```text\n" + "\n".join(tree_lines) + "\n```\n\n",
        "## 2. 文件清单\n\n| 文件 | 行数 |\n|---|---|\n",
    ]
    for path in inventory:
        rel = path.relative_to(ROOT).as_posix()
        count = len(path.read_text(encoding="utf-8", errors="replace").splitlines())
        parts.append(f"| `{rel}` | {count} |\n")

    parts.append(f"\n共 {len(inventory)} 个文件、{len([line for line in tree_lines if line.strip()])} 行目录树。\n")
    parts.append("\n## 3. 各文件完整内容\n")
    for path in inventory:
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            parts.append(f"\n### `{rel}`\n\n（空占位文件）\n")
            continue
        parts.append(f"\n### `{rel}`\n\n```{LANG.get(path.suffix, '')}\n{text.rstrip()}\n```\n")

    out = ROOT / "docs" / "skeleton-snapshot.md"
    out.write_text("".join(parts), encoding="utf-8")
    print(f"written: {out} | bytes: {out.stat().st_size} | files: {len(inventory)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
