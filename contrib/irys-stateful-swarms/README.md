# Upstream contribution: DPDP task family for Irys Stateful Swarms

Files to add to a fork of `dl1683/irys-stateful-swarms`, then open as one pull request:
- `benchmarks/dpdp/` (10 synthetic tasks, 130 binary criteria cited to India's DPDP Act 2023 & DPDP Rules 2025, manifest, README)
- `tests/test_dpdp_benchmark.py` (3/3 passing against upstream `main`: `TaskResolver`, 1 source doc + 13 cited criteria per task, zero criteria leakage, disclaimer check)

Regenerate the tasks from Sahmati with `python -m sahmati swarm-bench --out contrib/irys-stateful-swarms/benchmarks/dpdp`.

## Pull request text

**Title:** `feat(benchmarks): add DPDP, an Indian data protection task family (10 tasks, 130 cited criteria)`

**Why this matters (tied to Stateful Swarms' published finding):** Stateful Swarms' own evaluation analysis found that legal benchmark near-misses concentrate at the **final verification step — explicit legal citation and formal classification**. Existing benchmarks in this repo cover US practice (Harvey LAB) and Dutch law (DELTA), while open PRs (`#52`, `#59`, `#63`) strengthen cross-reference graphs, numeric verification, and live-witness checks. There is no Indian-law task family yet — even though India's DPDP Rules, 2025 (`G.S.R. 846(E)`, 13 Nov 2025; corrigenda `G.S.R. 892(E)`, 10 Dec 2025) enforce Rules 3, 7, 8, 9, 10, and 14 on **13 May 2027**.

**What it adds:** `benchmarks/dpdp/` adds 10 standard irys tasks (`task.json` + `source_documents/`), each a **100% synthetic** Indian consumer privacy notice (zero PII, zero real company names) paired with **13 binary criteria carrying `cited_authority`** (130 total) to directly stress-test explicit statutory citation and formal classification. Data + tests only — zero changes to core swarm or MCP runtime code.

**Verification:** `pytest tests/test_dpdp_benchmark.py -v` passes **3/3** against upstream `dl1683/irys-stateful-swarms` (`src.scoring.TaskResolver` + `src.runner._generation_metadata`).

**Honest limits:** Criteria labels were set by a human reader and are not lawyer-validated. On this synthetic seed set, Sahmati's deterministic rule reader scored 127/130 (tuned ceiling after a blind 116/130) vs 114/130 for a one-pass general yes/no review; on 59 real Indian notices in the companion Ch 01 study (Table 3.2), Irys was the gold reference and the rule reader missed 9 of 46 buried "browsing = consent" clauses. *Not legal advice.*
