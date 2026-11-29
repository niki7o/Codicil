"""One data source for every page (offline, no API calls): every "сигнал за проверка" of every type, for every bill.

Types (field "type"):
  law        the committee's text changes ANOTHER law between first and second reading (data/out/ai_changes.json:
             code + AI paragraph check, or the whole-bill AI with a code-checked quote)
  passenger  the bill AS SUBMITTED changes another law and the paragraph creates NEW RULES (a new article, chapter,
             item, paragraph, a fee, fine, sanction or licence). Routine passengers that only swap words or
             references are left out (EVIDENCE S: most passengers are reference updates). Example: budget
             52-602-01-19 § 34, Gambling Act, new чл. 30а with "годишна такса в размер на 6 000 евро".
  numbers    a rewritten paragraph of the bill's own law where a number, amount or date differs (citation brackets,
             paragraph numbers and references ignored), and the AI (sum-v6) confirmed a change in substance
  rewrite    a rewritten paragraph of the bill's own law the AI confirmed as substantive, without number changes
Every fact on a signal comes from the documents (code); an AI summary is attached only where the gate passed and is
labelled. The 10 hand-checked signals of the team (data/out/web.json, built by scripts/build_web_data.py) add their verified extras (votes, stenogram,
"thematically linked" notes) to the matching signal; they are not a separate list any more.

    python3 pipeline/signals.py      # -> data/out/signals.json, web/public/data/signals.json
"""
import collections, json, os, re, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import diffreport  # noqa: E402
import finalize  # noqa: E402
from lawrefs import amendments  # noqa: E402
from summarize import PROMPT_VERSION  # noqa: E402
from ai_changes import public_summary as public_summary_ok  # noqa: E402  (hides summaries with the prompt's А/Б labels)

ROOT = os.path.join(HERE, "..")
OUT = [os.path.join(ROOT, "data", "out", "signals.json"), os.path.join(ROOT, "web", "public", "data", "signals.json")]
API = "https://www.parliament.bg/api/v1"

# a passenger paragraph that creates new rules (not only "думите … се заменят")
NEW_RULES = re.compile(r"се\s+създава(?:т)?\s+(?:нов[аиоя]?\s+)?(?:чл\.|член|глава|раздел|ал\.|алине|т\.|точк|§)"
                       r"|\bтакса\b|\bтакси\b|\bглоба\b|имуществена санкция|\bлиценз", re.I)
CREATED = re.compile(r"се\s+създава(?:т)?\s+(?:нов[аиоя]?\s+)?((?:чл\.|глава|раздел|ал\.|т\.)\s*[\dа-яА-Я]+[а-я]?(?:\s*(?:и|,)\s*\d+[а-я]?)*)", re.I)
AMOUNT = re.compile(r"(\d{1,3}(?: \d{3})+(?:,\d+)?|\d+(?:,\d+)?)\s+(евро|лв\.|лева)")
# where the bill's own text ends: the signature block, the explanatory memorandum and the impact assessment follow it.
# Without this the LAST amending paragraph ran to the end of the file, so words or amounts in the memorandum
# ("такси", "глоба", "лиценз", "… лв.") made it look as if the paragraph created new rules (10 signals, 7 cards with
# amounts from the memorandum, 29 Nov). Annexes ("Приложение № N") are part of the law and are not an end.
END_OF_BILL = re.compile(r"^\s*(?:М\s*О\s*Т\s*И\s*В\s*И\b|МОТИВИ\b|Мотиви\b|Частична предварителна оценка|"
                         r"ОЦЕНКА НА ВЪЗДЕЙСТВИЕТО|ВНОСИТЕЛИ?\s*:|Вносители?\s*:|ПРЕДСЕДАТЕЛ НА НАРОДНОТО СЪБРАНИЕ)")
CITE = re.compile(r"\((?:[^()]|\([^()]*\)){0,3000}?(?:обн\.|ДВ[\s,.])(?:[^()]|\([^()]*\)){0,3000}?\)")
REF = re.compile(r"(?:§|чл\.|ал\.|т\.|б\.|буква|точка|алинея|член|параграф)\s*\d+[а-я]?(?:\s*(?:[-–,и]|до)\s*\d+[а-я]?)*", re.I)
NUM = re.compile(r"\d{1,3}(?: \d{3})+(?:,\d+)?|\d+(?:,\d+)?")
MONTHS = "януари февруари март април май юни юли август септември октомври ноември декември".split()


def J(*p): return json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
def fd(iso): return ".".join(reversed(iso[:10].split("-"))) if iso else ""
def slug(s): return re.sub(r"[^0-9a-zа-я]+", "-", s.lower()).strip("-")


def nums(lines):
    t = CITE.sub(" ", " ".join(lines)); t = REF.sub(" ", t)
    t = re.sub(r"(?:^|\s)(?:§|Чл\.)\s*\d+[а-я]?\.", " ", t)
    return collections.Counter(NUM.findall(t)) + collections.Counter(m for m in MONTHS if m in t.lower())


def bill_ids():
    ids, folder = {}, os.path.join(ROOT, "data", "raw", "bill")
    for n in os.listdir(folder) if os.path.isdir(folder) else []:
        try:
            d = json.load(open(os.path.join(folder, n), encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if d.get("L_Act_sign"): ids[d["L_Act_sign"]] = d.get("L_Act_id")
    return ids


def paragraph_end(lines, i):
    """Index of the first line after the paragraph that starts at line i: the next "§ N.", a section heading, or the
    end of the bill's own text (END_OF_BILL: signatures, memorandum, impact assessment)."""
    return next((j for j in range(i + 1, len(lines)) if re.match(r"^\s*[§$]\s*\d+[а-я]?\.", lines[j])
                 or re.match(r"^\s*(ЗАКЛЮЧИТЕЛН|ПРЕХОДН|ДОПЪЛНИТЕЛН)", lines[j]) or END_OF_BILL.match(lines[j])), len(lines))


def own_law(bill, law):
    """The bill's own law (from bills.json mainLaw or its title), also through an earlier amending act."""
    name = diffreport.law_name(law) or law
    k = diffreport.lkey(name)
    main = bill.get("mainLaw")
    if main and diffreport.lkey(main) == k: return True
    title = (bill.get("title") or "").lower()
    stem = re.sub(r"^(закон(а|ът)?|кодекс(а|ът)?)\s+", "", name.lower())[:35]
    return bool(stem) and re.search(r"(?:изменение|допълнение|отмяна)[^\n]{0,30}\bна\s+" + re.escape(stem), title) is not None


def build():
    bills = {b["sign"]: b for b in J("data", "out", "bills.json")}
    ids = bill_ids()
    url = lambda s: f"https://www.parliament.bg/bg/bills/ID/{ids[s]}" if ids.get(s) else None
    stage_status = lambda b: "promulgated_bill" if b.get("stage") == "promulgated" else "submitted"
    team = {(s["bill"], s["label"]): s for s in J("data", "out", "web.json").get("signals", [])}
    votes = {}
    for a in J("data", "out", "auto_cases.json"):
        if a.get("committeeParagraph"): votes[(a["bill"], a["committeeParagraph"])] = a
    out = []

    # --- law: from the AI-checked high-level changes
    ac = J("data", "out", "ai_changes.json")
    for i in ac["items"]:
        num = (re.search(r"\d+[а-я]?", i["label"]) or [None])[0]
        v = votes.get((i["bill"], num)) or {}
        for k, law in enumerate(i["laws"]):
            out.append({
                "id": i["id"] + (f"-{k}" if k else ""), "type": "law", "bill": i["bill"], "billTitle": i["billTitle"],
                "billUrl": i["billUrl"], "label": i["label"], "law": law, "laws": i["laws"],
                "reportIso": i["reportDate"], "reportDate": fd(i["reportDate"]), "reportUrl": i["reportUrl"],
                "status": v.get("status") or "committee", "vote": v.get("vote"), "block": v.get("blockVote"),
                "stenogram": v.get("stenogramUrl"),
                "who": ", ".join(re.sub(r"^н\.\s?п\.\s*", "", p["who"]).split(", направено")[0] for p in i["proposers"])[:200] or None,
                "summary": i.get("summary"), "quote": i.get("quote"), "detectors": i.get("detectors"),
                "agreement": i.get("agreement"), "check": i.get("check"), "anchor": f"ai-{i['id']}", "kind": i["kind"],
            })

    # --- passenger: the bill as submitted changes another law with new rules
    for sign, b in bills.items():
        p = os.path.join(ROOT, "data", "text", f"{sign}.txt")
        if not b.get("passengers") or not os.path.exists(p): continue
        lines = open(p, encoding="utf-8").read().split("\n")
        seen = set()
        for a in amendments(lines):
            law = diffreport.law_name(a["name"]) or a["name"]
            if own_law(b, a["name"]) or (a["par"], law) in seen: continue
            seen.add((a["par"], law))
            text = " ".join(l.strip() for l in lines[a["i"]:paragraph_end(lines, a["i"])])
            if not NEW_RULES.search(text): continue
            # only what the text states plainly: that it creates provisions, and the amounts it names (listing which
            # provisions would need the structure of the amended law, so it is not attempted)
            amounts = list(dict.fromkeys(f"{m[0]} {m[1]}" for m in AMOUNT.findall(CITE.sub(" ", text))))[:3]
            obj = re.sub(r"^Закон ", "Закона ", re.sub(r"^Кодекс ", "Кодекса ", law))
            what = (f"Внесеният законопроект изменя и {obj}" + (f" в {a['par']}" if a["par"] else "") + "."
                    + (" Създава нови разпоредби." if CREATED.search(text) else "")
                    + (f" Суми в текста: {', '.join(amounts)}." if amounts else ""))
            q = next((s for s in re.split(r"(?<=[.;:])\s+", text) if AMOUNT.search(s) and len(s) < 600), None) or text[:400]
            out.append({
                "id": f"{sign}-p-{slug(a['par'] or str(a['i']))}-{slug(law)[:20]}", "type": "passenger", "bill": sign,
                "billTitle": b.get("title"), "billUrl": url(sign), "label": a["par"] or "(номерът не е в текста)", "law": law, "laws": [law],
                "reportIso": b.get("date"), "reportDate": fd(b.get("date") or ""), "reportUrl": None,
                "sourceLabel": "внесен законопроект" + (" (прочетен автоматично от сканиран документ)" if b.get("textSource") == "ocr" else ""),
                "sourceUrl": b.get("source"), "status": stage_status(b), "dv": b.get("dv"), "what": what, "quote": q[:600],
                "ocr": b.get("textSource") == "ocr", "kind": "passenger",
            })

    # --- numbers / rewrite: the bill's own law, rewritten by the committee, confirmed substantive by the AI
    acc = {}
    for l in open(os.path.join(ROOT, "data", "ai", "summaries.jsonl"), encoding="utf-8"):
        r = json.loads(l)
        if r.get("prompt") == PROMPT_VERSION: acc[(r["stan"], r["label"])] = r
    for r in J("data", "out", "diff_all.json"):
        b = bills.get(r["bill"]) or {}
        for u in r["units"]:
            if u["decision"] != "rewritten" or not u["billText"] or not u["committeeText"]: continue
            a = acc.get((r["stan"], u["label"]))
            if not (a and a["ai_flags"]["status"] == "accepted" and a["gate"]["passed"] and not a.get("otherLaws")
                    and a["ai_flags"].get("change_type") == "substantive"):
                continue
            t = "numbers" if nums(u["billText"]) != nums(u["committeeText"]) else "rewrite"
            law = b.get("mainLaw") or re.sub(r"^.*?(?:изменение и допълнение|изменение|допълнение) на ", "", b.get("title") or "")
            out.append({
                "id": f"{r['bill']}-{t[0]}-{slug(u['label'])}-{r['stan']}", "type": t, "bill": r["bill"], "billTitle": r.get("title") or b.get("title"),
                "billUrl": url(r["bill"]), "label": u["label"], "law": law, "laws": [law],
                "reportIso": r.get("date"), "reportDate": fd(r.get("date") or ""), "reportUrl": f"{API}/com-stan/bg/{r['stan']}",
                "status": "committee", "summary": public_summary_ok(a.get("summary")), "quote": a["ai_flags"].get("evidence"),
                "what": ("Комисията променя числа, суми или срокове в " if t == "numbers" else "Комисията предлага нова редакция по същество на ") + u["label"] + ".",
                "kind": "rewritten",
            })

    # --- verified extras from the team's hand-checked signals (votes, stenogram, notes); never a separate list
    first = lambda label: (re.search(r"(чл\.|§)\s*(\d+[а-я]?)", label or "") or [None, None, None])
    key = lambda b, label: (b, first(label)[1], first(label)[2])          # "нов § 54" == "§ 54", "§ 3 и 4" == "§ 3"
    team_by = {key(b, l): s for (b, l), s in team.items()}
    used = set()
    for s in out:
        k = key(s["bill"], s["label"])
        t = team_by.get(k)
        if t and (t["type"] == s["type"] or {t["type"], s["type"]} <= {"numbers", "rewrite"}):
            for f in ("who", "vote", "block", "stenogram", "linked", "status"):
                if t.get(f) not in (None, ""): s[f] = t[f]
            s["checked"] = True; used.add(k)
    for k, t in team_by.items():          # a hand-checked case the rules do not produce stays, marked as checked
        if k not in used:
            out.append({**t, "laws": [t["law"]], "checked": True, "handPicked": True,
                        "reportIso": t.get("reportIso"), "kind": "checked"})
    # every signal names its source document with an official link and a SHA-256 (rule 1): the committee report's text
    # as served by the API (same convention as scripts/build_web_data.py) or the downloaded bill file
    import hashlib
    sha_cache = {}
    def sha_report(stan):
        if stan not in sha_cache:
            f = os.path.join(ROOT, "data", "raw", "stan", f"{stan}.json")
            t = json.load(open(f, encoding="utf-8")).get("A_Cm_Stan_text") or "" if os.path.exists(f) else None
            sha_cache[stan] = hashlib.sha256(t.encode("utf-8")).hexdigest() if t is not None else None
        return sha_cache[stan]
    def sha_file(u):
        name = (u or "").rsplit("/", 1)[-1]
        f = os.path.join(ROOT, "data", "raw", "files", name)
        if not name or not os.path.exists(f): return None
        if f not in sha_cache: sha_cache[f] = hashlib.sha256(open(f, "rb").read()).hexdigest()
        return sha_cache[f]
    for s in out:
        stan = (re.search(r"/com-stan/bg/(\d+)", s.get("reportUrl") or "") or [None, None])[1]
        if stan:
            s["sha256"] = sha_report(int(stan)); s["links"] = [["Доклад на комисията", s["reportUrl"]]]
        elif s.get("sourceUrl"):
            s["sha256"] = sha_file(s["sourceUrl"]); s["links"] = [["Текст на законопроекта", s["sourceUrl"]]]
        else:
            s["links"] = []
        if s.get("stenogram"): s["links"].append(["Стенограма", s["stenogram"]])
    # the bill's current status from parliament.bg's records (pipeline/statuses.py; run before this step)
    sp = os.path.join(ROOT, "data", "out", "statuses.json")
    st = json.load(open(sp, encoding="utf-8"))["bills"] if os.path.exists(sp) else {}
    for s in out:
        b = st.get(s["bill"])
        if b:
            v2 = next((x for x in b["steps"] if x["key"] in ("readopted", "vote2_ok")), None)
            s["billStatus"] = {"current": b["current"], "label": b["label"], "date": b.get("date"), "dv": b.get("dv"),
                               "vote2": v2.get("date") if v2 else None, "vote2Stenogram": v2.get("stenogram") if v2 else None}
    # the same last step for every path: rounding is not a signal, complete quotes, one name per law
    out, laws, _ = finalize.finalize(out)
    out.sort(key=lambda s: (s.get("reportIso") or "", s["bill"], s["label"]), reverse=True)
    return {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prompt": PROMPT_VERSION,
            "counts": dict(collections.Counter(s["type"] for s in out)), "signals": out, "laws": laws}

if __name__ == "__main__":
    data = build()
    for p in OUT:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + ".tmp", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(p + ".tmp", p)
    print("signals:", data["counts"], "| laws:", len(data["laws"]))
