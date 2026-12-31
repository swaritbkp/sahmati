# Real-notice benchmark (kept private)
The Challenge 01 audit labelled 13 real Indian startup notices (S01-S13) on 23 Dec 2026, read twice (quoted AI reading + independent Irys Thorough review, disagreements re-checked on the live page).
Labels: labels_s01_s13.csv (anonymised). The URL map is NOT in this repo (no naming companies, no copied third-party text).
To run: put `S01,https://...` lines in eval/real/urls.local.csv (git-ignored), then `make eval-real` (network-marked). Report agreement per rule next to the synthetic score.

## Files in `eval/real/`

- `labels_s01_s13.csv`: 13-notice verification subset (`S01–S13`), double-coded (quoted reader + Irys Thorough).
- `sample2_findings.csv`: `T01–T47` (40 coded real privacy notices across startup/consumer sectors, anonymized).
- `sample3_aggregates.csv`: `n=81` anonymized sector aggregates. This CSV preserves the **Dec 24 coded baseline** (`64/81` deemed consent, `5/81` in-product withdrawal) prior to the 4 Dec 25 hand reads documented in the final report, which yield the canonical **`65 of 81 (80%)`** and **`6 of 81 (7%)`** totals in *Licensed, Listed, Not Yet Ready* and the live Tab 4 (`State of DPDP`) view.
- See Report Appendices A–C for the 7-item codebook, maturity rules, and open-dataset schema.
