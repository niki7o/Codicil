"""Parse second-reading committee reports: every 'Предложение на ... (№ ...)' block, the laws it adds
('§ N. В Закона за …' / 'Създават се нови § …'), and the committee's position."""
import glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lawrefs import amendments   # the shared strict "changes another law" rule; mentions are not counted

BASE = os.path.join(os.path.dirname(__file__), "..", "data")
PROP = re.compile(r"^Предложение на\b(.*?)(?:\(№\s*([\d-]+)\))?\s*:?\s*$")

def clean(t):
    t = html.unescape(re.sub(r"<br\s*/?>", "\n", t)); t = re.sub(r"<[^>]+>", "", t)
    return [l.strip() for l in re.sub(r"[ \t]+", " ", t).split("\n") if l.strip()]

# map stan id -> bill sign
stan_bill = {}
for f in glob.glob(f"{BASE}/raw/bill/*.json"):
    d = json.load(open(f))
    for lst in ("stan_list2_1",):     # final reports only; stan_list2 holds drafts (see diffreport.FINAL_LISTS)
        for s in d.get(lst) or []:
            stan_bill[s["A_Cm_Stanid"]] = d.get("L_Act_sign")

def canon(n):
    n = re.sub(r"\s+", " ", n).strip(" .")
    n = re.sub(r"^Закона\b|^Законът\b", "Закон", n); n = re.sub(r"^Кодекса\b|^Кодексът\b", "Кодекс", n)
    return n

# laws the bill itself already amends (government bills: from bills.json)
inbill = {}
bj = f"{BASE}/out/bills.json"
if os.path.exists(bj):
    _all = json.load(open(bj)); _by = {b["sign"]: b for b in _all}
    def _laws(b):
        # passengers (after the ПЗР heading) + main law + any numbered amending paragraph in the body
        s = {canon(p["law"]) for p in b["passengers"]} | ({canon(b["mainLaw"])} if b.get("mainLaw") else set())
        tp = f"{BASE}/text/{b['sign']}.txt"
        if os.path.exists(tp): s |= {canon(a["name"]) for a in amendments(open(tp, encoding="utf-8").read().split("\n"))}
        return s
    for b in _all:
        merged = b.get("mergedFrom") or []
        if merged:
            # consolidated bill: the baseline is the original bills it was built from, and only when all have text
            origs = [_by.get(x.get("sign")) for x in merged]
            if all(o and o["hasText"] for o in origs):
                inbill[b["sign"]] = set().union(*(_laws(o) for o in origs))
        elif b["hasText"]:
            inbill[b["sign"]] = _laws(b)

def stance(d):
    if "недопустимост" in d: return "inadmissible"
    if "не подкрепя" in d: return "rejected"
    if "оттеглено" in d: return "withdrawn"
    if "подкрепя" in d or "предлага да се създа" in d: return "supported"
    return "unclear"

out = []
for f in glob.glob(f"{BASE}/raw/stan/*.json"):
    sid = int(os.path.basename(f)[:-5])
    if sid not in stan_bill: continue      # a cached draft report: not a committee decision
    d = json.load(open(f))
    L = clean(d.get("A_Cm_Stan_text") or "")
    heads = [i for i, l in enumerate(L) if l.startswith("Предложение на")]
    for k, h in enumerate(heads):
        end = heads[k + 1] if k + 1 < len(heads) else len(L)
        block = L[h:end]
        m = PROP.match(block[0])
        # take only until the next report section heading 'Комисията подкрепя текста на вносителя за'
        laws = [a["name"] for a in amendments(block)]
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
