"""Builds web/index.html (static, works offline) from the machine-produced JSON. No hand-written facts."""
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
  "added": [{k: a[k] for k in ("bill", "billTitle", "addedLaws", "proposers", "committeeParagraph", "reportUrl", "stenogramUrl", "status", "quote", "vote", "blockVote")} | {"url": link(a["bill"])} for a in auto],
}
# --- compare screen: committee reports for second reading, 52nd Assembly (see diffreport.py, eval_diff.py)
def _n(l):
    m = re.match(r"^(?:§|Чл\.)\s*(\d+[а-я]?)\.", l); return m.group(1) if m else None
def _ok(u):
    lab = re.search(r"\d+[а-я]?", u["label"]); return bool(lab) and bool(u["billText"]) and _n(u["billText"][0]) == lab.group(0)
cmp_rows = []
for r in json.load(open(f"{B}/data/out/diff_all.json")):
    if not (r["bill"] or "").startswith("52-") or not r["units"] or not (r["date"] or "").startswith("2026"): continue
    us = []
    for u in r["units"]:
        changed = bool(u["diff"]) and any(o[0] != "=" for o in u["diff"])
        props = [{"who": p["proposers"][:160], "no": p["number"], "stance": p["stance"], "laws": p["otherLaws"], "text": " ".join(p["text"])[:420] if p["otherLaws"] else ""} for p in u["proposals"]]
        if not (changed or u["decision"] in ("new", "dropped", "pending") or u["otherLawsBill"] or props): continue
        us.append({"label": u["label"], "dec": u["decision"], "ok": u["decision"] != "rewritten" or _ok(u),
                   "diff": u["diff"] if changed and _ok(u) else None, "text": " ".join(u["committeeText"])[:600] if u["decision"] == "new" and u["committeeText"] else None,
                   "added": u["otherLawsAddedByCommittee"], "inBill": u["otherLawsBill"], "props": props})
    if us:
        cmp_rows.append({"bill": r["bill"], "title": r["title"], "date": r["date"], "report": f"https://www.parliament.bg/api/v1/com-stan/bg/{r['stan']}", "url": link(r["bill"]), "units": us,
                         "nUnits": len(r["units"]), "nChanged": sum(1 for u in us if u["diff"]), "nAdded": sum(1 for u in us if u["added"] or u["dec"] == "new")})
cmp_rows.sort(key=lambda x: (-x["nAdded"], -x["nChanged"]))

# --- featured examples (EVIDENCE V): everything below is read from the parsed reports, nothing is typed by hand except the
#     selection and the "thematically linked" note, whose source is docs/EVIDENCE.md V.4
import hashlib
_reports = {r["bill"]: r for r in json.load(open(f"{B}/data/out/diff_all.json")) if (r["bill"] or "").startswith("52-") and (r["date"] or "").startswith("2026")}
def _short(text, n=700):
    t = re.sub(r"\s+", " ", text)
    t = re.sub(r"\((?:обн|Обн)\.[^)]*\)", "(обн., ДВ …)", t)      # abbreviate the long list of State Gazette issues, marked with an ellipsis
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"
def _own_lines(lines):
    """A new paragraph's committee text can run into the next renumbered paragraph; keep lines up to the next '§ N.' line."""
    out = []
    for i, l in enumerate(lines):
        if i > 0 and re.match(r"^§\s*\d+[а-я]?\.", l): break
        out.append(l)
    return out
def _prop(p):
    who, _, route = p["proposers"].partition(", направено по реда на")
    return {"who": who.strip(" :"), "route": ("по реда на" + route).strip(" :") if route else None, "no": p["number"], "stance": p["stance"],
            "decision": p["decision"], "text": _short(" ".join(p["text"]), 600)}
def _report_facts(r):
    raw = open(f"{B}/data/raw/stan/{r['stan']}.json", encoding="utf-8").read()
    txt = json.loads(raw).get("A_Cm_Stan_text") or ""
    return {"report": f"https://www.parliament.bg/api/v1/com-stan/bg/{r['stan']}", "stan": r["stan"], "date": r["date"], "sha": hashlib.sha256(txt.encode("utf-8")).hexdigest(),
            "bill": r["bill"], "title": r["title"], "url": link(r["bill"])}
def _vote(bill, laws):
    for a in auto:
        if a["bill"] == bill and any(l in a["addedLaws"] for l in laws): return {"status": a["status"], "vote": a["vote"], "block": a["blockVote"], "stenogram": a["stenogramUrl"]}
    return None
featured = []
def _new_unit(bill, label, linked=None):
    r = _reports[bill]
    u = next(x for x in r["units"] if x["decision"] == "new" and x["label"].replace("нов ", "").replace("нови ", "") == label)
    featured.append(_report_facts(r) | {"kind": "law", "label": u["label"], "laws": u["otherLawsAddedByCommittee"] or u["otherLawsCommittee"],
        "quote": _short(" ".join(_own_lines(u["committeeText"]))), "proposals": [_prop(p) for p in u["proposals"]], "vote": _vote(bill, u["otherLawsAddedByCommittee"] or u["otherLawsCommittee"]), "linked": linked})
_new_unit("52-602-01-13", "§ 102")
_new_unit("52-602-01-29", "§ 37", "Тематично свързано със законопроекта: разрешението за продължително пребиваване по чл. 24б от Закона за чужденците.")
_new_unit("52-602-01-29", "§ 38", "Тематично свързано със законопроекта: Регламент (ЕС) 2024/1356 за скрининг на границата.")
_r = _reports["52-602-01-19"]
_p = next(p for u in _r["units"] for p in u["proposals"] if p["number"] == "52-654-04-63")
featured.append(_report_facts(_r) | {"kind": "numbers", "label": "чл. 16 (и чл. 1)", "laws": [], "quote": None, "proposals": [_prop(_p)], "vote": None, "linked": None})
data["featured"] = featured
# --- home page hero: real redline scenes cut from the parsed diffs (nothing typed by hand except which change to show)
def _scene(bill, label, del_text, pairs, tag):
    r = _reports[bill]
    u = next(x for x in r["units"] if x["label"] == label and x["decision"] == "rewritten" and x["diff"])
    ops = u["diff"]
    i = next(k for k, o in enumerate(ops) if o[0] == "-" and o[1] == del_text and k > 0 and ops[k - 1][0] == "=" and k + 1 < len(ops) and ops[k + 1][0] == "+")
    end = i
    for _ in range(pairs):
        while end < len(ops) and ops[end][0] != "-": end += 1
        end += 2                                           # one deletion and its insertion
    end = min(end, len(ops) - 1)
    segs = []
    for k in range(i - 1, end + 1):
        t, x = ops[k]
        if t == "=":
            w = x.split()
            if k == i - 1: x = "… " + " ".join(w[-8:])
            elif k == end: x = " ".join(w[:7]) + " …"
        segs.append([t, x])
    return {"bill": bill, "label": label, "tag": tag, "segs": segs, "date": r["date"], "title": r["title"], "report": f"https://www.parliament.bg/api/v1/com-stan/bg/{r['stan']}"}
data["heroes"] = [
    _scene("52-602-01-13", "§ 4", "нямат право", 1, "формулировка"),
    _scene("52-602-01-13", "§ 75", "парични", 1, "термин"),
    _scene("52-602-01-29", "§ 24", "51,13 евро", 2, "числа"),
]

data["compare"] = cmp_rows
data["eval"] = json.load(open(f"{B}/data/out/eval.json"))
blob = json.dumps(data, ensure_ascii=False)
home_blob = json.dumps({k: data[k] for k in ("heroes", "eval", "featured", "stats")}, ensure_ascii=False)   # the home page needs only a small part
for tpl, out, b in (("template.html", "sravnenie.html", blob), ("home_template.html", "index.html", home_blob)):
    html = open(f"{B}/web/{tpl}", encoding="utf-8").read().replace("/*DATA*/null", b)
    open(f"{B}/web/{out}", "w", encoding="utf-8").write(html)
print("ok", data["stats"])
