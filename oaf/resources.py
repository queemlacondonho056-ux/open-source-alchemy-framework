"""Stable access to protocol schemas and blank templates.

Works both from a source checkout and from an installed wheel because the
top-level ``protocols`` and ``templates`` directories are resource packages.
"""

from __future__ import annotations

import json
from importlib.resources import files
from importlib.resources.abc import Traversable
from typing import Any


def protocol_file(*parts: str) -> Traversable:
    """Return a traversable protocol resource, e.g. ``events/event.schema.json``."""
    return files("protocols").joinpath(*parts)


def protocol_json(*parts: str) -> dict[str, Any]:
    return json.loads(protocol_file(*parts).read_text(encoding="utf-8"))


def blank_personality_file() -> Traversable:
    return files("templates").joinpath("blank_personality", "personality.json")


def blank_personality_data() -> dict[str, Any]:
    return json.loads(blank_personality_file().read_text(encoding="utf-8"))
