# API and web server

`backend/main.py` is the one server: a read-only FastAPI app (GET and HEAD only). It reads the JSON the pipeline writes
to `data/` (reloaded when the daily job rewrites a file): no database, no outbound calls, no AI calls. After
`npm run build` it also serves the React app from `web/dist`, so the whole site runs on one address.
(The former `backend/codicil_api` was merged into it on 29 Nov 2026; its exports, stats, curated examples and
website serving live here now, and its tests are in `test_main.py`.)

## Run
```
python3 pipeline/ai_changes.py && python3 pipeline/signals.py   # data/out/*.json (also part of pipeline/daily.sh)
python3 scripts/build_web_data.py                               # data/out/web.json (served at /api/web)
cd web && npm ci && npm run build && cd ..
cd backend && uv run fastapi run main.py --port 5080            # http://localhost:5080: the site and /api
```
Development with hot reload: `cd backend && uv run fastapi dev main.py --port 5080`, then `cd web && npm run dev`
(http://localhost:5174, `/api` proxied to :5080; start the API first). Without the server: `python3 scripts/offline.py`
serves `web/dist` with the saved copies in `web/public/data/`.

## Endpoints
| Endpoint | What |
|---|---|
| `/api/signals?type=&law=&bill=` | every signal: `law`, `passenger`, `numbers`, `rewrite` (comma list allowed) |
| `/api/laws` | every law with signals, counts per type |
| `/api/ai-changes?bill=&law=` | high-level changes confirmed by the AI |
| `/api/bills`, `/api/bills/{sign}` | bills with high-level changes; one bill with its changes |
| `/api/bills/{sign}/text` | the whole report: first- vs second-reading text, proposals and decisions |
| `/api/web`, `/api/web/bills/{sign}` | the data of the home page and the hand-checked bill |
| `/api/stats`, `/api/examples` | counts; the hand-checked demo cases |
| `/api/export.csv`, `/api/export/snapshot` | every signal with source link and SHA-256, as a spreadsheet or JSON |
| `/api/feed/{law}.xml` | RSS per law (the address is shown on the Laws page) |
| `/`, `/signali`, `/zakonoproekt/{sign}`, … | the built website |

## Protections
GET/HEAD only; validated inputs (bill numbers with `fullmatch`, signal types from a fixed list, feed names
`[a-z0-9-]`); per-client rate limit (`RATE_LIMIT_PER_MIN`, default 120; a full report text counts as 5); allowed host
names (`ALLOWED_HOSTS`); CORS only for the dev origin (`ALLOWED_ORIGINS`); CSP (`default-src 'none'` for the API,
`'self'` for the pages), nosniff, no-referrer, frame denial; only successful answers are cacheable; gzip; no
interactive API docs; spreadsheet formulas neutralised in the CSV. Public deployment behind a proxy: see the
docstring of `main.py`.

## Tests
```
cd backend && python3 -m pytest -q test_main.py
```
