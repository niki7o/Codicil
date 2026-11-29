"""Slow, polite check of promulgated State Gazette texts (dv.parliament.bg) for the committee-supported
additions. One request every 3 s; stops at the first non-200 / block page. Pages are cached."""
import html, json, os, re, sys, time, urllib.request, urllib.error

BASE = os.path.join(os.path.dirname(__file__), "..", "data")
CACHE = f"{BASE}/raw/dv"; os.makedirs(CACHE, exist_ok=True)
UA = {"User-Agent": "Stowaway-hackathon-research (public GET, slow)"}
_last = 0.0
class Blocked(Exception): pass

def page(idmat, full=False):
    p = f"{CACHE}/{idmat}.txt"
    if os.path.exists(p) and not full: return open(p).read()
    global _last
    w = 3.0 - (time.time() - _last)
    if w > 0: time.sleep(w)
    _last = time.time()
    try:
        r = urllib.request.urlopen(urllib.request.Request(
            f"https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat={idmat}", headers=UA), timeout=60).read()
    except urllib.error.HTTPError as e:
        raise Blocked(f"HTTP {e.code} at idMat {idmat}")
    s = r.decode("utf-8", "replace")
    if "Server Unavailable" in s[:3000]: raise Blocked(f"block page at idMat {idmat}")
    s = html.unescape(re.sub(r"(?is)<(script|style).*?</\1>", "", s)); s = re.sub(r"<[^>]+>", "\n", s)
    t = "\n".join(x.strip() for x in s.split("\n") if x.strip())
    open(p, "w").write(t); return t

def issue_of(idmat):
    t = page(idmat)
    m = re.search(r"брой:\s*(\d+),\s*от дата\s*([\d.]+)", t)
    return int(m.group(1)) if m else None

def title_of(idmat):
    L = page(idmat).split("\n")
    i = next((i for i, l in enumerate(L) if l.startswith("брой:")), None)
    return L[i + 1] if i is not None and i + 1 < len(L) else ""

# (issue, title keyword, phrases that must appear as a paragraph, label)
CASES = [
    (67, "кредитните институции", [r"^§\s*\d+\.\s*В Кодекса за социално осигуряване"], "52-602-01-13 Social Security Code"),
    (66, "Министерството на вътрешните работи", [r"^§\s*\d+\.\s*В Закона за защита на лица, застрашени"], "52-602-01-6 persons-endangered act"),
    (52, "събирането на приходи", [r"^§\s*3\.\s*В Кодекса за социално осигуряване", r"22ш"], "52-654-01-44 pensions (SSC)"),
    (104, "енергията от възобновяеми", [r"^§\s*\d+\.\s*В Закона за ограничаване (на )?изменението на климата"], "52-602-01-22 climate act"),
]
# anchors: idMat -> issue, found earlier by probing
anchors = {242520: 36, 243780: 51, 243700: 52, 244095: 57, 244410: 62, 245041: 69}
results = []
try:
    for issue, kw, pats, label in CASES:
        lo = max((k for k, v in anchors.items() if v < issue), default=240000)
        hi = min((k for k, v in anchors.items() if v > issue), default=lo + 6000)
        found = None
        for _ in range(16):                      # binary search for any material of this issue
            mid = (lo + hi) // 2; n = issue_of(mid)
            if n is None: mid += 1; n = issue_of(mid)
            if n is None: break
            anchors[mid] = n
            if n < issue: lo = mid
            elif n > issue: hi = mid
            else: found = mid; break
        r = {"case": label, "issue": issue, "found_issue_id": found, "law_id": None, "checks": {}}
        if found:
            for i in range(found - 45, found + 46):  # look for the law among the issue's materials
                if i in anchors and anchors[i] != issue: continue
                if kw.lower() in title_of(i).lower() and title_of(i).lower().startswith("закон"):
                    r["law_id"] = i; break
        if r["law_id"]:
            L = page(r["law_id"]).split("\n")
            for pat in pats: r["checks"][pat] = [l[:200] for l in L if re.search(pat, l)][:2]
        results.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
    status = "FINISHED"
except Blocked as e:
    status = f"BLOCKED: {e}"
json.dump(results, open(f"{BASE}/out/adoption_check.json", "w"), ensure_ascii=False, indent=1)
print(status, flush=True)
