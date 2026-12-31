
"""Run one check: rules + reader + verdicts + scores."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .forms import FormView
from .readers.keyword import KeywordReader
from .rules import RulePack, load_pack, load_patterns
from .trackers import BLIND_SPOT, TrackerScan
from .verdict import GAP, NA, PASS, UNCLEAR, Finding, decide_form, decide_notice

_NOTICE_KINDS = {"notice", "signal"}


@dataclass
class Result:
    findings: list[Finding]
    pack_version: str
    source: str = ""
    process: list[Finding] = field(default_factory=list)

    def score(self, tier: str) -> tuple[int, int]:
        rel = [f for f in self.findings if f.rule.tier == tier and f.rule.kind != "signal" and f.verdict in (PASS, GAP, UNCLEAR)]
        return sum(f.verdict == PASS for f in rel), len(rel)

    def gaps(self, tier: str | None = None) -> list[Finding]:
        return [f for f in self.findings if f.verdict in (GAP, UNCLEAR) and (tier is None or f.rule.tier == tier) and f.rule.kind != "signal"]


def run_check(text: str, form: FormView | None = None, sector: str | None = None, under_18: str = "no",
              pack: RulePack | None = None, reader: KeywordReader | None = None, source: str = "",
              trackers: TrackerScan | None = None) -> Result:
    pack = pack or load_pack(sector=sector, under_18=under_18)
    reader = reader or KeywordReader(load_patterns())
    notice_rules = [r for r in pack.rules if r.kind in _NOTICE_KINDS]
    quotes = reader.read(text, [r.id for r in notice_rules])
    findings: list[Finding] = []
    for r in pack.rules:
        if r.kind in _NOTICE_KINDS:
            if r.id in ("N11", "N12") and under_18 == "no":
                findings.append(Finding(r, NA, [], "service says it is not for under-18s"))
                continue
            f = decide_notice(r, quotes.get(r.id, []), text)
            norm_text = re.sub(r"\s+", " ", text)
            bad = [q for q in f.quotes if re.sub(r"\s+", " ", q) not in norm_text]  # hallucination guard
            if bad:
                raise AssertionError(f"quote not in input for {r.id}")
            findings.append(f)
        elif r.kind == "form":
            findings.append(decide_form(r, form))
        elif r.kind == "runtime":
            findings.append(_runtime(r, trackers))
    process = [Finding(r, "reminder", []) for r in pack.rules if r.kind == "reminder"]
    findings = [f for f in findings if f.rule.kind != "reminder"]
    return Result(findings, pack.version, source, process)


def _runtime(rule, trackers: TrackerScan | None) -> Finding:
    if trackers is None:
        return Finding(rule, NA, [], "add --html with the saved sign-up page to run the static tracker check")
    if trackers.found:
        return Finding(rule, GAP, trackers.hits, BLIND_SPOT)
    return Finding(rule, PASS, [], BLIND_SPOT)
