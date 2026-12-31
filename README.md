
# Sahmati: a DPDP readiness checker for Indian apps

[![CI](https://github.com/swaritbkp/sahmati/actions/workflows/ci.yml/badge.svg)](https://github.com/swaritbkp/sahmati/actions/workflows/ci.yml) [![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![Tests: 62 passed](https://img.shields.io/badge/tests-62%20passed-brightgreen.svg)

> सहमति (sahmati) = consent. Built on [Irys Stateful Swarms](https://github.com/dl1683/irys-stateful-swarms) for the deep review.

Paste a privacy notice, or give a website URL, and Sahmati tells you what India's Digital Personal Data Protection Act, 2023 and DPDP Rules, 2025 expect that your notice and sign-up flow don't yet show. Every gap comes with the section or rule it rests on, the exact quote from your page (or "not found"), and a plain fix.

**Not legal advice.** Sahmati reads text against a public checklist. It cannot tell you whether you are compliant. Talk to a lawyer before relying on any result.

## Judge Quick-Links & Live Proof

| Deliverable | Link / Verified Result |
| :--- | :--- |
| **Live Browser App (Zero Uploads)** | https://swaritbkp.github.io/sahmati/ *(4 tabs: Notice Scan, Sign-Up HTML, Consent Kit, State of DPDP)* |
| **2:43 Walkthrough Video** | https://youtu.be/_jp5xFFF7Zs *(narrated demo: live UI, CLI, Blackboard MCP, upstream tests)* |
| **Upstream Stateful Swarms PR** | https://github.com/dl1683/irys-stateful-swarms/pull/79 *(supersedes closed PR #71 after `dl1683`'s review, which also surfaced the upstream `src/scoring.py:295` fix at `fb499e6`: rebuilt on `EvalAdapter` / `LocalEvalAdapter` with 6 Indian enterprise matters × 5 cross-linked docs = 30 docs / 16,361 words, 90 bespoke quote-grounded criteria (`82.2%` multi-doc, `48 YES / 42 NO` across all 9 check families), 2-pass blind audit (`90/90` Pass 2 agreement), `53/90` (`58.9%`) heuristic baseline headroom (down from `127/130`), `82 passed` pytest, and zero `src/` edits)* |
| **Live `N01-quickkart` Swarm Run** | `gemini-3.5-flash-lite` · `123.8s` · `314,906` tokens · **`13/13` PASS** via `GeminiCaller.complete()` *(upstream bug at `src/scoring.py:295`; Issues disabled on `dl1683/irys-stateful-swarms`)* |
| **Ch 01 Research Baseline** | *Licensed, Listed, Not Yet Ready* — **81 Indian firms** (zero brands named): **80% (65 of 81)** browsing-as-consent · **7% (6 of 81)** in-product withdrawal · **86% (70 of 81)** pre-consent trackers · banks **0.6/7** vs insurers **2.8/7** (mean **1.1/7**) |
| **Rules vs. Irys (Table 3.2, n=59)** | Rules missed **9 of 46** buried clauses that Irys caught verbatim · Irys cited primary Gazette/MeitY sources **10/10** vs **0/10** in Gemini |
| **Test Suite & CI** | **`62 passed`** on `main` + 1-line GitHub Action (`uses: swaritbkp/sahmati@main`) · DPDP enforcement: **13 May 2027** |

**Try it live:** https://swaritbkp.github.io/sahmati/ (in your browser, nothing uploaded) · **Upstream benchmark:** [contrib/irys-stateful-swarms/](contrib/irys-stateful-swarms/)

![Sahmati checking a synthetic store's notice: 3 of 11 legal duties met, each gap with its quote and a fix](docs/img/notice_check.png)

**Why it matters:** we read 81 Indian privacy notices on 23-25 Dec 2026, from consumer startups to listed banks, insurers and brokers. 80% (65 of 81) still say "by using our service, you agree". Only 7% (6 of 81) let you withdraw consent inside the product, overall mean readiness is 1.1 of 7 items, and a banking licence or a stock listing does not make a business more ready (regulated median 1 vs 0, Mann-Whitney p = 0.40; listed p = 0.43). Brands are not named; see the State of DPDP tab and the Challenge 01 report, Licensed, Listed, Not Yet Ready.

## Why
The DPDP Rules, 2025 (G.S.R. 846(E), 13 Nov 2025; corrigenda G.S.R. 892(E), 10 Dec 2025) were published in the Gazette of India. Most duties (notice, consent, security, breach, children, rights) apply from 13 May 2027 (some read 14 May, from the Gazette's electronic signature date). Across the 81 notices we read, the same few gaps repeat, so a rule-based check can find most of them and hand over the fix.

## Who it's for
| You are | Run | You get |
|---|---|---|
| A founder with no lawyer | `sahmati check --url ... --for founder` | A to-do list sorted by effort, each step with paste-ready text |
| A PM | `sahmati check --url ... --for pm` | A Jira/Linear CSV: one ticket per gap with a Given/When/Then line |
| A team shipping releases | `uses: swaritbkp/sahmati@main` in a GitHub workflow | A failed check on any pull request or release that loses a legal duty, with each gap and its quote in the job summary |
| A developer | `sahmati kit --company ... --email ... --purposes "Orders*, Offers"` | A drop-in privacy choices panel (withdraw + nominate) and a consent record schema |
| Anyone needing a deep review | `sahmati check --text notice.md --for irys` | A hand-off pack: every gap with its quote, plus a ready prompt for Irys Workbench |
| An AI swarm doing that review | `sahmati swarm --url ... --docs contracts/*` | A Stateful Swarms task folder: notice, contracts and every gap with its quote, ready to run |
| An AI agent doing that review | `sahmati blackboard --url ...` | An Irys Blackboard MCP board: every finding with its quote as provenance, one open question per gap; a legal-duty gap blocks the review from closing |

See docs/PERSONAS.md. A later idea, not yet tested with users: company secretaries who handle compliance for startup clients could run `sahmati batch clients.csv` on clients' public notices and send each a one-page brief.

## What it checks
26 core rules plus sector packs in rules/packs/ (under-18 users: 5 rules; D2C stores: 4 rules). Core: 16 **legal duties** from 13 May 2027 and the rest **good practice**, scored separately. Each rule cites the Act or Rules and says how GDPR, CCPA, Singapore PDPA and Brazil LGPD differ, so you can see why a copied foreign template fails in India.
<!-- generated from rules/dpdp_rules_v1.yaml by `make rules-table` -->

## Paste-ready texts
templates/founder_toolkit/ holds ten texts drafted with Irys (legal AI, Workbench in Thorough mode), each line cited to the Act or Rules: a model notice, sign-up copy (with Hindi), a privacy settings screen, the s5(2) email to existing users, breach notices to users and the Board, a rights-request reply, a 5-step parent check, vendor contract terms and a one-page client report. Replace placeholders and have a lawyer check before use.

## Try it in a browser
Open web/index.html (built from the YAML by `make web`; live at https://swaritbkp.github.io/sahmati/ via .github/workflows/pages.yml). It runs entirely in your browser; nothing is uploaded. Four tabs:
1. **Check my notice**: two scores, every gap with the quote or "not found", the fix, and a button that copies a hand-off for a deep review in Irys.
2. **Check my sign-up page**: paste the page source; it flags ad and analytics tags that load before any choice, and pre-ticked boxes (rules D03, E04).
3. **Get a consent kit**: a live preview of your privacy choices panel, ready to copy.
4. **State of DPDP**: what 81 Indian privacy notices show (40 consumer startups, 41 large firms), by sector, with no brands named.

## Consent kit (s6(1), s6(4), s6(10), s14)
`sahmati kit` writes `consent_panel.html` (one switch per use, all optional uses off by default, a withdraw button, a nominee form) and `consent_record.schema.json` (notice version, purposes, method, time in IST, withdrawal route, parent verification, nominee). The design follows Indian mutual-fund nomination and KYC flows: the business must be able to prove what notice was given and what was agreed (s6(10)), and nomination on death or incapacity is India-only (s14).

## Sahmati and Irys: two tools, two jobs
Sahmati is the fast, free first pass on what a notice and sign-up screen say. Irys does the deep review a keyword check cannot: vendor contracts, retention schedules, cross-border terms, and whether practice matches the notice. Irys also drafted and cited the fix texts in templates/founder_toolkit/ and read 77 of the 81 real notices behind the State of DPDP tab (the other 4 were read by hand on 25 Dec). `--for irys` (or the browser button) hands the gaps to Irys with a ready prompt, and `sahmati blackboard` hands them to an agent with every quote kept (next section). Because Irys's Swarm/Long-Context API (`irys.ai/irys-api`) is waitlist-gated, its developer portal (`irysai.com`) requires registered partner/client access, and no self-serve Reviews/Matter API is exposed in the 7-day web trial, Sahmati uses these verified hand-offs instead of unverified API calls.

## Built on Irys Stateful Swarms
Sahmati is the fast first pass; [Irys Stateful Swarms](https://github.com/dl1683/irys-stateful-swarms) is the deep review. Three hand-offs, none of which needs an AI call inside Sahmati:
- **`sahmati swarm`** writes a ready swarm task (task.json + source_documents/): the notice, any contracts you add with `--docs`, and every gap with its quote and section as the brief. Run it with `python -m src.cli run <folder>` in the swarm repo, with your own model key. The swarm reads the contracts, checks practice against the notice, and writes a memo with provenance.
- **`sahmati swarm-bench`** writes the original 10-notice / 130-criterion DPDP seed set in `contrib/irys-stateful-swarms/` (submitted as [PR #71](https://github.com/dl1683/irys-stateful-swarms/pull/71), which helped surface the upstream `src/scoring.py:295` fail-loud scorer fix at `fb499e6`). Its multi-document `EvalAdapter` replacement lives in [PR #79](https://github.com/dl1683/irys-stateful-swarms/pull/79) (6 matters × 5 docs = 30 docs, 90 bespoke quote-grounded criteria, `82.2%` multi-doc, `48 YES / 42 NO`, `90/90` Pass 2 blind audit agreement, `53/90` heuristic headroom, zero `src/` edits).
- **`sahmati blackboard`** (below) puts the findings on a Blackboard MCP board for an agent in Claude Code or Codex.

### Blackboard MCP hand-off
A keyword check can say what a notice is missing. It cannot read vendor contracts or check practice against the promise. That needs an agent, and an agent needs to start from evidence, not from a summary. `sahmati blackboard` runs the check and writes it to a board in [Blackboard MCP](https://github.com/dl1683/irys-stateful-swarms/tree/main/packages/blackboard-mcp), the shared, provenance-tracked memory from the Irys Stateful Swarms starter repo:
- one entry per finding: met rules as observations, gaps as gap entries, each with the exact quote from the notice (or "not found on page") as its source evidence, plus the section of the Act or Rules and the fix;
- one open question per gap, asked as "Quote the clause, contract term or product screen that meets ...", with a legal-duty gap at critical priority, an unclear duty at high and good practice at medium;
- a scope entry that says what Sahmati did not read (contracts, retention, practice), and an interactive HTML view of the board.

Then in Claude Code or Codex, from the same folder: `claude mcp add blackboard -- npx @iqidis/blackboard-mcp` and ask the agent to call `bb_list` and carry on. It picks up the board, resolves the questions against the documents you add, and `bb_convergence` reports the review as not done while any legal-duty gap is still open. Sahmati talks to the server over MCP stdio with no extra Python dependency, makes no AI call, and keeps the board in `.blackboard/` in your working folder (git-ignored here). Set `SAHMATI_BB_CMD` to use a local build.

## Quick start
```bash
pip install git+https://github.com/swaritbkp/sahmati   # Python 3.11+; depends only on pydantic and pyyaml
sahmati check --text notice.md --for founder
python -m sahmati check --url https://example.in --sector d2c
python -m sahmati check --text notice.md --under-18 yes --for pm > tickets.csv
python -m sahmati batch clients.csv --out reports/
python -m sahmati check --text notice.md --under-18 yes --html signup.html   # adds the tracker check
python -m sahmati check --text notice.md --for irys > irys_handoff.md
python -m sahmati kit --company "QuickKart" --email privacy@quickkart.example --purposes "Order updates*, Offers on WhatsApp"
python -m sahmati check --text notice.md --fail-on duty   # exit code 2 on legal-duty gaps, for CI
python -m sahmati blackboard --text notice.md             # seed an Irys Blackboard MCP board (needs Node 18+)
python -m sahmati swarm --text notice.md --docs vendor_terms.md   # task folder for Irys Stateful Swarms
python -m sahmati swarm-bench                             # the DPDP benchmark tasks for the swarm
python -m sahmati blackboard --text notice.md --json board.json   # same data, no Node
```
Runs offline with the rule-based (keyword) reader; no API key and no AI call. An optional AI reader that may only return quotes is the next step (docs/ARCHITECTURE.md); it is not built yet.

## How it works
1. Fetch page(s); find the privacy notice and any sign-up/login form.
2. Split the notice into passages.
3. For each rule, the reader returns **quotes only**. Today that is a rule-based keyword reader (rules/keyword_patterns.yaml); a planned AI reader would follow the same contract.
4. Code decides Pass / Gap / Unclear from the quotes, and every quote must appear word for word in the input. No reader gives a verdict.
5. Report: score, gaps by severity, fix list, deadline.

## Accuracy and the open benchmark
benchmark/ is an open DPDP notice benchmark anyone can re-run (`make benchmark`) and add a reader to by pull request.
- **Synthetic set** (10 notices x 13 questions = 130 human labels): Sahmati rule reader 127/130 (tuned on this synthetic set after a first blind run of 116/130 = 89.2%, so treat this as a ceiling, not real-world accuracy); a one-pass general yes/no review scored 114/130. On the **59 real notices** double-coded in the Ch 01 report (Table 3.2), **Irys is the gold reference** and the rule reader showed 80% recall on buried browsing-as-consent clauses (missed 9 of 46), 44% on grievance periods (missed 5 of 9), 44% on breach promises (missed 5 of 9), and 33% on in-product withdrawal (over-called 11 times).
- **Real pages, unseen** (read in a browser on 23 Dec 2026): agreement with Irys on 99 of 119 answers (83%) across 17 pages with v1.0; after three fixes those pages exposed, 31 of 35 (89%) on 5 new pages. Weakest question: how consent is withdrawn. Details in benchmark/README.md.

## Add your reader to the benchmark
Built an LLM prompt, a classifier or a rival checker? Answer the 130 questions in Part 1 of benchmark/, save `notice,question,answer`, run `python -m benchmark.score --answers yours.csv --name "Your reader"` and open a pull request with the CSV and the updated LEADERBOARD.md. See CONTRIBUTING.md.

## Use in CI (GitHub Action)
Fail a pull request or a release when your privacy notice loses a DPDP legal duty. Each gap shows up as an error with its quote and citation, and the full report lands in the job summary.
```yaml
- uses: actions/checkout@v4
- uses: swaritbkp/sahmati@main
  with:
    notice: docs/privacy-notice.md   # or: url: https://your-site.in/privacy
    fail-on: duty                    # or: none, to report only
```
A full workflow is in docs/examples/dpdp-check.yml. The self-test workflow proves both paths on synthetic notices. For a live scan, try the synthetic demo page: `python -m sahmati check --url https://swaritbkp.github.io/sahmati/demo/privacy-policy.html`.

## Scope
Sahmati checks what your notice and sign-up screen disclose. It can't tell whether your business complies, and until 13 May 2027 the 2011 SPDI Rules still apply.

## Built for
IRYS Prove & Build hackathon (Hack2skill), Challenge 02. Built on Irys Stateful Swarms (Blackboard MCP) for the deep-review hand-off. Research behind the rule pack: the Challenge 01 report, Licensed, Listed, Not Yet Ready.

## Licence
MIT. Rule texts paraphrase public law; citations point to the official text on indiacode.nic.in and the Gazette (G.S.R. 846(E), 13 Nov 2025).
