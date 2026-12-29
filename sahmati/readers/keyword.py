
"""Keyword reader: returns QUOTES only (exact sentences from the input). Never a verdict."""
from __future__ import annotations

import re

from ..split import sentences


class KeywordReader:
    name = "keyword"

    def __init__(self, patterns: dict[str, list[str]]):
        self.compiled = {rid: [re.compile(p, re.I | re.M) for p in pats] for rid, pats in patterns.items()}

    def read(self, text: str, rule_ids: list[str]) -> dict[str, list[str]]:
        sents = sentences(text)
        out: dict[str, list[str]] = {}
        for rid in rule_ids:
            pats = self.compiled.get(rid, [])
            out[rid] = [s for s in sents if any(p.search(s) for p in pats)]
        return out
