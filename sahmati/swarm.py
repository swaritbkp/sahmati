
"""Hand-offs to Irys Stateful Swarms (dl1683/irys-stateful-swarms), the organiser's recommended starting repo.

1. task_folder(): a swarm task (task.json + source_documents/) for a deep DPDP review of one business. Sahmati's
   gaps, with their verbatim quotes and citations, become the swarm's instructions; contracts can be added.
2. benchmark(): the DPDP task family for the swarm's own batch runner and LLM-judge scorer: 10 synthetic
   notices, 13 binary criteria each, from the 130 human labels in eval/seeds. Criteria live in task.json, which
   the runner hides from generation. No model is called here."""
from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

from . import DISCLAIMER, __version__
from .check import Result
from .paths import SEEDS_DIR as SEEDS
from .rules import load_pack
from .verdict import GAP

MEMO = {"memo": "dpdp-readiness-memo.md"}

# question -> (rule id, positive question for the reviewer, criterion when the label is Y, when it is N)
QUESTIONS: dict[str, tuple[str, str, str, str]] = {
    "q1_items": ("N01", "Quote the line that lists the personal data collected, item by item.",
                 "lists the personal data it collects item by item", "does not list the personal data item by item"),
    "q2_item_purpose": ("N02", "Quote the line that ties each data item to a specific purpose.",
                        "ties each data item to a specific purpose", "does not tie each data item to a specific purpose"),
    "q3_by_using_consent": ("N04", "Quote any line that treats visiting or using the service as consent.",
                            "treats visiting or using the service as consent (\"by using ... you agree\"), which is not a clear affirmative action",
                            "does not treat mere use of the service as consent"),
    "q4_inapp_withdraw": ("N05", "Quote the line that lets a user withdraw consent inside the product.",
                          "lets users withdraw consent inside the product", "gives no in-product way to withdraw consent"),
    "q5_access_correct_erase": ("N06", "Quote the lines that explain the rights to access, correct and erase data.",
                                "explains the rights to access, correct and erase personal data",
                                "does not explain all three rights to access, correct and erase"),
    "q6_nomination": ("N07", "Quote the line that mentions the right to nominate someone.",
                      "mentions the right to nominate another person", "does not mention the right to nominate"),
    "q7_board": ("N08", "Quote the line that says how to complain to the Data Protection Board of India.",
                 "says how to complain to the Data Protection Board", "does not say how to complain to the Data Protection Board"),
    "q8_contact_email": ("N09", "Quote the contact (email or named officer) for privacy questions.",
                         "gives a contact for privacy questions", "gives no contact for privacy questions"),
    "q9_reply_le_90d": ("N10", "Quote the stated time to reply to a grievance, and say whether it is 90 days or less.",
                        "states a grievance reply time of 90 days or less", "does not state a grievance reply time of 90 days or less"),
    "q10_parent_verify": ("N11", "Quote the line that describes verifiable consent from a parent for users under 18.",
                          "describes verifiable parental consent for users under 18", "does not describe verifiable parental consent for users under 18"),
    "q11_retention": ("N13", "Quote the line that says data is deleted when its purpose ends.",
                      "says personal data is deleted when its purpose ends", "does not say personal data is deleted when its purpose ends"),
    "q12_breach": ("N14", "Quote the line that promises to tell users about a personal data breach.",
                   "promises to tell affected users about a breach", "does not promise to tell affected users about a breach"),
    "q13_indian_language": ("N15", "Quote the line that offers the notice in an Indian language.",
                            "offers the notice in an Indian language", "does not offer the notice in an Indian language"),
}
_LAW = "the Digital Personal Data Protection Act, 2023 and the DPDP Rules, 2025 (G.S.R. 846(E), 13 Nov 2025)"


def _cites() -> dict[str, str]:
    pack = load_pack(under_18="yes")
    return {r.id: "; ".join(r.cite) for r in pack.rules}


def bench_instructions() -> str:
    cites = _cites()
    lines = [f"Review the attached privacy notice of an Indian consumer business against {_LAW}. Write a readiness "
             "memo that answers each question below with Yes or No, quotes the line from the notice that supports the "
             "answer (or says the notice has no such line), and cites the section or rule. Base every answer on the "
             "notice text only; most duties apply from 13 May 2027.", ""]
    for i, (rid, ask, _, _) in enumerate(QUESTIONS.values(), 1):
        lines.append(f"{i}. {ask} ({cites[rid]})")
    return "\n".join(lines)


def _criteria(labels: dict[str, str], cites: dict[str, str]) -> list[dict]:
    out = []
    for q, (rid, _, yes, no) in QUESTIONS.items():
        said = yes if labels[q] == "Y" else no
        out.append({"title": f"{q}: the memo says the notice {said}",
                    "description": f"PASS if the memo correctly says that the notice {said}, consistent with the notice "
                                   f"text. Authority: {cites[rid]}.",
                    "cited_authority": cites[rid], "label": labels[q]})
    return out


def benchmark(out: Path) -> list[str]:
    """Write tasks/dpdp-notices/<id>/ (task.json + source_documents/notice.md) and manifest.json under out."""
    cites = _cites()
    rows = list(csv.DictReader(open(SEEDS / "labels_human_13q.csv", encoding="utf-8")))
    ids = []
    for row in rows:
        tid = f"dpdp-notices/{row['notice'].replace('_', '-')}"
        tdir = out / "tasks" / tid
        (tdir / "source_documents").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SEEDS / f"{row['notice']}.md", tdir / "source_documents" / "notice.md")
        task = {"title": f"DPDP readiness review: {row['notice'].split('_', 1)[1]} (synthetic notice)",
                "instructions": bench_instructions(), "work_type": "analyze", "deliverables": MEMO,
                "scorer": "llm_judge", "criteria": _criteria(row, cites)}
        (tdir / "task.json").write_text(json.dumps(task, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        ids.append(tid)
    manifest = {"sources": [{"name": "dpdp", "type": "local", "root": "benchmarks/dpdp", "default_scorer": "llm_judge"}],
                "tasks": [{"task_id": t, "source": "dpdp"} for t in ids]}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return ids


def task_folder(res: Result, text: str, source: str, out: Path, docs: list[Path] | None = None) -> Path:
    """A ready-to-run swarm task for one business: the notice, any added documents, and Sahmati's gaps as the brief."""
    sd = out / "source_documents"
    sd.mkdir(parents=True, exist_ok=True)
    (sd / "privacy_notice.md").write_text(text, encoding="utf-8")
    for p in docs or []:
        shutil.copyfile(p, sd / p.name)
    gaps = res.gaps()
    lines = [f"Review the documents in this folder against {_LAW}, as a deep second pass after a rule-based first pass "
             f"(Sahmati {__version__}). For each gap below: (1) quote the clause, contract term or product text that "
             "meets the duty, or say none of the documents has it; (2) give replacement text in plain English; "
             "(3) say what evidence the business should keep. Then check any contracts against s8(2), s8(5)-(7) and "
             "Rules 6-8, and list promises in the notice that the contracts do not support. Quote the documents; "
             "assume no facts outside them.", "", "Gaps from the first pass (quote, or 'not found on page'):"]
    for f in gaps:
        quote = f'"{f.quotes[0][:300]}"' if f.quotes else "not found on page"
        kind = "legal duty" if f.rule.tier == "duty" else "good practice"
        flag = "gap" if f.verdict == GAP else "unclear"
        lines.append(f"- {f.rule.id} {f.rule.title} ({kind}, {flag}; {'; '.join(f.rule.cite)}): {quote}")
    if not gaps:
        lines.append("- None in the visible notice. Focus on the contracts and on whether practice matches the notice.")
    lines += ["", f"End the memo with: {DISCLAIMER}"]
    task = {"title": f"DPDP deep review: {source or 'privacy notice'}", "instructions": "\n".join(lines),
            "work_type": "analyze", "deliverables": MEMO}
    (out / "task.json").write_text(json.dumps(task, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


RUN_HINT = ("Run it with Irys Stateful Swarms (needs your own provider key, set on your machine):\n"
            "  git clone https://github.com/dl1683/irys-stateful-swarms && cd irys-stateful-swarms && pip install -e .\n"
            "  python -m src.cli run {folder} -o results\n")
