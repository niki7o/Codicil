# Stowaway — flag changes between first and second reading

LiberHack Edition 2 (Burgas, 27–29 Nov 2026). The user interface is in Bulgarian; code and documentation are in English.

Between the first and the second plenary vote, MPs may propose changes and the committee writes the second-reading report. That report repeats the bill text paragraph by paragraph and records the committee's decision, but it does not show **what exactly differs from the submitted text**, and a paragraph that amends *another* law is easy to miss.

Stowaway compares the bill as submitted with the text the committee proposes, **flags** what a person should look at, and shows the quote, the change and the source:
- another law is amended or added (e.g. a new paragraph in the Social Security Code inside a Credit Institutions bill);
- numbers, amounts or deadlines change (e.g. +51,1 хил. евро in four rows of the 2026 budget);
- a paragraph is rewritten (word-level diff, plus a labelled AI summary in plain language).

It has two purposes: **prevention** (an early flag for people who follow a law: NGOs and trade organisations, journalists, administration experts) and **public information** (anyone can see what changed, with sources). The software flags; a person decides. It does not judge legality or intent; every flag reads "сигнал за проверка".

## What is evidenced, and what is not
- Verified in primary documents (committee reports, stenograms, State Gazette, Rules of Procedure): `docs/EVIDENCE.md` (sections A–V), `docs/FACTS.md`. Hand-checked examples with sources: `docs/EXAMPLES.md`. Three examples were checked verbatim against the report text (EVIDENCE V).
- **Not evidenced:** harm to people, that the practice is growing, that it is improper. Many additions are thematically linked to their bill, and the product says so. No real user has been asked yet.
- Measured parser quality (rules written on 2026 reports, tested on 2025 reports): structurally consistent rewritten paragraphs 89% / 75%. One rule fix followed the first 2025 run, so the 2025 figure is not fully independent. No manual random sample yet. The "decision lines placed" percentage was removed: its numerator (parsed units + proposals) is not a subset of its denominator (decision lines), so `data/out/eval.json` gives 5945 / 5878 = 101.1% for 2026. It is not an accuracy figure for either year. Details: `docs/CONCEPT.md` section 6.

## Status (28 Nov 2026)
Built: data fetchers (public GET, ~1 req/s, cached), bill-text extraction (docx/rtf), detector for paragraphs amending other laws, committee-report parser and diff, held-out evaluation, plenary-vote lookup, static page generator.
Not built yet: read-only API server, SQLite load, per-law RSS, signal classification, AI summary (DeepSeek), OCR for scanned PDFs (Gemini), manual accuracy checks. See `docs/PLAN.md`.

## Coverage limit
`data/out/bills.json` holds only bills whose sign type is `602` (`pipeline/detect.py` filters on it): 99 of the 288 bills of the 52nd Assembly. The 179 `654` and 10 consolidated `653` bills are not in it. Counts and the 30-record sample based on that file apply to those bills only.

## Run what exists
```
python3 pipeline/fetch_all.py 166934 167669 && python3 pipeline/extract.py   # first and last bill id (52nd Assembly on 28 Nov 2026; raise the last id for newer bills); download, extract docx/rtf
python3 pipeline/detect.py && python3 pipeline/reports.py      # paragraphs amending other laws; proposals in reports
python3 pipeline/auto.py                                       # plenary vote lines from stenograms
python3 pipeline/diffreport.py --all                           # report → units + diffs
python3 pipeline/eval_diff.py                                  # held-out evaluation
python3 pipeline/build_site.py                                 # writes web/index.html (static, offline)
```
Python 3 standard library only. Raw downloads go to `data/raw/` (not committed).

## Documentation map
| File | What it holds |
|---|---|
| `CLAUDE.md` | Rules, stack, data sources and status for contributors and coding agents |
| `docs/CONCEPT.md` | The concept, users, signal types, method, measured quality, stack decision, open questions |
| `docs/EVIDENCE.md` | Every verified fact with its source (A–V) |
| `docs/FACTS.md` | Verified facts for the gambling case and the Rules of Procedure |
| `docs/CHECKLIST.md` | Manual verification checklist |
| `docs/PLAN.md` | Work plan until the deadline and the demo script |
| `docs/HANDOFF.md` | Earlier handoff; superseded by CONCEPT.md, kept for the measured findings |
| `.claude/skills/`, `.claude/settings.json`, `.claude/hooks/` | Project skills (verify a fact, add a case, wording, parser discipline, evaluation, AI gate, Rules of Procedure, pre-submit, docs sync) and hooks (block direct parliament.bg downloads and committing keys; warn on forbidden UI words). Described in `CLAUDE.md` |

## Data and AI use
Source: public JSON of the National Assembly (`parliament.bg/api/v1`), public GET requests only, identifiable User-Agent, cache. No personal data except MPs' names as proposers. AI is used only at ingestion, never for facts: a summary of rewritten paragraphs (checked by a program against the source text, labelled) and OCR of scanned PDFs (labelled, checked against the report text). No AI or parliament.bg calls at demo time. Keys are kept in an untracked `.env`.

License: MIT.
