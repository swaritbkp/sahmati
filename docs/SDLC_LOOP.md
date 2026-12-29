# SDLC loop (per milestone)

PLAN -> RATE (to 10/10) -> TEST FIRST -> BUILD -> EVAL -> REVIEW (to 10/10) -> COMMIT + HANDOFF

Rating rubric (each 0-2, total 10):
1. PRD fit — does it serve the founder's 2-minute job?
2. Rule accuracy — every verdict traceable to a quote and a cite?
3. Testability — tests written first, offline, deterministic?
4. Demo value — visible in the 3-minute video?
5. Simplicity — smallest thing that works; no new dependency without reason?

Gate: a plan or output below 10 gets a written "what keeps this below 10" list, a fix, and a re-score. Max 3 rounds; if still < 10, write the blocker in docs/HANDOFF.md and stop for the human.

Eval gate: `make eval` must not lower field agreement. Any rule under 80% agreement gets its reader phrases or question fixed before new features.
