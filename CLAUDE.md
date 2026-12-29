# CLAUDE.md — Sahmati (DPDP readiness checker)

You are building Sahmati end to end, autonomously, in Claude Code. Read docs/PRD.md, docs/ARCHITECTURE.md and rules/dpdp_rules_v1.yaml before writing code.

## Hard rules
1. **The LLM never decides a verdict.** It only returns quotes from the input text (or "NOT_FOUND"). `sahmati/verdict.py` turns quotes into pass / gap / unclear with plain code. Every gap in a report shows its quote or says "not found on page".
2. **Every rule cites the Act or Rules.** No rule without `cite`. Never invent a section number. If unsure, mark the rule `kind: signal`.
3. **Honest scope.** Every report says Sahmati checks what the notice and sign-up screen disclose, not whether the business complies. Duty and practice scores are never merged. Today the 2011 SPDI Rules still apply; DPDP duties start 13 May 2027.
4. **"Not legal advice"** appears in the CLI output footer, the web UI header, every report and the README.
5. **No real company data in the repo.** Eval notices are synthetic. Never commit fetched third-party pages. Tests that fetch the web are marked `@pytest.mark.network` and skipped in CI.
6. **Positive, quote-first questions.** Never ask the reader a negated yes/no question (see eval/IRYS_REVIEW_LESSON.md). Durations and dates are parsed by code, not judged by the LLM.
7. **Offline first.** `SAHMATI_LLM=none` must run the whole pipeline with the keyword reader. CI runs this way.
8. **Rule pack is data.** Logic reads the YAML; adding a rule needs no code change unless it is a new `kind`.
9. Python 3.11, type hints, ruff clean, functions < 40 lines, files < 300 lines, coverage ≥ 85%.
10. Never push to a public remote, publish a package, or deploy without the human saying yes.

## The loop (follow it for every milestone)
1. **PLAN** — write `plans/Mx.md`: goal, files, tests, risks.
2. **RATE** — score the plan 1-10 against: PRD fit, rule accuracy, testability, demo value, simplicity. List what keeps it below 10. Improve and re-score. **Do not build until the plan scores 10/10.** Save both scores in the plan file.
3. **TEST FIRST** — write failing tests.
4. **BUILD** — smallest code that passes.
5. **EVAL** — `make eval`; field agreement on eval set must not drop. Target ≥ 90% by M3.
6. **REVIEW** — run the reviewer agent: rate the output 1-10 on the same criteria; fix until 10/10.
7. **COMMIT** — conventional commit, update CHANGELOG.md and `docs/HANDOFF.md` (what changed, eval numbers, open issues).

## Milestones (ship by 31 Dec 2026)
- **M1 Core**: rule loader, keyword reader, verdict engine, CLI `check --text`, JSON + Markdown report. Eval harness with 30 labelled synthetic notices.
- **M2 URL + forms**: fetch URL, find privacy link, read sign-up/login form (httpx + selectolax; Playwright fallback behind a flag), rules F01-F04.
- **M3 LLM reader**: Gemini or Claude reader returning quotes as JSON (schema-validated, retries, cache). Compare against keyword reader on eval set; report both.
- **M3b Personas**: `--for founder|pm|adviser` report modes from templates/actions.yaml; `--sector d2c` and the under-18 pack in rules/packs/; `sahmati batch clients.csv`. Tests: one golden report per mode on eval/seeds/quickkart.md and padhaipal.md.
- **M4 Web UI + CI + demo**: FastAPI + one HTML page (paste text or URL -> two scores, traffic-light gaps, quotes, "copy fix" buttons from templates/fix_clauses.yaml, print-to-PDF). `sahmati check --fail-on duty` + a GitHub Action example. Deploy to Cloud Run asia-south1 (only on yes).
- **Cut to ship by 31 Dec (stretch only):** runtime tracker checks E04/D03 (Playwright, page-load requests vs rules/packs/tracker_domains.txt), Playwright fallback, PDF export library, MCP server, LLM reader comparison beyond Gemini. A working first version counts.

## Commands
`make test` · `make eval` · `make lint` · `make rules-table` (writes the README table) · `make demo` (runs the 3 demo inputs)
