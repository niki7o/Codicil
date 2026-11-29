"""Writes web/src/committees.json: bill sign -> its lead committee (id, name), from the cached
parliament.bg bill records in data/raw/bill/ (dist_list, entry marked "водеща"), plus "open": True while the
bill is still before the committee (stage submitted / first_vote_passed in data/out/bills.json). Offline, no requests."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
bills = json.loads((ROOT / "data" / "out" / "bills.json").read_text(encoding="utf-8"))
bills = bills if isinstance(bills, list) else bills["bills"]
OPEN = {b["sign"] for b in bills if b.get("stage") in ("submitted", "first_vote_passed") and b["sign"].startswith("52-")}  # the 51st Assembly has ended
out = {}
for f in sorted((ROOT / "data" / "raw" / "bill").glob("*.json")):
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        continue
    sign = d.get("L_Act_sign")
    lead = next((c for c in d.get("dist_list") or [] if c.get("L_Act_DTL_value") == "водеща"), None)
    if sign and lead and lead.get("A_ns_C_id"):
        out[sign] = {"id": lead["A_ns_C_id"], "name": lead["A_ns_CL_value"], "open": sign in OPEN}
p = ROOT / "web" / "src" / "committees.json"
p.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, separators=(",", ":")), encoding="utf-8")
print(f"{len(out)} bills -> {p.relative_to(ROOT)}")
