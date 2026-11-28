"""Parse second-reading committee reports: every 'Предложение на ... (№ ...)' block, the laws it adds
('§ N. В Закона за …' / 'Създават се нови § …'), and the committee's position."""
import glob, html, json, os, re

BASE = os.path.join(os.path.dirname(__file__), "..", "data")
LAW = re.compile(r"^[„\"“]?\s*§\s*[\w.…\- ]{0,12}?\.?\s*(?:\([^)]*\)\s*)?В\s+((?:Закона|Закон|Кодекса|Кодекс|[А-Я][\w-]+ (?:закон|кодекс))[^(:]{2,200}?)\s*(?:\(|се\s|:)")
PROP = re.compile(r"^Предложение (?:на|от)\b(.*?)(?:\(№\s*([\d-]+)\))?\s*:?\s*$")

def clean(t):
    t = html.unescape(re.sub(r"<br\s*/?>", "\n", t)); t = re.sub(r"<[^>]+>", "", t)
    return [l.strip() for l in re.sub(r"[ \t]+", " ", t).split("\n") if l.strip()]

# map stan id -> bill sign
stan_bill = {}
for f in glob.glob(f"{BASE}/raw/bill/*.json"):
    d = json.load(open(f))
    for lst in ("stan_list2_1", "stan_list2"):
        for s in d.get(lst) or []:
            stan_bill[s["A_Cm_Stanid"]] = d.get("L_Act_sign")

def canon(n):
    n = re.sub(r"\s+", " ", n).strip(" .")
    n = re.sub(r"^Закона\b", "Закон", n); n = re.sub(r"^Кодекса\b", "Кодекс", n)
    return n

# laws the bill itself already amends (government bills: from bills.json)
inbill = {}
bj = f"{BASE}/out/bills.json"
if os.path.exists(bj):
    for b in json.load(open(bj)):
        if b["hasText"]: inbill[b["sign"]] = {canon(p["law"]) for p in b["passengers"]} | ({canon(b["mainLaw"])} if b.get("mainLaw") else set())

def stance(d):
    if "недопустимост" in d: return "inadmissible"
    if "не подкрепя" in d: return "rejected"
    if "оттеглено" in d: return "withdrawn"
    if "подкрепя" in d or "предлага да се създа" in d: return "supported"
    return "unclear"

out = []
for f in glob.glob(f"{BASE}/raw/stan/*.json"):
    sid = int(os.path.basename(f)[:-5]); d = json.load(open(f))
    L = clean(d.get("A_Cm_Stan_text") or "")
    heads = [i for i, l in enumerate(L) if l.startswith(("Предложение на", "Предложение от"))]
    for k, h in enumerate(heads):
        end = heads[k + 1] if k + 1 < len(heads) else len(L)
        block = L[h:end]
        m = PROP.match(block[0])
        # take only until the next report section heading 'Комисията подкрепя текста на вносителя за'
        laws = [LAW.match(x).group(1).strip() for x in block if LAW.match(x)]
        dec = next((x for x in block[1:] if x.startswith("Комисията") or "оттеглено" in x), "")
        laws = sorted({canon(l) for l in laws})
        known = inbill.get(stan_bill.get(sid))
        head = " ".join(block[:4])
        creates = bool(re.search(r"(Създава се|Създават се|Да се създаде|Да се създадат)[^.]{0,40}§", head))
        if known is not None: new = [l for l in laws if l not in known]
        else: new = laws if creates else []   # no bill text: rely on 'creates a new §' wording
        out.append({"bill": stan_bill.get(sid), "stance": stance(dec), "new_laws": new, "bill_known": known is not None, "creates_new_par": creates, "stan": sid, "date": d.get("A_Cm_Stan_date"),
                    "proposers": (m.group(1).strip(" :") if m else block[0])[:300],
                    "proposal": m.group(2) if m else None, "laws": laws,
                    "decision": dec[:120], "line": h})
json.dump(out, open(f"{BASE}/out/report_proposals.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "proposal blocks;", sum(1 for o in out if o["laws"]), "add a law")
