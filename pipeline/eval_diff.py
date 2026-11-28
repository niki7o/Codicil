"""Held-out evaluation of diffreport.py. Rules were developed on 2026 reports (52nd Assembly); 2025 (51st) is the test set."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from diffreport import clean, BASE
d = json.load(open(f"{BASE}/out/diff_all.json"))
def second(r):
    L = clean(json.load(open(f"{BASE}/raw/stan/{r['stan']}.json")).get("A_Cm_Stan_text") or "")
    return bool(re.search(r"Второ гласуване|Проект!?", " ".join(L[:15])))
EV = {}
for y in ("2026", "2025"):
    R = [r for r in d if (r["date"] or "").startswith(y) and second(r)]
    dec = sum(r["decisionLines"] for r in R); pl = sum(r["placed"] for r in R)
    nou = sum(1 for r in R if not r["units"])
    rw = [u for r in R for u in r["units"] if u["decision"] in ("rewritten", "new")]
    rwno = sum(1 for u in rw if not u["committeeText"])
    EV[y] = {"reports": len(R), "noUnits": nou, "decisionLines": dec, "placed": pl}
    print(f"{y}: second-reading reports {len(R)}, with no units parsed {nou}, decision lines {dec}, placed {pl} ({100*pl/max(dec,1):.0f}%), rewritten/new units {len(rw)} of which no committee text {rwno}")

# structural consistency of rewritten units: bill text must start with the unit's own number, committee text with a unit number
def n(l):
    m = re.match(r"^(?:§|Чл\.)\s*(\d+[а-я]?)\.", l); return m.group(1) if m else None
for y in ("2026", "2025"):
    U = [u for r in d if (r["date"] or "").startswith(y) for u in r["units"] if u["decision"] == "rewritten" and u["committeeText"] and u["billText"]]
    def good(u):
        lab = re.search(r"\d+[а-я]?", u["label"]); return bool(lab) and n(u["billText"][0]) == lab.group(0) and n(u["committeeText"][0]) is not None
    EV[y].update({"rewritten": len(U), "consistent": sum(good(u) for u in U)})
    print(f"{y}: rewritten units {len(U)}, structurally consistent {sum(good(u) for u in U)} ({100*sum(good(u) for u in U)/max(len(U),1):.0f}%)")

json.dump(EV, open(f"{BASE}/out/eval.json", "w"), indent=1)
