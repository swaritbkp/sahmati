
"""GitHub Actions output: one error annotation per legal-duty gap, and the report in the job summary."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from . import report
from .check import Result


def _escape(text: str) -> str:
    """GitHub workflow commands need %, CR and LF escaped."""
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def annotation_lines(res: Result, path: str = "") -> list[str]:
    """One ::error line per duty gap and one ::warning line per practice gap."""
    lines = []
    where = f" file={path},title=" if path else " title="
    for f in res.gaps():
        level = "error" if f.rule.tier == "duty" else "warning"
        quote = f.quotes[0][:180].rstrip(". ") if f.quotes else "not found on page"
        msg = f"{f.rule.title}. Evidence: {quote}. Cite: {'; '.join(f.rule.cite)}. Fix: {f.rule.fix}"
        lines.append(f"::{level}{where}Sahmati {f.rule.id}::{_escape(msg)}")
    return lines


def summary(res: Result) -> str:
    """Markdown for the job summary: the two scores, then the full report."""
    d_ok, d_all = res.score("duty")
    p_ok, p_all = res.score("practice")
    head = f"## Sahmati DPDP check\n\n**Legal duties:** {d_ok} of {d_all} met · **Good practice:** {p_ok} of {p_all} met\n\n"
    return head + report.markdown(res)


def emit(res: Result, path: str = "", out=None) -> None:
    """Print annotations to `out` and append the summary to $GITHUB_STEP_SUMMARY when it is set."""

    stream = out or sys.stdout
    for line in annotation_lines(res, path):
        stream.write(line + "\n")
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        with Path(target).open("a", encoding="utf-8") as fh:
            fh.write(summary(res))
