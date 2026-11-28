"""Fully automatic chain, no human step: final committee report -> proposals that add ANOTHER law ->
plenary second-reading vote (stenogram) -> status with the quoted vote line.
Everything it prints is a quote from a primary document plus its URL; nothing is written by a person.
Public GET only, 1 request/s, cache in data/raw/."""
import glob, html, json, os, re, time, urllib.request

BASE = os.path.join(os.path.dirname(__file__), "..", "data")
UA = {"User-Agent": "Stowaway-hackathon-research (public GET, ~1 req/s)"}
API = "https://www.parliament.bg/api/v1"
_last = [0.0]

def get(kind, id_):
    p = f"{BASE}/raw/{kind}/{id_}.json"
    if os.path.exists(p) and os.path.getsize(p) > 2: return json.load(open(p))
    w = 1.0 - (time.time() - _last[0])
    if w > 0: time.sleep(w)
    _last[0] = time.time()
    url = {"stan": f"{API}/com-stan/bg/{id_}", "sten": f"{API}/pl-sten/{id_}"}[kind]
    try: raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
    except Exception: return None
    os.makedirs(os.path.dirname(p), exist_ok=True)
    try: d = json.loads(raw)
    except Exception: return None
    json.dump(d, open(p, "w"), ensure_ascii=False); return d

def text(t):
    t = html.unescape(re.sub(r"<br\s*/?>", "\n", t or "")); t = re.sub(r"<[^>]+>", "", t)
    return [re.sub(r"\s+", " ", l).strip() for l in t.split("\n") if l.strip()]

VOTE = re.compile(r"Гласували\s+(\d+)\s+народни представители:\s*за\s+(\d+),\s*против\s+(\d+),\s*въздържали се\s+(\d+|няма)")
OK = re.compile(r"Предложението е прието|Предложенията са приети|Законът е приет")
NO = re.compile(r"Предложението не е прието|Предложенията не са приети")

def sten_ids_for(d):
    """All stenogram ids of the second reading; if the record gives none, find the sitting by the date of 'приет'."""
    ids = []
    for a in d.get("activity", []):
        if "второ" in a["L_Act_St2_name"] and a["Pl_Sten_id"] and a["Pl_Sten_id"] not in ids: ids.append(a["Pl_Sten_id"])
    if ids: return ids
    dates = {a["L_Act_St_date"] for a in d.get("activity", []) if "второ" in a["L_Act_St2_name"]}
    return [i for dt in sorted(dates) for i in sten_by_date(dt)]

_anchor = None
def sten_by_date(dt):
    """Stenogram ids rise with the date. Take the nearest known id from any bill record and walk forward (cached)."""
    global _anchor
    if _anchor is None:
        _anchor = {}
        for f in glob.glob(f"{BASE}/raw/bill/*.json"):
            for a in json.load(open(f)).get("activity", []):
                if a["Pl_Sten_id"]: _anchor[a["Pl_Sten_id"]] = a["L_Act_St_date"]
    below = [i for i, x in _anchor.items() if x < dt]
    i = max(below) + 1 if below else min(_anchor)
    res = []
    for _ in range(12):
        d = get("sten", i)
        if d is None: break
        sd = (d.get("Pl_Sten_date") or "")[:10]
        if sd == dt: res.append(i)
        elif sd > dt: break
        i += 1
    return res

def plenary_status(par, sten):
    """Find the vote that covers the committee's new § par. Returns (status, quote, vote, block_vote)."""
    L = text(sten.get("Pl_Sten_body"))
    if len(" ".join(L)) < 2000: return "stenogram_not_published", None, None, None
    n = re.escape(par)
    pat = re.compile(rf"(?:създаване(?:то)? на (?:нов )?(?:§\s*\d+[а-я]?\s*(?:,|и)\s*)*§\s*{n}\b|нов(?:и)? (?:§\s*\d+[а-я]?\s*(?:,|и)\s*)*§\s*{n}\b)[^.]{{0,200}}?(?:предложение на (?:Комисията|н\.п\.|народния)|редакция на Комисията|предложение на комисията)", re.I)
    for i, l in enumerate(L):
        for m in pat.finditer(l):
            window = " ".join(L[i:i + 4]); v = VOTE.search(window)
            if not v: continue
            after = window[v.end():v.end() + 120]
            block = len(re.findall(r"§\s*\d+", l)) > 2
            st = "adopted_plenary" if OK.search(after) else "rejected_plenary" if NO.search(after) else "unknown"
            q = l[max(0, m.start() - 60):m.end() + 40] + " … " + v.group(0) + " " + (OK.search(after) or NO.search(after) or re.search("", after)).group(0)
            return st, q, {"present": int(v.group(1)), "for": int(v.group(2)), "against": int(v.group(3)),
                           "abstained": 0 if v.group(4) == "няма" else int(v.group(4))}, block
    return "vote_line_not_found", None, None, None

def main():
    props = json.load(open(f"{BASE}/out/report_proposals.json"))
    bills = {}
    for f in glob.glob(f"{BASE}/raw/bill/*.json"):
        d = json.load(open(f)); bills[d.get("L_Act_sign")] = d
    final_ids = {s["A_Cm_Stanid"]: sign for sign, d in bills.items() for s in (d.get("stan_list2_1") or [])}
    out = []
    for p in props:
        p["new_laws"] = [l for l in p["new_laws"] if not re.match(r"Закон за (?:изменение|допълнение)", l)]
        if p["stan"] not in final_ids or p["stance"] != "supported" or not p["new_laws"]: continue
        if not p["bill"].startswith("52-"): continue
        d = bills[p["bill"]]; rep = get("stan", p["stan"])
        L = text(rep["A_Cm_Stan_text"]); blk = L[p["line"]:p["line"] + 60]
        nxt = next((j for j, x in enumerate(blk[1:], 1) if x.startswith(("Предложение на", "Предложение от"))), len(blk))
        blk = blk[:nxt]
        m = next((re.search(r"(?:създаде|създадат)[^§]*§\s*(\d+[а-я]?)", x) for x in blk if re.search(r"(?:създаде|създадат)[^§]*§\s*\d", x)), None)
        par = m.group(1) if m else None
        sids = sten_ids_for(d); sid = None
        status = vote = quote = block = None
        if not par: status = "no_committee_paragraph_number"
        elif not sids: status = "no_stenogram_id"
        else:
            for sid in sids:
                sten = get("sten", sid)
                status, quote, vote, block = plenary_status(par, sten) if sten else ("stenogram_unavailable", None, None, None)
                if status in ("adopted_plenary", "rejected_plenary", "unknown"): break
        out.append({"bill": p["bill"], "billTitle": d["L_ActL_title"], "addedLaws": p["new_laws"], "proposers": p["proposers"],
                    "proposal": p["proposal"], "committeeParagraph": par, "reportUrl": f"{API}/com-stan/bg/{p['stan']}",
                    "stenogramUrl": f"{API}/pl-sten/{sid}" if sid else None, "status": status, "quote": quote, "vote": vote,
                    "blockVote": block, "automatic": True})
    # the same proposal can appear twice (committee text + proposal block); keep the entry that has a paragraph number
    best = {}
    for o in out:
        k = (o["bill"], tuple(o["addedLaws"]))
        if k not in best or (o["committeeParagraph"] and not best[k]["committeeParagraph"]): best[k] = o
    out = list(best.values())
    json.dump(out, open(f"{BASE}/out/auto_cases.json", "w"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(out), "candidates;", dict(Counter(o["status"] for o in out)))

if __name__ == "__main__": main()
