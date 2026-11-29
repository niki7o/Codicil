"""AI summaries (OpenAI, at ingestion only, cached) of paragraphs the committee rewrote for second reading.

Input per summary is ONLY the bill text and the committee text of one rewritten paragraph, taken from
data/out/diff_all.json (pipeline/diffreport.py). Nothing else is sent: no bill numbers, names, dates or links.
Output: 1-2 Bulgarian sentences on what changes. Every summary goes through a programmatic gate before use:
each number, month, article/paragraph reference and law name in the summary must occur in the two input texts,
and the project's forbidden words are rejected. Rejected summaries are stored (so they are not paid for again)
but never shown; the card then shows the diff only. Shown with "AI резюме — провери в оригинала".

Cache: data/ai/summaries.jsonl, one JSON line per paragraph, keyed by sha256(prompt version + model + texts).
API: OpenAI Responses API (POST {AI_BASE_URL}/responses; text in output[] -> type "message" -> content[] ->
type "output_text"), as documented at developers.openai.com (28 Nov 2026). OpenAI states API data is not used
for training. Configuration in the untracked .env: AI_API_KEY, AI_MODEL (e.g. gpt-6-luna), optional AI_BASE_URL,
AI_REASONING_EFFORT (default "none"; some models reject it, then set "low"), AI_PRICE_IN / AI_PRICE_OUT.

Usage:
  python3 pipeline/summarize.py --dry-run              # how many paragraphs, estimated cost; no API calls
  python3 pipeline/summarize.py --limit 5              # summarise 5 paragraphs (52nd Assembly first)
  python3 pipeline/summarize.py --max-usd 0.30         # stop before the estimated spend passes $0.30
  python3 pipeline/summarize.py --bill 52-653-01-51    # only paragraphs of one bill's reports
"""
import argparse, datetime, hashlib, json, os, re, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diffreport  # noqa: E402  (apply_baseline)

BASE = os.path.join(os.path.dirname(__file__), "..")
DIFF = os.path.join(BASE, "data", "out", "diff_all.json")
OUT = os.path.join(BASE, "data", "ai", "summaries.jsonl")
PROMPT_VERSION = "sum-v6"   # v6: judged against the WHOLE bill — the model gets every law the bill already amends
# v5: reject unless proven — a change counts only with certainty + a verbatim quote of it
# v4: evidence + certainty for flags; v3: flags as JSON; v2: compare only A with B; separate prompt for new paragraphs
MAX_INPUT_CHARS = 12_000       # longer paragraphs (e.g. whole budget tables) are skipped, not cut
MIN_GAP = float(os.environ.get("AI_MIN_GAP", "1"))
# Prices for gpt-6-luna, USD per 1M tokens (developers.openai.com/api/docs/pricing, Standard, 28 Nov 2026).
PRICE_IN = float(os.environ.get("AI_PRICE_IN", "0.10"))
PRICE_OUT = float(os.environ.get("AI_PRICE_OUT", "0.50"))
LABEL = "AI резюме — провери в оригинала"

_RULES = (
    "Използвай само информацията от дадения текст. Не добавяй числа, дати, имена, институции или закони, "
    "които ги няма в текста; ако споменаваш число, член или закон, пиши го точно както е в текста. "
    "Не оценявай законосъобразност, мотиви, намерения или последици. "
    "Никога не използвай думите „нарушение“, „нарушения“, „незаконно“, „корупция“, „измама“, „скрит“, "
    "„прокарано“, дори ако ги има в текста. "
    "Всичко, което поставяш в кавички, трябва да е копирано дума по дума от текста; ако не можеш да цитираш "
    "точно, не използвай кавички. Не използвай предположения („вероятно“, „може би“, „изглежда“). "
    # v5: reject unless proven. A change counts only if the model is certain AND quotes it word for word.
    "Освен резюмето (summary) провери дали има промяна, като приемаш, че НЯМА промяна, докато не я докажеш "
    "с точен цитат. Ако не си сигурен — отговорът е „няма промяна“. "
    "change_type: \"substantive\" само ако можеш да цитираш дума по дума разпоредба от Б (или от новия "
    "параграф), която променя смисъла: число, срок, размер, кръг от лица, задължение, право, санкция или "
    "условие; \"editorial\", ако разликите са само в думите, правописа, пунктуацията, номерацията, препратките "
    "или начина на изписване; \"no_real_change\", ако текстовете казват едно и също; ако не си сигурен — "
    "\"editorial\". "
    "amends_other_law: \"yes\" само ако можеш да цитираш дума по дума изречението, с което друг закон (различен "
    "от закона, който законопроектът изменя, И различен от всеки закон в списъка „Внесеният законопроект вече "
    "изменя“ — тези закони законопроектът изменя още при внасянето, в друг свой параграф) се изменя, допълва или отменя — например „В Закона за … се "
    "правят следните изменения“ или „В Кодекса за … думите … се заменят …“; \"no\", ако друг закон само се "
    "споменава, ако се изменя самият закон по законопроекта или закон от списъка „Внесеният законопроект вече "
    "изменя“; \"not_applicable\", ако не става дума за друг "
    "закон; ако не си сигурен — \"no\". "
    "evidence: точен откъс от текста (до 25 думи), копиран дума по дума, който доказва промяната: при "
    "amends_other_law = \"yes\" — изречението, което изменя другия закон, с името на закона; иначе при "
    "change_type = \"substantive\" — изменената разпоредба; празен низ, ако няма промяна. "
    "certain: true само ако цитатът недвусмислено доказва промяната; иначе false. "
    "flag_reason: до 15 думи защо, с думи от текста; празен низ, ако няма какво да се отбележи.")

SCHEMA = {   # OpenAI Structured Outputs (strict): text.format = {"type": "json_schema", ...}
    "type": "object", "additionalProperties": False,
    "required": ["summary", "change_type", "amends_other_law", "evidence", "certain", "flag_reason"],
    "properties": {
        "summary": {"type": "string"},
        "change_type": {"type": "string", "enum": ["substantive", "editorial", "no_real_change"]},
        "amends_other_law": {"type": "string", "enum": ["yes", "no", "not_applicable"]},
        "evidence": {"type": "string"},
        "certain": {"type": "boolean"},
        "flag_reason": {"type": "string"},
    },
}

INSTRUCTIONS = (   # a paragraph the committee rewrote: bill text (A) vs committee text (B)
    "Обясняваш на обикновени граждани какво променя парламентарна комисия в един параграф на законопроект. "
    "Получаваш два текста: А) текстът на вносителя и Б) текстът, който комисията предлага за второ гласуване. "
    "Напиши 1–2 кратки изречения на български: какво е различно в Б спрямо А. "
    "Сравнявай само А с Б: не описвай промени в действащия закон, които вече са в текста на вносителя. "
    "Ако съдържанието е същото и се различава само начинът на изписване (например цяло изречение е заменено "
    "с отделни думи, разделено е на точки или е преномерирано), кажи с едно изречение, че промяната е "
    "редакционна или правно-техническа. " + _RULES)

INSTRUCTIONS_NEW = (   # a paragraph the committee created; there is no bill text
    "Обясняваш на обикновени граждани нов параграф, който парламентарна комисия предлага да се добави към "
    "законопроект между първо и второ гласуване; в първоначалния законопроект го няма. "
    "Получаваш само текста на новия параграф. Напиши 1–2 кратки изречения на български: какво въвежда. "
    "Ако той изменя друг закон, назови този закон точно както е в текста. " + _RULES)

MONTHS = ("януари", "февруари", "март", "април", "май", "юни", "юли", "август", "септември", "октомври", "ноември", "декември")
FORBIDDEN = ("нарушени", "незаконн", "корупци", "измам", "скрит", "прокаран")

def load_env():
    """KEY=VALUE lines from the repo's .env (never printed); real environment variables win."""
    p = os.path.join(BASE, ".env")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

def norm(s):
    s = s.replace(" ", " ").replace("„", '"').replace("“", '"').replace("”", '"').lower()
    s = re.sub(r"\bзакона?\b|\bзаконът\b", "закон", s)
    s = re.sub(r"\bкодекса?\b|\bкодексът\b", "кодекс", s)
    # references written in words ("Алинея 3", "алинеи 5 и 6", "член 12", "точка 4") -> "ал. 3", "чл. 12", "т. 4"
    s = re.sub(r"\bалине(?:я|и|ята)\s+(?=\d)", "ал. ", s)
    s = re.sub(r"\bчлен(?:ове|а|ът)?\s+(?=\d)", "чл. ", s)
    s = re.sub(r"\bточк(?:а|и|ата)\s+(?=\d)", "т. ", s)
    s = re.sub(r"\bпараграф(?:и|а|ът)?\s+(?=\d)", "§ ", s)
    return re.sub(r"\s+", " ", s)

def sentence_count(text):
    # a sentence ends at . ! ? followed by a capital letter or the end; abbreviations such as "ал. 4",
    # "чл. 5", "т. 3", "лв." followed by a digit or a lower-case word do not end a sentence
    return len(re.findall(r"[.!?](?=\s+[А-ЯA-Z„\"]|\s*$)", text.strip()))

def ref_numbers(src):
    """{"ал.": {"1", "2", "4", "5", …}, "чл.": {…}, …}: every number the source cites after a reference marker,
    including lists and ranges ("ал. 1, 2 и 4", "ал. 5 - 9" -> 5..9)."""
    refs = {}
    for m in re.finditer(r"(чл\.|ал\.|т\.|§)\s*(\d+[а-я]?(?:\s*(?:,|и|-|–)\s*\d+[а-я]?)*)", src):
        part = m.group(2)
        nums = set(re.findall(r"\d+[а-я]?", part))
        for a, b in re.findall(r"(\d+)\s*[-–]\s*(\d+)", part):
            a, b = int(a), int(b)
            if a < b and b - a <= 30: nums |= {str(n) for n in range(a, b + 1)}
        refs.setdefault(m.group(1), set()).update(nums)
    return refs

def range_numbers(src):
    # numbers inside explicit ranges in the source ("Алинеи 5 - 9", "ал. 1-4") are allowed in a summary
    nums = set()
    for a, b in re.findall(r"(\d+)\s*[-–]\s*(\d+)", src):
        a, b = int(a), int(b)
        if a < b and b - a <= 30: nums |= {str(n) for n in range(a, b + 1)}
    return nums

def gate(summary, source):
    """Reasons to reject a summary; an empty list means it passes. Pure function, see tests/test_summarize_gate.py."""
    reasons = []
    s, src = norm(summary), norm(source)
    if not s.strip():
        return ["empty summary"]
    if len(summary) > 600 or sentence_count(summary) > 3:
        reasons.append("longer than 1-2 sentences")
    src_numbers = set(re.findall(r"\d+", src.replace(" ", "")))  # "10 346,7" in the source also matches "10346"
    src_numbers |= set(re.findall(r"\d+", src)) | range_numbers(src)
    for d in re.findall(r"\d+", s):
        if d not in src_numbers:
            reasons.append(f"number {d} not in the source")
    for m in MONTHS:
        if re.search(rf"\b{m}\b", s) and not re.search(rf"\b{m}\b", src):
            reasons.append(f"month {m} not in the source")
    refs = ref_numbers(src)
    for m in re.finditer(r"(чл\.|ал\.|т\.|§)\s*(\d+[а-я]?)", s):
        if m.group(2) not in refs.get(m.group(1), set()):
            reasons.append(f"reference {m.group(1)} {m.group(2)} not in the source")
    # law names: "закон за …" or an adjective ending in -ия/-ият/-ото before "кодекс" ("наказателния кодекс");
    # not any word before "кодекс" ("променя кодекса" is not a law name)
    for m in re.finditer(r"(закон за [^,.;:()\"]{3,60}|[а-я-]+(?:ия|ият|ото) (?:процесуален )?кодекс)", s):
        name = m.group(1).strip()
        if name[:24] not in src:
            reasons.append(f"law \"{name}\" not in the source")
    for w in FORBIDDEN:
        if w in s:
            reasons.append(f"forbidden word ({w}…)")
    # strict: anything the summary puts in quotation marks must be copied word for word from the source
    for q in re.findall(r"[„\"“]([^„“”\"]{2,300})[“”\"]", summary):
        if not verbatim(q, source):
            reasons.append(f"quote not in the source: „{q[:40]}…“")
    for w in ("вероятно", "може би", "изглежда"):
        if re.search(rf"\b{w}\b", s):
            reasons.append(f"speculation ({w})")
    return reasons

def verbatim(excerpt, source):
    """True if `excerpt` occurs in `source` word for word (ignoring case, spacing, quote style and edge punctuation)."""
    flat = lambda t: re.sub(r"\s+", " ", t.replace(" ", " ").replace("„", '"').replace("“", '"')
                            .replace("”", '"').lower()).strip(" .,;:\"")
    e = flat(excerpt.replace("­", "").replace("¬", ""))
    return bool(e) and e in flat(source.replace("­", "").replace("¬", ""))

# A proof stitched from several quoted pieces ("„В Кодекса за …“ … „в чл. 123а … се заменят …“"; prompt v6 answers
# like this): every piece must occur word for word, and at least one piece must be a real sentence (4+ words).
_PIECES = re.compile(r"\s*(?:…|\.\.\.|;|[“”\"]\s*[,;]?\s*[„\"])\s*")

def verbatim_parts(excerpt, source):
    if verbatim(excerpt, source): return True
    parts = [p.strip(" „“”\"'.,;:") for p in _PIECES.split(excerpt or "")]
    parts = [p for p in parts if p]
    return len(parts) > 1 and all(verbatim(p, source) for p in parts) and max(len(p.split()) for p in parts) >= 4

_DRAFTING = set("в се правят следните изменения и допълнения допълнение изменение изменя изменят така създава създават "
                "отменя отменят заличават заличава заменят заменя със с думите думата думи изречение изречения първо второ "
                "трето четвърто пето алинея алинеи ал т точка точки чл член буква букви накрая след пред запетая запетаята "
                "поставя добавя добавят досегашната досегашният досегашното става стават текстът текста основният текст преди "
                "на от за по а или".split())
_CITATION = re.compile(r"\((?:[^()]|\([^()]*\)){0,3000}?(?:обн\.|ДВ[\s,.])(?:[^()]|\([^()]*\)){0,3000}?\)")

def substantive(u):
    """A rewrite whose CONTENT changed: at least 3 changed content words, or a changed number, after ignoring
    State Gazette citation brackets ("(обн., ДВ, бр. …)" lists are updated routinely), paragraph/article numbers,
    drafting words ("се правят следните изменения", "думите", …) and punctuation."""
    def side(op):
        t = " ".join(x for o, x in (u.get("diff") or []) if o == op)
        t = _CITATION.sub(" ", t)
        t = re.sub(r"(?:§|чл\.|ал\.|т\.)\s*\d+[а-я]?", " ", t)
        return t
    rem, add = side("-"), side("+")
    words = lambda t: [w for w in re.findall(r"[а-яa-z]+", t.lower()) if w not in _DRAFTING and len(w) > 2]
    nums = lambda t: sorted(re.findall(r"\d[\d ,.]*\d|\d", t))
    changed = set(words(rem)) ^ set(words(add))
    return len(changed) >= 3 or nums(rem) != nums(add)

def units(only_bill=None, scope="signals"):
    """Paragraphs to summarise, 52nd Assembly first, newest first.
    scope="signals" (default): only committee changes that amend ANOTHER law — the product's core signal —
      (a) new paragraphs the committee creates ("предлага да се създаде нов §") that amend another law, and
      (b) rewritten paragraphs whose committee text adds an amendment of another law.
    scope="all": also every other rewritten paragraph that parsed cleanly and actually changed (routine
      redrafting included; ~800 on 28 Nov: committees rewrite about 1 in 6 paragraphs at second reading)."""
    def num(l):
        m = re.match(r"^(?:§|Чл\.)\s*(\d+[а-я]?)\.", l); return m.group(1) if m else None
    out = []
    main_law = {}   # bill sign -> the law the bill amends (from its title, via detect.py), given to the model as context
    _bj = os.path.join(BASE, "data", "out", "bills.json")
    if os.path.exists(_bj):
        main_law = {b["sign"]: b.get("mainLaw") for b in json.load(open(_bj, encoding="utf-8"))}
    for r in json.load(open(DIFF, encoding="utf-8")):
        if only_bill and r.get("bill") != only_bill: continue
        # v6: the same whole-bill baseline as the report parser — a law the bill already amends anywhere (or, for a
        # consolidated bill, any of its original bills does) is not "added by the committee"
        r = diffreport.apply_baseline(r)
        ml = main_law.get(r.get("bill")) or r.get("mainLaw") or ""
        bl = [n for n in r.get("baselineLaws") or [] if n != ml]
        for u in r["units"]:
            other_law = bool(u.get("otherLawsAddedByCommittee"))
            if u["decision"] == "new" and u["committeeText"] and other_law:
                out.append({"stan": r["stan"], "bill": r.get("bill"), "date": r.get("date"), "label": u["label"],
                            "kind": "new", "mainLaw": ml, "billLaws": bl, "billText": "", "committeeText": "\n".join(u["committeeText"]),
                            "otherLaws": u["otherLawsAddedByCommittee"]})
                continue
            if u["decision"] != "rewritten" or not u["billText"] or not u["committeeText"]: continue
            if scope == "signals" and not other_law: continue
            if scope == "focus" and not other_law and not (str(r.get("bill") or "").startswith("52-") and substantive(u)):
                continue
            lab = re.search(r"\d+[а-я]?", u["label"])
            if not lab or num(u["billText"][0]) != lab.group(0) or num(u["committeeText"][0]) is None: continue
            if not any(o[0] != "=" for o in (u["diff"] or [])): continue
            bill, com = "\n".join(u["billText"]), "\n".join(u["committeeText"])
            out.append({"stan": r["stan"], "bill": r.get("bill"), "date": r.get("date"), "label": u["label"],
                        "kind": "rewritten", "mainLaw": ml, "billLaws": bl, "billText": bill, "committeeText": com,
                        "otherLaws": u.get("otherLawsAddedByCommittee") or []})
    out.sort(key=lambda x: str(x["date"] or ""), reverse=True)            # newest report first …
    out.sort(key=lambda x: not (x["bill"] or "").startswith("52-"))      # … within the 52nd Assembly first (stable)
    return out

def key_of(model, u):
    laws = "; ".join(u.get("billLaws") or [])
    return hashlib.sha256(f"{PROMPT_VERSION}\n{model}\n{laws}\n{u['billText']}\n---\n{u['committeeText']}".encode()).hexdigest()

def cost(tin, tout): return tin / 1e6 * PRICE_IN + tout / 1e6 * PRICE_OUT

class Stop(Exception): pass

class OpenAI:
    def __init__(self):
        self.key, self.model = os.environ.get("AI_API_KEY"), os.environ.get("AI_MODEL")
        self.base = os.environ.get("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.effort = os.environ.get("AI_REASONING_EFFORT", "low")   # strict mode: think a little before answering
        self._last = 0.0; self.tin = self.tout = 0

    def summarize(self, u):
        ctx = f"Законопроектът изменя: {u['mainLaw']}\n" if u.get("mainLaw") else ""
        if u.get("billLaws"):
            ctx += "Внесеният законопроект вече изменя (в целия си текст): " + "; ".join(u["billLaws"]) + "\n"
        ctx += "\n" if ctx else ""
        if u.get("kind") == "new":
            body = {"model": self.model, "instructions": INSTRUCTIONS_NEW, "max_output_tokens": 1500,
                    "input": f"{ctx}Нов параграф, предложен от комисията:\n{u['committeeText']}"}
        else:
            body = {"model": self.model, "instructions": INSTRUCTIONS, "max_output_tokens": 1500,
                    "input": f"{ctx}А) Текст на вносителя:\n{u['billText']}\n\nБ) Текст на комисията:\n{u['committeeText']}"}
        body["text"] = {"format": {"type": "json_schema", "name": "stowaway_summary", "schema": SCHEMA, "strict": True}}
        if self.effort: body["reasoning"] = {"effort": self.effort}
        return self._post(body)

    def ask(self, instructions, text, schema, name, max_tokens=4000):
        """Any strict-JSON question (used by ai_scan.py). Returns (answer, input tokens, output tokens)."""
        body = {"model": self.model, "instructions": instructions, "max_output_tokens": max_tokens, "input": text,
                "text": {"format": {"type": "json_schema", "name": name, "schema": schema, "strict": True}}}
        if self.effort: body["reasoning"] = {"effort": self.effort}
        return self._post(body)

    def _post(self, body):
        req = urllib.request.Request(f"{self.base}/responses", data=json.dumps(body).encode(), method="POST",
                                     headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"})
        for attempt in range(3):
            w = MIN_GAP - (time.time() - self._last)
            if w > 0: time.sleep(w)
            self._last = time.time()
            try:
                with urllib.request.urlopen(req, timeout=120) as r: d = json.loads(r.read())
                break
            except urllib.error.HTTPError as e:
                msg = e.read()[:400].decode("utf-8", "replace")
                if e.code == 429 and ("insufficient_quota" in msg or "billing" in msg):
                    raise Stop(f"OpenAI quota/billing: {msg}")
                if e.code in (429, 500, 502, 503) and attempt < 2:
                    time.sleep(30 * (attempt + 1)); continue
                if e.code == 429: raise Stop(f"rate limited: {msg}")
                raise RuntimeError(f"HTTP {e.code}: {msg}") from None
            except urllib.error.URLError as e:
                if attempt < 2: time.sleep(10); continue
                raise RuntimeError(f"network: {e.reason}") from None
        u_ = d.get("usage") or {}
        self.tin += u_.get("input_tokens") or 0; self.tout += u_.get("output_tokens") or 0
        parts = [c for o in d.get("output") or [] if o.get("type") == "message" for c in o.get("content") or []]
        refusal = next((c.get("refusal") for c in parts if c.get("type") == "refusal"), None)
        if refusal: raise RuntimeError(f"model refused: {str(refusal)[:200]}")
        if d.get("status") == "incomplete":
            raise RuntimeError(f"incomplete answer: {(d.get('incomplete_details') or {}).get('reason')}")
        raw = "".join(c.get("text", "") for c in parts if c.get("type") == "output_text")
        try:
            out = json.loads(raw)
        except ValueError:
            raise RuntimeError(f"answer is not the expected JSON: {raw[:120]!r}") from None
        return out, u_.get("input_tokens") or 0, u_.get("output_tokens") or 0

def verdict(out, u, src):
    """Reject unless proven (prompt v5). Returns (accepted, evidence_is_verbatim).
    A rewrite of the bill's own law is accepted only if the model says "substantive", is certain, and its evidence
    occurs word for word in the texts. A "changes another law" signal is accepted only if the model says "yes", is
    certain, and quotes the actual change word for word from the committee's text; which law it is was already
    established by the code (lawrefs.py). Everything else is rejected."""
    evidence = (out.get("evidence") or "").strip()
    certain = out.get("certain") is True
    ev_ok = bool(evidence) and verbatim_parts(evidence, src)
    if u["otherLaws"]:
        return (out.get("amends_other_law") == "yes" and certain and bool(evidence)
                and verbatim_parts(evidence, u["committeeText"])), ev_ok
    return (out.get("change_type") == "substantive" and certain and ev_ok), ev_ok

def regate():
    """Re-apply the current gate AND the current accept/reject verdict to every cached summary (no API calls),
    e.g. after fixing the rules; rewrites the cache atomically."""
    if not os.path.exists(OUT):
        print("no cached summaries"); return
    U = {(u["stan"], u["label"]): u for u in units(scope="all")}
    recs, changed = [], 0
    for line in open(OUT, encoding="utf-8"):
        try: r = json.loads(line)
        except ValueError: continue
        u = U.get((r.get("stan"), r.get("label")))
        if u is not None:
            s = u.get("mainLaw", "") + "\n" + u["billText"] + "\n" + u["committeeText"]
            reasons = gate(r.get("summary", ""), s)
            if r.get("gate", {}).get("reasons") != reasons: changed += 1
            r["gate"] = {"passed": not reasons, "reasons": reasons}
            f = r.get("ai_flags") or {}
            if "status" in f:   # v5 records: recompute the verdict from the stored answer
                acc, ev_ok = verdict(f, u, s)
                new = "accepted" if acc else "rejected"
                if f.get("status") != new: changed += 1
                f["status"], f["evidence_verified"] = new, ev_ok
        recs.append(r)
    tmp = OUT + ".part"
    with open(tmp, "w", encoding="utf-8") as fh:
        for r in recs: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, OUT)
    print(f"re-gated {len(recs)} summaries: {changed} changed, "
          f"{sum(1 for r in recs if r.get('gate', {}).get('passed'))} pass, "
          f"{sum(1 for r in recs if not r.get('gate', {}).get('passed'))} rejected")

def main():
    ap = argparse.ArgumentParser(description="AI summaries of rewritten paragraphs (OpenAI), with a gate")
    ap.add_argument("--dry-run", action="store_true", help="count paragraphs and estimate cost; no API calls")
    ap.add_argument("--limit", type=int, help="at most N new summaries this run")
    ap.add_argument("--max-usd", type=float, help="stop before the estimated spend of this run passes this amount")
    ap.add_argument("--bill", help="only paragraphs from the reports of this bill sign")
    ap.add_argument("--scope", choices=("signals", "focus", "all"), default="focus",
                    help="signals: only committee changes that amend another law; focus (default): signals + rewrites "
                         "in the 52nd Assembly whose content changed; all: every clean rewrite")
    ap.add_argument("--per-report", type=int, help="at most N new paragraphs per committee report this run "
                                                   "(spreads a sample across bills, e.g. for the manual check)")
    ap.add_argument("--regate", action="store_true",
                    help="re-check all cached summaries with the current gate (no API calls), e.g. after a gate fix")
    args = ap.parse_args()
    if not os.path.exists(DIFF):
        sys.exit("No data/out/diff_all.json - run pipeline/diffreport.py --all first.")
    if args.regate:
        regate(); return
    load_env()
    model = os.environ.get("AI_MODEL", "")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            try: done.add(json.loads(line)["key"])
            except (ValueError, KeyError): pass
    todo, too_long = [], 0
    for u in units(args.bill, args.scope):
        if len(u["billText"]) + len(u["committeeText"]) > MAX_INPUT_CHARS: too_long += 1; continue
        if key_of(model, u) not in done: todo.append(u)
    if args.per_report:
        seen, spread = {}, []
        for u in todo:
            if seen.get(u["stan"], 0) < args.per_report:
                spread.append(u); seen[u["stan"]] = seen.get(u["stan"], 0) + 1
        todo = spread
    if args.limit: todo = todo[: args.limit]
    est_in = sum((len(u["billText"]) + len(u["committeeText"]) + len(INSTRUCTIONS)) / 2.5 for u in todo)
    kinds = {k: sum(1 for u in todo if u["kind"] == k) for k in ("new", "rewritten")}
    print(f"scope {args.scope}: {len(todo)} paragraphs to summarise (new paragraphs: {kinds['new']}, rewritten: "
          f"{kinds['rewritten']}; {too_long} skipped as longer than {MAX_INPUT_CHARS} chars), "
          f"estimated ~${cost(est_in, 150 * len(todo)):.2f} at ${PRICE_IN}/${PRICE_OUT} per 1M", flush=True)
    if args.dry_run or not todo: return
    if not os.environ.get("AI_API_KEY") or not model:
        print("SKIP: set AI_API_KEY and AI_MODEL in .env (see README, 'AI summary setup'). Nothing was sent.")
        return
    ai, passed, rejected = OpenAI(), 0, 0
    with open(OUT, "a", encoding="utf-8") as fh:
        for i, u in enumerate(todo, 1):
            if args.max_usd is not None:
                est = cost((len(u["billText"]) + len(u["committeeText"]) + len(INSTRUCTIONS)) / 2.5, 150)
                if cost(ai.tin, ai.tout) + est > args.max_usd:
                    print(f"STOP: spending cap ${args.max_usd:.2f} reached (~${cost(ai.tin, ai.tout):.2f}).", flush=True); break
            try:
                out, tin, tout = ai.summarize(u)
            except Stop as e:
                print(f"STOP: {e}", flush=True); break
            except RuntimeError as e:
                print(f"ERR {u['bill']} {u['label']}: {e}", flush=True); continue
            src = u.get("mainLaw", "") + "\n" + u["billText"] + "\n" + u["committeeText"]
            text = (out.get("summary") or "").strip()
            reasons = gate(text, src)
            # the flag's reason goes through the same gate (no invented numbers, laws, words); if it fails it is
            # dropped, the flags themselves are enum values and are kept
            why = (out.get("flag_reason") or "").strip()
            if why and [r for r in gate(why, src) if "sentences" not in r]: why = ""
            evidence = (out.get("evidence") or "").strip()
            accepted, ev_ok = verdict(out, u, src)
            flags = {"status": "accepted" if accepted else "rejected",
                     "change_type": out.get("change_type"), "amends_other_law": out.get("amends_other_law"),
                     "evidence": evidence, "evidence_verified": ev_ok, "certain": out.get("certain"),
                     "reason": why, "verified_by": None}   # the AI's verdict; a person can overrule it
            passed += not reasons; rejected += bool(reasons)
            fh.write(json.dumps({"key": key_of(model, u), "stan": u["stan"], "bill": u["bill"], "label": u["label"],
                                 "kind": u["kind"], "otherLaws": u["otherLaws"],
                                 "model": model, "prompt": PROMPT_VERSION, "label_ui": LABEL,
                                 "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                                 "summary": text, "gate": {"passed": not reasons, "reasons": reasons}, "ai_flags": flags,
                                 "tokens_in": tin, "tokens_out": tout}, ensure_ascii=False) + "\n"); fh.flush()
            flag_note = " [accepted]" if accepted else \
                f" [REJECTED by AI: {flags['change_type']}, other law: {flags['amends_other_law']}, " \
                f"certain={flags['certain']}, quote verbatim={ev_ok}]"
            print(f"[{i}/{len(todo)}] {u['bill']} {u['label']}: {'OK' if not reasons else 'REJECTED ' + '; '.join(reasons)}{flag_note}", flush=True)
    print(f"this run: {passed} passed, {rejected} rejected by the gate, {ai.tin}+{ai.tout} tokens, "
          f"~${cost(ai.tin, ai.tout):.2f}", flush=True)

if __name__ == "__main__":
    main()
