---
name: add-case
description: Use to add a new verified example (a flagged change between first and second reading) to EVIDENCE.md and to the demo set. Walks from finding the unit in a committee report to a signal card with quote, diff, proposer, decision and links.
---

# Add a verified case

A case is one flagged change with everything needed to show it as a signal card (see `docs/CONCEPT.md` section 4).

1. **Locate it.** Run the parser (`python3 pipeline/diffreport.py <stan_id>`) and open `data/out/diff_dev.json` / `diff_all.json`, or search the report text under `data/raw/stan/{id}.json` for the paragraph. Prefer cases where the committee adds another law, changes numbers/deadlines, or rewrites a paragraph.
2. **Verify verbatim** with the `verify-fact` skill. Capture: bill number and title; report id, date and URL (`https://www.parliament.bg/api/v1/com-stan/bg/{id}`); paragraph label; the proposal block (`Предложение на/от н.п. …`, register number if any, route such as "по реда на чл. 79, ал. 8, т. 2"); the committee decision line; the committee text; units and context for numbers.
3. **Check topic link.** Say whether the addition is thematically linked to the bill (e.g. Foreigners Act → Ombudsman Act via Regulation 2024/1356). Never imply it is off-topic without evidence.
4. **Check status.** Submitted / supported by the committee / voted in the plenary (stenogram line) / promulgated (State Gazette). Only the last two support "adopted".
5. **Write it up** in `docs/EVIDENCE.md` (next free letter, English, quotes in Bulgarian, links). Include what the case does not show.
6. **Card fields** to prepare for the UI: what changed (one sentence from structured data), quote, diff, proposers, decision, status, links, SHA-256 of the source, rule note (art. 79(3)), what a person can do (art. 31(2), 73(8)). Use the `ui-wording` skill on the text.
7. **Noise check**: reference swaps, "заглавие" → "наименование", rounding under 1 euro are not flags (see EVIDENCE V.3).
8. Add the case to `docs/CONCEPT.md` section 4 and to the demo list in `docs/PLAN.md` only if it is verified.
