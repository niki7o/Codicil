"""Status of every bill, from the National Assembly's own records (offline, no new requests).

Source: GET https://www.parliament.bg/api/v1/bill/{id} (already cached in data/raw/bill/ by fetch_all.py, which
refreshes bills still in progress once a day). Its "activity" list is the official timeline: committee first
reading, plenary first vote (with stenogram ids), second-reading report, plenary second vote, presidential veto and
re-adoption, withdrawal by the sponsor; the record also holds the State Gazette issue (L_Act_dv_iss / _year).
Merges into a consolidated bill come from bills.json (mergedInto).

Wording follows rule 3: "приет на второ гласуване" is not "в сила"; a promulgated law says to check the entry into
force in the law itself. Every step names its source (parliament.bg) and, for plenary votes, the stenogram.

    python3 pipeline/statuses.py      # -> data/out/statuses.json, web/public/data/statuses.json
"""
import glob, json, os
from datetime import datetime, timezone

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = [os.path.join(ROOT, "data", "out", "statuses.json"), os.path.join(ROOT, "web", "public", "data", "statuses.json")]
API = "https://www.parliament.bg/api/v1"

# (stage, result) in the API -> our step key and Bulgarian label
STEP = {
    ("комисии първо гласуване", "приет"): ("committee1_ok", "приет от комисия на първо четене"),
    ("комисии първо гласуване", "отхвърлен"): ("committee1_no", "отхвърлен от комисия на първо четене"),
    ("зала първо гласуване", "приет"): ("vote1_ok", "приет на първо гласуване"),
    ("зала първо гласуване", "отхвърлен"): ("vote1_no", "отхвърлен на първо гласуване"),
    ("комисии второ гласуване", "приет"): ("committee2_ok", "доклад на комисия за второ гласуване"),
    ("комисии второ гласуване", "второ гласуване"): ("committee2_ok", "доклад на комисия за второ гласуване"),
    ("комисии второ гласуване", "отхвърлен"): ("committee2_no", "отхвърлен от комисия на второ четене"),
    ("зала второ гласуване", "приет"): ("vote2_ok", "приет на второ гласуване"),
    ("зала второ гласуване", "отхвърлен"): ("vote2_no", "отхвърлен на второ гласуване"),
    ("вето президент", "наложено вето"): ("veto", "президентът наложи вето"),
    ("преразглеждане зала (след вето)", "повторно приемане"): ("readopted", "приет повторно след вето"),
    ("оттеглен", "оттеглен от вносителя"): ("withdrawn", "оттеглен от вносителя"),
}
# the current status: the furthest step reached (a later step in this order wins)
ORDER = ["submitted", "committee1_no", "committee1_ok", "vote1_no", "vote1_ok", "built", "merged", "committee2_draft", "committee2_no", "committee2_ok",
         "vote2_no", "vote2_ok", "veto", "readopted", "promulgated", "withdrawn"]
CURRENT = {
    "submitted": "внесен", "committee1_ok": "в комисия, преди първо гласуване", "committee1_no": "отхвърлен от комисия",
    "vote1_ok": "приет на първо гласуване", "vote1_no": "отхвърлен на първо гласуване",
    "built": "общ законопроект след първо гласуване",
    "merged": "обединен в общ законопроект", "committee2_draft": "проект на доклад за второ гласуване",
    "committee2_ok": "доклад за второ гласуване", "committee2_no": "отхвърлен от комисия",
    "vote2_ok": "приет на второ гласуване", "vote2_no": "отхвърлен на второ гласуване", "veto": "наложено вето",
    "readopted": "приет повторно след вето", "promulgated": "обнародван", "withdrawn": "оттеглен от вносителя",
}
DONE = {"vote1_no", "committee1_no", "committee2_no", "vote2_no", "withdrawn", "promulgated", "merged"}   # no further steps expected


def day(s): return (s or "")[:10] or None


def build():
    bj = json.load(open(os.path.join(ROOT, "data", "out", "bills.json"), encoding="utf-8"))
    merged = {b["sign"]: b.get("mergedInto") or [] for b in bj}
    built = {b["sign"]: b.get("mergedFrom") or [] for b in bj}
    out = {}
    for f in glob.glob(os.path.join(ROOT, "data", "raw", "bill", "*.json")):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except (ValueError, OSError):
            continue
        sign = d.get("L_Act_sign")
        if not sign: continue
        steps = [{"key": "submitted", "label": "внесен", "date": day(d.get("L_Act_date"))}]
        seen = set()
        for a in sorted(d.get("activity") or [], key=lambda a: (a.get("L_Act_St_date") or "", a.get("L_Act_A_id") or 0)):
            st = STEP.get((a.get("L_Act_St2_name"), a.get("L_Act_St_name")))
            if not st: continue
            key, label = st
            who = a.get("A_ns_CL_value") if key.startswith("committee") else None
            if (key, who) in seen: continue
            seen.add((key, who))
            # the plenary stenogram of that day, if the API lists one for the same stage
            sten = next((x.get("Pl_Sten_id") for x in d.get("activity") or [] if x.get("Pl_Sten_id")
                         and x.get("L_Act_St2_name") == a.get("L_Act_St2_name") and x.get("L_Act_St_date") == a.get("L_Act_St_date")), None)
            steps.append({"key": key, "label": label + (f" ({who})" if who else ""), "date": day(a.get("L_Act_St_date")),
                          "stenogram": f"{API}/pl-sten/{sten}" if sten and key.startswith(("vote", "readopted")) else None})
        # stan_list2_1 = final second-reading reports; stan_list2 = the committee's drafts ("проект второ гласуване"),
        # which are not a decision: a bill with only a draft says so and never shows "доклад за второ гласуване"
        for s in d.get("stan_list2_1") or []:
            if not any(x["key"] == "committee2_ok" for x in steps):
                steps.append({"key": "committee2_ok", "label": f"доклад за второ гласуване ({s.get('A_ns_CL_value')})",
                              "date": day(s.get("A_Cm_Stan_date")), "report": f"{API}/com-stan/bg/{s.get('A_Cm_Stanid')}"})
        if not any(x["key"] == "committee2_ok" for x in steps):
            for s in (d.get("stan_list2") or [])[:1]:
                steps.append({"key": "committee2_draft", "label": f"проект на доклад за второ гласуване ({s.get('A_ns_CL_value')}), без решение на комисията",
                              "date": day(s.get("A_Cm_Stan_date")), "report": f"{API}/com-stan/bg/{s.get('A_Cm_Stanid')}"})
        # a consolidated bill ("общ законопроект") is drafted after the first vote on the bills it merges: it has no
        # first vote of its own, so the timeline says where it comes from
        src = built.get(sign) or []
        if src:
            steps.append({"key": "built", "label": f"общ законопроект от {len(src)} законопроекта, приети на първо гласуване",
                          "date": day(d.get("L_Act_date")), "from": [x.get("sign") for x in src if x.get("sign")]})
        for m in merged.get(sign, []):
            steps.append({"key": "merged", "label": f"обединен в общ законопроект {m.get('sign') or ''}".strip(), "date": None,
                          "into": m.get("sign")})
        if d.get("L_Act_dv_iss"):
            steps.append({"key": "promulgated", "label": f"обнародван в ДВ бр. {d['L_Act_dv_iss']}/{d.get('L_Act_dv_year')}",
                          "date": None, "dv": f"{d['L_Act_dv_iss']}/{d.get('L_Act_dv_year')}"})
        if d.get("withdrawn") and not any(x["key"] == "withdrawn" for x in steps):
            steps.append({"key": "withdrawn", "label": "оттеглен от вносителя", "date": None})
        cur = max(steps, key=lambda x: ORDER.index(x["key"]))
        out[sign] = {
            "sign": sign, "title": d.get("L_ActL_title"), "current": cur["key"], "label": CURRENT[cur["key"]],
            "date": cur.get("date"), "final": cur["key"] in DONE, "dv": next((x["dv"] for x in steps if x.get("dv")), None),
            "url": f"https://www.parliament.bg/bg/bills/ID/{d.get('L_Act_id')}",
            # the record may lack the State Gazette issue even for a promulgated law (seen for 11 bills adopted months
            # ago), so "not promulgated" is never claimed, only that the record names no issue
            "note": ("Обнародван не означава в сила: проверете датата на влизане в сила в закона." if cur["key"] == "promulgated"
                     else "Приет от Народното събрание. В записа на parliament.bg няма брой на „Държавен вестник“; обнародването не е проверено." if cur["key"] in ("vote2_ok", "readopted")
                     else None),
            "steps": sorted(steps, key=lambda x: (x.get("date") or "9999", ORDER.index(x["key"]))),
        }
    return {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": "parliament.bg, api/v1/bill/{id} (activity, stan_list2_1 = доклади, stan_list2 = проекти на доклади, L_Act_dv_iss)", "bills": out}


if __name__ == "__main__":
    data = build()
    for p in OUT:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + ".tmp", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(p + ".tmp", p)
    import collections
    print("statuses:", len(data["bills"]), dict(collections.Counter(b["label"] for b in data["bills"].values()).most_common()))
