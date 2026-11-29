"""Security checks for the API in main.py (the one the web app uses). Runs in-process, no server needed:

    cd backend && uv run --frozen pytest -q test_main.py
"""
import os

os.environ["ALLOWED_HOSTS"] = "testserver"
os.environ["RATE_LIMIT_PER_MIN"] = "60"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402

SIGN = "52-602-01-13"


@pytest.fixture()
def client():
    main._hits.clear()
    return TestClient(main.app)


def test_only_get(client):
    for method in ("POST", "PUT", "PATCH", "DELETE"):
        assert client.request(method, "/api/health").status_code == 405, method


def test_no_docs_or_files(client):
    for path in ("/docs", "/redoc", "/openapi.json", "/.env", "/main.py", "/api/../.env"):
        assert client.get(path).status_code == 404, path


def test_sign_is_checked_exactly(client):
    # A trailing newline passed the old re.match check; traversal never reaches the file system.
    for path in (f"/api/bills/{SIGN}%0A/text", f"/api/bills/{SIGN}%00/text", "/api/bills/%2e%2e/text",
                 f"/api/web/bills/{SIGN}%0A"):
        assert client.get(path).status_code in (404, 422), path
    assert client.get(f"/api/bills/{SIGN}%0A").status_code == 422
    assert client.get("/api/ai-changes", params={"bill": SIGN + "\n"}).status_code == 422
    assert client.get("/api/bills/..%2f..%2fetc%2fpasswd/text").status_code == 404


def test_unknown_host_is_refused(client):
    assert client.get("/api/health", headers={"Host": "evil.example"}).status_code == 400


def test_no_cors_for_other_sites(client):
    r = client.get("/api/health", headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in r.headers


def test_security_headers(client):
    h = client.get("/api/health").headers
    assert h["x-content-type-options"] == "nosniff"
    assert h["referrer-policy"] == "no-referrer"
    assert "frame-ancestors 'none'" in h["content-security-policy"]
    assert h["x-frame-options"] == "DENY"


def test_only_success_is_cacheable(client):
    assert client.get("/api/health").headers["cache-control"].startswith("public")
    assert client.get("/api/bills/abc").headers["cache-control"] == "no-store"
    assert client.get("/nope").headers["cache-control"] == "no-store"


def test_rate_limit_and_429_not_cached(client):
    codes = [client.get("/api/health") for _ in range(70)]
    limited = [r for r in codes if r.status_code == 429]
    assert limited, "no 429 after 70 requests with a limit of 60"
    assert limited[0].headers["cache-control"] == "no-store"
    assert limited[0].headers["retry-after"] == "60"


def test_full_text_costs_more(client):
    ok = sum(client.get(f"/api/bills/{SIGN}/text").status_code == 200 for _ in range(15))
    assert ok == 60 // main.COST["text"]


def test_spoofed_forwarded_for_does_not_reset_the_limit(client):
    codes = [client.get("/api/health", headers={"X-Forwarded-For": f"10.0.0.{i}"}).status_code for i in range(70)]
    assert 429 in codes


def test_large_answers_are_compressed(client):
    r = client.get(f"/api/bills/{SIGN}/text", headers={"Accept-Encoding": "gzip"})
    assert r.headers.get("content-encoding") == "gzip"


# --- golden data and the endpoints moved here from the former backend/codicil_api (its test_api.py) -------------

def test_gambling_paragraph_from_budget(client):
    # docs/FACTS.md, the gambling case: budget 52-602-01-19 § 34 amends the Gambling Act (affiliate operators, 6 000 евро)
    d = client.get("/api/signals", params={"law": "Закон за хазарта"}).json()
    hit = [s for s in d["signals"] if s["bill"] == "52-602-01-19" and s["label"] == "§ 34"]
    assert len(hit) == 1 and hit[0]["type"] == "passenger"
    assert "6 000 евро" in hit[0]["quote"] and len(hit[0]["sha256"]) == 64


def test_added_social_security_paragraph(client):
    # EVIDENCE V.2: Credit Institutions bill, new § 102 changes the Social Security Code between the readings
    d = client.get("/api/signals", params={"type": "law", "bill": SIGN}).json()
    assert ("нов § 102", "Кодекс за социално осигуряване") in [(s["label"], s["law"]) for s in d["signals"]]


def test_every_signal_has_law_source_link_and_hash(client):
    for s in client.get("/api/export/snapshot").json()["signals"]:
        assert s["law"] and s["links"], s["id"]
        assert len(s.get("sha256") or "") == 64, s["id"]
        for _, url in s["links"]:
            assert url.startswith(("https://www.parliament.bg/", "https://parliament.bg/", "https://dv.parliament.bg/")), url


def test_stats_agree_with_signals(client):
    assert client.get("/api/stats").json()["signals"] == client.get("/api/signals").json()["count"]


def test_unknown_signal_type_is_refused(client):
    assert client.get("/api/signals", params={"type": "other"}).status_code == 422
    assert client.get("/api/signals", params={"bill": SIGN + "x"}).status_code == 422


def test_csv_export_is_safe_for_spreadsheets(client):
    r = client.get("/api/export.csv")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    assert main.spreadsheet_safe("=HYPERLINK(1)") == "'=HYPERLINK(1)" and main.spreadsheet_safe("§ 34") == "§ 34"


def test_rss_feed_per_law(client):
    r = client.get("/api/feed/zakon-za-hazarta.xml")
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/rss+xml")
    assert "<rss" in r.text and "52-602-01-19" in r.text and "Не е оценка на законосъобразността" in r.text
    for bad in ("nyama", "..%2f..%2fetc", "a" * 200):
        assert client.get(f"/api/feed/{bad}.xml").status_code == 404, bad
