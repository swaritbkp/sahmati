"""Agreement of Sahmati's answers with human labels on the 13-question set (130 answers).
Same questions and notices on which Irys Reviews scored 114/130 (synthetic seed set, one-pass review)."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from sahmati.check import run_check
from sahmati.readers.keyword import KeywordReader
from sahmati.rules import load_pack, load_patterns
from sahmati.verdict import PASS

SEEDS = Path(__file__).parent / "seeds"
QMAP = {"q1_items": "N01", "q2_item_purpose": "N02", "q4_inapp_withdraw": "N05", "q5_access_correct_erase": "N06",
        "q6_nomination": "N07", "q7_board": "N08", "q9_reply_le_90d": "N10", "q11_retention": "N13",
        "q12_breach": "N14", "q13_indian_language": "N15"}


def answers(text: str) -> dict[str, str]:
    reader = KeywordReader(load_patterns())
    res = run_check(text, under_18="yes", pack=load_pack(under_18="yes"), reader=reader)
    by = {f.rule.id: f for f in res.findings}
    a = {q: ("Y" if by[r].verdict == PASS else "N") for q, r in QMAP.items()}
    a["q3_by_using_consent"] = "Y" if by["N04"].quotes else "N"
    a["q8_contact_email"] = "Y" if by["N09"].verdict == PASS else "N"
    a["q10_parent_verify"] = "Y" if by["N11"].verdict == PASS else "N"
    return a


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).parent / "REPORT.md"))
    args = ap.parse_args()
    rows = list(csv.DictReader(open(SEEDS / "labels_human_13q.csv", encoding="utf-8")))
    irys = {(r["notice"], r["question"]): r["irys"] for r in csv.DictReader(open(SEEDS / "irys_review_vs_human.csv", encoding="utf-8"))}
    qs = [k for k in rows[0] if k != "notice"]
    ok = iok = n = 0
    per_q = {q: [0, 0] for q in qs}
    misses = []
    for r in rows:
        a = answers((SEEDS / f"{r['notice']}.md").read_text(encoding="utf-8"))
        for q in qs:
            n += 1
            hit = a[q] == r[q]
            ok += hit
            iok += irys.get((r["notice"], q)) == r[q]
            per_q[q][0] += hit
            per_q[q][1] += irys.get((r["notice"], q)) == r[q]
            if not hit:
                misses.append(f"{r['notice']} {q}: human {r[q]}, sahmati {a[q]}")
    lines = ["# Eval report (synthetic seed set, 10 notices x 13 questions)", "",
             f"Sahmati keyword reader: **{ok}/{n} = {ok / n:.1%}**", f"Irys Reviews baseline: {iok}/{n} = {iok / n:.1%}", "",
             "| Question | Sahmati | Irys |", "|---|---|---|"]
    lines += [f"| {q} | {v[0]}/10 | {v[1]}/10 |" for q, v in per_q.items()]
    lines += ["", "Misses:", ""] + [f"- {m}" for m in misses]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"sahmati {ok}/{n} = {ok / n:.1%} | irys {iok}/{n} = {iok / n:.1%}")
    for m in misses:
        print(" ", m)


if __name__ == "__main__":
    main()
