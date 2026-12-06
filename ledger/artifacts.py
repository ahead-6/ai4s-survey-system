"""版本化产物仓库 / Versioned artifact store.

作业2 要求「产物版本化、可回滚」。step 4 之前内容只活在内存里，刷新就没了；
本模块把每份中间产物**真的写到磁盘**，并让账本记录 ``artifact.created``：

::

    data/artifacts/<run_id>/<kind 归一化>-v1.md      # 文件（含版本号，永不覆盖）
    data/artifacts/<run_id>/<kind 归一化>-v2.md
    ...

规则：

1. **只写不覆盖**：同一 ``kind`` 再次产出一律 ``version+1``，旧版本文件保留；
2. **内容哈希**：``sha256(内容)`` 进账本（``artifact.created.payload.content_hash``），
   与磁盘文件重算的哈希一致才算"未篡改"；
3. **相对路径**入账，绝对路径不入库（便于换机器/换存储根目录）；
4. 同时实现 ``ArtifactResolver`` 协议（``latest`` / ``get``），供智能体读取上游产物。
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from .models import canonical_json, utcnow
from .recorder import LedgerRecorder

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARTIFACT_ROOT = REPO_ROOT / "data" / "artifacts"

_SLUG = re.compile(r"[^0-9a-zA-Z]+")


def slug(value: str) -> str:
    """``"search.records"`` → ``"search-records"``（文件系统安全、可读）。"""
    cleaned = _SLUG.sub("-", value).strip("-").lower()
    return cleaned or "artifact"


@dataclass(slots=True)
class StoredArtifact:
    """一份落盘产物。"""

    artifact_id: str
    kind: str
    version: int
    produced_by: str
    run_id: str
    content_hash: str
    rel_path: str
    size: int
    created_at: str
    metadata: Mapping[str, Any] = field(default_factory=dict)
    content: Any = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "kind": self.kind,
            "version": self.version,
            "produced_by": self.produced_by,
            "run_id": self.run_id,
            "content_hash": self.content_hash,
            "path": self.rel_path,
            "size": self.size,
            "created_at": self.created_at,
            "metadata": dict(self.metadata),
        }


class ArtifactStore:
    """``run_id`` 作用域内的版本化产物仓库（同时是 ``ArtifactResolver``）。"""

    def __init__(self, root: Path | str | None = None, *, recorder: LedgerRecorder | None = None) -> None:
        self.root = Path(root) if root else DEFAULT_ARTIFACT_ROOT
        self.root.mkdir(parents=True, exist_ok=True)
        self.recorder = recorder
        self._index: dict[str, list[StoredArtifact]] = {}

    # ------------------------------------------------------------------ 内部
    def _run_dir(self, run_id: str) -> Path:
        path = self.root / run_id
        path.mkdir(parents=True, exist_ok=True)
        return path

    def _next_version(self, run_id: str, kind: str) -> int:
        """版本号 = max(内存索引, 目录里已有文件) + 1，重启后也不会覆盖旧文件。"""
        known = [item.version for item in self._index.get(f"{run_id}:{kind}", ())]
        pattern = f"{slug(kind)}-v*.*"
        found = list(self._run_dir(run_id).glob(pattern))
        for path in found:
            match = re.search(r"-v(\d+)\.", path.name)
            if match:
                known.append(int(match.group(1)))
        return (max(known) if known else 0) + 1

    # ------------------------------------------------------------------ 写入
    def save(
        self,
        *,
        kind: str,
        content: str | Mapping[str, Any] | list[Any],
        produced_by: str,
        ext: str | None = None,
        metadata: Mapping[str, Any] | None = None,
    ) -> StoredArtifact:
        """写一个版本化产物：落盘 → 账本记 ``artifact.created`` → 返回句柄。"""
        if self.recorder is None:
            raise RuntimeError("ArtifactStore 需要 LedgerRecorder 才能登记产物")
        run_id = self.recorder.run_id
        body = content if isinstance(content, str) else canonical_json(content)
        suffix = ext or ("md" if isinstance(content, str) else "json")
        version = self._next_version(run_id, kind)
        filename = f"{slug(kind)}-v{version}.{suffix}"
        path = self._run_dir(run_id) / filename
        path.write_text(body, encoding="utf-8")

        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        # rel_path 尽量相对仓库根（默认 data/artifacts/...），自定义根目录时退回绝对路径
        try:
            rel_path = path.relative_to(Path.cwd()).as_posix()
        except ValueError:
            rel_path = path.as_posix()
        artifact = self.recorder.register_artifact(
            kind=kind,
            content=content,
            produced_by=produced_by,
            version=version,
            content_ref=rel_path,
            metadata={
                "path": rel_path,
                "size": len(body.encode("utf-8")),
                "ext": suffix,
                **dict(metadata or {}),
            },
        )
        stored = StoredArtifact(
            artifact_id=artifact.artifact_id,
            kind=kind,
            version=version,
            produced_by=produced_by,
            run_id=run_id,
            content_hash=digest,
            rel_path=rel_path,
            size=len(body.encode("utf-8")),
            created_at=utcnow().isoformat(timespec="seconds"),
            metadata=dict(metadata or {}),
            content=content,
        )
        self._index.setdefault(f"{run_id}:{kind}", []).append(stored)
        return stored

    # ------------------------------------------------------------------ 读取
    def latest(self, kind: str, *, run_id: str | None = None) -> StoredArtifact | None:
        """最新版本（``ArtifactResolver`` 协议：智能体读上游产物走这里）。"""
        key_run = run_id or (self.recorder.run_id if self.recorder else "")
        items = self._index.get(f"{key_run}:{kind}", [])
        if items:
            return items[-1]
        # 重启后内存索引为空：按文件名回退到磁盘
        files = sorted(self._run_dir(key_run).glob(f"{slug(kind)}-v*.*"))
        if not files:
            return None
        path = files[-1]
        match = re.search(r"-v(\d+)\.", path.name)
        body = path.read_text(encoding="utf-8")
        return StoredArtifact(
            artifact_id=f"{key_run}:{kind}:v{match.group(1) if match else '?'}",
            kind=kind,
            version=int(match.group(1)) if match else 1,
            produced_by="(from disk)",
            run_id=key_run,
            content_hash=hashlib.sha256(body.encode("utf-8")).hexdigest(),
            rel_path=f"data/artifacts/{key_run}/{path.name}",
            size=len(body.encode("utf-8")),
            created_at="",
            content=body,
        )

    def get(self, artifact_id: str) -> StoredArtifact | None:
        for items in self._index.values():
            for item in items:
                if item.artifact_id == artifact_id:
                    return item
        return None

    def read(self, kind: str, *, run_id: str | None = None) -> Any | None:
        item = self.latest(kind, run_id=run_id)
        if item is None:
            return None
        if item.content is not None:
            return item.content
        return item.content

    def list(self, *, run_id: str | None = None) -> list[dict[str, Any]]:
        """某次运行的全部产物（按 kind → version 排序），给 ``/ledger`` 用。"""
        key_run = run_id or (self.recorder.run_id if self.recorder else "")
        items: list[StoredArtifact] = []
        for key, values in self._index.items():
            if key.startswith(f"{key_run}:"):
                items.extend(values)
        if not items:  # 重启后的只读视图
            for path in sorted(self._run_dir(key_run).glob("*")):
                match = re.search(r"(.+)-v(\d+)\.", path.name)
                body = path.read_bytes()
                items.append(
                    StoredArtifact(
                        artifact_id=f"{key_run}:{path.name}",
                        kind=match.group(1) if match else path.stem,
                        version=int(match.group(2)) if match else 1,
                        produced_by="(from disk)",
                        run_id=key_run,
                        content_hash=hashlib.sha256(body).hexdigest(),
                        rel_path=f"data/artifacts/{key_run}/{path.name}",
                        size=len(body),
                        created_at="",
                        content=None,
                    )
                )
        items.sort(key=lambda item: (item.kind, item.version))
        return [item.to_dict() for item in items]
