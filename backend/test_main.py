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
