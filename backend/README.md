# Codicil API and front end

`backend/` is a read-only FastAPI app (GET and HEAD only). It reads the committed JSON in `data/` and keeps it in memory:
no database, no outbound calls. After `npm run build` it also serves the React app in `frontend/dist` next to `/api`.

## Run
```
python3 scripts/build_frontend_data.py   # writes frontend/src/data.json
cd frontend && npm ci && npm run build && cd ..
cd backend && python3 -m venv .venv && .venv/bin/pip install fastapi uvicorn && .venv/bin/python -m uvicorn codicil_api.main:app --port 5080
```
Development with hot reload: `cd frontend && npm run dev` (http://localhost:5174, `/api` proxied to :5080). Without the server: `python3 scripts/offline.py` (http://127.0.0.1:8080). The app reads `frontend/src/data.json`; it does not call `/api` yet.

## Endpoints
`/api/health`, `/api/stats`, `/api/laws`, `/api/signals?law=&type=all|bill_text|added&limit=&offset=`,
`/api/examples`, `/api/bills/{sign}`, `/api/export.csv`, `/api/export/snapshot`

## Protections
GET/HEAD only; validated inputs; 120 API requests per minute per client address (`CODICIL_RATE_LIMIT`; the counter is
per process, and behind a proxy all clients share the proxy's address); allowed host names (`CODICIL_ALLOWED_HOSTS`);
no CORS headers (same origin); CSP and other security headers; no interactive API docs; spreadsheet formulas are
neutralised in the CSV.

## Tests
```
CODICIL_RATE_LIMIT=60 python3 -m uvicorn codicil_api.main:app --port 5081
CODICIL_URL=http://127.0.0.1:5081 CODICIL_RATE_LIMIT=60 python3 -m unittest -v test_api
```

## Differences from CLAUDE.md (to be agreed by the team)
Data in memory instead of SQLite; no per-law RSS yet.
The three example cards live in `data/curated/examples.json`. The old static pages (`web/site/`) were removed: one interface, two data sources.
