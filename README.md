# Codicil — flag changes between first and second reading

LiberHack Edition 2 (Burgas, 27–29 Nov 2026). The user interface is in Bulgarian; code and documentation are in English.

Between the first and the second plenary vote, MPs may propose changes and the committee writes the second-reading report. That report repeats the bill text paragraph by paragraph and records the committee's decision, but it does not show **what exactly differs from the submitted text**, and a paragraph that amends *another* law is easy to miss.

Codicil compares the bill as submitted with the text the committee proposes, **flags** what a person should look at, and shows the quote, the change and the source:
- another law is amended or added (e.g. a new paragraph in the Social Security Code inside a Credit Institutions bill);
- numbers, amounts or deadlines change (e.g. +51,1 хил. евро in four rows of the 2026 budget);
- a paragraph is rewritten (word-level diff, plus a labelled AI summary in plain language).

It has two purposes: **prevention** (an early flag for people who follow a law: NGOs and trade organisations, journalists, administration experts) and **public information** (anyone can see what changed, with sources). The software flags; a person decides. It does not judge legality or intent; every flag reads "сигнал за проверка".

## What is evidenced, and what is not
- Verified in primary documents (committee reports, stenograms, State Gazette, Rules of Procedure): `docs/EVIDENCE.md` (sections A–V), `docs/FACTS.md`. Three examples were checked verbatim against the report text (EVIDENCE V).
- **Not evidenced:** harm to people, that the practice is growing, that it is improper. Many additions are thematically linked to their bill, and the product says so. No real user has been asked yet.
- Parser coverage and consistency, not accuracy (counts from `pipeline/eval_diff.py` → `data/out/eval.json`, rerun 29 Nov 2026; rules written on 2026 reports, tested on 2025 reports): second-reading reports with no units parsed 30 of 116 (2026) and 36 of 149 (2025); decision lines 5,878 against 5,945 placed in 2026 (placed also counts MP proposals, so it can pass 100%) and 6,036 against 5,522 in 2025 (91%); structurally consistent rewritten paragraphs 509 of 570 (89%) and 445 of 573 (78%). One rule fix followed the first 2025 run, so 2025 is not fully independent. No manual random sample yet. `docs/CONCEPT.md` section 6 still holds earlier figures.

## Status (29 Nov 2026)
Built: data fetchers (public GET, ~1 req/s, cached), bill-text extraction (docx/rtf), detector for paragraphs amending other laws, committee-report parser and diff, held-out evaluation, plenary-vote lookup, AI summary (OpenAI, `pipeline/summarize.py`) and OCR (Gemini, `pipeline/ocr.py`), a daily update job, a read-only API (`backend/`, GET only, data held in memory from committed JSON) and the React web app (`web/`, with a saved offline copy).
Not built yet: SQLite load (the API keeps JSON in memory), per-law RSS (the Laws page shows feed addresses, but `/api/feed/…` does not exist), signal classification into types, manual accuracy checks (30 paragraphs; 10-document OCR check). First-reading signals exist in the API (`/api/signals?type=bill_text`, e.g. budget § 34 amending the Gambling Act) but the web app shows only 10 curated signals. See `docs/PLAN.md`.

## Run what exists
```
python3 pipeline/fetch_all.py --since 2025-01 --reports      # bills + adopted laws since 2025 (+ second-reading reports)
python3 pipeline/extract.py                                    # extract docx/rtf
python3 pipeline/ocr.py --dry-run --assembly 52                # OCR plan for bills that exist only as scanned PDF (no API calls)
python3 pipeline/ocr.py --assembly 52 --max-usd 5             # OCR with Gemini -> data/ocr/, stops before ~$5 (needs .env, see below)
python3 pipeline/detect.py && python3 pipeline/reports.py      # paragraphs amending other laws; proposals in reports
python3 pipeline/auto.py                                       # plenary vote lines from stenograms
python3 pipeline/diffreport.py --all                           # report → units + diffs
python3 pipeline/eval_diff.py                                  # held-out evaluation
python3 pipeline/build_site.py                                 # writes web/index.html (static, offline)
```
Python 3 standard library only. Raw downloads go to `data/raw/` (not committed).

### Daily update (12:00)
`pipeline/daily.sh` runs the whole pipeline once and only adds what is new: `fetch_all.py --reports` (new bills and files; bills still in progress are refreshed once a day, finished ones never), `ocr.py` (new scanned bills, daily cap `OCR_DAILY_USD`, default $0.50; skipped without `.env`), then `extract`, `detect`, `reports`, `auto`, `diffreport`, `eval_diff`, `build_site`. A failing step is logged and the rest still run. It holds a lock and skips the day if a `fetch_all.py`/`ocr.py` run is already going. Log: `data/raw/logs/daily-YYYY-MM-DD.log` (30 days kept).
On macOS it is scheduled with launchd (`ops/com.codicil.daily.plist`, every day at 12:00; if the Mac is asleep, it runs on wake):
```
cp ops/com.codicil.daily.plist ~/Library/LaunchAgents/ && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.codicil.daily.plist
launchctl kickstart gui/$(id -u)/com.codicil.daily      # run now
launchctl bootout gui/$(id -u)/com.codicil.daily        # remove
DRY_RUN=1 pipeline/daily.sh                              # print the steps only
```
The plist contains absolute paths for one checkout; edit them for another machine. macOS may block background access to `~/Desktop`: if `data/raw/logs/launchd.log` shows "Operation not permitted", give `/bin/bash` Full Disk Access (System Settings → Privacy & Security) or move the repo out of Desktop.

### AI summary setup
`pipeline/summarize.py` writes 1–2 Bulgarian sentences per committee change that amends another law (by default: new paragraphs the committee creates and rewritten paragraphs that add such an amendment; `--scope all` adds every routine rewrite), through OpenAI's Responses API. Input: only that paragraph's bill text and committee text (for a new paragraph: only its text). Add to the untracked `.env`:
```
AI_API_KEY=<your OpenAI API key>
AI_MODEL=<a model id from developers.openai.com/api/docs/models, e.g. gpt-6-luna>
```
Every summary passes a gate before use (numbers, months, чл./ал./т./§ references and law names must occur in the source; forbidden words are rejected; `tests/test_summarize_gate.py`). Results are cached in `data/ai/summaries.jsonl`; only passed summaries reach the page, labelled "AI резюме — провери в оригинала". `--dry-run` shows the work and cost; `--max-usd` caps it (prices: `AI_PRICE_IN`, `AI_PRICE_OUT`, default gpt-6-luna $0.10/$0.50 per 1M). Scopes on 28 Nov: `signals` 63 paragraphs (~$0.01, changes to another law only); `focus` (default) 389 (~$0.08: signals + 52nd-Assembly rewrites whose content changed); `all` 824 (~$0.17). The daily run adds new ones with `AI_DAILY_USD` (default $0.30).

### OCR setup
`pipeline/ocr.py` reads two values from an untracked `.env` file in the repo root (never commit it):
```
OCR_API_KEY=<your Gemini API key from aistudio.google.com>
OCR_MODEL=<a model id from aistudio.google.com/docs/models, e.g. gemini-3.5-flash-lite>
```
Output goes to `data/ocr/{file}.txt` with a provenance record `data/ocr/{file}.json` (`source=ocr`, model, PDF SHA-256, tokens).
Cost control: `--max-usd N` stops before the estimated spend passes N (prices for gemini-3.5-flash-lite: $0.30 / $2.50 per 1M input/output tokens; override with `OCR_PRICE_IN`, `OCR_PRICE_OUT`); `OCR_MIN_GAP` sets seconds between calls (default 8, free-tier friendly). Measured: ~560 input + ~570 output tokens per page. On HTTP 429 that persists, the run stops cleanly; rerun later. Gemini sometimes refuses a transcription with `code: recitation` (its filter against reproducing published text); those PDFs are logged as `ERR` and left for the offline fallback. OCR text is shown only with "прочетено автоматично от сканиран документ — провери в оригинала" and a link to the PDF.

## Web app and API
- **API and web server** (`backend/main.py`, the one server): FastAPI, read-only (GET/HEAD), reads the JSON the pipeline writes to `data/out/`. `/api/signals` and `/api/laws` feed every page (all signal types), `/api/bills/{sign}/text` the full first- vs second-reading comparison with proposals, `/api/feed/{law}.xml` the RSS feeds, `/api/export.csv` all signals with source link and SHA-256; after `npm run build` it also serves the site. Endpoints and protections: `backend/README.md`.
- **Web app** (`web/`): React 19 + Vite. At startup it loads `/api/web`; if the API cannot be reached it uses the saved copy `web/public/data/web.json` and says so on the page. Details: `web/README.md`.
```
python3 scripts/build_web_data.py      # data/out/web.json (API) and web/public/data/web.json (saved copy). Needs the pipeline outputs (e.g. data/out/diff_all.json, not committed). In a fresh clone skip this step: both files are already committed
cd web && npm ci && npm run build && cd ..
cd backend && uv run fastapi run main.py --port 5080               # http://localhost:5080: the site and /api
```
Development with hot reload: `cd web && npm run dev` (http://localhost:5174, `/api` proxied to :5080). Without the back end: `python3 scripts/offline.py` serves `web/dist` from the saved copy.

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
