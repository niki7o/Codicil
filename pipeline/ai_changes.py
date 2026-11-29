"""Builds the list of HIGH-LEVEL changes confirmed by the AI (served by backend/main.py at /api/ai-changes).

Offline, at ingestion only: reads cached files, makes no AI or parliament.bg calls.

"High level" here means one thing, the product's core signal: between first and second reading the committee's
text CHANGES ANOTHER LAW, and
  1. the code found it (lawrefs.amendments(); the law is not amended anywhere in the bill as submitted, or for a
     consolidated bill in none of the original bills: diffreport.apply_baseline()), and
  2. the AI confirmed it under prompt sum-v5 ("reject unless proven"): certain, and quoted the change word for word
     from the committee's text (ai_flags.status == "accepted"), and its summary passed the gate.
Rewrites of the bill's own law (most of them redrafting), anything the AI rejected and anything whose summary failed
the gate are left out. Which law and which paragraph come from the documents (code); the AI only confirms and
summarises, and its text is shown with "AI резюме — провери в оригинала".

    python3 pipeline/ai_changes.py      # -> data/out/ai_changes.json and web/public/data/ai_changes.json
"""
import json, os, re, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from summarize import PROMPT_VERSION  # noqa: E402
import diffreport  # noqa: E402  (apply_baseline: the same "already in the bill" rule as the report parser)
import fulltext  # noqa: E402  (full first- vs second-reading text, aligned)

ROOT = os.path.join(HERE, "..")
OUT = [os.path.join(ROOT, "data", "out", "ai_changes.json"), os.path.join(ROOT, "web", "public", "data", "ai_changes.json")]
API = "https://www.parliament.bg/api/v1"

STAGE = {"promulgated": "обнародван", "adopted": "приет", "withdrawn": "оттеглен", "rejected": "отхвърлен"}


def load_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def bill_ids():
    """sign -> L_Act_id, for links to the bill's page on parliament.bg."""
    ids, folder = {}, os.path.join(ROOT, "data", "raw", "bill")
    for n in os.listdir(folder) if os.path.isdir(folder) else []:
        if not n.endswith(".json"): continue
        try:
            d = json.load(open(os.path.join(folder, n), encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if d.get("L_Act_sign"): ids[d["L_Act_sign"]] = d.get("L_Act_id")
    return ids


# the prompt calls the two texts "А" (bill) and "Б" (committee); a summary that says "в Б" means nothing to a reader,
# so it is not shown (the verbatim quote still is)
_INTERNAL = re.compile(r"(?<![\w„])[АБAB](?![\w“])")

def public_summary(s):
    return None if not s or _INTERNAL.search(s) else s


def slug(label):
    return re.sub(r"[^0-9a-zа-я]+", "-", label.lower()).strip("-")


def build():
    # newest answer per paragraph under the current prompt version
    latest = {}
    for r in load_jsonl(os.path.join(ROOT, "data", "ai", "summaries.jsonl")):
        if r.get("prompt") == PROMPT_VERSION:
            latest[(r["stan"], r["label"])] = r
    # high level only: the AI also has to call the change substantive (51-502-01-45 § 71, accepted as "amends
    # another law" but only replacing an abbreviation with the full name, is editorial and is left out)
    confirmed = {k: r for k, r in latest.items()
                 if r.get("otherLaws") and (r.get("ai_flags") or {}).get("status") == "accepted"
                 and (r.get("ai_flags") or {}).get("change_type") == "substantive"
                 and (r.get("gate") or {}).get("passed")}

    # the whole-bill AI detector (pipeline/ai_scan.py): findings whose quote code checked word for word
    scan, scanned = {}, set()
    sp = os.path.join(ROOT, "data", "out", "ai_scan.json")
    if os.path.exists(sp):
        for rep in json.load(open(sp, encoding="utf-8")).get("reports", []):
            scanned.add(rep["stan"])
            for c in rep.get("compare", []):
                if c.get("ai"): scan[(rep["stan"], c["label"])] = c

    keys = set(confirmed) | set(scan)
    reports = {r["stan"]: diffreport.apply_baseline(r) for r in json.load(open(os.path.join(ROOT, "data", "out", "diff_all.json"), encoding="utf-8"))
               if r["stan"] in {s for s, _ in keys}}
    bills = {b["sign"]: b for b in json.load(open(os.path.join(ROOT, "data", "out", "bills.json"), encoding="utf-8"))}
    ids = bill_ids()

    items, dropped, hidden = [], [], []
    for (stan, label) in keys:
        rep = reports.get(stan) or {}
        # a report can hold two paragraphs with the same label (52-602-01-29: the submitted § 37, rewritten, and a
        # NEW § 37 the committee created): take the one that changes another law, else the new one, else the first
        same = [(k, u) for k, u in enumerate(rep.get("units", [])) if u["label"] == label]
        pick = (next((x for x in same if x[1].get("otherLawsAddedByCommittee")), None)
                or next((x for x in same if x[1]["decision"] == "new"), None) or (same[0] if same else (None, None)))
        idx, u = pick
        conf, sc = confirmed.get((stan, label)), scan.get((stan, label))
        code_laws = (u or {}).get("otherLawsAddedByCommittee") or []
        by_code = bool(conf and code_laws)          # code found it + the AI confirmed the paragraph
        by_scan = bool(sc and u)                    # the AI found it reading the whole bill, quote checked by code
        if not (by_code or by_scan):                # the bill already amends that law (baseline), or the unit is gone
            dropped.append(f"{rep.get('bill') or (conf or {}).get('bill')} {label}"); continue
        # only changes that are in the second reading ALONE are shown: for a consolidated bill with an original that
        # could not be read (not fetched, or a scan without OCR), the law may already be amended at first reading, so
        # the change is left out (team decision 29 Nov) and listed in "hidden" until every original has been checked
        if not rep.get("baseline", {}).get("complete", True):
            hidden.append(f"{rep['bill']} {label}"); continue
        laws = code_laws or sorted({diffreport.law_name(a["law"]) or a["law"] for a in sc["ai"]})
        detectors = (["code"] if code_laws else []) + (["ai-paragraph"] if conf and code_laws else []) + (["ai-whole"] if by_scan else [])
        b = bills.get(rep.get("bill")) or {}
        committee = " ".join(u.get("committeeText") or [])
        items.append({
            "id": f"{rep['bill']}-{slug(label)}",
            "bill": rep["bill"], "billTitle": rep.get("title") or b.get("title"),
            "billUrl": f"https://www.parliament.bg/bg/bills/ID/{ids[rep['bill']]}" if ids.get(rep["bill"]) else None,
            "billStage": STAGE.get(b.get("stage")), "dv": b.get("dv") if b.get("stage") == "promulgated" else None,
            "stan": stan, "reportDate": rep.get("date"), "reportUrl": f"{API}/com-stan/bg/{stan}",
            "label": label, "kind": u["decision"], "unit": idx,   # "new" = the committee creates the paragraph
            "laws": laws,
            # which detectors found it: code (lawrefs + baseline), the AI on the paragraph, the AI on the whole bill
            "detectors": detectors,
            "agreement": "both" if code_laws and by_scan else ("ai_only" if not code_laws else "code_only"),
            "scanned": stan in scanned,                     # False: the whole-bill AI pass has not read this report yet
            "check": u.get("addedCheck") if code_laws else "ai_quote_verified",
            "baseline": rep.get("baseline", {}).get("type"),
            # verbatim from the committee's text (checked by code)
            "quote": (conf["ai_flags"].get("evidence") if conf else None) or (sc["ai"][0]["quote"] if sc else None),
            "committeeExcerpt": committee[:700] + ("…" if len(committee) > 700 else ""),
            # the whole paragraph in both documents, line by line, for the side-by-side view (report text, not AI)
            "billText": u.get("billText") or [], "committeeText": u.get("committeeText") or [],
            "summary": public_summary(conf.get("summary")) if conf and code_laws else None,
            "proposers": [{"who": p["proposers"][:200], "stance": p.get("stance")} for p in u.get("proposals") or [] if p.get("otherLaws")],
        })
    # status: the bill's stage from parliament.bg's records (pipeline/statuses.py, run before this step) and, where the
    # stenogram was read (pipeline/auto.py -> auto_cases.json), the vote on this very paragraph
    sp = os.path.join(ROOT, "data", "out", "statuses.json")
    st = json.load(open(sp, encoding="utf-8"))["bills"] if os.path.exists(sp) else {}
    ap = os.path.join(ROOT, "data", "out", "auto_cases.json")
    votes = {(a["bill"], a.get("committeeParagraph")): a for a in (json.load(open(ap, encoding="utf-8")) if os.path.exists(ap) else [])}
    for i in items:
        b = st.get(i["bill"])
        if b:
            done = {x["key"]: x for x in b["steps"]}
            v2 = done.get("readopted") or done.get("vote2_ok")
            i["billStatus"] = {"current": b["current"], "label": b["label"], "dv": b.get("dv"),
                               "vote2": v2.get("date") if v2 else None, "vote2Stenogram": v2.get("stenogram") if v2 else None}
        v = votes.get((i["bill"], (re.search(r"\d+[а-я]?", i["label"]) or [None])[0]))
        if v:
            i.update({"status": v.get("status"), "vote": v.get("vote"), "block": v.get("blockVote"), "stenogram": v.get("stenogramUrl")})
    # "thematically linked" notes (rule 2) come from the team's hand-checked signals (data/out/web.json), matched by
    # bill and paragraph number; nothing is written here by hand
    wp = os.path.join(ROOT, "data", "out", "web.json")
    if os.path.exists(wp):
        num = lambda l: (re.search(r"\d+[а-я]?", l or "") or [None])[0]
        linked = {(t["bill"], num(t["label"])): t["linked"] for t in json.load(open(wp, encoding="utf-8")).get("signals", []) if t.get("linked")}
        for i in items:
            if (i["bill"], num(i["label"])) in linked: i["linked"] = linked[(i["bill"], num(i["label"]))]
    items.sort(key=lambda x: (x["reportDate"] or "", x["bill"], x["label"]), reverse=True)
    models = sorted({r.get("model") for r in confirmed.values() if r.get("model")})
    by_bill = {}
    for i in items:
        b = by_bill.setdefault(i["bill"], {"sign": i["bill"], "title": i["billTitle"], "url": i["billUrl"], "stage": i["billStage"],
                                           "dv": i["dv"], "reports": set(), "laws": set(), "count": 0, "lastReport": ""})
        b["count"] += 1; b["laws"].update(i["laws"]); b["reports"].add(i["stan"]); b["lastReport"] = max(b["lastReport"], i["reportDate"] or "")
    bill_list = sorted(({**b, "reports": sorted(b["reports"]), "laws": sorted(b["laws"])} for b in by_bill.values()),
                       key=lambda b: b["lastReport"], reverse=True)
    return {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "prompt": PROMPT_VERSION, "model": ", ".join(models),
        "aiLabel": "AI резюме — провери в оригинала",
        "standing": "Автоматичен сигнал за преглед от човек. Не е оценка на законосъобразността.",
        "counts": {"aiAnswers": len(latest), "confirmedOtherLaw": len(confirmed), "shown": len(items),
                   "both": sum(1 for i in items if i["agreement"] == "both"),
                   "codeOnly": sum(1 for i in items if i["agreement"] == "code_only"),
                   "aiOnly": sum(1 for i in items if i["agreement"] == "ai_only"), "reportsScanned": len(scanned),
                   "droppedByBaseline": len(dropped), "unverifiable": sum(1 for i in items if i["check"] == "unverifiable"),
                   "hiddenUnverifiable": len(hidden)},
        "dropped": sorted(dropped),
        "hidden": sorted(hidden),          # not shown: an original of the consolidated bill could not be read
        "bills": bill_list,
        "items": items,
    }


def whole_texts(data):
    """For EVERY bill with a parsed second-reading report: the WHOLE report, paragraph by paragraph, bill text next
    to the committee text, high-level changes marked, so every bill page can show the comparison. From the report
    (code), not from the AI."""
    hl = {(i["stan"], i["unit"]): i["id"] for i in data["items"]}
    out = {}
    for r in json.load(open(os.path.join(ROOT, "data", "out", "diff_all.json"), encoding="utf-8")):
        if not r["units"] or not r.get("bill"): continue
        units = [{"label": u["label"], "decision": u["decision"], "ai": hl.get((r["stan"], k))} for k, u in enumerate(r["units"])]
        rows = fulltext.align(r["units"])       # full first-reading text vs full second-reading text
        # every MP proposal between the readings with the committee's decision, as the report states it
        props = [{"label": u["label"], "who": re.sub(r"\s+", " ", p.get("proposers") or "")[:240], "no": p.get("number"),
                  "stance": p.get("stance"), "decision": (p.get("decision") or "")[:200], "otherLaws": p.get("otherLaws") or [],
                  "text": re.sub(r"\s+", " ", " ".join(p.get("text") or []))[:500]}
                 for u in r["units"] for p in u.get("proposals") or []]
        out.setdefault(r["bill"], []).append({"stan": r["stan"], "date": r.get("date"), "title": r.get("title"), "reportUrl": f"{API}/com-stan/bg/{r['stan']}",
                                              "unparsed": r.get("unparsedCount", 0), "units": units, "rows": rows, "proposals": props})
    return {s: sorted(v, key=lambda x: x["date"] or "") for s, v in out.items()}


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, path)


if __name__ == "__main__":
    data = build()
    for p in OUT:
        write(p, data)
    texts = whole_texts(data)
    # the API serves every bill (data/out/bills); the offline copy (web/public/data/bills) keeps the 52nd Assembly
    # and every bill with a high-level change, so the saved site stays a reasonable size
    offline = {b["sign"] for b in data["bills"]} | {s for s in texts if s.startswith("52-")}
    targets = {os.path.join(ROOT, "data", "out", "bills"): set(texts), os.path.join(ROOT, "web", "public", "data", "bills"): offline}
    for d, keep in targets.items():
        os.makedirs(d, exist_ok=True)
        for sign in keep:                 # one file per bill, loaded only when its page is opened
            write(os.path.join(d, f"{sign}.json"), {"bill": sign, "generated": data["generated"], "reports": texts[sign]})
        for n in os.listdir(d):           # bills that are no longer in the set
            if n.endswith(".json") and n[:-5] not in keep: os.remove(os.path.join(d, n))
    print("ai changes:", data["counts"], "| whole texts:", len(texts), "bills")
