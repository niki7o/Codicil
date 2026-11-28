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

BASE = os.path.join(os.path.dirname(__file__), "..", "data")

def clean(t):
    t = html.unescape(re.sub(r"<br\s*/?>", "\n", t)); t = re.sub(r"<[^>]+>", "", t)
    return [l.strip() for l in re.sub(r"[ \t ]+", " ", t).split("\n") if l.strip()]

DEC_SUPPORT = re.compile(r"^Комисията подкрепя текста на вносителя за (.+?)(?:,\s*като\s+(.*?))?\.?$")
DEC_REWRITE = re.compile(r"^Комисията подкрепя(?: по принцип)? текста на вносителя.*?предлага следната редакция на (.+?)[:.]?\s*$")
DEC_DROP = re.compile(r"^Комисията (?:не )?подкрепя(?: по принцип)? текста на вносителя.*?предлага\s+((?:§|чл\.)\s*\d+[а-я]?).*?(?:отхвърлен|отпадне)")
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

def law_name(rest):
    m = re.split(r"\s*\(|\s+се\s+|:|\s+поради\s+|\s+и\s+в\s+ЗИД", rest, maxsplit=1)[0].strip().rstrip(",")
    w = m.split()
    ok = bool(w) and w[0][0].isupper() and any(re.match(r"(закон|кодекс)", x, re.I) for x in w[:4])
    n = re.sub(r"\s+", " ", m).strip(" .")
    n = re.sub(r"^Закон за изменение и допълнение на ", "", n)
    n = re.sub(r"^Закона\b", "Закон", n); n = re.sub(r"^Кодекса\b", "Кодекс", n); n = re.sub(r"^Търговския закон", "Търговски закон", n)
    return n if ok else None

def laws_in(lines):
    out = []
    for l in lines:
        m = PAR_LAW.match(l)
        if m:
            n = law_name(m.group(1))
            if n and n not in out: out.append(n)
    return out

def toks(lines): return re.findall(r"\S+", " ".join(lines).replace("„", '"').replace("“", '"').replace("”", '"'))

def diff(a, b):
    A, B = toks(a), toks(b)
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if tag == "equal": ops.append(["=", " ".join(A[i1:i2])])
        else:
            if i2 > i1: ops.append(["-", " ".join(A[i1:i2])])
            if j2 > j1: ops.append(["+", " ".join(B[j1:j2])])
    return ops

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

    def close_prop(dec_line):
        nonlocal prop, mode
        prop["decision"] = dec_line; prop["stance"] = stance(dec_line)
        props.append(prop); prop = None; mode = "bill"

    for l in lines:
        # --- end of committee text?
        if mode == "ctext":
            m = START.match(l)
            ends = l.startswith("Комисията") or PROP.match(l) or (m and m.group(2) not in allowed and (m.group(1) == cur["kind"]))
            if not ends:
                cur["committee_text"].append(l); continue
            mode = "bill"; cur = None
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
        m = DEC_DROP.match(l)
        if m:
            units.append(mk(m.group(1), buf, props, "dropped", None, l[:200])); buf, props = [], []; continue
        m = DEC_SUPPORT.match(l)
        if m:
            units.append(mk(m.group(1), buf, props, "supported", None, m.group(2))); buf, props = [], []; continue
        m = DEC_REWRITE.match(l)
        if m:
            cur = mk(m.group(1), buf, props, "rewritten", [], None); units.append(cur); buf, props = [], []
            allowed = set(re.findall(r"\d+[а-я]?", m.group(1))); mode = "ctext"; continue
        m = DEC_NEW.match(l)
        if m:
            cur = mk(m.group(1), [], props, "new", [], None); cur["bill_text_lines"] = []; units.append(cur); props = []
            allowed = set(re.findall(r"\d+[а-я]?", m.group(1))); mode = "ctext"; continue
        m = DEC_OTHER_BILL.match(l)
        if m:
            units.append(mk(m.group(1), buf, props, "not_supported", None, None)); buf, props = [], []; continue
        if l.startswith("Комисията"):
            unparsed.append(l[:160]); continue
        buf.append(l)
    if prop: close_prop("")
    return {"mainLaw": mainlaw, "units": units, "unparsed": unparsed}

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
        r["otherLawsBill"] = other(bill); r["otherLawsCommittee"] = other(com or [])
        r["otherLawsAddedByCommittee"] = [n for n in r["otherLawsCommittee"] if n not in r["otherLawsBill"]]
        out.append(r)
    return {"mainLaw": parsed["mainLaw"], "units": out, "unparsed": parsed["unparsed"]}

def stan_to_bill():
    m = {}
    for f in glob.glob(f"{BASE}/raw/bill/*.json"):
        d = json.load(open(f))
        for lst in ("stan_list2_1", "stan_list2"):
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
        res.append(r)
    return res

if __name__ == "__main__":
    args = sys.argv[1:]
    ids = [os.path.basename(f)[:-5] for f in glob.glob(f"{BASE}/raw/stan/*.json")] if args == ["--all"] else args
    res = run(ids)
    out = f"{BASE}/out/diff_{'all' if args == ['--all'] else 'dev'}.json"
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    for r in res:
        ch = sum(1 for u in r["units"] if u["diff"] and any(o[0] != "=" for o in u["diff"]))
        print(r["stan"], r["bill"], "units", len(r["units"]), "changed", ch, "decisionLines", r["decisionLines"], "placed", r["placed"], "unparsed", r["unparsedCount"])
