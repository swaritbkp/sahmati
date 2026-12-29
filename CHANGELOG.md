
# Changelog

## 1.5.0 (29 Dec 2026): submission hardening
- Fix: renamed `sahmati/forms.py` `_pending` attribute to `_pending_cb` to eliminate collision with Python 3.12+ `HTMLParser._pending` (which crashed `read_form()` on empty or malformed HTML). Added graceful guards and regression tests (`tests/test_v15_hardening.py`).
- Sync: aligned README, State of DPDP web tab, benchmark docs, and demo script with final Ch 01 report figures (80% / 65 of 81 browsing-as-consent, 7% / 6 of 81 in-product withdrawal, 1.1 of 7 mean readiness; DPDP Rules 2025 G.S.R. 846(E) & corrigenda G.S.R. 892(E); Phase 3 May 13, 2027).
- Clarified synthetic seed-set reference points vs Ch 01 Table 3.2 real-notice recall (59 double-coded notices with Irys as gold reference).
- Upstream: regenerated `contrib/irys-stateful-swarms/benchmarks/dpdp/` (10 tasks, 130 binary cited criteria), added `tests/test_dpdp_benchmark.py` verified against `dl1683/irys-stateful-swarms`, and framed PR as complementary to cross-reference / live-witness PRs.
- Legal hygiene: explicit "Not legal advice" notices confirmed across CLI help, README, and all four browser tabs.
- Repo hygiene: added `.blackboard/` to `.gitignore`.

## 1.4.1 (25 Dec 2026): review fixes
- Fix: `pip install` now ships the rule pack, templates, schema and seed notices inside the wheel (sahmati/paths.py finds them in a checkout or an install). Before, the installed command crashed on its first check.
- CI: Python 3.11, 3.12 and 3.13; mypy; a job that installs the wheel and runs it outside the repo.
- CLI: a missing file is a one-line error, not a traceback; one load-and-check path for check, blackboard and swarm; help text on --text and --url.
- Founder report names the paste-ready file (templates/founder_toolkit/A_model_notice.md), not "kit A".
- mypy clean; `ci.annotations` renamed `ci.annotation_lines`; unused optional extras removed; CONTRIBUTING.md; README install by pip and badges.

## 1.4.0 (25 Dec 2026)
- `sahmati swarm`: writes an Irys Stateful Swarms task folder (task.json + source_documents/) for a deep review: the notice, any contracts added with `--docs`, and every gap with its verbatim quote and section as the brief. Checked against the swarm repo's own document discovery and generation metadata.
- `sahmati swarm-bench`: the DPDP task family for the swarm's batch runner and `llm_judge` scorer (10 synthetic notices, 130 cited binary criteria from the human labels). Ready as an upstream pull request in contrib/irys-stateful-swarms/, with tests that pass against the swarm repo.
- pytest now collects only tests/.

## 1.3.0 (25 Dec 2026)
- `sahmati blackboard`: seeds an Irys Blackboard MCP board (dl1683/irys-stateful-swarms, packages/blackboard-mcp) with the findings. Each finding is an entry with its exact quote as source evidence; each gap opens a question, legal duties at high priority; the board exports to HTML and an agent in Claude Code or Codex carries on with `bb_list`. MCP stdio client with no new dependency; `--json` writes the same data with no Node.
- `.blackboard/` is git-ignored, so no fetched page lands in the repo.
- README: "Built on Irys Stateful Swarms" section; State of DPDP described as 81 notices; Irys read 77 of 81.

## 1.2.1 (24 Dec 2026)
- Historical Dec 24 pre-hand-read alignment (superseded in v1.5.0 by final Dec 25 report: 65 of 81 / 80% and 6 of 81 / 7%).
- State of DPDP tab, README and demo script updated; commencement date given as 13 May 2027.

## 1.2.0 (24 Dec 2026)
- Reusable GitHub Action (`action.yml`): `uses: swaritbkp/sahmati@main` checks a notice file or URL, adds one error annotation per legal-duty gap with its quote and citation, writes the report to the job summary, and fails only on duty gaps. New `--github` flag; self-test workflow proves the fail and report-only paths on synthetic notices.
- Example workflow moved to docs/examples so it never runs on this repo.
- Synthetic demo page (web/demo/privacy-policy.html) for live URL scans that name no real company.
- State of DPDP tab now shows aggregates from 81 notices (23-24 Dec 2026); groups under 5 notices are merged so no firm can be singled out.
- Users: founders, product managers and release owners. Company secretaries are a later idea, not yet tested; batch and brief code stay.

## 1.1.0 (24 Dec 2026)
- Browser page: four tabs (notice check, sign-up page check, consent kit, State of DPDP from 40 coded notices); GitHub Pages workflow.
- Static tracker check decides E04/D03 from sign-up page HTML (`--html`), and prints its blind spot.
- `--for irys`: hand-off pack with every gap, its quote and a ready prompt for a deep review in Irys.
- `sahmati kit`: drop-in withdraw + nominate panel and consent record schema (s6(1), s6(4), s6(10), s14).
- `batch --firm`: white-label, print-ready client brief per client.
- benchmark/: open DPDP notice benchmark, leaderboard and add-your-reader scorer.
- Model notice: 48-hour notice before erasing inactive accounts on large platforms (Rule 8).

## 1.0.0 (23 Dec 2026)
- Rule pack (26 core rules, under-18 and D2C packs), keyword reader, verdict engine, CLI, founder / PM / adviser reports, batch, eval, browser page, CI and a GitHub Action example.
