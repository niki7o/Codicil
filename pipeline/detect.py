"""First-pass detector: which other laws does each bill amend, and where.
Counts only paragraphs of the form '§ N. В <Закона за …|… кодекс|…> (…)' at line start."""
import csv, json, os, re

BASE = os.path.join(os.path.dirname(__file__), "..", "data")
TEXT = f"{BASE}/text"
BILLS = f"{BASE}/raw/bill"
OUT = f"{BASE}/out"
os.makedirs(OUT, exist_ok=True)

PZR = re.compile(r"^\s*(?:преходни\s+и\s+)?заключителн[аи]\s+разпоредби?\s*$", re.I)
PAR = re.compile(r"^\s*§\s*(\d+[а-я]?)\s*\.\s*(?:\([^)]*\)\s*)?В\s+(.+)$")
# Some extracted texts lose the automatic "§ N." numbering: after the transitional/final heading accept a bare "В <law>" line.
PAR_BARE = re.compile(r"^\s*()В\s+(.+)$")
LAWWORD = re.compile(r"закон|кодекс|конституци", re.I)

def is_law(nm):
    w = nm.split()
    if not w or not w[0][0].isupper(): return False
    if re.match(r"Конституци", w[0]): return True
    return any(re.match(r"(закон|кодекс)", x, re.I) for x in w[:4])

def law_name(rest):
    # name = text up to the first '(' , ' се ' , ':' , ' поради ' or ' и в ЗИД'. Not up to a comma: official names
    # contain commas ("Закон за защита на лицата, подаващи сигнали …", "Закон за признаване, изпълнение …").
    m = re.split(r"\s*\(|\s+се\s+|:|\s+поради\s+|\s+и\s+в\s+ЗИД", rest, maxsplit=1)[0].strip().rstrip(",")
    return m

def canon(name):
    n = re.sub(r"\s+", " ", name).strip(" .")
    n = re.sub(r"^Закона\b", "Закон", n)
    n = re.sub(r"^Кодекса\b", "Кодекс", n)
    n = re.sub(r"^Закон за изменение и допълнение на (?:Закона|Закон)\b", "Закон за изменение и допълнение на Закон", n)
    return n

def main_law(title):
    m = re.search(r"за (?:изменение и допълнение|изменение|допълнение|отмяна)\s+на\s+(.+?)(?:,\s*№|$)", title)
    return canon(m.group(1)) if m else None

rows = []
summary = []
for fn in sorted(os.listdir(BILLS)):
    d = json.load(open(f"{BILLS}/{fn}"))
    if not d.get("L_Act_sign"): continue
    sign = d["L_Act_sign"]
    tp = f"{TEXT}/{sign}.txt"
    title = d.get("L_ActL_title", "")
    rec = {"sign": sign, "title": title, "date": d.get("L_Act_date"), "dv": d.get("L_Act_dv_iss"),
           "has_text": os.path.exists(tp), "proposals": len(d.get("proposal_12_list", []))}
    if not rec["has_text"]:
        summary.append({**rec, "pzr": None, "laws": 0}); continue
    lines = open(tp).read().split("\n")
    pzr = max((i for i, l in enumerate(lines) if PZR.match(l)), default=None)
    found = []
    # bare "В <law> (обн. …" lines are trusted only where no numbered "§ N. В <law>" paragraph exists after the heading
    def _numbered_law(x):
        mm = PAR.match(x)
        return bool(mm) and is_law(law_name(mm.group(2)))
    bare_ok = pzr is not None and not any(_numbered_law(x) for x in lines[pzr:])
    for i, l in enumerate(lines):
        m = PAR.match(l)
        if not m and bare_ok and i > pzr and re.search(r"\((?:обн\.|ДВ)", l, re.I): m = PAR_BARE.match(l)
        if not m: continue
        nm = law_name(m.group(2))
        if not is_law(nm) or len(nm) > 250: continue
        found.append({"sign": sign, "par": ("§ " + m.group(1)) if m.group(1) else "(номерът не е в извлечения текст)", "law": canon(nm),
                      "in_pzr": pzr is not None and i > pzr,
                      "amending_act": nm.startswith("Закона за изменение") or nm.startswith("Закон за изменение"), "quote": l.strip()[:300]})
    main = main_law(title)
    for f in found: f["is_main_law"] = (main is not None and f["law"] == main)
    rows += found
    others = {f["law"] for f in found if f["in_pzr"] and not f["is_main_law"]}
    summary.append({**rec, "pzr": pzr, "main_law": main, "laws": len(others)})

json.dump(rows, open(f"{OUT}/amendments_candidates.json", "w"), ensure_ascii=False, indent=1)
with open(f"{OUT}/bills_summary.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["sign", "title", "date", "dv", "has_text", "proposals", "pzr", "main_law", "laws"], extrasaction="ignore")
    w.writeheader(); w.writerows(summary)
print("bills", len(summary), "with text", sum(s["has_text"] for s in summary), "candidates", len(rows))

# ---- bills.json for the API ----
def stage(d):
    act = d.get("activity", [])
    if d.get("L_Act_dv_iss"): return "promulgated"
    names = [(a.get("L_Act_St2_name"), a.get("L_Act_St_name")) for a in act]
    if ("зала второ гласуване", "приет") in names: return "second_vote_passed"
    if ("зала първо гласуване", "приет") in names: return "first_vote_passed"
    return "submitted"

by_bill = {}
for f in rows: by_bill.setdefault(f["sign"], []).append(f)
out = []
for fn in sorted(os.listdir(BILLS)):
    d = json.load(open(f"{BILLS}/{fn}"))
    if not d.get("L_Act_sign"): continue
    sign = d["L_Act_sign"]
    if sign.split("-")[1] != "602": continue
    s_ = next((x for x in summary if x["sign"] == sign), {})
    ns = sign.split("-")[0]
    files = [f["FILENAME"] for f in d.get("file_list", [])]
    am = [f for f in by_bill.get(sign, []) if f["in_pzr"] and not f["is_main_law"] and not f["amending_act"]]
    out.append({
        "sign": sign, "title": d.get("L_ActL_title"), "date": (d.get("L_Act_date") or "")[:10],
        "stage": stage(d), "dv": f"{d['L_Act_dv_iss']}/{d['L_Act_dv_year']}" if d.get("L_Act_dv_iss") else None,
        "mainLaw": s_.get("main_law"),
        "sponsors": [" ".join(x.get(k, "") for k in ("A_ns_MPL_Name1", "A_ns_MPL_Name2", "A_ns_MPL_Name3")).strip() for x in d.get("imp_list", [])],
        "source": f"https://www.parliament.bg/bills/{ns}/{files[0]}" if files else None,
        "hasText": s_.get("has_text", False),
        "passengers": [{"law": f["law"], "par": f["par"], "quote": f["quote"], "verified": False} for f in am],
        "proposals": [{"doc": p["RN_DOC"], "date": p["DAT_DOC"],
                       "by": [" ".join(x.get(k, "") for k in ("A_ns_MPL_Name1", "A_ns_MPL_Name2", "A_ns_MPL_Name3")).strip() for x in p.get("imp_list", [])],
                       "url": f"https://www.parliament.bg/bills/{ns}/{p['act_files'][0]['FILENAME']}" if p.get("act_files") else None}
                      for p in d.get("proposal_12_list", [])],
    })
json.dump(out, open(f"{OUT}/bills.json", "w"), ensure_ascii=False, indent=1)
print("bills.json", len(out), "bills,", sum(len(b["passengers"]) for b in out), "passenger records")
