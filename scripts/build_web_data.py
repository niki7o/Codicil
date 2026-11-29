"""Builds data/out/web.json (served by the API at /api/web) and web/public/data/web.json (offline copy) from the parsed reports (data/out, data/raw). Nothing here is typed by hand except
which units are shown and the two "thematically linked" notes, whose source is docs/EVIDENCE.md V.4.
Run: python3 scripts/build_web_data.py"""
import glob, hashlib, json, os, re

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = lambda p: json.load(open(os.path.join(B, p), encoding="utf-8"))
auto = J("data/out/auto_cases.json")
bills = {b["sign"]: b for b in J("data/out/bills.json")}
reports = [r for r in J("data/out/diff_all.json") if r["units"] and (r["bill"] or "").startswith("52-")]
by_stan = {str(r["stan"]): r for r in reports}
raw_bill = {}
for f in glob.glob(os.path.join(B, "data/raw/bill/*.json")):
    d = json.load(open(f, encoding="utf-8"))
    if d.get("L_Act_sign"): raw_bill[d["L_Act_sign"]] = d

def bill_url(sign): return f"https://www.parliament.bg/bg/bills/ID/{raw_bill[sign]['L_Act_id']}"
def report_url(stan): return f"https://www.parliament.bg/api/v1/com-stan/bg/{stan}"
def d_bg(iso): return f"{iso[8:10]}.{iso[5:7]}.{iso[0:4]}" if iso else None
def sha_report(stan):
    txt = json.load(open(os.path.join(B, f"data/raw/stan/{stan}.json"), encoding="utf-8")).get("A_Cm_Stan_text") or ""
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()
def shorten_dv(t):  # long lists of State Gazette issues are abbreviated and marked with an ellipsis
    return re.sub(r"\((?:обн|Обн)\.[^)]*\)", "(обн., ДВ …)", re.sub(r"\s+", " ", t))
def own_lines(lines):
    out = []
    for i, l in enumerate(lines):
        if i > 0 and re.match(r"^§\s*\d+[а-я]?\.", l): break
        out.append(l)
    return out
def proposer(p):
    who, _, route = p["proposers"].partition(", направено по реда на")
    return {"who": re.sub(r"^н\.п\.?\s*", "", who.strip(" :")), "route": ("по реда на" + route).strip(" :") if route else None, "no": p.get("number")}
def report_of(bill, date_prefix="2026"):
    rs = [r for r in reports if r["bill"] == bill and (r["date"] or "").startswith(date_prefix)]
    return max(rs, key=lambda r: r["date"])
def unit(r, label, decision=None):
    return next(u for u in r["units"] if u["label"] == label and (decision is None or u["decision"] == decision))
def diff_ops(u):
    return [[t, shorten_dv(x)] for t, x in u["diff"]]

EDITORIAL = {("заглавие:", "наименование:")}
def is_editorial(u):
    ch = [(o[0], o[1]) for o in u["diff"] if o[0] != "="]
    pairs = list(zip(ch[::2], ch[1::2]))
    return bool(pairs) and len(ch) % 2 == 0 and all(a[0] == "-" and b[0] == "+" and (a[1], b[1]) in EDITORIAL for a, b in pairs)

# ---------- the bill page: 52-602-01-13 ----------
SIGN = "52-602-01-13"
rb, r = raw_bill[SIGN], report_of(SIGN)
act = rb["activity"]
def stage_date(st2, st):
    return next((a["L_Act_St_date"] for a in act if a["L_Act_St2_name"] == st2 and a["L_Act_St_name"] == st), None)
c102 = unit(r, "нов § 102", "new")
p102 = c102["proposals"][0]
a102 = next(a for a in auto if a["bill"] == SIGN and a["committeeParagraph"] == "102")
rewritten = [u for u in r["units"] if u["decision"] == "rewritten" and u["diff"]]
editorial = [u["label"] for u in rewritten if is_editorial(u)]
def summary_unit(u, kind):
    return {"label": u["label"], "kind": kind, "decision": u["decision"], "diff": diff_ops(u),
            "billText": [shorten_dv(x) for x in u["billText"]], "committeeText": [shorten_dv(x) for x in u["committeeText"]],
            "proposals": [proposer(p) | {"stance": p.get("stance"), "decision": p.get("decision")} for p in u["proposals"]],
            "changes": sum(1 for o in u["diff"] if o[0] != "=")}
bill = {
    "sign": SIGN, "title": rb["L_ActL_title"], "url": bill_url(SIGN),
    "pdf": f"https://www.parliament.bg/bills/52/{rb['file_list'][0]['FILENAME']}" if rb.get("file_list") else None,
    "committee": next((x["A_ns_CL_value"] for x in rb["dist_list"] if x["L_Act_DTL_value"] == "водеща"), None),
    "stages": [
        {"name": "Внесен", "date": d_bg(rb["L_Act_date"][:10])},
        {"name": "Първо гласуване", "date": d_bg(stage_date("зала първо гласуване", "приет"))},
        {"name": "Доклад за второ гласуване", "date": d_bg(r["date"])},
        {"name": "Второ гласуване", "date": d_bg(stage_date("зала второ гласуване", "приет") or (rb["L_Act_date2"] or "")[:10])},
        {"name": "Обнародван", "date": None, "dv": f"ДВ бр. {rb['L_Act_dv_iss']}/{rb['L_Act_dv_year']}" if rb.get("L_Act_dv_iss") else None},
    ],
    "report": {"stan": r["stan"], "date": d_bg(r["date"]), "url": report_url(r["stan"]), "sha": sha_report(r["stan"]),
               "units": len(r["units"]), "unparsed": r["unparsedCount"],
               "counts": {k: sum(1 for u in r["units"] if u["decision"] == k) for k in ("supported", "rewritten", "new", "dropped")}},
    "s102": {"label": "§ 102", "kind": "law", "law": c102["otherLawsAddedByCommittee"][0],
             "committeeText": [shorten_dv(x) for x in own_lines(c102["committeeText"])],
             "proposal": proposer(p102) | {"decision": p102.get("decision"), "text": [shorten_dv(x) for x in p102["text"]]},
             "vote": a102["vote"], "block": a102["blockVote"], "stenogram": a102["stenogramUrl"],
             "plenaryQuote": a102["quote"]},
    "s4": summary_unit(unit(r, "§ 4", "rewritten"), "rewrite"),
    "s75": summary_unit(unit(r, "§ 75", "rewritten"), "rewrite"),
    "editorial": editorial,
    "proposals": [proposer(p) | {"label": re.sub(r"^нови? ", "", u["label"]), "isNew": u["decision"] == "new", "stance": p.get("stance"), "decision": p.get("decision")}
                  for u in r["units"] for p in u["proposals"]],
    "otherRewritten": [{"label": u["label"], "changes": sum(1 for o in u["diff"] if o[0] != "="),
                        "proposer": proposer(u["proposals"][0])["who"] if u["proposals"] else None}
                       for u in rewritten if u["label"] not in editorial and u["label"] not in ("§ 4", "§ 75")],
}

# ---------- the signals list: laws added between readings (auto_cases), plus three rewritten units ----------
LINKED = {("52-602-01-29", "37"): "Тематично свързано със законопроекта: разрешението за продължително пребиваване по чл. 24б от Закона за чужденците.",
          ("52-602-01-29", "38"): "Тематично свързано със законопроекта: Регламент (ЕС) 2024/1356 за скрининг на граждани на трети държави на външните граници."}
UNDER_REVIEW = {("52-602-01-19", "44")}   # docs/FACTS.md "Under review — do not show"
signals = []
for a in auto:
    if (a["bill"], a["committeeParagraph"]) in UNDER_REVIEW: continue
    stan = a["reportUrl"].rstrip("/").split("/")[-1]
    rr = by_stan.get(stan)
    law = sorted(a["addedLaws"], key=len)[0]
    nu = next((u for u in (rr["units"] if rr else []) if u["decision"] == "new" and re.sub(r"^нови? ", "", u["label"]) == f"§ {a['committeeParagraph']}"), None)
    whos = list(dict.fromkeys(proposer(p)["who"] for p in nu["proposals"])) if nu and nu["proposals"] else []
    whos = [w for w in whos if not any(o != w and o.startswith(w) for o in whos)]   # "Петър Тодоров" is inside "Петър Тодоров и гр.н.п."
    signals.append({"id": f"{a['bill']}-p{a['committeeParagraph']}", "bill": a["bill"], "billTitle": a["billTitle"], "billUrl": bill_url(a["bill"]),
                    "label": f"§ {a['committeeParagraph']}", "law": law, "type": "law",
                    "who": "; ".join(whos) if whos else (proposer({"proposers": a["proposers"]})["who"] if a["proposers"] else None),
                    "reportDate": d_bg(rr["date"]) if rr else None, "reportIso": rr["date"] if rr else "", "reportUrl": a["reportUrl"],
                    "status": a["status"], "vote": a["vote"], "block": a["blockVote"], "stenogram": a["stenogramUrl"],
                    "linked": LINKED.get((a["bill"], a["committeeParagraph"]))})
for lbl in ("§ 4", "§ 75"):
    u = unit(r, lbl, "rewritten")
    signals.append({"id": f"{SIGN}-{lbl.replace('§ ', 'p')}", "bill": SIGN, "billTitle": rb["L_ActL_title"], "billUrl": bill_url(SIGN), "label": lbl,
                    "law": "Закон за кредитните институции", "type": "rewrite", "who": proposer(u["proposals"][0])["who"] if u["proposals"] else None,
                    "reportDate": d_bg(r["date"]), "reportIso": r["date"], "reportUrl": report_url(r["stan"]), "status": "committee",
                    "changes": sum(1 for o in u["diff"] if o[0] != "="), "linked": None})
rbud = report_of("52-602-01-19")
pbud = next(p for u in rbud["units"] for p in u["proposals"] if p.get("number") == "52-654-04-63")
signals.append({"id": "52-602-01-19-p16", "bill": "52-602-01-19", "billTitle": raw_bill["52-602-01-19"]["L_ActL_title"], "billUrl": bill_url("52-602-01-19"),
                "label": "чл. 16", "law": "Закон за държавния бюджет на Република България за 2026 г.", "type": "numbers",
                "who": proposer(pbud)["who"], "no": "52-654-04-63", "reportDate": d_bg(rbud["date"]), "reportIso": rbud["date"],
                "reportUrl": report_url(rbud["stan"]), "status": "committee", "linked": None,
                "quote": [re.sub(r"\s+", " ", x) for x in pbud["text"]], "decision": pbud.get("decision")})
signals.sort(key=lambda s: s["reportIso"], reverse=True)

def sha_file(path):
    with open(os.path.join(B, path), "rb") as f: return hashlib.sha256(f.read()).hexdigest()
def sha_sten(i):
    d = json.load(open(os.path.join(B, f"data/raw/sten/{i}.json"), encoding="utf-8"))
    return hashlib.sha256((d.get("Pl_Sten_body") or "").encode("utf-8")).hexdigest(), d.get("Pl_Sten_date")
bill["pdfSha"] = sha_file(f"data/raw/files/{SIGN}.pdf")
_s = bill["s102"]["stenogram"].rstrip("/").split("/")[-1]
bill["stenogram"] = {"id": _s, "url": bill["s102"]["stenogram"], "sha": sha_sten(_s)[0], "date": d_bg((sha_sten(_s)[1] or "")[:10])}
# AI summaries for the three compared paragraphs: current prompt only, summary gate passed, AI verdict "accepted",
# and none that use the prompt's internal "А/Б" labels (pipeline/ai_changes.py hides those too). Later answers win.
AI_PROMPT = "sum-v6"
_ai = {}
for line in open(os.path.join(B, "data", "ai", "summaries.jsonl"), encoding="utf-8"):
    r = json.loads(line)
    if (r.get("bill") == SIGN and r.get("prompt") == AI_PROMPT and (r.get("gate") or {}).get("passed")
            and (r.get("ai_flags") or {}).get("status") == "accepted" and r.get("summary")
            and not re.search(r"(?<![\w])[АБ](?![\w])", r["summary"])):
        _ai[r["label"]] = {"summary": r["summary"], "label": r["label_ui"], "model": r["model"], "prompt": r["prompt"]}
for key, label in (("s102", "нов § 102"), ("s4", "§ 4"), ("s75", "§ 75")):
    bill[key]["ai"] = _ai.get(label)
ev = J("data/out/eval.json")
data = {"dataDate": "28.11.2026", "bill": bill, "signals": signals, "eval": ev,
        "billsMain": {s: {"title": raw_bill[s]["L_ActL_title"], "url": bill_url(s), "dv": bills[s]["dv"] if s in bills else None} for s in sorted({x["bill"] for x in signals})}}
data["_comment"] = "Generated by scripts/build_web_data.py from data/out and data/raw. Do not edit by hand."
# data/out/web.json is what the API serves (/api/web); web/public/data/web.json is the saved copy the app falls back to.
blob = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
for out in (os.path.join(B, "data", "out", "web.json"), os.path.join(B, "web", "public", "data", "web.json")):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(blob)
print("ok", len(signals), "signals;", "editorial", editorial, "; other rewritten", len(bill["otherRewritten"]))
