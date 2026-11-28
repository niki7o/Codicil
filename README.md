# Codicil

**See which other laws a bill changes.** A tool for Bulgarian citizens, made for LiberHack Edition 2 (Burgas, 27–29 Nov 2026).
The user interface is in Bulgarian; code and documentation are in English.

A bill's title names one law, but its last paragraphs (the transitional and final provisions) often amend other laws. MPs can also add such paragraphs between the first and the second vote. Codicil finds these paragraphs and shows, for each one:

- which law it changes and the quoted text of the paragraph;
- how far the bill has gone: committee report, second vote in the plenary, promulgation in the State Gazette;
- who signed the proposal, when a change was added between the two votes;
- links to the original documents on parliament.bg, so every line can be checked.

The software flags; a person decides. Every card reads "Автоматичен сигнал за преглед от човек. Не е оценка на законосъобразността." Codicil does not judge legality, intent or harm. When an addition is related to the topic of the bill, the card says so.

## How to use it
1. Type the law you follow, for example „Кодекс на труда“ (part of the name is enough).
2. Read where it is changed and how far each change has gone (✓ yes, empty circle not yet, ? not checked).
3. Open the original documents (links marked ↗ open in a new tab).
4. In the examples, copy the facts and sources to send an opinion to the committee.

The same steps are on the home page and on the page „Как да четем резултата“ (`/guide`).

## Architecture
```
parliament.bg (public JSON, offline ingestion)  ->  pipeline/ (Python stdlib)  ->  data/out/*.json, data/curated/
                                                                                          |
                                         backend/codicil_api (FastAPI, read-only, GET/HEAD)  <-  pipeline/records.py
                                                                                          |
                                                     frontend/ (React + Vite)  ->  /api/...
                                                               \-> falls back to frontend/public/data/snapshot.json
```
- **Ingestion** (`pipeline/`): standard-library Python, public GET requests only, about 1 request per second, identifiable User-Agent, cache in `data/raw/` (not committed). It never runs during the demo.
- **API** (`backend/codicil_api/main.py`): FastAPI, data held in memory from the committed JSON, no database and no write endpoints. Endpoints: `/api/health`, `/api/stats`, `/api/laws`, `/api/signals?law=&type=all|bill_text|added&limit=&offset=`, `/api/examples`, `/api/bills/{sign}`, `/api/export.csv`, `/api/export/snapshot`. Security: validated inputs, per-client rate limit, allowed host names, CSP and other security headers, no CORS, no API docs pages. Details: `backend/README.md`.
- **Front end** (`frontend/`): React 19 with a small History API router, no third-party scripts, no cookies. Pages: home (search and how-to guide), search results, three checked examples, guide (how to read a result, glossary, limits). Built for WCAG 2.1 AA: 44 px targets, focus moved to the page heading on navigation, screen-reader text for removed and added text and for links that open a new tab.
- **Offline mode**: if the API cannot be reached, the front end answers from `frontend/public/data/snapshot.json` and says that it shows saved data. `scripts/offline.py` serves the built app this way with the standard library only.

## Run it
Back end and front end (Python 3.9+, Node 20+):
```
cd backend && python3 -m venv .venv && .venv/bin/pip install fastapi uvicorn
cd ../frontend && npm ci && npm run build
cd ../backend && .venv/bin/python -m uvicorn codicil_api.main:app --port 5080     # http://localhost:5080
```
Front-end development server with hot reload (calls the API on port 5080): `cd frontend && npm run dev`.

Without the back end, from the saved data:
```
python3 scripts/export_snapshot.py      # writes frontend/public/data/snapshot.json
cd frontend && npm run build && cd ..
python3 scripts/offline.py              # http://127.0.0.1:8080
```

Tests (API must be running on port 5081):
```
cd backend && CODICIL_RATE_LIMIT=60 .venv/bin/python -m uvicorn codicil_api.main:app --port 5081
CODICIL_URL=http://127.0.0.1:5081 CODICIL_RATE_LIMIT=60 python3 -m unittest -v test_api      # in another terminal
```

Environment variables (all optional): `CODICIL_DATA_ROOT`, `CODICIL_WEB_DIST`, `CODICIL_RATE_LIMIT` (requests per minute per client, default 120), `CODICIL_ALLOWED_HOSTS` (default `localhost,127.0.0.1`).

## Data pipeline
```
python3 pipeline/fetch_all.py 166934 167669 && python3 pipeline/extract.py   # first and last bill id (52nd Assembly on 28 Nov 2026); download, extract docx/rtf
python3 pipeline/detect.py && python3 pipeline/reports.py      # paragraphs amending other laws; proposals in reports
python3 pipeline/auto.py                                       # plenary vote lines from stenograms
python3 pipeline/diffreport.py --all                           # committee report -> units + diffs
python3 pipeline/eval_diff.py                                  # held-out evaluation (2026 dev / 2025 test)
python3 scripts/export_snapshot.py                             # saved copy for the offline mode
```
`pipeline/build_site.py` and `web/template.html` build an older single static page; the React app replaces it.

## Coverage and limits (snapshot of 28 Nov 2026)
- `data/out/bills.json` holds only bills with sign type `602` (`pipeline/detect.py` filters on it): 99 of the 288 bills of the 52nd National Assembly. The 179 `654` and 10 consolidated `653` bills are not covered yet. Counts in the app apply to the covered bills only, and the app says so.
- The bill texts come from docx/rtf files. The 186 bill PDFs and the sampled proposal PDFs are scans without a text layer; OCR is not built yet.
- A bill that only refers to another law ("по реда на Закона за …") is not counted; only paragraphs that amend one.
- "Adopted in the plenary" is shown only when checked in the stenogram, and it is not the same as "in force".
- Not built yet: per-law RSS, AI summaries of rewritten paragraphs, OCR, the 30-paragraph manual check of the parser. A test with a real screen reader has not been done.

## What is evidenced, and what is not
- Verified in primary documents (committee reports, stenograms, State Gazette, Rules of Procedure): `docs/EVIDENCE.md` (sections A–V) and `docs/FACTS.md`. The three examples in the app were checked word for word against the report text (EVIDENCE V).
- **Not evidenced:** harm to people, that the practice is growing, that it is improper. Many additions are related to the topic of their bill. No real user has been asked yet.
- Parser quality (rules written on 2026 reports, tested on 2025 reports): structurally consistent rewritten paragraphs 89% / 75%. One rule fix followed the first 2025 run, so the 2025 figure is not fully independent. Details: `docs/CONCEPT.md` section 6.

## Data and AI use
Source: public JSON of the National Assembly (`parliament.bg/api/v1`). No personal data except MPs' names as proposers. No user accounts. AI is planned only at ingestion and never for facts: a plain-language summary of a rewritten paragraph (checked by a program against the source text and labelled) and OCR of scanned PDFs (labelled, checked against the report text). No AI or parliament.bg calls during the demo. Keys are kept in an untracked `.env`.

## Documentation map
| File | What it holds |
|---|---|
| `CLAUDE.md` | Rules, stack, data sources and status for contributors and coding agents |
| `backend/README.md` | API endpoints, security settings, tests |
| `docs/CONCEPT.md` | Concept, users, signal types, method, measured quality, open questions |
| `docs/EVIDENCE.md` | Every verified fact with its source (A–V) |
| `docs/FACTS.md` | Verified facts for the gambling case and the Rules of Procedure |
| `docs/EXAMPLES.md` | Hand-checked examples with sources |
| `docs/CHECKLIST.md` | Manual verification checklist |
| `docs/PLAN.md` | Work plan until the deadline and the demo script |
| `docs/HANDOFF.md` | Earlier handoff, kept for the measured findings |
| `.claude/` | Project skills and hooks (block direct parliament.bg downloads and committing keys; warn on forbidden UI words) |

## License
Code and original documentation: see [LICENSE](LICENSE). Public documents of the National Assembly and the State Gazette keep their own status: see [NOTICE.md](NOTICE.md).
