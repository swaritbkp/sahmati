# PRD — Sahmati v1

## Problem
India's DPDP Act 2023 and DPDP Rules 2025 set notice, consent, children, rights, breach and retention duties that apply in full from 13 May 2027. Small Indian apps copy privacy notices from 2011-era or EU templates. In a 40-notice sample of well-known Indian startups (23 Dec 2026): 11 named the DPDP Act, 34 relied on "by using you agree" (including 8 of the 11 that name the Act), 4 let users withdraw inside the product, 6 told users they can complain to the Data Protection Board. A first, deeper read of 13 notices found no edtech notice explaining how a parent is verified. Founders don't know which lines to change, and the same few gaps repeat across sites.

## Users (see docs/PERSONAS.md)
1. **Founder (Priya):** solo D2C or app founder, no lawyer. Needs a publishable notice, the settings to change and a customer email.
2. **PM (Arjun):** product manager at an edtech or consumer app, often with under-18 users. Needs tickets with acceptance criteria and a parent-check spec.
3. **Release owner:** the engineer who ships the app. Needs a check in CI that fails a pull request or release when the notice loses a legal duty (GitHub Action).
4. **Later idea, not yet tested with users:** a company secretary who handles compliance for startup clients could batch-check their public notices and send a one-page brief (`sahmati batch`).

## Job to be done
"Tell me in 2 minutes what my privacy notice and sign-up screen are missing under DPDP, show me the line, and give me the fix."

## Inputs
- URL (home page or privacy page). Sahmati finds the privacy link and the sign-up/login form.
- Or pasted notice text (+ optional pasted form HTML).
- Optional: "Is your app used by under-18s?" (yes / no / not sure) to switch on N11-N12 and rules/packs/edtech_children.yaml.
- Optional: `--sector d2c` to switch on rules/packs/d2c_stack.yaml.
- Batch: `sahmati batch clients.csv` (columns: client, url, under_18, sector).

## Outputs
- Two scores, never mixed: **Legal duties** (tier: duty, from 13 May 2027) and **Good practice** (tier: practice). Counts by severity.
- Scope line on every report: "Sahmati checks what your notice and sign-up screen disclose. It can't tell whether your business complies."
- Gap list: rule title, tier, why (cite), quote or "not found", a ready-to-paste fix clause (templates/fix_clauses.yaml), effort (text / settings / process), deadline, and a one-line note on how GDPR/CCPA/PDPA/LGPD differ (intl_note) so founders copying a foreign template see why it fails here.
- Process reminders on every report: P01 tell existing users (s5(2)); P02 processor contracts (s8(1)-(2)).
- Fix list sorted by effort, so text fixes come first.
- Report modes, all built from the same verdicts plus templates/actions.yaml:
  - `--for founder`: plain to-do list sorted by effort, each step with the ready-to-paste text it needs (templates/founder_toolkit A-J).
  - `--for pm`: Jira/Linear CSV, one ticket per gap with a Given/When/Then acceptance criterion and the citation.
  - `--for adviser`: one-page client report (templates/founder_toolkit/J_client_report.md), plus a batch summary CSV ranked by duty gaps.
- Export: Markdown, JSON, CSV, PDF. Shareable result URL (stretch).
- Footer: "Not legal advice. Checks visible text only."

## Paid tier (after the hackathon)
Hosted re-checks when a notice or sign-up page changes, and a batch view for advisers such as company secretaries, if user interviews show demand. Free tier stays: single check, CLI, GitHub Action.

## Non-goals (v1)
Legal opinions, DPIAs, data mapping, SDF obligations, cross-border rules. Sahmati does not rewrite a notice; it points to the model notice in templates/founder_toolkit and the fix line for each gap. Runtime tracker checks (E04, D03) look only at requests on page load, and report "unclear" rather than "gap" outside a child or checkout screen.

## Quality bar
- Compare with Irys Reviews as a second labeller (114/130 on eval/seeds). Target ≥ 92% on the same set, and report agreement with Irys on real notices (eval/real, benchmark/README.md). Irys stays the deep-review step for contracts and practice.
- Zero invented citations (test: every `cite` in output exists in the rule pack).
- p50 < 3 s with the keyword reader (v1.1). Planned AI reader: < 20 s for a URL check.
- Works with no API key (keyword reader).

## Success metrics (hackathon + after)
Demo: 3 inputs end to end in < 3 min. After: sites checked, gaps fixed (re-check shows pass), GitHub stars, agencies using it on client sites before 13 May 2027.

## Risks
Wrong legal reading -> rules cite text, verdicts are "gap on visible text", disclaimer everywhere, rule pack versioned and open to PRs. JS-heavy sign-up forms -> Playwright fallback, else "form not readable". Timeline change (a 12-month cut was floated in Jan 2026, not notified) -> dates live in the YAML.
