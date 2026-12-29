
# Architecture

```
sahmati/
  rules.py      load + validate YAML (pydantic), version
  fetch.py      httpx GET, robots-aware, 10 s timeout, size cap 2 MB; find privacy link (anchor text/href: privacy, data-protection, policy)
  forms.py      selectolax: forms with password/phone/email/otp inputs; checkboxes (checked attr, label text), links near submit
  split.py      notice -> passages (headings, 800-char chunks, keep offsets)
  readers/
    keyword.py  regex/phrase lists per rule -> quotes (offline, deterministic)
    llm.py      PLANNED (M3, not built in v1.1): provider adapter (gemini|claude) -> JSON {rule_id: [quotes]} ; schema-validated; temperature 0; cache by sha256(text+rule_version)
  verdict.py    quotes + rule -> pass|gap|unclear|not_applicable (pure functions, 100% tested)
  score.py      readiness score, severity counts, fix ordering
  report.py     markdown / json / pdf (reportlab)
  cli.py        argparse: check, batch, blackboard, kit, rules-table
  swarm.py      findings -> Irys Stateful Swarms task folder; DPDP benchmark tasks (llm_judge criteria) from eval/seeds labels
  blackboard.py findings -> Irys Blackboard MCP board (MCP stdio client, no new dependency); --json for offline
  web/app.py    FastAPI: GET / (form), POST /check, GET /r/{id}
  mcp_server.py (M5) tool check_dpdp
eval/
  notices/*.md  30 synthetic notices (no real brands)
  labels.csv    notice_id, rule_id, label (pass|gap|unclear|na)
  run_eval.py   per-rule agreement, confusion matrix -> eval/REPORT.md
```

Data flow: input -> fetch/split -> reader(s) -> verdict -> score -> report.
Planned AI reader (not built in v1.1; today only readers/keyword.py ships): the LLM would see one passage set and a list of reader_questions; it must answer with exact substrings of the input. The substring guard already runs for every reader: `check.py` rejects any quote that is not in the input.

Config (planned with the AI reader; v1.1 needs none of it): `SAHMATI_LLM` (none|gemini|claude), `GEMINI_API_KEY` / `ANTHROPIC_API_KEY`, `SAHMATI_PLAYWRIGHT=0|1`.
Deploy: Dockerfile, Cloud Run asia-south1, min instances 0. No user data stored by default; result pages keep only the report JSON for 7 days (say so in the UI).

Blackboard hand-off (v1.3): `build_plan` turns a Result into plain data (task with the disclaimer, the notice as a document, one entry per counted finding with the verbatim quote as `source.evidence`, one signal per gap pointing at its entry). `seed` writes it through the server's own tools (bb_create, bb_add_document, bb_add_entries, bb_add_signal, bb_export), so the board is exactly what the server would build for an agent. Duty gaps become high-priority signals, so `bb_convergence` blocks a final answer until they are resolved.
