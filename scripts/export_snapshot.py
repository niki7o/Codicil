"""Writes web/public/data/snapshot.json: every signal, the laws, the stats and the curated examples in one file
(the same answer as GET /api/export/snapshot), for readers who want the data without the server.
Run it after pipeline/signals.py:

    python3 scripts/export_snapshot.py
"""
import json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))

signals, ai = J("data", "out", "signals.json"), J("data", "out", "ai_changes.json")
examples = J("data", "curated", "examples.json"); examples.pop("_comment", None)
stats = {"generated": signals["generated"], "signals": len(signals["signals"]), "byType": signals["counts"],
         "laws": len(signals["laws"]), "bills": len({s["bill"] for s in signals["signals"]}), "aiChanges": ai.get("counts", {})}
snapshot = {"stats": stats, "laws": signals["laws"], "signals": signals["signals"], "examples": examples}
out = os.path.join(ROOT, "web", "public", "data", "snapshot.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump(snapshot, f, ensure_ascii=False, separators=(",", ":"))
print("ok", out, {"signals": stats["signals"], "laws": stats["laws"]})
