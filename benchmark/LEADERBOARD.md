# DPDP notice benchmark: leaderboard

Open synthetic set: 10 notices x 13 questions = 130 answers, human-labelled. Re-run: `python -m benchmark.score`.

| Rank | Reader | Correct | Score |
|---|---|---|---|
| 1 | Sahmati keyword reader (rules + code, offline) | 127/130 | 127/130 (tuned ceiling) |
| 2 | Irys Reviews (yes/no review, one pass) | 114/130 | 114/130 (one-pass) |

Honest caveat: Sahmati's patterns were tuned on this set after a first blind run of 116/130 (89.2%).
On unseen real pages it agreed with Irys on 83-89% of answers (benchmark/README.md).

Different jobs: Sahmati is a fast first pass on fixed questions; Irys does the deep review that a
keyword check cannot (contracts, practice, edge cases). Real-page agreement is in benchmark/README.md.

_Not legal advice._

> **Note on methodology:** Scores above are on the **10-notice synthetic seed set** (130 binary criteria; Sahmati rule reader was tuned on this set after a blind run of 116/130). On the **59 real notices** double-coded in the Ch 01 report (Table 3.2), **Irys is the gold reference** and the rule reader achieved 80% recall on buried browsing-as-consent clauses, 44% on grievance periods and breach promises, and 33% on in-product withdrawal. Not legal advice.
