"""Whole-bill AI detector (offline, at ingestion only): the AI reads the WHOLE bill, not one paragraph, and looks for
the core signal itself — between first and second reading the committee's text changes a law the bill as submitted
does not change anywhere. Code then checks every answer against the documents. It runs next to the code detector
(lawrefs + diffreport.apply_baseline) so each catches what the other misses; neither is trusted alone.

Step 1 (baseline, the whole submitted text, in chunks): "list every law this text amends, supplements or repeals,
         with a verbatim quote of the amending sentence". Quotes not found word for word in the text are dropped.
Step 2 (the committee's changes, in chunks): every paragraph the committee rewrote or created, with its submitted text
         when there is one, plus the list from step 1: "which of these paragraphs change a law NOT in the list?
         An empty answer is normal." Each finding needs the paragraph label and a verbatim quote of the change.
Check (code): the paragraph exists in that chunk, the quote occurs word for word in its committee text, the law is
         not in the step-1 list (nor the bill's own law), and the model says it is certain. Failing findings are
         kept with the reason, never shown as signals.
Compare: code-only / AI-only / both, per paragraph -> data/out/ai_scan.json. Only verified AI findings count.

Nothing but public report text is sent. Cached in data/ai/scan.jsonl by sha256(version + model + input).

    python3 pipeline/ai_scan.py --dry-run                   # what would be sent, estimated cost; no API calls
    python3 pipeline/ai_scan.py --max-usd 0.40              # 52nd Assembly reports (default)
    python3 pipeline/ai_scan.py --assembly 51 --max-usd 0.60
    python3 pipeline/ai_scan.py --bill 52-602-01-13
"""
import argparse, datetime, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import diffreport  # noqa: E402
from summarize import OpenAI, Stop, load_env, verbatim, verbatim_parts, cost  # noqa: E402

ROOT = os.path.join(HERE, "..")
CACHE = os.path.join(ROOT, "data", "ai", "scan.jsonl")
OUT = os.path.join(ROOT, "data", "out", "ai_scan.json")
VERSION = "scan-v1"
CHUNK = 40_000          # characters of document text per request

LAWS_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["laws"], "properties": {"laws": {
    "type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["law", "quote"],
                               "properties": {"law": {"type": "string"}, "quote": {"type": "string"}}}}}}
FIND_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["findings"], "properties": {"findings": {
    "type": "array", "items": {"type": "object", "additionalProperties": False,
                               "required": ["label", "law", "quote", "certain", "why"],
                               "properties": {"label": {"type": "string"}, "law": {"type": "string"}, "quote": {"type": "string"},
                                              "certain": {"type": "boolean"}, "why": {"type": "string"}}}}}}

_COMMON = ("Използвай само дадения текст. Всеки цитат (quote) трябва да е копиран дума по дума от текста, до 30 думи; "
           "ако не можеш да цитираш точно, не включвай находката. Не оценявай законосъобразност, мотиви или последици. "
           "Никога не използвай думите „нарушение“, „незаконно“, „корупция“, „измама“, „скрит“, „прокарано“.")

LAWS_INSTR = ("Получаваш част от текста на законопроект, както е внесен в Народното събрание. Изброй ВСЕКИ закон или "
              "кодекс, който този текст изменя, допълва или отменя (включително в преходните и заключителните "
              "разпоредби), и за всеки дай точен цитат на изречението, с което се изменя, например „В Закона за … "
              "се правят следните изменения“. Не изброявай закони, които само се споменават или към които има "
              "препратка („по реда на Закона за …“). " + _COMMON)

FIND_INSTR = ("Получаваш параграфите, които парламентарна комисия е преработила или създала между първо и второ "
              "четене на законопроект, всеки с етикет в „=== … ===“; при преработен параграф е даден и внесеният "
              "текст. Получаваш и списък със законите, които ВНЕСЕНИЯТ законопроект вече изменя. Задача: намери "
              "параграфите, в които ТЕКСТЪТ НА КОМИСИЯТА изменя, допълва или отменя закон, който НЕ е в списъка и не "
              "е законът, който законопроектът изменя. Приемай, че няма такава промяна, докато не я докажеш с точен "
              "цитат от текста на комисията. Празен списък е нормален и очакван отговор в повечето случаи. Не "
              "включвай: закон от списъка; закон, който само се споменава; промени в самия закон по законопроекта; "
              "редакционни промени. label: етикетът точно както е в „=== … ===“. law: името на закона, както е в "
              "текста. quote: изречението от текста на комисията, с което този закон се изменя. certain: true само "
              "ако цитатът недвусмислено доказва промяната. why: до 15 думи. " + _COMMON)


def chunks(blocks, size=CHUNK):
    """Group text blocks into chunks of about `size` characters; a block longer than that is its own chunk."""
    out, cur, n = [], [], 0
    for b in blocks:
        if cur and n + len(b) > size:
            out.append(cur); cur, n = [], 0
        cur.append(b); n += len(b)
    return out + ([cur] if cur else [])


def lkey(n):
    return diffreport.lkey(n)


# A finding must quote the amending sentence itself. 52-654-01-129 § 2: the model quoted "едномесечният срок по
# чл. 91 … от Кодекса на труда не се прилага" — a reference to the Labour Code, not an amendment of it.
AMENDING = re.compile(r"се\s+(?:правят|изменя|изменят|допълва|допълват|отменя|отменят|създава|създават|заменя|заменят|"
                      r"заличава|заличават|добавя|добавят)\b|\bсе\s+(?:изменя|допълва)\s+така|\bотменя\s+се\b", re.I)


def norm_label(s):
    """The model may return the label with the markers it was given: "=== нов § 102 (нов параграф) ===" -> "нов § 102"."""
    s = s.strip().strip("=").strip()
    s = re.sub(r"\s*\((?:нов параграф|нова редакция)\)\s*$", "", s)
    return s.strip().strip("=").strip()


class Cache:
    def __init__(self):
        self.d = {}
        if os.path.exists(CACHE):
            for l in open(CACHE, encoding="utf-8"):
                if l.strip():
                    r = json.loads(l); self.d[r["key"]] = r
    def get(self, k): return self.d.get(k)
    def put(self, r):
        self.d[r["key"]] = r
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, "a", encoding="utf-8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")


def ask(ai, cache, model, kind, instr, text, schema, dry, budget):
    k = hashlib.sha256(f"{VERSION}\n{model}\n{kind}\n{text}".encode()).hexdigest()
    hit = cache.get(k)
    if hit: return hit["answer"], 0.0
    est = cost(len(text) / 2.5 + len(instr) / 2.5, 600)
    if dry: return None, est
    if budget["spent"] + est > budget["max"]: raise Stop(f"budget ${budget['max']:.2f} reached")
    try:
        ans, tin, tout = ai.ask(instr, text, schema, f"stowaway_{kind}", max_tokens=16000)
    except RuntimeError as e:        # one bad answer (e.g. cut off at max_output_tokens) must not end the run
        budget.setdefault("errors", []).append(str(e)[:160]); print("   request failed:", str(e)[:120], flush=True)
        return None, est
    c = cost(tin, tout); budget["spent"] += c
    cache.put({"key": k, "kind": kind, "model": model, "version": VERSION, "answer": ans, "tokens_in": tin, "tokens_out": tout,
               "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")})
    return ans, c


def scan_report(r, bills, ai, cache, model, dry, budget):
    b = bills.get(r["bill"]) or {}
    main_law = b.get("mainLaw") or r.get("mainLaw") or ""
    units = r["units"]
    # step 1: what the submitted bill already amends (whole text, in chunks); for a consolidated bill the report's
    # submitted text is the merged text, so the originals' laws (from code) are added below as well
    sub_blocks = [f"=== {u['label']} ===\n" + "\n".join(u["billText"]) for u in units if u.get("billText")]
    base, base_quotes, est = {}, [], 0.0
    for ch in chunks(sub_blocks):
        text = "\n\n".join(ch)
        ans, c = ask(ai, cache, model, "laws", LAWS_INSTR, text, LAWS_SCHEMA, dry, budget); est += c
        for x in (ans or {}).get("laws", []):
            if x.get("law") and verbatim_parts(x.get("quote", ""), text):
                base[lkey(x["law"])] = x["law"]; base_quotes.append(x)
    if main_law: base[lkey(main_law)] = main_law
    # union with the code baseline: code reliably confirms an amendment that exists ("В Закона за … (обн., ДВ"), the
    # AI's list can miss some (52-602-01-13: 6 laws found by the AI, more by code); a law in EITHER list is not new.
    # For a consolidated bill this also brings in the laws of the original bills.
    r2 = diffreport.apply_baseline(json.loads(json.dumps(r)))
    for n in r2.get("baselineLaws") or []:
        base.setdefault(lkey(n), n)

    # step 2: the committee's rewritten and new paragraphs
    changed = [u for u in units if u["decision"] in ("rewritten", "new") and u.get("committeeText")]
    by_label = {}
    for u in changed:   # two paragraphs with one label (rewritten § 37 and a new § 37): the new one wins
        if u["label"] not in by_label or u["decision"] == "new": by_label[u["label"]] = u
    blocks = []
    for u in changed:
        kind = "нов параграф" if u["decision"] == "new" else "нова редакция"
        s = f"=== {u['label']} ({kind}) ===\n"
        if u["decision"] != "new" and u.get("billText"): s += "Внесен текст:\n" + "\n".join(u["billText"]) + "\n"
        blocks.append(s + "Текст на комисията:\n" + "\n".join(u["committeeText"]))
    listing = "Законопроектът изменя: " + (main_law or "—") + "\nВнесеният законопроект вече изменя: " + ("; ".join(sorted(base.values())) or "—")
    findings = []
    for ch in chunks(blocks):
        text = listing + "\n\n" + "\n\n".join(ch)
        ans, c = ask(ai, cache, model, "find", FIND_INSTR, text, FIND_SCHEMA, dry, budget); est += c
        for f in (ans or {}).get("findings", []):
            u = by_label.get(norm_label(f.get("label") or ""))
            reason = None
            if not u: reason = "label not found"
            elif not verbatim_parts(f.get("quote", ""), "\n".join(u["committeeText"])): reason = "quote not verbatim in the committee text"
            elif not AMENDING.search(f.get("quote", "")): reason = "quote does not amend the law (only mentions it)"
            elif lkey(f.get("law", "")) in base: reason = "law already amended by the submitted bill"
            elif not f.get("certain"): reason = "model not certain"
            findings.append({**f, "label": norm_label(f.get("label") or ""), "verified": reason is None, "reason": reason})
    # compare with the code detector (same baseline as the pages)
    code = {u["label"]: u["otherLawsAddedByCommittee"] for u in r2["units"] if u.get("otherLawsAddedByCommittee")}
    ai_ok = {}
    for f in findings:
        if f["verified"]: ai_ok.setdefault(f["label"], []).append(f)
    compare = []
    for lab in sorted(set(code) | set(ai_ok), key=lambda x: [int(n) if n.isdigit() else n for n in re.findall(r"\d+|\D+", x)]):
        compare.append({"label": lab, "code": code.get(lab, []), "ai": [{"law": f["law"], "quote": f["quote"], "why": f["why"]} for f in ai_ok.get(lab, [])],
                        "agreement": "both" if lab in code and lab in ai_ok else ("code_only" if lab in code else "ai_only")})
    return {"stan": r["stan"], "bill": r["bill"], "title": r.get("title"), "date": r.get("date"),
            "aiBaseline": sorted(base.values()), "baselineQuotes": base_quotes, "findings": findings, "compare": compare}, est


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--assembly", default="52"); ap.add_argument("--bill"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-usd", type=float, default=0.40); ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    load_env()
    bills = diffreport.bills_index()
    reps = [r for r in json.load(open(os.path.join(ROOT, "data", "out", "diff_all.json"), encoding="utf-8")) if r["units"]
            and (r["bill"] == a.bill if a.bill else (r["bill"] or "").startswith(a.assembly + "-"))]
    reps.sort(key=lambda r: r.get("date") or "", reverse=True)
    if a.limit: reps = reps[:a.limit]
    ai = OpenAI(); model = ai.model or "?"
    if not a.dry_run and not (ai.key and ai.model): sys.exit("Set AI_API_KEY and AI_MODEL in .env")
    cache, budget = Cache(), {"spent": 0.0, "max": a.max_usd}
    prev = {}
    if os.path.exists(OUT):
        prev = {x["stan"]: x for x in json.load(open(OUT, encoding="utf-8")).get("reports", [])}
    total = 0.0; done = []
    def save():   # after every report, so a later failure cannot lose what was already paid for
        allr = list(prev.values())
        summary = {k: sum(1 for x in allr for c in x["compare"] if c["agreement"] == k) for k in ("both", "code_only", "ai_only")}
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        tmp = OUT + ".tmp"
        json.dump({"version": VERSION, "model": model, "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                   "summary": summary, "errors": budget.get("errors", []), "reports": allr}, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.replace(tmp, OUT)
        return summary
    try:
        for i, r in enumerate(reps, 1):
            res, c = scan_report(r, bills, ai, cache, model, a.dry_run, budget); total += c
            n = sum(1 for f in res["findings"] if f["verified"])
            print(f"[{i}/{len(reps)}] {r['bill']} ({len(r['units'])} paragraphs): "
                  + (f"~${c:.3f} to send" if a.dry_run else f"{n} verified AI findings, " + ", ".join(f"{k}={sum(1 for x in res['compare'] if x['agreement']==k)}" for k in ("both", "code_only", "ai_only"))), flush=True)
            if not a.dry_run: prev[r["stan"]] = res; done.append(r["stan"]); save()
    except Stop as e:
        print("stopped:", e)
    if a.dry_run:
        print(f"{len(reps)} reports, estimated ~${total:.2f} (not counting cached answers)"); return
    summary = save()
    print(f"this run: {len(done)} reports, ~${budget['spent']:.2f}, {len(budget.get('errors', []))} failed requests; all scanned: {summary}")


if __name__ == "__main__":
    main()
