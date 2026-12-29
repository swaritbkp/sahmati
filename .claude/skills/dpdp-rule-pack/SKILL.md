---
name: dpdp-rule-pack
description: How to add or change a Sahmati rule safely.
---
1. Add the rule to rules/dpdp_rules_v1.yaml with id, title, kind, cite, applies_from, severity, reader_question, pass_when/gap_when, fix, effort.
2. Bump `version` (minor for new rule, patch for wording).
3. Add keyword phrases in sahmati/readers/keyword.py for the rule id.
4. Label it in eval/labels.csv for all 30 notices.
5. Run law-checker agent, then `make eval`. Agreement for the new rule ≥ 80% before merge.
