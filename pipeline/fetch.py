"""Fetch all bills of the 52nd National Assembly from the public parliament.bg API.
GET only, ~1 req/s, identifiable User-Agent, everything cached under data/raw/."""
import json, os, sys, time, urllib.request, urllib.error

ROOT = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
API = "https://www.parliament.bg/api/v1/"
UA = {"User-Agent": "Stowaway-hackathon-research (public GET, ~1 req/s)"}
os.makedirs(os.path.join(ROOT, "bill"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "files"), exist_ok=True)
_last = 0.0

def get(url, binary=False):
    global _last
    wait = 1.0 - (time.time() - _last)
    if wait > 0: time.sleep(wait)
    _last = time.time()
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if binary else json.loads(data)

def cached_json(path, url):
    if os.path.exists(path):
        return json.load(open(path))
    d = get(url)
    json.dump(d, open(path, "w"), ensure_ascii=False)
    return d

committees = cached_json(f"{ROOT}/committees.json", API + "coll-list/bg/3")
bills = {}
for c in committees:
    lst = cached_json(f"{ROOT}/acts_{c['A_ns_C_id']}.json", f"{API}com-acts/bg/{c['A_ns_C_id']}/1")
    for a in lst:
        bills[a["L_Act_id"]] = a
print(len(committees), "committees,", len(bills), "unique bills", flush=True)

for i, (bid, a) in enumerate(bills.items(), 1):
    d = cached_json(f"{ROOT}/bill/{bid}.json", f"{API}bill/{bid}")
    ns = d["L_Act_sign"].split("-")[0]
    for f in d.get("file_list", []):
        fn = f["FILENAME"]
        p = f"{ROOT}/files/{fn}"
        if os.path.exists(p): continue
        try:
            open(p, "wb").write(get(f"https://www.parliament.bg/bills/{ns}/{fn}", binary=True))
        except urllib.error.HTTPError as e:
            print("ERR", fn, e.code, flush=True)
    if i % 25 == 0: print(i, "/", len(bills), flush=True)
print("done", flush=True)
