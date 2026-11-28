---
name: report-parser
description: Use when changing or running the committee-report parser (pipeline/diffreport.py) or adding a new decision/proposal format. Enforces the dev/test discipline (develop on 2026 reports, test on 2025) and the "mark as unparsed, never guess" rule.
---

# Working on pipeline/diffreport.py

What it does: splits a second-reading report (`data/raw/stan/{id}.json`, field `A_Cm_Stan_text`) into units (§ / чл.): bill text → decision line → committee text, plus MP proposals with their decisions. Then diff per unit, laws named, numbers.

Discipline (this is what makes the measured numbers honest):
1. **Develop only on 2026 reports** (52nd Assembly). **2025 reports (51st) are the test set.** Do not read 2025 failures to design a rule without saying so.
2. If you change a rule after looking at 2025 results, **record it**: what you changed, and that the 2025 figure is no longer independent (as already noted in CONCEPT.md section 6 and CLAUDE.md).
3. **Never guess.** Anything not placed goes into `unparsed` and is counted; the UI shows a link instead of a diff. Draft reports with placeholders ("подкрепя / не подкрепя") are `pending`, not errors.
4. Keep legal strings in Bulgarian in code; code and comments in English.
5. Known issues: numbers with thousand separators are split in the word-level diff ("10 346,7" → "346,7"); renumbered units ("§ 5, който става § 3"); formats "Предложение от …" and "нар.пр."; reports with no decision lines at all (drafts).

Run:
```
python3 pipeline/diffreport.py 22815 24451 23158   # the three dev cases → data/out/diff_dev.json
python3 pipeline/diffreport.py --all               # every cached report → data/out/diff_all.json (large, gitignored)
python3 pipeline/eval_diff.py                      # measured numbers → data/out/eval.json
```
After any change re-run the three dev cases and check by eye: Credit Institutions new § 102 (Social Security Code), Foreigners § 37/§ 38, Budget new § 44–45 and the +51,1 rows. Then run `evaluate-parser` and update the numbers in README, CLAUDE.md and CONCEPT.md (`docs-sync`).
