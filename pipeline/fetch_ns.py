"""List bills of an earlier National Assembly via committee ids (com-acts works for old committee ids),
then cache bill JSON and second-reading reports. Public GET, ~1 req/s."""
import json, os, sys, time, urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
API = "https://www.parliament.bg/api/v1/"
UA = {"User-Agent": "Stowaway-hackathon-research (public GET, ~1 req/s)"}
for d in ("acts", "bill", "stan"): os.makedirs(f"{ROOT}/{d}", exist_ok=True)
_last = 0.0
def get(url):
    global _last
    w = 1.0 - (time.time() - _last)
    if w > 0: time.sleep(w)
    _last = time.time()
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())

lo, hi, ns = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
bills = {}
for cid in range(lo, hi + 1):
    p = f"{ROOT}/acts/{cid}.json"
    if os.path.exists(p): lst = json.load(open(p))
    else:
        try: lst = get(f"{API}com-acts/bg/{cid}/1")
        except Exception as e: print("ERR com", cid, e, flush=True); continue
        json.dump(lst, open(p, "w"), ensure_ascii=False)
    for a in lst:
        if a.get("L_Act_sign", "").startswith(ns + "-"): bills[a["L_Act_id"]] = a
print("committee scan done:", len(bills), "bills of NS", ns, flush=True)
for i, bid in enumerate(bills, 1):
    p = f"{ROOT}/bill/{bid}.json"
    if os.path.exists(p): d = json.load(open(p))
    else:
        try: d = get(f"{API}bill/{bid}")
        except Exception as e: print("ERR bill", bid, e, flush=True); continue
        json.dump(d, open(p, "w"), ensure_ascii=False)
    for lst in ("stan_list2_1", "stan_list2"):
        for s in d.get(lst) or []:
            sp = f"{ROOT}/stan/{s['A_Cm_Stanid']}.json"
            if not os.path.exists(sp):
                try: json.dump(get(f"{API}com-stan/bg/{s['A_Cm_Stanid']}"), open(sp, "w"), ensure_ascii=False)
                except Exception as e: print("ERR stan", s["A_Cm_Stanid"], e, flush=True)
    if i % 25 == 0: print(i, "/", len(bills), flush=True)
print("done", flush=True)
