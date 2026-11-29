"""Split a committee report for second reading into units (§ / чл.) and diff the bill text against the
committee's text.

A second-reading report repeats the bill text unit by unit and, after each unit, the committee's decision:
  'Комисията подкрепя текста на вносителя за § N'              -> unchanged
  'Комисията подкрепя по принцип … и предлага следната редакция на § N:'  -> committee text follows
  'Комисията предлага да се създаде нов § N:'                  -> new unit
  'Предложение на н.п. …:' … 'Комисията (не) подкрепя предложението.'    -> MP proposal + decision
Everything is derived from the report itself; nothing is inferred. Lines the parser cannot place are kept in
`unparsed` and counted, so coverage can be measured.

Usage: python3 pipeline/diffreport.py 22815 24451 23158   (dev cases)   |   --all  (every report in data/raw/stan)
"""
import difflib, glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lawrefs import amendments

BASE = os.path.join(os.path.dirname(__file__), "..", "data")

def clean(t):
    t = html.unescape(re.sub(r"<br\s*/?>", "\n", t)); t = re.sub(r"<[^>]+>", "", t)
    return [l.strip() for l in re.sub(r"[ \t ]+", " ", t).split("\n") if l.strip()]

DEC_SUPPORT = re.compile(r"^Комисията подкрепя текста на вносителя за (.+?)(?:,\s*като\s+(.*?))?\.?$")
DEC_REWRITE = re.compile(r"^Комисията подкрепя(?: по принцип)? текста на вносителя.*?предлага следната редакция на (.+?)[:.]?\s*$")
DEC_DROP = re.compile(r"^Комисията (?:не )?подкрепя(?: по принцип)? текста на вносителя.*?предлага\s+((?:§|чл\.)\s*\d+[а-я]?).*?(?:отхвърлен|отпадне)")
# "Комисията подкрепя по принцип текста на вносителя за § 29, но предлага да бъде отхвърлен …" (report 20428)
DEC_DROP2 = re.compile(r"^Комисията (?:не )?подкрепя(?: по принцип)? текста на вносителя за ((?:§|чл\.)\s*\d+[а-я]?)\s*,?\s*(?:но|и)\s+предлага\s+(?:да\s+бъде\s+отхвърлен|да\s+отпадне)", re.I)
ANNEX = re.compile(r"^Приложение\s*№\s*\d+[а-я]?\s*$")
DEC_TEMPLATE = re.compile(r"^Комисията подкрепя\s*/\s*не подкрепя(?:\s*/\s*подкрепя по принцип)?\s*текста на вносителя за (.+?)\.?$")
DEC_NEW = re.compile(r"^Комисията предлага да се създад(?:е|ат)\s+(.*?):?\s*$")
DEC_OTHER_BILL = re.compile(r"^Комисията не подкрепя текста на вносителя за (.+?)\.?$")
PROP = re.compile(r"^Предложение (?:на|от)\b\s*(.*?)\s*(?:\(№\s*([\d-]+)\))?\s*:?\s*$")
START = re.compile(r"^(§|Чл\.)\s*(\d+[а-я]?)\s*\.")
PAR_LAW = re.compile(r"^\s*§\s*\d+[а-я]?\s*\.\s*(?:\([^)]*\)\s*)?В\s+(.+)$")

def stance(d):
    if "недопустимост" in d or "не допусне" in d: return "inadmissible"
    if "не подкрепя" in d: return "rejected"
    if "оттеглено" in d or "оттегля" in d: return "withdrawn"
    if "подкрепя" in d: return "supported"
    return "unclear"

def law_name(name):
    # normalise a law name found by lawrefs.amendments (the strict "changes another law" rule)
    n = re.sub(r"\s+", " ", name).strip(" .")
    n = re.sub(r"^Закон(?:а|ът)? за изменение и допълнение на ", "", n)
    n = re.sub(r"^Закона\b|^Законът\b", "Закон", n); n = re.sub(r"^Кодекса\b|^Кодексът\b", "Кодекс", n)
    n = re.sub(r"^Търговския закон", "Търговски закон", n)
    return n or None

def laws_in(lines):
    # laws that these lines actually amend or repeal; a law that is only mentioned is not counted
    out = []
    for a in amendments(lines):
        n = law_name(a["name"])
        if n and n not in out: out.append(n)
    return out

# numbers with thousand separators stay one token: "10 346,7" (was split, so a diff showed "346,7" alone)
def toks(lines): return re.findall(r"\d{1,3}(?:[ \u00a0]\d{3})+(?:,\d+)?(?=[\s.,;:)\"]|$)|\S+", " ".join(lines).replace("„", '"').replace("“", '"').replace("”", '"'))

def diff(a, b):
    A, B = toks(a), toks(b)
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if tag == "equal": ops.append(["=", " ".join(A[i1:i2])])
        else:
            if i2 > i1: ops.append(["-", " ".join(A[i1:i2])])
            if j2 > j1: ops.append(["+", " ".join(B[j1:j2])])
    return ops

# --- boundaries between units (manual 30-paragraph check, 29 Nov 2026; see tests/test_diffreport.py) -------------
# Lines at the END of a committee text that belong to the NEXT unit: a "Вариант N:" label, a part/section heading
# ("Раздел III", "Глава втора", "ДОПЪЛНИТЕЛНА РАЗПОРЕДБА") with its short title, or the title of the next article
# ("Съдействие от длъжника") right before "Чл. N." Quoted lines („…) are never moved: they are the committee's text.
VARIANT = re.compile(r"^Вариант\s+\d+\s*:?$")
SECTION = re.compile(r"^(?:Раздел|Глава|Част|РАЗДЕЛ|ГЛАВА|ЧАСТ)\s+(?:[IVXLC]+|\d+|[А-Яа-я]+)\b\.?$")
SIGNATURE = re.compile(r"^(?:Председател|ПРЕДСЕДАТЕЛ|Зам\.?\s*-?\s*председател|ЗАМ\.?\s*-?\s*ПРЕДСЕДАТЕЛ|Докладчик|ДОКЛАДЧИК)\b")
NAME = re.compile(r"^[А-Я][а-я]+(?:[ -][А-Я][а-я]+){1,2}$|^[А-Я]\.\s*[А-Я][а-я]+$")

def _caps(l):
    return not l.startswith(("„", '"')) and len(re.findall(r"[А-Я]{2,}", l)) >= 2 and not re.search(r"[а-я]", l)

def _title(l):
    return (len(l.split()) <= 8 and not re.search(r"[.;:“\"”]$", l) and not re.match(r"^(?:\d|\(|„|\"|§|Чл\.)", l))

def _trailing_next(ctext, ended_by_start):
    """Pop lines from the end of a committee text that belong to the next unit; returns them in report order."""
    moved = []
    while len(ctext) > 1:
        last, prev = ctext[-1], ctext[-2]
        if VARIANT.match(last) or SECTION.match(last) or _caps(last):
            moved.insert(0, ctext.pop()); continue
        if (SECTION.match(prev) or _caps(prev)) and _title(last) and len(ctext) > 2:
            moved[:0] = [ctext.pop(-2), ctext.pop()]; continue
        if _title(last) and (ended_by_start or moved):
            moved.insert(0, ctext.pop()); continue
        break
    return moved

def _signature(ctext):
    """Pop the report's closing signature from the end of a text: name + "Председател на …" in either order, also a
    block in capitals over several lines ("ПРЕДСЕДАТЕЛ НА / КОМИСИЯТА ПО / ТРАНСПОРТ И СЪОБЩЕНИЯ / КИРИЛ ДОБРЕВ")."""
    k, sig = len(ctext), False
    while k > 1 and (SIGNATURE.match(ctext[k - 1]) or NAME.match(ctext[k - 1])):
        sig = sig or bool(SIGNATURE.match(ctext[k - 1])); k -= 1
    if not sig:
        # the last "ПРЕДСЕДАТЕЛ…" line within the last 6, followed only by short capital lines or a name
        for j in range(len(ctext) - 1, max(0, len(ctext) - 7), -1):
            if SIGNATURE.match(ctext[j]) and j > 0 and all(
                    (len(x.split()) <= 5 and not re.search(r"[а-я\d]", x)) or NAME.match(x) for x in ctext[j + 1:]):
                k, sig = j, True
                break
    if not sig: return []
    out = ctext[k:]; del ctext[k:]
    return out

def parse(lines):
    units, unparsed = [], []
    title = next((l for l in lines[:25] if re.match(r"^(З\s?А\s?К\s?О\s?Н|ЗА ИЗМЕНЕНИЕ|ЗА ДОПЪЛНЕНИЕ)", l) and "ЗА " in l), None)
    mainlaw = None
    for l in lines[:25]:
        m = re.search(r"ЗА (?:ИЗМЕНЕНИЕ(?: И ДОПЪЛНЕНИЕ)?|ДОПЪЛНЕНИЕ)\s+НА\s+(.+)$", l)
        if m: mainlaw = m.group(1).strip(); break
    buf, props = [], []
    cur = None          # unit collecting committee text
    mode = "bill"       # bill | prop | ctext
    prop = None
    allowed = set()
    seen = set()        # paragraph numbers already used in the current committee text
    quote_depth = quote_from = 0   # open quotation in the current committee text, and where it opened
    edit_unit, quote_open = None, 0   # "…подкрепя текста на вносителя за § 9, като ал. 4 се изменя така:" + „…“

    def close_prop(dec_line):
        nonlocal prop, mode
        prop["decision"] = dec_line; prop["stance"] = stance(dec_line)
        props.append(prop); prop = None; mode = "bill"

    for l in lines:
        # --- end of committee text?
        if mode == "ctext":
            m = START.match(l)
            # a second unquoted "§ N." with a number already used in this committee text is the SUBMITTED text of the
            # next paragraph: "…редакция на § 51, който става § 52: § 52. (1) …" is followed by the bill's own
            # "§ 52. В Закона за енергетиката …" (52-602-01-22); without this it was read as committee text, the next
            # paragraph lost its submitted text and the committee looked as if it added the Energy Act
            dup = bool(m and m.group(2) in seen)
            # C1: a "§ N." line inside a quotation the committee opened ("„§ 1б. … / § 1в. …“", report 21952) is part
            # of the committee's text; capped at 30 lines so an unclosed quote cannot swallow the report
            # only for a line that looks like a paragraph OF THE AMENDED LAW, i.e. a lettered number ("§ 1в"): quotes are
            # often unbalanced in reports, so an open quote alone swallowed the next bill paragraph in 104 units, and
            # "the line ends with a closing quote" still did in ~20 ("§ 23. … думите „…“ се заменят с „…“")
            inner = bool(m) and re.search(r"[а-я]$", m.group(2)) is not None   # "§ 1в", "§ 2г": not a bill paragraph
            in_quote = quote_depth > 0 and len(cur["committee_text"]) - quote_from <= 30 and inner
            # C3: a unit without a number (a title: "наименованието на раздел IV") ends at any § / Чл. line
            title_unit = not allowed
            annex = (ANNEX.match(l) and cur["committee_text"] and not in_quote                         # C2: the next annex,
                     and "приложение" not in cur["label"].lower())                                    # not the unit's own
            ends = (l.startswith("Комисията") or PROP.match(l) or annex
                    or (not in_quote and (dup or (m and (title_unit or (m.group(2) not in allowed and m.group(1) == cur["kind"]))))))
            if not ends:
                cur["committee_text"].append(l)
                if m: seen.add(m.group(2))
                opened = l.count("„") - l.count("“") - l.count("”")
                if quote_depth <= 0 and opened > 0: quote_from = len(cur["committee_text"])
                quote_depth = max(0, quote_depth + opened)
                continue
            moved = _trailing_next(cur["committee_text"], ended_by_start=bool(m))
            if moved:
                cur["movedToNext"] = moved; buf = moved + buf
            mode = "bill"; cur = None
        if mode == "edit":
            # the quoted edit text after a "supported, with …:" decision belongs to that unit, not to the next one
            # a new paragraph, a decision or a proposal always ends it (unbalanced quotes must not swallow the
            # rest of the report: report 21979 lost everything after § 17 that way)
            boundary = START.match(l) or l.startswith("Комисията") or PROP.match(l)
            if not boundary and (l.startswith("„") or quote_open > 0):
                edit_unit["edit_text"].append(l)
                quote_open += l.count("„") - l.count("“") - l.count("”")
                continue
            mode = "bill"; edit_unit = None
        if mode == "prop":
            if l.startswith("Комисията"):
                if re.match(r"^Комисията (не )?подкрепя(?: по принцип)? предложението|^Комисията.*(недопустимост|не допусне)|^Комисията.*оттегл", l):
                    close_prop(l); continue
                close_prop(""); # proposal without own decision; fall through to unit decision
            elif PROP.match(l):
                close_prop("")
            else:
                prop["text"].append(l); continue
        # --- bill mode
        m = PROP.match(l)
        if m:
            prop = {"proposers": m.group(1).strip(" :"), "number": m.group(2), "text": []}; mode = "prop"; continue
        m = DEC_TEMPLATE.match(l)
        if m:   # draft report, decision not made yet: 'Комисията подкрепя / не подкрепя текста на вносителя за § N'
            units.append(mk(m.group(1), buf, props, "pending", None, None)); buf, props = [], []; continue
        m = DEC_DROP.match(l) or DEC_DROP2.match(l)
        if m:
            units.append(mk(m.group(1), buf, props, "dropped", None, l[:200])); buf, props = [], []; continue
        m = DEC_SUPPORT.match(l)
        if m:
            u = mk(m.group(1), buf, props, "supported", None, m.group(2)); units.append(u); buf, props = [], []
            if m.group(2) and l.rstrip().endswith(":"):
                u["edit_text"] = []; edit_unit, quote_open, mode = u, 0, "edit"
            continue
        m = DEC_REWRITE.match(l)
        if m:
            cur = mk(m.group(1), buf, props, "rewritten", [], None); units.append(cur); buf, props = [], []
            allowed = set(re.findall(r"\d+[а-я]?", m.group(1))); seen = set(); quote_depth = quote_from = 0; mode = "ctext"; continue
        m = DEC_NEW.match(l)
        if m:
            cur = mk(m.group(1), [], props, "new", [], None); cur["bill_text_lines"] = []; units.append(cur); props = []
            allowed = set(re.findall(r"\d+[а-я]?", m.group(1))); seen = set(); quote_depth = quote_from = 0; mode = "ctext"; continue
        m = DEC_OTHER_BILL.match(l)
        if m:
            units.append(mk(m.group(1), buf, props, "not_supported", None, None)); buf, props = [], []; continue
        if l.startswith("Комисията"):
            unparsed.append(l[:160]); continue
        buf.append(l)
    if prop: close_prop("")
    trailer = []
    if mode == "ctext" and cur and cur["committee_text"]:
        trailer = _signature(cur["committee_text"])
    elif buf:
        trailer = _signature(buf)
    return {"mainLaw": mainlaw, "units": units, "unparsed": unparsed, "trailer": trailer}

def num(label):
    m = re.search(r"\d+[а-я]?", label); return m.group(0) if m else None

def mk(label, buf, props, dec, ctext, edit):
    kind = "Чл." if re.search(r"чл\.", label, re.I) else "§"
    m = re.search(r"((?:нов[и]? )?(?:§|чл\.)\s*\d+[а-я]?(?:\s*(?:и|,)\s*\d+[а-я]?)*)", label, re.I)
    label = m.group(1) if m else label
    return {"label": label.strip(), "kind": kind, "decision": dec, "edit": edit,
            "bill_text_lines": list(buf), "committee_text": ctext if ctext is not None else None, "proposals": list(props)}

def finish(parsed):
    main = (parsed["mainLaw"] or "").lower()
    def other(lines):
        return [n for n in laws_in(lines) if (not main) or n.lower() not in main.lower()]
    out = []
    for u in parsed["units"]:
        bill = u["bill_text_lines"]; com = u["committee_text"]
        r = {"label": u["label"], "decision": u["decision"], "billText": bill, "committeeText": com, "edit": u["edit"],
             "diff": diff(bill, com) if (com and bill) else None,
             "proposals": [{"proposers": p["proposers"], "number": p["number"], "text": p["text"], "decision": p["decision"], "stance": p["stance"],
                            "otherLaws": other(p["text"])} for p in u["proposals"]]}
        if u.get("movedToNext"): r["movedToNext"] = u["movedToNext"]     # lines handed to the next unit (shown, not lost)
        if u.get("edit_text"): r["editText"] = u["edit_text"]            # quoted edit after "supported, като …:"
        r["otherLawsBill"] = other(bill); r["otherLawsCommittee"] = other(com or [])
        r["otherLawsAddedByCommittee"] = [n for n in r["otherLawsCommittee"] if n not in r["otherLawsBill"]]
        out.append(r)
    return {"mainLaw": parsed["mainLaw"], "units": out, "unparsed": parsed["unparsed"], "trailer": parsed.get("trailer", [])}

# --- baseline: what counts as "already in the bill" -------------------------------------------------------------
# A law is "added by the committee" only if the bill does not amend it ANYWHERE (not just in the same paragraph).
# For a consolidated bill ("общ законопроект", built after first reading from several bills) the report's bill text
# is the merged text, so the baseline is the ORIGINAL bills it was built from (bills.json mergedFrom, their texts in
# data/text/); if an original has no text the result is marked "unverifiable". Laws in the merged text that are in
# none of the originals were added during consolidation and get their own signal.
def lkey(n):
    return re.sub(r"\s+", " ", (law_name(n) or n).lower())[:30]

_BILLS = None
def bills_index():
    global _BILLS
    if _BILLS is None:
        p = f"{BASE}/out/bills.json"
        _BILLS = {b["sign"]: b for b in json.load(open(p, encoding="utf-8"))} if os.path.exists(p) else {}
    return _BILLS

def text_laws(sign):
    """Laws a bill amends in its full text, as detect.py found them (bills.json passengers + mainLaw), or None if
    the bill has no text. Same source as reports.py; detect.py also handles texts whose "§ N." numbering was lost
    in the docx extraction (Word auto-numbering)."""
    b = bills_index().get(sign)
    if not b or not b.get("hasText"): return None
    laws = {lkey(p["law"]): law_name(p["law"]) or p["law"] for p in b.get("passengers") or []}
    if b.get("mainLaw"): laws[lkey(b["mainLaw"])] = b["mainLaw"]
    # passengers are only the amendments after the ПЗР heading; a short bill without that heading can still amend
    # another law in its body (51-502-01-12 § 3, Criminal Code), so add every numbered amending paragraph too
    p = f"{BASE}/text/{sign}.txt"
    if os.path.exists(p):
        laws.update({lkey(a["name"]): law_name(a["name"]) or a["name"] for a in amendments(open(p, encoding="utf-8").read().split("\n"))})
    return laws   # {key: display name}

def title_law(title):
    """The law a bill amends, from its title: "…за изменение и допълнение на Закона за X" -> "Закона за X"."""
    title = (title or "").translate(str.maketrans("aeopcxAEOPCX", "аеорсхАЕОРСХ"))   # Latin look-alikes ("изменениe")
    m = re.search(r"(?:изменени[ея]|допълнени[ея]|отмяна)(?:\s+и\s+допълнение)?\s+на\s+(.+?)\s*$", title, re.I)
    return law_name(m.group(1)) or m.group(1) if m else None

def apply_baseline(r):
    b = bills_index().get(r.get("bill")) or {}
    merged = b.get("mergedFrom") or []
    bill_wide = {lkey(n): n for u in r["units"] for n in u["otherLawsBill"]}
    if merged:
        origs = [x["sign"] for x in merged if x.get("sign")]
        per = {s: text_laws(s) for s in origs}
        readable = [s for s, v in per.items() if v is not None]
        base = {}
        for s in readable: base.update(per[s])
        for s in origs:
            ml = (bills_index().get(s) or {}).get("mainLaw")
            if ml: base[lkey(ml)] = ml
        complete = len(readable) == len(merged)
        r["baseline"] = {"type": "originals", "originals": [x.get("sign") or x.get("title") for x in merged],
                         "withText": len(readable), "total": len(merged), "complete": complete}
        # only claim "added during consolidation" when every original could be read
        r["addedInConsolidation"] = sorted({n for u in r["units"] for n in u["otherLawsBill"] if lkey(n) not in base}) if complete else []
        base.update(bill_wide)
    else:
        base = dict(bill_wide)
        r["baseline"] = {"type": "bill", "complete": True}
        r["addedInConsolidation"] = []
    # the bill's own law, from its title ("Законопроект за изменение и допълнение на Изборния кодекс"), is never
    # "another law", also when the committee reaches it through an earlier amending act ("В Закона за изменение и
    # допълнение на Изборния кодекс (обн. ДВ, бр. 104 от 2022 г.)", 51-654-01-10 § 4): law_name() drops that wrapper
    own = title_law(b.get("title") or r.get("title") or "")
    if own: base.setdefault(lkey(own), own)
    for u in r["units"]:
        # also not "added" if the submitted text of the same paragraph already names that law, in a form the strict
        # rule does not count as amending (52-602-01-44 § 19: "В Заключителните разпоредби на Закона за … се правят")
        own = re.sub(r"\s+", " ", " ".join(u.get("billText") or [])).lower()
        named = lambda n: (re.sub(r"^\S+\s+", "", (law_name(n) or n).lower())[:40] or "\0") in own
        u["otherLawsAddedByCommittee"] = [n for n in u["otherLawsAddedByCommittee"] if lkey(n) not in base and not named(n)]
        u["addedCheck"] = (("verified" if r["baseline"]["complete"] else "unverifiable")
                           if u["otherLawsAddedByCommittee"] else None)
    # every law the bill (or, for a consolidated bill, its originals) already amends anywhere: given to the AI as
    # context so it judges "another law" against the whole bill, not one paragraph (summarize.py, prompt sum-v6)
    r["baselineLaws"] = sorted(set(base.values()))
    return r

# Final second-reading reports only. In the bill record, stan_list2_1 holds the final reports ("второ гласуване") and
# stan_list2 the committee's DRAFTS ("проект второ гласуване": every decision is a "подкрепя/не подкрепя" template).
# A draft is not a committee decision (rule 3), so drafts are never parsed, compared or turned into signals; a cached
# draft in data/raw/stan is ignored (fetch_all.py no longer downloads them).
FINAL_LISTS = ("stan_list2_1",)

def stan_to_bill():
    m = {}
    for f in glob.glob(f"{BASE}/raw/bill/*.json"):
        d = json.load(open(f))
        for lst in FINAL_LISTS:
            for s in d.get(lst) or []:
                m[s["A_Cm_Stanid"]] = (d.get("L_Act_sign"), d.get("L_ActL_title"))
    return m

def run(ids):
    s2b = stan_to_bill(); res = []
    for sid in ids:
        f = f"{BASE}/raw/stan/{sid}.json"
        d = json.load(open(f)); lines = clean(d.get("A_Cm_Stan_text") or "")
        r = finish(parse(lines)); sign, title = s2b.get(int(sid), (None, None))
        # structure check: committee decision lines in the report vs decisions we placed
        n_dec = sum(1 for l in lines if re.match(r"^Комисията (подкрепя|не подкрепя|предлага)", l))
        placed = len(r["units"]) + sum(len(u["proposals"]) for u in r["units"])
        r.update({"stan": int(sid), "bill": sign, "title": title, "date": d.get("A_Cm_Stan_date"), "decisionLines": n_dec,
                  "placed": placed, "unparsedCount": len(r["unparsed"]), "lines": len(lines)})
        res.append(apply_baseline(r))
    return res

if __name__ == "__main__":
    args = sys.argv[1:]
    finals = stan_to_bill()   # --all: every cached FINAL report; a cached draft is skipped
    ids = ([os.path.basename(f)[:-5] for f in glob.glob(f"{BASE}/raw/stan/*.json") if int(os.path.basename(f)[:-5]) in finals]
           if args == ["--all"] else args)
    res = run(ids)
    out = f"{BASE}/out/diff_{'all' if args == ['--all'] else 'dev'}.json"
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    for r in res:
        ch = sum(1 for u in r["units"] if u["diff"] and any(o[0] != "=" for o in u["diff"]))
        print(r["stan"], r["bill"], "units", len(r["units"]), "changed", ch, "decisionLines", r["decisionLines"], "placed", r["placed"], "unparsed", r["unparsedCount"])
