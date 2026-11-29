"""Read-only API. GET only, no database writes, no outbound calls (no parliament.bg, no AI at request time).

GET /api/ai-changes   high-level changes confirmed by the AI: the committee's text changes ANOTHER law, the code
                      found it, and the AI confirmed it with a verbatim quote. Built offline by
                      pipeline/ai_changes.py into data/out/ai_changes.json; this server only reads that file.
                      Optional filters: ?bill=52-602-01-13  ?law=<part of a law name>
GET /api/health       data date and item count

Run (port 5080 is where the front end's dev server sends /api):
    cd backend && uv run fastapi dev main.py --port 5080
"""
import os
import re
import json
import threading
import time
from collections import deque
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("AI_CHANGES_FILE", ROOT / "data" / "out" / "ai_changes.json"))
SIGN_RE = re.compile(r"^\d{2}-\d{3}-\d{2}-\d{1,4}$")
RATE_LIMIT = int(os.environ.get("RATE_LIMIT_PER_MIN", "120"))
ORIGINS = os.environ.get("ALLOWED_ORIGINS", "http://localhost:5174,http://127.0.0.1:5174").split(",")

app = FastAPI(title="Stowaway API", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=["GET"], allow_headers=[], allow_credentials=False)


# --- data: loaded once, reloaded when the daily job rewrites the file -------------------------------------------
SIGNALS = Path(os.environ.get("SIGNALS_FILE", ROOT / "data" / "out" / "signals.json"))
_cache: dict = {}
_lock = threading.Lock()

def load(path):
    try:
        mtime = path.stat().st_mtime
    except OSError:
        raise HTTPException(503, "Данните още не са изградени.")
    with _lock:
        hit = _cache.get(path)
        if not hit or hit[0] != mtime:
            hit = (mtime, json.loads(path.read_text(encoding="utf-8")))
            _cache[path] = hit
        return hit[1]

def data():
    return load(DATA)


# --- per-client rate limit (sliding one-minute window) and security headers -------------------------------------
_hits: dict[str, deque] = {}
_hits_lock = threading.Lock()

@app.middleware("http")
async def guard(request: Request, call_next):
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        return JSONResponse({"detail": "Само GET."}, status_code=405, headers={"Allow": "GET"})
    client = request.client.host if request.client else "?"
    now = time.monotonic()
    with _hits_lock:
        if client not in _hits and len(_hits) > 5000:
            _hits.clear()
        q = _hits.setdefault(client, deque())
        while q and now - q[0] > 60:
            q.popleft()
        limited = len(q) >= RATE_LIMIT
        if not limited:
            q.append(now)
    response = (JSONResponse({"detail": "Твърде много заявки. Опитайте след минута."}, status_code=429, headers={"Retry-After": "60"})
                if limited else await call_next(request))
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    response.headers["Cache-Control"] = "public, max-age=300"
    return response


# --- endpoints ----------------------------------------------------------------------------------------------------
@app.get("/api/ai-changes")
def ai_changes(bill: str | None = Query(None, max_length=20), law: str | None = Query(None, max_length=120)):
    d = data()
    if bill is not None and not SIGN_RE.match(bill):
        raise HTTPException(422, "Номерът на законопроекта трябва да е във вида 52-602-01-13.")
    items = d["items"]
    if bill:
        items = [i for i in items if i["bill"] == bill]
    if law:
        q = law.strip().lower()
        items = [i for i in items if any(q in l.lower() for l in i["laws"])]
    return {**{k: v for k, v in d.items() if k != "items"}, "count": len(items), "items": items}


@app.get("/api/bills")
def bills():
    """Bills that have at least one high-level AI-confirmed change."""
    d = data()
    return {"generated": d.get("generated"), "count": len(d.get("bills", [])), "bills": d.get("bills", [])}


@app.get("/api/bills/{sign}")
def bill(sign: str):
    """One bill: its high-level changes, each with the full paragraph in both documents (for the side-by-side view)."""
    if not SIGN_RE.match(sign):
        raise HTTPException(422, "Номерът на законопроекта трябва да е във вида 52-602-01-13.")
    d = data()
    b = next((b for b in d.get("bills", []) if b["sign"] == sign), None)
    if b is None:
        raise HTTPException(404, "Няма важни промени, потвърдени от AI, за този законопроект.")
    items = [i for i in d["items"] if i["bill"] == sign]
    return {"generated": d.get("generated"), "aiLabel": d.get("aiLabel"), "standing": d.get("standing"),
            "bill": b, "count": len(items), "items": items}


TYPES = {"law", "passenger", "numbers", "rewrite"}

@app.get("/api/signals")
def signals(type: str | None = Query(None, max_length=40), law: str | None = Query(None, max_length=200),
            bill: str | None = Query(None, max_length=20)):
    """Every signal of every type (pipeline/signals.py). type: one type or a comma list (law,passenger,numbers,rewrite)."""
    d = load(SIGNALS)
    items = d["signals"]
    if type:
        want = set(type.split(","))
        if not want <= TYPES:
            raise HTTPException(422, "Непознат вид сигнал.")
        items = [s for s in items if s["type"] in want]
    if bill:
        if not SIGN_RE.match(bill):
            raise HTTPException(422, "Номерът на законопроекта трябва да е във вида 52-602-01-13.")
        items = [s for s in items if s["bill"] == bill]
    if law:
        items = [s for s in items if law in s.get("laws", [s.get("law")])]
    return {"generated": d["generated"], "counts": d["counts"], "count": len(items), "signals": items}


@app.get("/api/laws")
def laws():
    """Every law with signals, how many and of which types."""
    d = load(SIGNALS)
    return {"generated": d["generated"], "count": len(d["laws"]), "laws": d["laws"]}


TEXTS = Path(os.environ.get("BILL_TEXTS_DIR", ROOT / "data" / "out" / "bills"))

@app.get("/api/bills/{sign}/text")
def bill_text(sign: str):
    """The whole committee report of a bill, paragraph by paragraph: bill text next to committee text (from the
    report, not the AI). Units with a high-level AI-confirmed change carry its id in "ai"."""
    if not SIGN_RE.match(sign):   # validated before it becomes part of a file name
        raise HTTPException(422, "Номерът на законопроекта трябва да е във вида 52-602-01-13.")
    p = TEXTS / f"{sign}.json"
    if not p.is_file():
        raise HTTPException(404, "Няма пълен текст за този законопроект.")
    return json.loads(p.read_text(encoding="utf-8"))


@app.get("/api/health")
def health():
    d = data()
    return {"ok": True, "generated": d.get("generated"), "items": len(d.get("items", []))}
