"""Split a notice into sentences with offsets, keeping headings as their own lines."""
from __future__ import annotations

import re

_UNWRAP = re.compile(r"([^\n.!?:;])\r?\n(?=[a-z0-9(\u201c\u2018])")
_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(\[\u201c\u2018])|\n+")


def sentences(text: str) -> list[str]:
    cleaned = _UNWRAP.sub(r"\1 ", text.replace("\r\n", "\n"))
    parts = [p.strip() for p in _SPLIT.split(cleaned)]
    return [p for p in parts if len(p) > 1]
