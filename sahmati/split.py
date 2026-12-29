
"""Split a notice into sentences with offsets, keeping headings as their own lines."""
from __future__ import annotations

import re

_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(\[])|\n+")


def sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SPLIT.split(text)]
    return [p for p in parts if len(p) > 1]
