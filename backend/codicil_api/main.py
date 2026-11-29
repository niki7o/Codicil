"""Read-only API over the committed data snapshot. GET only; no database writes, no outbound calls.

The data is loaded once from the JSON files in data/ and kept in memory. When the frontend has been
built (web/dist) the same server also serves it, so the browser needs no cross-origin access.
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
import sys
import threading
import time
from collections import deque
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

ROOT = Path(os.environ.get("CODICIL_DATA_ROOT", Path(__file__).resolve().parents[2]))
DIST = Path(os.environ.get("CODICIL_WEB_DIST", ROOT / "web" / "dist"))
SIGN_RE = re.compile(r"^\d{2}-\d{3}-\d{2}-\d{1,4}$")
RATE_LIMIT = int(os.environ.get("CODICIL_RATE_LIMIT", "120"))  # requests per minute and client
CSP = ("default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; "
       "form-action 'self'; frame-ancestors 'none'")

sys.path.insert(0, str(ROOT / "pipeline"))
import records  # noqa: E402  (the same record builder the static pages use)

app = FastAPI(title="Codicil API", version="0.2.0", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=os.environ.get("CODICIL_ALLOWED_HOSTS", "localhost,127.0.0.1").split(","),
)


class RateLimiter:
    """Sliding one-minute window per client address, with a bounded number of tracked clients."""

    def __init__(self, limit: int, window: float = 60.0, max_clients: int = 5000):
        self.limit, self.window, self.max_clients = limit, window, max_clients
        self.hits: dict[str, deque] = {}
        self.lock = threading.Lock()

    def allow(self, client: str) -> bool:
        now = time.monotonic()
        with self.lock:
            if client not in self.hits and len(self.hits) >= self.max_clients:
                self.hits.clear()
            queue = self.hits.setdefault(client, deque())
            while queue and now - queue[0] > self.window:
                queue.popleft()
            if len(queue) >= self.limit:
                return False
            queue.append(now)
            return True


limiter = RateLimiter(RATE_LIMIT)


@app.middleware("http")
async def guard(request: Request, call_next):
    if request.method not in ("GET", "HEAD"):
        response: Response = JSONResponse({"detail": "Method not allowed"}, status_code=405, headers={"Allow": "GET, HEAD"})
    elif request.url.path.startswith("/api/") and not limiter.allow(request.client.host if request.client else "?"):
        response = JSONResponse({"detail": "Too many requests"}, status_code=429, headers={"Retry-After": "60"})
    else:
        response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = CSP
    return response


def signals() -> list[dict]:
    return records.data["records"]


@lru_cache(maxsize=1)
def examples() -> dict:
    data = json.loads((ROOT / "data/curated/examples.json").read_text(encoding="utf-8"))
    data.pop("_comment", None)
    return data


def normalise(text: str) -> str:
    """Same folding as the page: case, quotation marks, spaces and the definite forms Закона / Кодекса."""
    text = re.sub(r"[„“\"]", "", text.casefold())
    text = re.sub(r"\s+", " ", text)
    return text.replace("закона ", "закон ").replace("кодекса ", "кодекс ").strip()


def is_added(record: dict) -> bool:
    return record["kind"] == "added"


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "source": "local snapshot", "records": len(signals())}


@app.get("/api/stats")
def stats() -> dict:
    return records.stats()


@app.get("/api/laws")
def laws() -> list[str]:
    return records.data["laws"]


@app.get("/api/signals")
def list_signals(
    law: str = Query(default="", max_length=120),
    type: str = Query(default="all", pattern="^(all|bill_text|added)$"),
    limit: int = Query(default=10, ge=1, le=50),
    offset: int = Query(default=0, ge=0, le=10000),
) -> dict:
    needle = normalise(law)
    if law and len(needle) < 3:
        raise HTTPException(status_code=422, detail="Type at least 3 characters")
    rows = [r for r in signals()
            if (not needle or needle in normalise(r["law"]))
            and (type == "all" or is_added(r) == (type == "added"))]
    rows.sort(key=lambda r: r.get("date") or "", reverse=True)
    return {"items": rows[offset:offset + limit], "total": len(rows), "limit": limit, "offset": offset}


@app.get("/api/examples")
def list_examples() -> dict:
    return examples()


# ---- AI-confirmed changes (built offline by pipeline/ai_changes.py); same responses as backend/main.py ----
def ai_data() -> dict:
    path = ROOT / "data/out/ai_changes.json"
    if not path.is_file():
        raise HTTPException(status_code=503, detail="AI data not built. Run: python3 pipeline/ai_changes.py")
    return _load_json(path)


@lru_cache(maxsize=4)
def _load_json_cached(path: str, mtime: float) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _load_json(path: Path) -> dict:
    return _load_json_cached(str(path), path.stat().st_mtime)


@app.get("/api/ai-changes")
def ai_changes(bill: str = Query(default="", max_length=20), law: str = Query(default="", max_length=120)) -> dict:
    if bill and not SIGN_RE.fullmatch(bill):
        raise HTTPException(status_code=400, detail="Invalid bill sign")
    d = ai_data()
    items = d["items"]
    if bill:
        items = [i for i in items if i["bill"] == bill]
    if law:
        q = law.strip().lower()
        items = [i for i in items if any(q in l.lower() for l in i["laws"])]
    return {**{k: v for k, v in d.items() if k != "items"}, "count": len(items), "items": items}


@app.get("/api/bills")
def ai_bills() -> dict:
    d = ai_data()
    return {"generated": d.get("generated"), "count": len(d.get("bills", [])), "bills": d.get("bills", [])}


@app.get("/api/bills/{sign}")
def get_bill(sign: str) -> dict:
    """One bill with its AI-confirmed changes (the shape the web app's AI pages read)."""
    if not SIGN_RE.fullmatch(sign):
        raise HTTPException(status_code=400, detail="Invalid bill sign")
    d = ai_data()
    b = next((x for x in d.get("bills", []) if x["sign"] == sign), None)
    if b is None:
        raise HTTPException(status_code=404, detail="No AI-confirmed changes for this bill")
    items = [i for i in d["items"] if i["bill"] == sign]
    return {"generated": d.get("generated"), "aiLabel": d.get("aiLabel"), "standing": d.get("standing"),
            "bill": b, "count": len(items), "items": items}


@app.get("/api/bills/{sign}/text")
def get_bill_text(sign: str) -> dict:
    """The whole committee report of a bill, paragraph by paragraph (data/out/bills/{sign}.json)."""
    if not SIGN_RE.fullmatch(sign):
        raise HTTPException(status_code=400, detail="Invalid bill sign")
    path = ROOT / "data/out/bills" / f"{sign}.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="No full text for this bill")
    return _load_json(path)


def spreadsheet_safe(value: object) -> object:
    """Stops a cell that starts like a formula from being run by a spreadsheet program."""
    return "'" + value if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


@app.get("/api/export.csv")
def export_csv() -> Response:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["bill_sign", "bill_title", "bill_date", "paragraph", "amended_law", "status", "quote", "source", "sha256"])
    for r in signals():
        writer.writerow([spreadsheet_safe(v) for v in (
            r["sign"], r["title"], r["date"], r["par"], r["law"], r["status"], r["quote"],
            r["links"][0][1] if r["links"] else "", r.get("sha256", ""))])
    return Response("﻿" + output.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": "attachment; filename=codicil-signals.csv"})


@app.get("/api/export/snapshot")
def export_snapshot() -> dict:
    return {"stats": stats(), "laws": laws(), "signals": signals(), "examples": examples()}


# ---- data for the web app (generated by scripts/build_web_data.py into data/out/web.json) ----
@lru_cache(maxsize=1)
def web_data() -> dict:
    path = ROOT / "data/out/web.json"
    if not path.is_file():
        raise HTTPException(status_code=503, detail="Web data not built. Run: python3 scripts/build_web_data.py")
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_comment", None)
    return data


@app.get("/api/web")
def web() -> dict:
    """Everything the web app shows: data date, signals, measured accuracy and the bills with a full comparison."""
    return web_data()


@app.get("/api/web/bills/{sign}")
def web_bill(sign: str) -> dict:
    if not SIGN_RE.fullmatch(sign):
        raise HTTPException(status_code=400, detail="Invalid bill sign")
    bill = web_data()["bill"]
    if bill["sign"] != sign:
        raise HTTPException(status_code=404, detail="No comparison for this bill yet")
    return bill


# ---- the built frontend, if present ----
# Page addresses are answered with index.html; the React app shows its own 404 for unknown pages.
APP_ROUTES = ("/", "/signali", "/ai-promeni", "/zakonoproekt", "/zakoni", "/kak-raboti", "/sastoyaniya", "/zakonoproekt/{sign}", "/signal/{signal_id}")
if (DIST / "index.html").is_file():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")
    if (DIST / "data").is_dir():   # saved copies the app falls back to (web.json, ai_changes.json, bills/*.json)
        app.mount("/data", StaticFiles(directory=DIST / "data"), name="data")

    def index() -> FileResponse:
        return FileResponse(DIST / "index.html")

    for route in APP_ROUTES:
        app.add_api_route(route, index, methods=["GET", "HEAD"], include_in_schema=False)
