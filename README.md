# Codicil — flag changes between first and second reading

LiberHack Edition 2 (Burgas, 27–29 November 2026). Theme: "Technology for people (but punk)".
**The user interface is in Bulgarian; code and documentation are in English.**

A bill's title names one law, but its paragraphs can amend others. Between the first and the second plenary vote, MPs propose changes and the lead committee writes a second-reading report. The report repeats the bill paragraph by paragraph with the committee's decision and text, but it does not mark **what differs from the submitted text**, and a paragraph that amends *another* law is easy to miss.

Codicil reads the public documents of the National Assembly, compares the two texts and **flags what a person should look at**, with the quote, the change and the source.

> Every flag is a "сигнал за проверка" (flag for review). Codicil **does not judge legality, intent or harm.** The software flags; a person decides.

## Quick start

Needs [uv](https://docs.astral.sh/uv/) (it fetches Python 3.13) and Node.js 20.19+ or 22.12+. The data is committed, so no keys and no downloads from parliament.bg are needed.

```
git clone https://github.com/niki7o/Codicil.git && cd Codicil
cd web && npm ci && npm run build && cd ..
cd backend && uv run fastapi run main.py --port 5080      # http://localhost:5080
```

One server serves both the site and `/api`. These commands were run on a fresh clone on 29 November 2026.

- **Development with hot reload:** `cd backend && uv run fastapi dev main.py --port 5080`, then in another terminal `cd web && npm run dev` (http://localhost:5174).
- **Without the back end:** after `npm run build`, run `python3 scripts/offline.py` (Python standard library only; http://127.0.0.1:8080 by default). The app then uses the saved copies in `web/public/data/`. RSS needs the API server.

## What you can do

| Page | What it shows |
|---|---|
| `/` Начало | The problem, with the example of § 102 (bill 52-602-01-13) |
| `/signali` Сигнали | All signals, with filters |
| `/ai-promeni` Важни промени | Changes to another law between the readings, with AI confirmation and summary |
| `/zakonoproekt` Законопроекти | Bills; each bill page shows its stages and, where a report was parsed, the first- and second-reading text side by side |
| `/zakoni` Закони | Laws with signals, each with an RSS feed |
| `/kak-raboti` Как работи | Method, AI use, measured quality, limits |

### The four signal types

| Type | Meaning |
|---|---|
| `law` | The committee's text amends **another** law between first and second reading |
| `passenger` | The bill **as submitted** amends another law and the paragraph creates new rules (a new article, item, fee, fine, sanction or licence). Routine swaps of words or references are left out |
| `numbers` | The committee rewrote a paragraph of the bill's own law and a number, amount or date differs; the AI check judged the change one of substance |
| `rewrite` | The same, without number changes |

(`passenger` is an internal code name, not a judgement.)

A signal can show the quoted text, who signed the proposal, the committee decision, the status and links to the source. Not every signal has all of these. **A proposal is not an adopted text, and "adopted in the plenary" is not "in force".** Rows of one block vote share one result.

**RSS:** every law has a feed at `/api/feed/{law}.xml` (up to 50 newest items). No account and no e-mail: a feed reader checks the address itself. It announces a new signal after the data is updated, not the moment a law changes. A feed on `localhost` can only be read from the same computer. Outlook for Mac and the new Outlook for Windows do not support RSS.

## The data in this repository

Counted from `data/out/` as committed on 29 November 2026. It is a snapshot, not live.

- **451 signals** in 121 bills, naming 128 laws: 175 `passenger`, 147 `numbers`, 87 `rewrite`, 42 `law`. A `numbers` change that is only rounding (differences under 1) is left out; if the paragraph also has another edit, it is listed as `rewrite`. This is a code rule over the report text and can miss cases.
- 311 signals are from the 52nd National Assembly, 140 from the 51st. All `numbers` and `rewrite` signals are from the 52nd.
- Status of the 451: 268 supported by the committee (adoption in the plenary not checked), 91 in a bill whose law was promulgated (the paragraph was **not** compared with the promulgated text), 84 in a submitted text, 6 adopted in the plenary according to the stenogram, 1 with the stenogram not yet published, 1 where the vote line was not found.
- 196 signals carry an AI summary. 22 come from text read by OCR from scanned PDFs.
- `data/out/bills.json` lists 721 bills of the 51st and 52nd Assemblies; text is available for 421 of them. **No signal for a law does not mean the law is not being changed.**

## Three examples, checked against the committee reports

Checked word for word against the report text; details in `docs/EVIDENCE.md`, section V.

1. **2026 State Budget (52-602-01-19)**, [report](https://www.parliament.bg/api/v1/com-stan/bg/23158): proposal 52-654-04-63 adds 51.1 thousand euro in table rows of чл. 16 and a new row „Научен институт „Западни покрайнини““. The committee supported it. The report is marked as a draft.
2. **Credit Institutions bill (52-602-01-13)**, [report](https://www.parliament.bg/api/v1/com-stan/bg/22815): the committee proposes a new § 102 amending the Social Security Code (чл. 123а, ал. 2, т. 5: „16 или 24“ → „16 или 28“), on a proposal by MP К. Проданов under art. 79(8)(2) of the Rules of Procedure. Stenogram 11149 (9 July 2026) records a **block vote**: 165 for, 8 against, 0 abstentions. The bill was promulgated (State Gazette 67/2026); whether § 102 matches the promulgated text was not checked.
3. **Foreigners Act bill (52-602-01-29)**, [report](https://www.parliament.bg/api/v1/com-stan/bg/24451): new § 37 (Health Insurance Act) and § 38 (Ombudsman Act). **Both are thematically linked to the bill.** This is the honest counter-example: an added law is a reason to read, not a sign that something is wrong. A paragraph of that report whose only change is the rounding of fines (differences under 1 euro) is not a signal; a paragraph with another edit as well is listed as `rewrite`, and its diff shows the rounded amounts too.

## What is evidenced, and what is not

- Facts are recorded with their sources in `docs/EVIDENCE.md` (sections A–X) and `docs/FACTS.md`. Section X lists the pitch claims checked on 29 November, with the limits of each.
- **Not evidenced:** harm to people, that the practice is growing, or that it is improper. Amending other laws in a bill's final provisions is a normal legislative technique, and many additions are thematically linked to their bill.
- **The warning time can be short.** In 7 bills checked, the time from report to plenary sitting was 1–16 days, median 2 (dates from the API; two of the votes are unconfirmed; not a random sample).
- **No real user has been asked yet.**

## How it works

```
parliament.bg public JSON ──> pipeline/ (offline) ──> data/out/*.json ──> backend/main.py (read-only) ──> web/ (React)
                              download, parse, compare,                                           └─> saved copy if no API
                              AI checks and OCR (optional)
```

1. **Download:** public GET requests only, about one per second, with an identifiable User-Agent and a cache. Bills are listed through the monthly archive.
2. **Compare:** `pipeline/diffreport.py` splits a second-reading report into bill text, committee decision, committee text and MP proposals, and marks what it cannot place as not parsed.
3. **Find other laws:** one shared rule (`pipeline/lawrefs.py`) counts only real amendments, not references such as "по реда на Закона за…". A law counts as added only if the bill amends it nowhere.
4. **Serve:** the server reads the committed JSON into memory. It makes **no calls to parliament.bg and no AI calls**.

### What AI does and does not do

AI runs only while data is prepared, never when the site is used.
- **AI check and summary (OpenAI):** judges whether a rewrite changes substance or whether a paragraph amends another law, and writes 1–2 Bulgarian sentences. It is accepted only with a certain answer and a word-for-word quote from the text. A program then rejects a summary with a number, article, month or law name that is not in the source, or with a forbidden word. A second detector reads whole bills. Summaries carry the label „AI резюме — провери в оригинала“.
- **OCR (Gemini):** reads scanned PDFs. OCR text is marked as read automatically from a scan, to be checked in the original.
- AI **does** affect which rewrites and additions are shown, so a real change it rejects can be missing. It never supplies numbers, names, dates or article numbers as facts, and it does not judge legality.
- Only the text of public documents is sent. Keys live in an untracked `.env`.

## Measured quality

These are coverage and consistency figures, **not accuracy**. The parser rules were written on 2026 reports; 2025 reports are the test set (`pipeline/eval_diff.py` → `data/out/eval.json`).

| | 2026 | 2025 |
|---|---|---|
| Second-reading reports (final reports only) | 63 | 60 |
| Reports with no unit parsed | 0 | 1 |
| Decision lines / units and proposals placed¹ | 4,342 / 4,346 | 3,027 / 3,021 |
| Rewritten paragraphs that are structurally consistent² | 513 of 570 (90%) | 378 of 493 (77%) |

¹ "Placed" also counts MP proposals, so it can exceed the number of decision lines. ² Both texts start with a paragraph number in the expected way; it is a check of form, not of correctness.

**The 2025 figures are no longer fully independent:** rules were fixed after looking at 2025 reports.

**One set of counts:** the table is `data/out/eval.json` (commit e44993f: final committee reports only; drafts with placeholder decisions are excluded). The page „Как работи“ shows the same figures (`data/out/web.json`, `eval` block updated 29 Nov). Neither is an accuracy figure.

**Manual checks of the parser (29 November, 30 rewritten paragraphs from 2025 reports, seed 7):** the first found the paragraph in all 30 and a wrong boundary in 7. After fixes, the sample was drawn again: 26 of 30 boundaries were right; 4 more cases were fixed, after which those 30 were right. The second figure is measured on the same sample used for the fix, so it does not predict accuracy on new reports.

**AI summaries:** the last check recorded in this repository (28 November, 20 summaries, the **first** prompt version) found 17 accurate, 2 misleading and 1 affected by a parser error (`docs/CONCEPT.md`, section 7a). The prompt has changed since. **No check of the summaries now on the site is published here.**

**Other-law detector:** 30 of 30 randomly drawn records were real amendments of another law (`docs/EVIDENCE.md`, section S; an earlier detector version, Council of Ministers bills of the 52nd Assembly only). The recorded method describes a reading by an AI assistant; the team reports that the records were also checked by hand, but who, when and with what result is not recorded. It does not measure what is missed.

## Known limits and open problems

- **Only explicit amendments are found.** A provision that affects another law without naming it needs legal analysis and is not covered.
- **RSS items do not show the status** (proposal or adopted) or the OCR note. Check the status on the linked page.
- The home page still says „10 сигнала в макета“, left from an earlier stage with 10 hand-picked signals; the site shows all signals. The help text on the Laws page names Outlook without the limit above.
- Many bill PDFs and the sampled proposal PDFs are scans without a text layer. **OCR accuracy has no published measurement**, and some documents were refused by the OCR service.
- Proposals made between the readings are not yet a source of signals before the committee report.
- There is no database (JSON in memory), no accounts and no e-mail alerts.
- Accessibility: layout and keyboard were checked in a browser (see `web/README.md`). **A screen-reader test, a print test and a Windows test are not published.**
- The daily update depends on one team computer being on; it is not a hosted service.

## Security and privacy

- Read-only: GET and HEAD only, no accounts, no write endpoints, no database, no cookies, no third-party scripts.
- Validated inputs, per-client rate limit, allowed host names, Content-Security-Policy and other headers, no interactive API docs, spreadsheet formulas neutralised in the CSV export. Details: `backend/README.md`.
- On 29 November, `pip-audit` (back end and pipeline requirements) and `npm audit` reported no known vulnerabilities. This is a point-in-time result, not a guarantee, and no deployed server was tested.
- Personal data: names of MPs and other proposers or signatories as they appear in the public documents.
- API keys are kept out of the repository; `.env` is ignored by git.
- For a public deployment, set `ALLOWED_HOSTS` and the proxy options described at the top of `backend/main.py`. Set up TLS in the proxy.

## Tests

```
cd backend && uv run --with pytest python -m pytest -q test_main.py && cd ..          # API and security: 18 passed
uv run --project backend --with pytest --with-requirements requirements.txt pytest -q tests   # pipeline: 86 passed
```

GitHub Actions (`.github/workflows/ci.yml`) runs both test suites, the web build and `npm audit` on every push and pull request, with no secrets and no calls to parliament.bg or AI services.

## Rebuilding the data (optional)

Not needed to run the site. It downloads from parliament.bg, takes a long time, and the steps with AI or OCR cost money. Raw downloads go to `data/raw/` (not committed), so a fresh clone must run the download first. The pipeline uses the Python standard library, plus the two pinned packages in `requirements.txt` for text comparison.

`pipeline/daily.sh` runs the whole pipeline and adds only what is new; `DRY_RUN=1 pipeline/daily.sh` prints the steps without running them. Read the script for the order. The main steps:

| Step | Script |
|---|---|
| Download bills and reports | `pipeline/fetch_all.py --since 2025-01 --reports` |
| OCR scanned bills (needs a key) | `pipeline/ocr.py --assembly 52 --max-usd 5` (`--dry-run` first) |
| Extract text, find other laws | `pipeline/extract.py`, `detect.py`, `reports.py`, `auto.py` |
| Compare and measure | `pipeline/diffreport.py --all`, `eval_diff.py` |
| AI checks and summaries (needs a key) | `pipeline/summarize.py`, `ai_scan.py` (both take `--max-usd`) |
| Build what the site reads | `pipeline/statuses.py`, `ai_changes.py`, `signals.py` (ends with `finalize.py`: one name per law, rounding, full quotes), and the scripts in `scripts/` |

Keys go in an untracked `.env`: `AI_API_KEY`, `AI_MODEL` (optional `AI_BASE_URL`), `OCR_API_KEY`, `OCR_MODEL`. Take model names from the providers' documentation. The daily job has spending caps (`AI_DAILY_USD`, `OCR_DAILY_USD`). On macOS it can be scheduled with `ops/com.codicil.daily.plist`; replace its paths with your own first.

## Repository map

| Path | Contents |
|---|---|
| `backend/` | The read-only API and web server, with its tests |
| `web/` | React 19 + Vite app; `web/public/data/` holds the saved copies |
| `pipeline/` | Offline ingestion, parsing, comparison and AI steps |
| `data/out/` | The data the server reads |
| `scripts/`, `ops/`, `tests/` | Build and offline scripts, daily schedule, pipeline tests |
| `docs/CONCEPT.md` | Concept, users, method, measured quality, open questions (an early draft in parts) |
| `docs/EVIDENCE.md`, `docs/FACTS.md` | Verified facts with sources |
| `docs/UI_PLAN.md`, `docs/PLAN.md`, `docs/CHECKLIST.md`, `docs/HANDOFF.md`, `docs/EXAMPLES.md` | Design, plan and working notes |
| `CLAUDE.md`, `.claude/` | Project rules, skills and hooks used with AI coding agents |

## Licence and sources

Code and original documentation: [MIT](LICENSE). Documents and data from parliament.bg and dv.parliament.bg are **not** relicensed; see [NOTICE.md](NOTICE.md).
