"""Optional identity continuity anchor.

The anchor deliberately covers only supplied identity sources. Runtime state
(session history, mood, wishes) must not be included unless the application
explicitly wants those to define identity.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ANCHOR_VERSION = 1


def canonical_fingerprint(sources: Mapping[str, str | bytes]) -> str:
    """Hash named identity sources in a stable order."""
    digest = hashlib.sha256()
    digest.update(f"oaf-anchor-v{ANCHOR_VERSION}\0".encode("utf-8"))
    for name in sorted(sources):
        value = sources[name]
        digest.update(str(name).encode("utf-8"))
        digest.update(b"\0")
        if isinstance(value, bytes):
            digest.update(value)
        else:
            digest.update(str(value).encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()


@dataclass(frozen=True, slots=True)
class ContinuityAnchor:
    fingerprint: str
    version: int = ANCHOR_VERSION
    created_at: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.fingerprint, str) or not self.fingerprint:
            raise ValueError("fingerprint must be a non-empty string")
        if type(self.version) is not int or self.version < 1:
            raise ValueError("version must be a positive integer")
        if not isinstance(self.created_at, str):
            raise ValueError("created_at must be a string")

    @classmethod
    def create(cls, sources: Mapping[str, str | bytes]) -> "ContinuityAnchor":
        return cls(
            fingerprint=canonical_fingerprint(sources),
            created_at=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        )

    def matches(self, sources: Mapping[str, str | bytes]) -> bool:
        return self.fingerprint == canonical_fingerprint(sources)

    def to_dict(self) -> dict[str, Any]:
        return {"fingerprint": self.fingerprint, "version": self.version,
                "created_at": self.created_at}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ContinuityAnchor":
        return cls(fingerprint=str(data["fingerprint"]),
                   version=int(data.get("version", ANCHOR_VERSION)),
                   created_at=str(data.get("created_at", "")))

    def save(self, path: str | Path) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
        os.replace(tmp, target)

    @classmethod
    def load(cls, path: str | Path) -> "ContinuityAnchor":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("anchor file must contain an object")
        return cls.from_dict(data)
