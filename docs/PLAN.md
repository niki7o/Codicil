# Plan until the deadline (Sat 28 Nov evening → Sun 29 Nov 13:00)
Replaces the earlier .NET/Angular plan. Decisions are in `docs/CONCEPT.md` (stack A: Python ingestion + read-only FastAPI server + SQLite + vanilla JS; DeepSeek for summaries; Gemini for OCR). Owners are left blank for the team to fill in.

## Priorities
| # | Task | Done when | Owner |
|---|---|---|---|
| 1 | **Look at the compare page in a browser** | **Done 28 Nov:** loads, four verified signal rows render, no console errors, 375px has no sideways scroll. Still to check: print, Windows fonts, keyboard-only | |
| 2 | Signal card screen: quote, diff, proposer, committee decision, status, links, SHA-256, rule note, standing disclaimer | the three verified examples render as cards in the wording of CLAUDE.md | |
| 3 | Number/date layer at word level, fix the thousand-separator split ("10 346,7") | budget example shows 10 346,7 → 10 397,8 | |
| 4 | Classify units: other law added / numbers changed / rewritten / editorial (collapsed) / thematically linked note | counts per type over the 2026 reports; rules written down | |
| 5 | Manual check: 30 random paragraphs from 2025 compared by eye with the report; record the result in CONCEPT 6 | "X of 30 correct" in the docs | |
| 6 | Read-only API (FastAPI, GET only) over SQLite, per-law RSS, rate limit, security headers, snapshot fallback | endpoints in CLAUDE.md respond; `pip-audit` clean | |
| 7 | AI summary (DeepSeek) with the programmatic gate; 20 summaries checked by hand | gate rejects unknown numbers/laws; result recorded in CONCEPT 7a | |
| 8 | OCR (Gemini) of scanned PDFs, at least the 6 bills with no text; 10-document check against report text | OCR text shown only with label and link; accuracy recorded in CONCEPT 5 | |
| 9 | Talk to one journalist / NGO / lawyer: "What would you do with this flag?" | answer written in CONCEPT 10 | |
| 10 | Docs final pass: README, CLAUDE.md, CONCEPT, EVIDENCE up to date; run the commands from a clean clone | clean clone builds | |

If time runs out, cut in this order: 8, 7, 6 (keep the static snapshot page), 4. Never cut 1, 2, 3, 5, 10.

## Milestones
| By | Done when |
|---|---|
| Sat 23:00 | Tasks 1–3 done; compare page viewed in a browser |
| Sun 06:00 | Tasks 4–5 done; numbers for the quality panel are final |
| Sun 10:00 | Tasks 6–8 done or cut; README, license, clean-clone run |
| Sun 11:30 | Demo rehearsed twice; backup screen recording |
| **Sun 13:00** | **Repo link submitted** |

## Demo (5 minutes, no live calls to parliament.bg or AI)
1. (30 s) The problem: the second-reading report repeats the text but does not show what changed. Show one report page.
2. (75 s) Credit Institutions: card for new § 102 (Social Security Code), quote, proposer, committee decision, the Rules of Procedure article for reference.
3. (60 s) Budget 2026: +51,1 хил. евро in four rows and one new row, found by the numbers layer, with source.
4. (45 s) Foreigners Act: Ombudsman and Health Insurance additions, **thematically linked**; we show that honestly. Fines rounded by under 1 euro are not a flag.
5. (45 s) Two purposes: early flag for people who follow a law, plain-language information for the public; what a person can do (Rules of Procedure art. 31(2), 73(8)).
6. (45 s) How accurate (held-out numbers and the 30-paragraph check) and what we do not claim: no harm, no illegality, no implicit effects.

## Risks
- Factual accuracy of the parser is not measured (75% structural consistency on the 2025 reports is a format check only): show "не успяхме да сравним" with a link instead of guessing.
- "Prevention" depends on a draft report being public early; when it becomes public is not measured: claim "earlier and checkable", not "days of warning".
- DeepSeek and Gemini quality on Bulgarian legal text is unmeasured: nothing AI-made is shown without the gate and the label.
- Venue network: demo from the committed snapshot; backup recording.
- No real user has been asked yet (task 9).
