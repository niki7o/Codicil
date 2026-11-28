"""Scan bill ids sequentially (the committee lists miss bills), cache every bill, its files and its
second-reading reports. Public GET only, ~1 req/s, identifiable User-Agent, everything cached."""
import json, os, sys, time, urllib.request, urllib.error

ROOT = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
API = "https://www.parliament.bg/api/v1/"
UA = {"User-Agent": "Stowaway-hackathon-research (public GET, ~1 req/s)"}
for d in ("bill", "files", "stan"):
    os.makedirs(f"{ROOT}/{d}", exist_ok=True)
_last = 0.0

def get(url, binary=False):
    global _last
    w = 1.0 - (time.time() - _last)
    if w > 0: time.sleep(w)
    _last = time.time()
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        data = r.read()
    return data if binary else json.loads(data)

lo, hi = int(sys.argv[1]), int(sys.argv[2])
new = 0
for bid in range(lo, hi + 1):
    p = f"{ROOT}/bill/{bid}.json"
    if os.path.exists(p):
        d = json.load(open(p))
    else:
        try: d = get(f"{API}bill/{bid}")
        except Exception as e: print("ERR bill", bid, e, flush=True); continue
        json.dump(d, open(p, "w"), ensure_ascii=False)
    sign = d.get("L_Act_sign")
    if not sign or not sign.startswith("52-"): continue
    new += 1
    ns = sign.split("-")[0]
    for f in d.get("file_list", []):
        fp = f"{ROOT}/files/{f['FILENAME']}"
        if not os.path.exists(fp):
            try: open(fp, "wb").write(get(f"https://www.parliament.bg/bills/{ns}/{f['FILENAME']}", binary=True))
            except Exception as e: print("ERR file", f["FILENAME"], e, flush=True)
    for lst in ("stan_list2_1", "stan_list2"):
        for s in d.get(lst) or []:
            sp = f"{ROOT}/stan/{s['A_Cm_Stanid']}.json"
            if not os.path.exists(sp):
                try: json.dump(get(f"{API}com-stan/bg/{s['A_Cm_Stanid']}"), open(sp, "w"), ensure_ascii=False)
                except Exception as e: print("ERR stan", s["A_Cm_Stanid"], e, flush=True)
    if bid % 50 == 0: print("id", bid, "bills so far", new, flush=True)
print("done", new, flush=True)
