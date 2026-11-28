---
name: docs-sync
description: Use after any change to the pipeline, measured numbers, scope or a decision, to keep README.md, CLAUDE.md, docs/CONCEPT.md, docs/PLAN.md and docs/EVIDENCE.md consistent with each other and with the code.
---

# Keep the docs consistent

Source of truth by topic:
| Topic | Lives in | Mirrored in |
|---|---|---|
| Verified facts, quotes, links | `docs/EVIDENCE.md` | README (summary), CLAUDE.md (demo examples) |
| Concept, users, signal types, stack decision, open questions | `docs/CONCEPT.md` | README, CLAUDE.md |
| Measured quality (placed %, structural %, manual sample) | `data/out/eval.json` → `docs/CONCEPT.md` §6 | README "What is evidenced", CLAUDE.md "Report parser" |
| Work plan, demo script, risks | `docs/PLAN.md` | — |
| Rules and commands for contributors | `CLAUDE.md` | README "Run what exists" |

Checklist after a change:
1. Re-run `python3 pipeline/eval_diff.py` if the parser changed; copy the numbers exactly (and whether 2025 is still independent).
2. Update **Status** in README and CLAUDE.md: move items between "Built" and "Not built" only when they exist and were run. Do not claim the page works unless it was opened in a browser.
3. Update CONCEPT.md (decisions, open questions answered, new limits). Date any new decision.
4. Update PLAN.md tasks (done / cut) and the demo script.
5. Add new verified facts to EVIDENCE.md with a new lettered section; fix earlier wrong statements explicitly.
6. Language: docs, code, commits in English; UI strings in Bulgarian.
7. Grep for stale phrases: ".NET", "Angular", "PostgreSQL", "ДВ 60/2024", "hidden laws", "рейтинг". They should only appear where the docs say they were dropped.
