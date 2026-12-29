
# Contributing to Sahmati

Thank you for helping Indian apps get ready for the DPDP Act. Sahmati is not legal advice, and neither is any contribution to it.

## Ground rules
- **No AI verdicts.** A reader may only return quotes from the input; `sahmati/verdict.py` decides pass, gap or unclear in plain code, and `check.py` rejects any quote that is not in the input.
- **Every rule cites the Act or the Rules.** Never invent a section number. If unsure, mark the rule `kind: signal`.
- **No real company text in the repo.** Test notices are synthetic.
- **Questions to a reader are positive and quote-first** ("Quote the line that ..."), never negated yes/no.

## Add a rule (data only)
1. Add it to `rules/dpdp_rules_v1.yaml` (or a sector pack in `rules/packs/`) with `id`, `title`, `kind`, `cite`, `tier`, `reader_question`, `pass_when`, `fix`.
2. Add its phrases to `rules/keyword_patterns.yaml`.
3. Add a synthetic notice line to a seed in `eval/seeds/` that should pass it, and one that should not, then run `make eval`.

## Add a reader
Answer the 130 questions in `benchmark/` and send the CSV: see the README section "Add your reader to the benchmark".

## Before a pull request
```bash
pip install -e ".[dev]" mypy
make lint && python -m mypy sahmati --ignore-missing-imports && make test && make eval
```
CI runs the same checks on Python 3.11, 3.12 and 3.13, and installs the wheel in a clean folder to make sure the rule pack ships with it.
