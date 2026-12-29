# Open DPDP notice benchmark

A shared test for anything that reads Indian privacy notices against the DPDP Act 2023 and DPDP Rules 2025:
a keyword tool, an LLM, a legal AI or a person. _Not legal advice._

## Part 1: synthetic set (fully open, fully reproducible)

- 10 synthetic notices modelled on common Indian startup patterns (`eval/seeds/N01-N10`), no real company text.
- 13 questions per notice, 130 human labels (`eval/seeds/labels_human_13q.csv`).
- Baselines: Sahmati keyword reader and Irys Reviews (`eval/seeds/irys_review_vs_human.csv`).
- Run `python -m benchmark.score` to rebuild [LEADERBOARD.md](LEADERBOARD.md).

**Caveat:** Sahmati's patterns were tuned on this set after a first blind run of 116/130 (89.2%), so treat its
score as a ceiling. Part 2 is the out-of-sample check.

## Part 2: 40 real notices (coded, two readers)

- 40 public privacy pages of Indian consumer startups, read on 23 Dec 2026, across 10 sectors.
- Brands are replaced by codes T01-T40; page text and the code-to-site map are not published (copyright and
  fairness: DPDP duties start 13 May 2027).
- Labels per notice (`eval/real/sample2_findings.csv`): names the DPDP Act, "by using you agree" consent,
  withdrawal route (in-product / email only / none), Board route, nomination, grievance reply days, breach promise.
- Reader for each row is recorded: Irys Workbench read 34 pages; Sahmati read the 6 Irys could not open.
- Where both read the same page, Sahmati v1.0 agreed with Irys on 99/119 answers (83.2%); v1.1 on 5 new pages
  31/35 (88.6%). Agreement is not accuracy: either reader can be wrong.
- **Open:** a third, human adjudication of the disagreements. The `adjudicated` column is empty until then.

Headline from final Ch 01 cohort (81 notices, 23-25 Dec 2026): 65 of 81 (80%) still say "by using our service you agree"; 6 of 81 (7%) let users withdraw inside
the product; 8 of the 11 that name the DPDP Act kept the "by using you agree" line.

## Add your reader

1. Answer every notice and question in Part 1. Save as CSV: `notice,question,answer` (Y or N).
2. `python -m benchmark.score --answers yours.csv --name "Your reader"`.
3. Open a pull request with the CSV and the updated LEADERBOARD.md. Say how the reader works and whether it
   saw these notices before.

Data and code: MIT licence, same as the repo.
