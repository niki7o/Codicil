"""Read-only API. GET only, no database writes, no outbound calls (no parliament.bg, no AI at request time).

GET /api/ai-changes   high-level changes confirmed by the AI: the committee's text changes ANOTHER law, the code
                      found it, and the AI confirmed it with a verbatim quote. Built offline by
                      pipeline/ai_changes.py into data/out/ai_changes.json; this server only reads that file.
                      Optional filters: ?bill=52-602-01-13  ?law=<part of a law name>
GET /api/health       data date and item count
GET /api/signals      every signal of every type (?type=law,passenger,numbers,rewrite &law= &bill=); /api/laws
GET /api/bills/{sign}/text   the whole report: first- vs second-reading text, proposals
GET /api/stats, /api/examples, /api/export.csv, /api/export/snapshot, /api/feed/{law}.xml (RSS)
/ and every page address: the built website (web/dist), so one server serves the whole app
GET /api/web          everything else the web app shows (signals, the compared bill, measured accuracy);
                      built offline by scripts/build_web_data.py into data/out/web.json

Run (port 5080 is where the front end's dev server sends /api):
    cd backend && uv run fastapi dev main.py --port 5080
Public deployment, behind a reverse proxy or tunnel (the proxy's own address in --forwarded-allow-ips, so the rate
limit counts real clients and not the proxy; no "server: uvicorn" banner):
    ALLOWED_HOSTS=codicil.example uv run uvicorn main:app --host 127.0.0.1 --port 5080 \
        --proxy-headers --forwarded-allow-ips=127.0.0.1 --no-server-header
"""
import csv
import io
import os
import re
import json
import threading
import time
from collections import OrderedDict, deque
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("AI_CHANGES_FILE", ROOT / "data" / "out" / "ai_changes.json"))
# Checked with fullmatch: with re.match, "$" also accepts a trailing newline ("52-602-01-13\n").
SIGN_RE = re.compile(r"\d{2}-\d{3}-\d{2}-\d{1,4}")
RATE_LIMIT = int(os.environ.get("RATE_LIMIT_PER_MIN", "120"))
ORIGINS = os.environ.get("ALLOWED_ORIGINS", "http://localhost:5174,http://127.0.0.1:5174").split(",")
HOSTS = os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
MAX_CLIENTS = 10000
# Requests that cost more count as several: the full report text of a bill is about 650 KB.
COST = {"text": 5}

app = FastAPI(title="Stowaway API", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=["GET"], allow_headers=[], allow_credentials=False)
app.add_middleware(GZipMiddleware, minimum_size=1024)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=HOSTS)  # a request for another host name gets 400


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
# Clients are kept in least-recently-seen order; when there are too many, the oldest are dropped one by one, so a
# flood of new addresses cannot reset everyone's counter at once.
_hits: "OrderedDict[str, deque]" = OrderedDict()
_hits_lock = threading.Lock()


def over_limit(client: str, cost: int) -> bool:
    now = time.monotonic()
    with _hits_lock:
        q = _hits.get(client)
        if q is None:
            while len(_hits) >= MAX_CLIENTS:
                _hits.popitem(last=False)
            q = _hits[client] = deque()
        _hits.move_to_end(client)
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) + cost > RATE_LIMIT:
            return True
        q.extend([now] * cost)
        return False


@app.middleware("http")
async def guard(request: Request, call_next):
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        response = JSONResponse({"detail": "Само GET."}, status_code=405, headers={"Allow": "GET"})
    else:
        client = request.client.host if request.client else "?"
        cost = COST["text"] if request.url.path.endswith("/text") else 1
        response = (JSONResponse({"detail": "Твърде много заявки. Опитайте след минута."}, status_code=429, headers={"Retry-After": "60"})
                    if over_limit(client, cost) else await call_next(request))
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    # the API answers allow nothing; the website's own pages may load their own scripts, styles and data
    api = request.url.path.startswith("/api/")
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'" if api else PAGE_CSP
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    # Only a successful answer may be cached. A cached 429 or error would be served to every user behind a shared cache.
    path = request.url.path
    if response.status_code != 200:
        response.headers["Cache-Control"] = "no-store"
    elif path.startswith("/assets/"):     # file names carry a content hash: a new build gets new names
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    elif api:
        response.headers["Cache-Control"] = "public, max-age=300"
    else:                                 # the page itself: always ask, so a new build is seen at once
        response.headers["Cache-Control"] = "no-cache"
    return response


# --- endpoints ----------------------------------------------------------------------------------------------------
@app.get("/api/ai-changes")
def ai_changes(bill: str | None = Query(None, max_length=20), law: str | None = Query(None, max_length=120)):
    d = data()
    if bill is not None and not SIGN_RE.fullmatch(bill):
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
    if not SIGN_RE.fullmatch(sign):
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
        if not SIGN_RE.fullmatch(bill):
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
_texts: dict[str, tuple] = {}  # sign -> (mtime, parsed); bounded by the number of files in TEXTS

@app.get("/api/bills/{sign}/text")
def bill_text(sign: str):
    """The whole committee report of a bill, paragraph by paragraph: bill text next to committee text (from the
    report, not the AI). Units with a high-level AI-confirmed change carry its id in "ai"."""
    if not SIGN_RE.fullmatch(sign):   # validated before it becomes part of a file name
        raise HTTPException(422, "Номерът на законопроекта трябва да е във вида 52-602-01-13.")
    p = TEXTS / f"{sign}.json"
    try:
        mtime = p.stat().st_mtime
    except OSError:
        raise HTTPException(404, "Няма пълен текст за този законопроект.")
    with _lock:  # parsed once per file version, not on every request
        hit = _texts.get(sign)
        if not hit or hit[0] != mtime:
            hit = _texts[sign] = (mtime, json.loads(p.read_text(encoding="utf-8")))
        return hit[1]


WEB = Path(os.environ.get("WEB_DATA_FILE", ROOT / "data" / "out" / "web.json"))
_web = {"mtime": None, "data": None}

def web_data():
    try:
        mtime = WEB.stat().st_mtime
    except OSError:
        raise HTTPException(503, "Данните още не са изградени.")
    with _lock:
        if _web["mtime"] != mtime:
            d = json.loads(WEB.read_text(encoding="utf-8"))
            d.pop("_comment", None)
            _web["data"], _web["mtime"] = d, mtime
        return _web["data"]


@app.get("/api/web")
def web():
    """Everything the web app shows apart from the AI pages: data date, signals, measured accuracy, compared bill."""
    return web_data()


@app.get("/api/web/bills/{sign}")
def web_bill(sign: str):
    if not SIGN_RE.fullmatch(sign):
        raise HTTPException(422, "Номерът на законопроекта трябва да е във вида 52-602-01-13.")
    b = web_data()["bill"]
    if b["sign"] != sign:
        raise HTTPException(404, "Още няма сравнение за този законопроект.")
    return b


@app.get("/api/health")
def health():
    d = data()
    return {"ok": True, "generated": d.get("generated"), "items": len(d.get("items", []))}


STATUSES = Path(os.environ.get("STATUSES_FILE", ROOT / "data" / "out" / "statuses.json"))

@app.get("/api/bills/{sign}/status")
def bill_status(sign: str):
    """A bill's status and timeline from parliament.bg's own records (pipeline/statuses.py)."""
    if not SIGN_RE.fullmatch(sign):
        raise HTTPException(422, "Номерът на законопроекта трябва да е във вида 52-602-01-13.")
    d = load(STATUSES)
    b = d["bills"].get(sign)
    if b is None:
        raise HTTPException(404, "Няма данни за този законопроект.")
    return {"generated": d["generated"], "source": d["source"], **b}


# --- stats, curated examples and exports (moved here from the former backend/codicil_api) -----------------------
@app.get("/api/stats")
def stats():
    s, a = load(SIGNALS), data()
    return {"generated": s["generated"], "signals": len(s["signals"]), "byType": s["counts"], "laws": len(s["laws"]),
            "bills": len({x["bill"] for x in s["signals"]}), "aiChanges": a.get("counts", {})}


EXAMPLES = Path(os.environ.get("EXAMPLES_FILE", ROOT / "data" / "curated" / "examples.json"))

@app.get("/api/examples")
def examples():
    """The hand-checked demo cases (data/curated/examples.json)."""
    d = dict(load(EXAMPLES)); d.pop("_comment", None)
    return d


def spreadsheet_safe(value):
    """Stops a cell that starts like a formula from being run by a spreadsheet program."""
    return "'" + value if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


@app.get("/api/export.csv")
def export_csv():
    """Every signal as a spreadsheet, with its official source link and SHA-256."""
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["type", "bill_sign", "bill_title", "paragraph", "law", "status", "date", "quote", "ai_summary_check_original",
                "source", "sha256"])
    for s in load(SIGNALS)["signals"]:
        w.writerow([spreadsheet_safe(v) for v in (
            s["type"], s["bill"], s.get("billTitle"), s["label"], s["law"], s.get("status"), s.get("reportIso"),
            s.get("quote") or s.get("what"), s.get("summary"), (s.get("links") or [["", ""]])[0][1], s.get("sha256"))])
    return Response("﻿" + out.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": "attachment; filename=stowaway-signals.csv"})


@app.get("/api/export/snapshot")
def export_snapshot():
    """Everything in one answer (also written to web/public/data/snapshot.json by scripts/export_snapshot.py)."""
    s = load(SIGNALS)
    return {"stats": stats(), "laws": s["laws"], "signals": s["signals"], "examples": examples()}


# --- RSS: one feed per law, the newest signals first ------------------------------------------------------------
# The address is the law's name in Latin letters, the same transliteration as the Laws page (web/src/pages/Laws.jsx).
TR = dict(zip("абвгдежзийклмнопрстуфхцчшщъьюя", ["a", "b", "v", "g", "d", "e", "zh", "z", "i", "y", "k", "l", "m", "n",
          "o", "p", "r", "s", "t", "u", "f", "h", "ts", "ch", "sh", "sht", "a", "y", "yu", "ya"]))
SLUG_RE = re.compile(r"[a-z0-9-]{1,160}")

def slug(law):
    s = "".join(TR.get(c, c) for c in law.lower())
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", s))


@app.get("/api/feed/{name}.xml")
def feed(name: str, request: Request):
    if not SLUG_RE.fullmatch(name):
        raise HTTPException(404, "Няма такъв абонамент.")
    s = load(SIGNALS)
    law = next((l["law"] for l in s["laws"] if slug(l["law"]) == name), None)
    if law is None:
        raise HTTPException(404, "Няма такъв абонамент.")
    base = str(request.base_url).rstrip("/")
    items = [x for x in s["signals"] if law in x.get("laws", [x.get("law")])][:50]
    def item(x):
        when = x.get("reportIso")
        date = format_datetime(datetime.fromisoformat(when[:10]).replace(tzinfo=timezone.utc)) if when else ""
        text = " ".join(t for t in (x.get("what") or f"{x['label']}: изменя {x['law']}.", x.get("summary") and
                        f"AI резюме — провери в оригинала: {x['summary']}", "Автоматичен сигнал за преглед от човек. "
                        "Не е оценка на законосъобразността.") if t)
        link = f"{base}/zakonoproekt/{x['bill']}" + (f"#{x['anchor']}" if x.get("anchor") else "")
        return (f"<item><title>{escape(x['label'] + ' · ' + (x.get('billTitle') or x['bill']))}</title><link>{escape(link)}</link>"
                f"<guid isPermaLink=\"false\">{escape(x['id'])}</guid>" + (f"<pubDate>{date}</pubDate>" if date else "")
                + f"<description>{escape(text)}</description></item>")
    body = (f"<?xml version=\"1.0\" encoding=\"UTF-8\"?><rss version=\"2.0\"><channel><title>{escape('Сигнали: ' + law)}</title>"
            f"<link>{escape(base + '/signali?law=' + quote(law))}</link><description>{escape('Сигнали за проверка за ' + law)}</description>"
            f"<language>bg</language>" + "".join(item(x) for x in items) + "</channel></rss>")
    return Response(body, media_type="application/rss+xml; charset=utf-8")


# --- the built website (web/dist), so one server serves the whole app ---------------------------------------------
# Page addresses are answered with index.html; the React app shows its own "not found" page for unknown addresses.
DIST = Path(os.environ.get("WEB_DIST", ROOT / "web" / "dist"))
PAGE_CSP = "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
APP_ROUTES = ("/", "/signali", "/ai-promeni", "/zakonoproekt", "/zakoni", "/kak-raboti", "/sastoyaniya",
              "/zakonoproekt/{sign}", "/signal/{signal_id}")
if (DIST / "index.html").is_file():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")
    if (DIST / "data").is_dir():   # saved copies the app falls back to (signals, ai_changes, bills/*.json)
        app.mount("/data", StaticFiles(directory=DIST / "data"), name="data")
    for f in ("favicon.svg",):
        if (DIST / f).is_file():
            app.add_api_route(f"/{f}", lambda f=f: FileResponse(DIST / f), methods=["GET", "HEAD"], include_in_schema=False)

    def index():
        return FileResponse(DIST / "index.html")

    for route in APP_ROUTES:
        app.add_api_route(route, index, methods=["GET", "HEAD"], include_in_schema=False)
