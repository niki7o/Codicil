"""Download bills (законопроекти) and adopted laws (закони) from parliament.bg.

Bills are listed with the monthly archive (archive-period/bg/L_Acts/{year}/{month}/1/0), which returns the
ids of exactly the bills filed that month, so no ids are scanned blindly. For each bill it caches:
  data/raw/bill/{id}.json   bill details (sign, title, dates, stages, State Gazette fields)
  data/raw/files/{name}     the bill text as submitted (file_list: docx / rtf / pdf)
                            and, once adopted, the text of the law (static_file, static_file_rtf)
Committee reports are not downloaded unless --reports is given (then: data/raw/stan/{id}.json, the FINAL
second-reading reports from stan_list2_1; the drafts in stan_list2 are skipped). Public GET only, ~1 req/s, identifiable User-Agent, everything cached: a re-run skips what exists.

Usage: python3 pipeline/fetch_all.py [--since YYYY-MM] [--until YYYY-MM] [--reports]
  --since    first month (default 2025-01)       --until   last month (default: this month)
  --reports  also download second-reading committee reports (needed by diffreport.py / reports.py)"""
import argparse, datetime, json, os, time, urllib.request, urllib.error
from urllib.parse import quote

ROOT = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
API = "https://www.parliament.bg/api/v1/"
UA = {"User-Agent": "Codicil-hackathon-research (public GET, ~1 req/s)"}
_last = 0.0

def get(url, binary=False):
    global _last
    w = 1.0 - (time.time() - _last)
    if w > 0: time.sleep(w)
    _last = time.time()
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        data = r.read()
    return data if binary else json.loads(data)

def safe(name):
    # file names come from the API; never let one write outside data/raw/files
    return bool(name) and name == os.path.basename(name) and not name.startswith(".")

def save(path, data):
    # write to a temporary file and rename: stopping the script mid-write never leaves a broken file
    tmp = path + ".part"
    with open(tmp, "wb") as fh: fh.write(data)
    os.replace(tmp, path)

def cached(path):
    # a cached JSON file, or None if it is missing or broken (then it is downloaded again)
    try: return json.load(open(path))
    except (OSError, ValueError): return None

def months(since, until):
    y, m = since
    while (y, m) <= until:
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)

def ym(s): return tuple(int(x) for x in s.split("-"))

ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
ap.add_argument("--since", default="2025-01")
ap.add_argument("--until", default=datetime.date.today().strftime("%Y-%m"))
ap.add_argument("--reports", action="store_true")
ap.add_argument("--refresh-hours", type=float, default=20,
                help="re-download details of bills still in progress if the cached copy is older (default 20)")
args = ap.parse_args()
for d in ("bill", "files", "archive") + (("stan",) if args.reports else ()):
    os.makedirs(f"{ROOT}/{d}", exist_ok=True)
this_month = datetime.date.today().strftime("%Y-%m")

# 1. list the bill ids month by month (the current month is always re-read: new bills arrive daily)
ids = []
for y, m in months(ym(args.since), ym(args.until)):
    p = f"{ROOT}/archive/{y}-{m:02d}.json"
    rows = cached(p) if f"{y}-{m:02d}" != this_month else None
    if rows is None:
        try: rows = get(f"{API}archive-period/bg/L_Acts/{y}/{m}/1/0")
        except Exception as e: print("ERR month", f"{y}-{m:02d}", e, flush=True); continue
        save(p, json.dumps(rows, ensure_ascii=False).encode())
    new_ids = [r["t_id"] for r in rows if isinstance(r, dict) and r.get("t_id") and r["t_id"] not in ids]
    ids += new_ids
    print(f"month {y}-{m:02d}: {len(new_ids)} bills (total {len(ids)})", flush=True)

# 2. bill details + bill text + law text
files = refreshed = 0
for i, bid in enumerate(ids, 1):
    p = f"{ROOT}/bill/{bid}.json"
    d = cached(p)
    # a bill still in progress changes (stages, reports, proposals, final text): refresh it once a day.
    # Promulgated or withdrawn bills are final and never re-downloaded.
    if d is not None and not (d.get("L_Act_dv_iss") or d.get("withdrawn")) \
            and time.time() - os.path.getmtime(p) > args.refresh_hours * 3600:
        d = None; refreshed += 1
    if d is None:
        try: d = get(f"{API}bill/{bid}")
        except Exception as e: print("ERR bill", bid, e, flush=True); continue
        save(p, json.dumps(d, ensure_ascii=False).encode())
    sign = d.get("L_Act_sign") or ""
    # folder used in file URLs (/bills/{folder}/…): from A_ns_folder, since older signs do not start with it
    ns = str(d.get("A_ns_folder") or sign.split("-")[0])
    names = [f.get("FILENAME", "") for f in d.get("file_list") or []]          # законопроект
    names += [d[k].strip() for k in ("static_file", "static_file_rtf") if (d.get(k) or "").strip()]  # закон
    for fn in names:
        if not safe(fn): print("ERR file name", repr(fn), flush=True); continue
        fp = f"{ROOT}/files/{fn}"
        # download first, then write, so a failed download never leaves an empty file behind
        if os.path.exists(fp) and os.path.getsize(fp) > 0: continue
        try: data = get(f"https://www.parliament.bg/bills/{ns}/{quote(fn)}", binary=True)
        except Exception as e: print("ERR file", fn, e, flush=True); continue
        save(fp, data); files += 1
    if args.reports:
        # final second-reading reports only: stan_list2_1 ("второ гласуване"). stan_list2 holds the committee's DRAFT
        # reports ("проект второ гласуване", decisions left as "подкрепя/не подкрепя"), which are not decisions (rule 3)
        for lst in ("stan_list2_1",):
            for s in d.get(lst) or []:
                sp = f"{ROOT}/stan/{s['A_Cm_Stanid']}.json"
                if cached(sp) is None:
                    try: save(sp, json.dumps(get(f"{API}com-stan/bg/{s['A_Cm_Stanid']}"), ensure_ascii=False).encode())
                    except Exception as e: print("ERR stan", s["A_Cm_Stanid"], e, flush=True)
    if i % 25 == 0: print(f"bill {i}/{len(ids)} ({sign}) - files downloaded {files}", flush=True)
print(f"done: {len(ids)} bills ({refreshed} in-progress bills refreshed), {files} files downloaded", flush=True)
