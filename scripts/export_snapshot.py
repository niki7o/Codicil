"""Writes frontend/public/data/snapshot.json: everything the React app shows, as one file.

The app uses it automatically when the API cannot be reached, so the same interface also works
without the backend (see scripts/offline.py). Run it after the data in data/ changes:

    python3 scripts/export_snapshot.py
"""
import json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import records  # noqa: E402  (the same record builder the API uses)

with open(os.path.join(ROOT, "data/curated/examples.json"), encoding="utf-8") as f:
    examples = json.load(f)
examples.pop("_comment", None)

snapshot = {
    "stats": records.stats(),
    "laws": records.data["laws"],
    "signals": records.data["records"],
    "examples": examples,
}
out = os.path.join(ROOT, "frontend/public/data/snapshot.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump(snapshot, f, ensure_ascii=False, separators=(",", ":"))
print("ok", out, {"signals": len(snapshot["signals"]), "laws": len(snapshot["laws"])})
