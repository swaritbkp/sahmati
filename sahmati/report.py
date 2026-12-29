
"""Reports: markdown (default), json, founder to-do, PM ticket CSV, adviser client report."""
from __future__ import annotations

import csv
import io
import json

from . import DISCLAIMER
from .check import Result
from .paths import TEMPLATES_DIR
from .rules import load_actions
from .verdict import GAP, PASS

_EFFORT = {"text": 0, "settings": 1, "process": 2}
_SEV = {"high": 0, "medium": 1, "low": 2}


def _cite(f) -> str:
    return "; ".join(f.rule.cite)


def _scores(res: Result) -> str:
    dp, dn = res.score("duty")
    pp, pn = res.score("practice")
    return f"Legal duties (from 13 May 2027): {dp}/{dn} met · Good practice: {pp}/{pn} met"


def _ordered(res: Result):
    return sorted(res.gaps(), key=lambda f: (f.rule.tier != "duty", _EFFORT.get(f.rule.effort, 3), _SEV.get(f.rule.severity, 3)))


def markdown(res: Result) -> str:
    out = [f"# Sahmati report {res.source}".rstrip(), "", _scores(res), "", f"_{DISCLAIMER}_", "", "| Rule | Tier | Verdict | Quote or note | Cite |", "|---|---|---|---|---|"]
    for f in res.findings:
        if f.rule.kind == "signal" or f.verdict == "not_applicable":
            continue
        q = (f.quotes[0][:140] if f.quotes else f.note or "not found on page").replace("|", "/")
        out.append(f"| {f.rule.id} {f.rule.title} | {f.rule.tier} | {f.verdict} | {q} | {_cite(f)} |")
    out += ["", "Process reminders: " + "; ".join(f"{p.rule.title} ({_cite(p)})" for p in res.process)]
    return "\n".join(out) + "\n"


def as_json(res: Result) -> str:
    return json.dumps({"source": res.source, "pack_version": res.pack_version, "disclaimer": DISCLAIMER,
                       "duty": res.score("duty"), "practice": res.score("practice"),
                       "findings": [{"id": f.rule.id, "tier": f.rule.tier, "verdict": f.verdict, "quotes": f.quotes,
                                     "note": f.note, "cite": f.rule.cite} for f in res.findings]}, indent=2, ensure_ascii=False)


def _toolkit_file(letter: str) -> str:
    """Name the paste-ready file for a toolkit letter, e.g. A -> templates/founder_toolkit/A_model_notice.md."""
    hits = sorted((TEMPLATES_DIR / "founder_toolkit").glob(f"{letter}_*.md"))
    return f"templates/founder_toolkit/{hits[0].name}" if hits else f"templates/founder_toolkit (text {letter})"


def founder(res: Result) -> str:
    acts = load_actions()
    out = [f"# Your DPDP to-do list {res.source}".rstrip(), "", _scores(res), "", "Do these in order (quickest first):", ""]
    for i, f in enumerate(_ordered(res), 1):
        a = acts.get(f.rule.id, {})
        paste = f" Paste-ready text: {_toolkit_file(a['paste'])}." if a.get("paste") else ""
        out.append(f"{i}. **{f.rule.title}** ({f.rule.effort}, {_cite(f)}): {a.get('founder', f.rule.fix)}{paste}")
    out += ["", f"_{DISCLAIMER}_"]
    return "\n".join(out) + "\n"


def pm_csv(res: Result) -> str:
    acts = load_actions()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Summary", "Description", "Acceptance criteria", "Labels", "Priority"])
    for f in _ordered(res):
        a = acts.get(f.rule.id, {})
        quote = f.quotes[0] if f.quotes else "not found on page"
        w.writerow([f"DPDP: {f.rule.title}", f"Found: {quote}. Law: {_cite(f)}.", a.get("pm", f.rule.fix),
                    f"dpdp,{f.rule.tier},{f.rule.effort}", {"high": "High", "medium": "Medium"}.get(f.rule.severity, "Low")])
    return buf.getvalue()


def adviser(res: Result, client: str = "") -> str:
    acts = load_actions()
    duty = [f for f in _ordered(res) if f.rule.tier == "duty"]
    prac = [f for f in _ordered(res) if f.rule.tier != "duty"]
    out = [f"# DPDP notice review: {client or res.source}", "",
           "**Scope:** We reviewed the visible privacy notice and sign-up screen. This is not a legal opinion or a test of operational compliance.", "",
           _scores(res), "", "**Legal-duty gaps (from 13 May 2027)**", ""]
    out += [f"- {acts.get(f.rule.id, {}).get('agency', f.rule.title)}" for f in duty] or ["- None found on visible text."]
    out += ["", "**Good-practice gaps**", ""]
    out += [f"- {acts.get(f.rule.id, {}).get('agency', f.rule.title)}" for f in prac] or ["- None found."]
    out += ["", "**Deadline:** fix legal-duty gaps by 13 May 2027.", "",
            "**Next steps:** owner updates the notice and sign-up screen, tests the withdrawal route, and re-runs Sahmati.", "",
            "**Questions a notice review cannot answer:** what each pixel sends and when; whether withdrawal stops use across vendors; who sends breach notices after hours.", ""]
    return "\n".join(out)


def batch_summary(rows: list[tuple[str, Result]]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["client", "duty_met", "duty_total", "duty_gaps", "practice_met", "practice_total", "top_gap"])
    ranked = sorted(rows, key=lambda r: -len(r[1].gaps("duty")))
    for name, res in ranked:
        dp, dn = res.score("duty")
        pp, pn = res.score("practice")
        g = res.gaps("duty")
        w.writerow([name, dp, dn, len(g), pp, pn, g[0].rule.title if g else ""])
    return buf.getvalue()


__all__ = ["markdown", "as_json", "founder", "pm_csv", "adviser", "batch_summary", "PASS", "GAP"]
