"""Builds web/static.html (static, works offline) from the machine-produced JSON. No hand-written facts.
web/index.html is the React app's entry page (web/README.md), so this page must not be written there."""
import glob, json, os, re
B = os.path.join(os.path.dirname(__file__), "..")
bills = json.load(open(f"{B}/data/out/bills.json"))
auto = json.load(open(f"{B}/data/out/auto_cases.json"))
ids = {}
for f in glob.glob(f"{B}/data/raw/bill/*.json"):
    d = json.load(open(f))
    if d.get("L_Act_sign"): ids[d["L_Act_sign"]] = d["L_Act_id"]
def link(sign): return f"https://www.parliament.bg/bg/bills/ID/{ids[sign]}" if sign in ids else None
b52 = [b for b in bills if b["sign"].startswith("52-") and b["hasText"]]
rank = sorted((b for b in b52 if b["passengers"]), key=lambda b: -len({p["law"] for p in b["passengers"]}))
def core(law):
    return re.sub(r"^(?:Закон(?:а)? за |Закон(?:а)? на |Кодекс(?:а)? на |Кодекс(?:а)? за |Закон(?:а)? |Кодекс(?:а)? )", "", law, flags=re.I).lower().strip()
def mentioned(title, law):
    c = core(law)
    return len(c) > 3 and c in title.lower()
def bill_row(b):
    laws = {}
    for p in b["passengers"]: laws.setdefault(p["law"], p)
    return {"sign": b["sign"], "title": b["title"], "date": b["date"], "stage": b["stage"], "dv": b["dv"], "url": link(b["sign"]),
            "n": len(laws), "inTitle": sum(mentioned(b["title"], l) for l in laws), "laws": [{"law": l, "par": p["par"], "quote": re.sub(r"\s+", " ", p["quote"])[:240]} for l, p in laws.items()]}
data = {
  "stats": {"bills": len(b52), "withPassengers": len(rank), "passengerLaws": sum(len({p["law"] for p in b["passengers"]}) for b in rank),
            "addedBetween": len([a for a in auto if a["status"] == "adopted_plenary"]), "candidates": len(auto)},
  "titleSilent": sum(1 for b in rank if sum(mentioned(b["title"], p["law"]) for p in {x["law"]: x for x in b["passengers"]}.values()) == 0),
  "gambling66": link("52-602-01-66"),
  "ranking": [bill_row(b) for b in rank[:15]],
  "budget": bill_row(next(b for b in b52 if b["sign"] == "52-602-01-19")),
  "added": [{k: a[k] for k in ("bill", "billTitle", "addedLaws", "proposers", "committeeParagraph", "reportUrl", "stenogramUrl", "status", "quote", "vote", "blockVote")} | {"url": link(a["bill"])} for a in auto],
}
# --- compare screen: committee reports for second reading, 52nd Assembly (see diffreport.py, eval_diff.py)
def _n(l):
    m = re.match(r"^(?:§|Чл\.)\s*(\d+[а-я]?)\.", l); return m.group(1) if m else None
def _ok(u):
    lab = re.search(r"\d+[а-я]?", u["label"]); return bool(lab) and bool(u["billText"]) and _n(u["billText"][0]) == lab.group(0)
# AI summaries (pipeline/summarize.py): only those that passed the gate and were made with the CURRENT prompt
# version (older versions are kept in the cache but not shown), latest per (report, paragraph);
# shown next to the diff / the new text with "AI резюме — провери в оригинала", never alone
from summarize import PROMPT_VERSION
ai, ai_flag = {}, {}
_sp = f"{B}/data/ai/summaries.jsonl"
if os.path.exists(_sp):
    for line in open(_sp, encoding="utf-8"):
        try: s = json.loads(line)
        except ValueError: continue
        if s.get("prompt") != PROMPT_VERSION: continue
        f = s.get("ai_flags") or {}
        # reject unless proven (prompt v5): a summary is shown only if it passed the gate AND the AI proved the change
        if f.get("status") == "accepted" and s.get("gate", {}).get("passed") and s.get("summary"):
            ai[(s["stan"], s["label"])] = s["summary"]
        if f.get("status") == "rejected":
            ai_flag[(s["stan"], s["label"])] = {
                "rejected": True, "otherLaws": s.get("otherLaws") or [],
                "notes": ["AI не потвърди промяна в друг закон" if s.get("otherLaws") else "AI не потвърди промяна по същество"],
                "reason": f.get("reason") or ""}
cmp_rows = []
for r in json.load(open(f"{B}/data/out/diff_all.json")):
    if not (r["bill"] or "").startswith("52-") or not r["units"] or not (r["date"] or "").startswith("2026"): continue
    us = []
    for u in r["units"]:
        changed = bool(u["diff"]) and any(o[0] != "=" for o in u["diff"])
        props = [{"who": p["proposers"][:160], "no": p["number"], "stance": p["stance"], "laws": p["otherLaws"], "text": " ".join(p["text"])[:420] if p["otherLaws"] else ""} for p in u["proposals"]]
        if not (changed or u["decision"] in ("new", "dropped", "pending") or u["otherLawsBill"] or props): continue
        us.append({"label": u["label"], "dec": u["decision"], "ok": u["decision"] != "rewritten" or _ok(u),
                   "diff": u["diff"] if changed and _ok(u) else None,
                   "ai": ai.get((r["stan"], u["label"])) if (changed and _ok(u)) or u["decision"] == "new" else None,
                   "aiFlag": ai_flag.get((r["stan"], u["label"])), "text": " ".join(u["committeeText"])[:600] if u["decision"] == "new" and u["committeeText"] else None,
                   # an "adds another law" finding the AI did not prove is rejected: not counted, not flagged, but
                   # still listed under aiFlag so a reader can see what the code found and why it was dropped
                   "added": [] if (ai_flag.get((r["stan"], u["label"])) or {}).get("otherLaws") else u["otherLawsAddedByCommittee"],
                   "check": u.get("addedCheck"), "inBill": u["otherLawsBill"], "props": props})
    if us:
        cmp_rows.append({"bill": r["bill"], "title": r["title"], "date": r["date"],
                         "baseline": r.get("baseline") or {"type": "bill", "complete": True},
                         "addedInConsolidation": r.get("addedInConsolidation") or [], "report": f"https://www.parliament.bg/api/v1/com-stan/bg/{r['stan']}", "url": link(r["bill"]), "units": us,
                         "nUnits": len(r["units"]), "nChanged": sum(1 for u in us if u["diff"]), "nAdded": sum(1 for u in us if u["added"] or u["dec"] == "new")})
cmp_rows.sort(key=lambda x: (-x["nAdded"], -x["nChanged"]))
data["compare"] = cmp_rows
data["eval"] = json.load(open(f"{B}/data/out/eval.json"))
html = open(f"{B}/web/template.html").read().replace("/*DATA*/null", json.dumps(data, ensure_ascii=False))
open(f"{B}/web/static.html", "w").write(html)
print("ok", data["stats"])
