
"""DPDP notice benchmark scorer. Scores any reader's answers against human labels on the open synthetic set
(10 notices x 13 questions = 130 answers) and writes benchmark/LEADERBOARD.md.

Add a reader: write a CSV with columns notice,question,answer (Y/N) for every notice and question in
eval/seeds/labels_human_13q.csv, then run: python -m benchmark.score --answers yours.csv --name "Your reader"."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from eval.run_eval import answers

ROOT = Path(__file__).resolve().parent.parent
SEEDS = ROOT / "eval" / "seeds"
OUT = Path(__file__).resolve().parent / "LEADERBOARD.md"


def labels() -> dict[tuple[str, str], str]:
    rows = csv.DictReader(open(SEEDS / "labels_human_13q.csv", encoding="utf-8"))
    return {(r["notice"], q): v for r in rows for q, v in r.items() if q != "notice"}


def keyword_answers() -> dict[tuple[str, str], str]:
    notices = sorted({n for n, _ in labels()})
    return {(n, q): a for n in notices for q, a in answers((SEEDS / f"{n}.md").read_text(encoding="utf-8")).items()}


def csv_answers(path: Path, col: str = "answer") -> dict[tuple[str, str], str]:
    return {(r["notice"], r["question"]): r[col] for r in csv.DictReader(open(path, encoding="utf-8"))}


def score(ans: dict[tuple[str, str], str]) -> tuple[int, int]:
    lab = labels()
    return sum(ans.get(k) == v for k, v in lab.items()), len(lab)


def board(extra: list[tuple[str, dict]]) -> str:
    readers = [("Sahmati keyword reader (rules + code, offline)", keyword_answers()),
               ("Irys Reviews (yes/no review, one pass)", csv_answers(SEEDS / "irys_review_vs_human.csv", "irys"))] + extra
    scored = sorted(((n, *score(a)) for n, a in readers), key=lambda r: -r[1])
    lines = ["# DPDP notice benchmark: leaderboard", "",
             "Open synthetic set: 10 notices x 13 questions = 130 answers, human-labelled. Re-run: `python -m benchmark.score`.", "",
             "| Rank | Reader | Correct | Score |", "|---|---|---|---|"]
    lines += [f"| {i} | {n} | {ok}/{t} | {ok / t:.1%} |" for i, (n, ok, t) in enumerate(scored, 1)]
    lines += ["", "Honest caveat: Sahmati's patterns were tuned on this set after a first blind run of 116/130 (89.2%).",
              "On unseen real pages it agreed with Irys on 83-89% of answers (benchmark/README.md).",
              "", "Different jobs: Sahmati is a fast first pass on fixed questions; Irys does the deep review that a",
              "keyword check cannot (contracts, practice, edge cases). Real-page agreement is in benchmark/README.md.",
              "", "_Not legal advice._", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", help="CSV with notice,question,answer")
    ap.add_argument("--name", default="Submitted reader")
    args = ap.parse_args(argv)
    extra = [(args.name, csv_answers(Path(args.answers)))] if args.answers else []
    text = board(extra)
    OUT.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
