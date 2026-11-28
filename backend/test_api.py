"""Checks a running API. Standard library only.

    cd backend && python3 -m uvicorn codicil_api.main:app --port 5081
    CODICIL_URL=http://127.0.0.1:5081 python3 -m unittest -v test_api      (in another terminal)
"""
import json, os, unittest, urllib.error, urllib.parse, urllib.request

URL = os.environ.get("CODICIL_URL", "http://127.0.0.1:5081")


def call(path, method="GET", headers=None):
    request = urllib.request.Request(URL + path, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers), error.read()


def get_json(path):
    status, _, body = call(path)
    return status, json.loads(body)


def search(law, **extra):
    return get_json("/api/signals?" + urllib.parse.urlencode({"law": law, **extra}))


class GoldenData(unittest.TestCase):
    def test_gambling_paragraph_from_budget(self):
        status, data = search("Закон за хазарта")
        self.assertEqual(status, 200)
        hit = [r for r in data["items"] if r["sign"] == "52-602-01-19" and r["par"] == "34"]
        self.assertEqual(len(hit), 1)
        self.assertIn("афилиейт оператори", hit[0]["quote"])
        self.assertEqual(len(hit[0]["sha256"]), 64)

    def test_added_social_security_paragraph(self):
        _, data = search("Кодекс за социално осигуряване", type="added")
        self.assertIn(("52-602-01-13", "102"), [(r["sign"], r["par"]) for r in data["items"]])

    def test_definite_form_matches(self):
        self.assertEqual(search("Закона за хазарта")[1]["total"], search("Закон за хазарта")[1]["total"])

    def test_every_signal_has_law_quote_and_official_link(self):
        _, data = get_json("/api/export/snapshot")
        for r in data["signals"]:
            self.assertTrue(r["law"] and r["quote"] and r["links"], r["sign"])
            for _, url in r["links"]:
                self.assertRegex(url, r"^https://(www\.|dv\.)?parliament\.bg/")

    def test_stats_agree_with_records(self):
        _, stats = get_json("/api/stats")
        self.assertEqual(stats["records"], search("", limit=1)[1]["total"])

    def test_only_the_checked_example_claims_the_state_gazette(self):
        _, data = get_json("/api/examples")
        gazette = {x["id"]: dict(x["facts"])["В „Държавен вестник“"] for x in data["items"]}
        self.assertIn("брой 67", gazette["case-credit"])
        self.assertNotIn("брой", gazette["case-foreigners"] + gazette["case-budget"])

    def test_paging(self):
        first = search("закон", limit=5)[1]
        second = search("закон", limit=5, offset=5)[1]
        self.assertEqual(len(first["items"]), 5)
        self.assertNotEqual(first["items"], second["items"])


class Security(unittest.TestCase):
    def test_only_get_and_head(self):
        for method in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS"):
            self.assertEqual(call("/api/stats", method)[0], 405, method)

    def test_input_validation(self):
        self.assertEqual(call("/api/signals?law=ab")[0], 422)
        self.assertEqual(call("/api/signals?law=" + "a" * 121)[0], 422)
        self.assertEqual(call("/api/signals?limit=1000")[0], 422)
        self.assertEqual(call("/api/signals?type=other")[0], 422)
        self.assertEqual(call("/api/bills/abc")[0], 400)
        self.assertEqual(call("/api/bills/52-602-01-9999")[0], 404)

    def test_headers(self):
        _, headers, _ = call("/api/stats")
        lower = {k.lower(): v for k, v in headers.items()}
        self.assertEqual(lower["x-content-type-options"], "nosniff")
        self.assertEqual(lower["referrer-policy"], "no-referrer")
        self.assertIn("default-src 'self'", lower["content-security-policy"])
        self.assertNotIn("access-control-allow-origin", lower)

    def test_unknown_host_is_refused(self):
        self.assertEqual(call("/api/stats", headers={"Host": "evil.example"})[0], 400)

    def test_docs_and_traversal_are_not_served(self):
        for path in ("/docs", "/openapi.json", "/assets/..%2f..%2fCLAUDE.md", "/CLAUDE.md", "/.env"):
            self.assertEqual(call(path)[0], 404, path)

    def test_zz_rate_limit(self):  # runs last: it uses up the window
        codes = [call("/api/health")[0] for _ in range(int(os.environ.get("CODICIL_RATE_LIMIT", "120")) + 5)]
        self.assertIn(429, codes)


if __name__ == "__main__":
    unittest.main()
