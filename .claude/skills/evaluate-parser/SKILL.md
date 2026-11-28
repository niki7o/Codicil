---
name: evaluate-parser
description: Use to measure parser quality: the automatic held-out evaluation and the manual 30-paragraph random check. Produces the honest numbers that go into README, CLAUDE.md and CONCEPT.md.
---

# Measure parser quality

## A. Automatic (already built)
`python3 pipeline/diffreport.py --all && python3 pipeline/eval_diff.py` prints and writes `data/out/eval.json`:
decision lines placed, reports with no units, rewritten units and how many are "structurally consistent" (bill text starts with its own number, committee text starts with a unit number), for 2026 (dev) and 2025 (test). Report both, say which is held out, and whether any rule was changed after seeing 2025.

## B. Manual random sample (planned, not done yet)
1. Fix a seed (e.g. 7) and draw 30 units at random from the 2025 reports where the parser produced a diff.
2. For each, open the report text and compare by eye: is the bill text the right paragraph? is the committee text the right paragraph? is each shown change really in the source? are any real changes missing? Record per unit: correct / wrong bill text / wrong committee text / spurious change / missed change.
3. Report "X of 30 correct" with the failure types. Do not round up. A sample of 30 gives a wide interval; say so.
4. Save the sheet as `docs/EVAL_MANUAL.md` (unit id, report id, verdict, note) so anyone can check it.
5. Update the figures in `docs/CONCEPT.md` section 6, `README.md` and `CLAUDE.md` (`docs-sync` skill).

## C. Summary and OCR checks
AI summaries: 20 checked by hand against the source (see `ai-summary-gate`). OCR: 10 scanned documents that also appear in a published report, scored by exact match of numbers, law names and articles against the report text.
