# Who Sahmati is for (and what "done" looks like for each)

Scores are usefulness out of 10 for each user's real Monday, given by Gemini (Neon, high thinking, 23 Dec 2026) before this version and re-checked after it. Each change below closes a gap that a user named.

## Priya: solo D2C skincare founder, 20 staff, Shopify store, no lawyer
**Walks away with:** a notice she can publish today, the store settings to change, and an email for existing customers.
**Before (Gemini 6/10):** gap score and fix lines, but no full notice, no Indian-language copy, no check of store apps and pixels.
**Added:**
- `templates/founder_toolkit/A-G`: a full model notice, sign-up copy, a privacy settings screen, the s5(2) customer email, breach notices and a rights-request reply, all drafted with Irys with citations.
- `B_signup_microcopy.md` also has a Hindi version, drafted in Irys with notes where wording could shift the legal meaning.
- `rules/packs/d2c_stack.yaml`: marketing over WhatsApp/SMS/email as its own unticked box, ad pixels before choice, vendor list, card details.
- `I_processor_checklist.md`: DPDP terms for each vendor contract, statutory vs good practice.
- Report mode `--for founder`: a to-do list sorted by effort, each line from `templates/actions.yaml`.

## Arjun: PM at a 200-person edtech app with under-18 learners
**Walks away with:** tickets his team can build this sprint and a spec for the parent check.
**Before (Gemini 5/10):** benchmarks and quotes, but policy text does not fix code: no parent-consent spec, no tracker check.
**Added:**
- `rules/packs/edtech_children.yaml`: age screen, parent verification, no tracking or targeted ads, parent withdrawal, and a runtime check that no tracker loads before a choice.
- `H_parent_flow.md`: a 5-step Rule 10 flow and the list of trackers to switch off.
- Report mode `--for pm`: a Jira or Linear CSV with one Given/When/Then acceptance criterion per gap (`templates/actions.yaml`).

## Later idea: a company secretary serving startup clients (not yet tested)
We assume a company secretary who handles compliance for startup and SME clients could run `sahmati batch clients.csv` on clients' public notices and send each a one-page brief. We have not tested this with a practising CS, so it is not a target user for v1.2. The code (`batch`, `brief.py`, `J_client_report.md`) stays in the repo.

## What stays out (honest scope)
Sahmati reads what a notice and sign-up screen show. It cannot prove what a business does with data, write a legal opinion or replace a lawyer for a Significant Data Fiduciary.
