"""One strict rule for "this paragraph changes another law", shared by detect.py, diffreport.py and reports.py.

Bulgarian drafting puts every amendment of another law in its own paragraph that STARTS with the law:
  § 34. В Закона за хазарта (обн., ДВ, бр. 26 от 2012 г.; …) се правят следните изменения: …    (amend, cited)
  § 13. В Закона за предучилищното и училищното образование (обн. …) чл. 281 се отменя.          (amend, cited)
  § 7. В Закона за X се правят следните изменения: …                                              (amend, verb)
  § 5. Законът за X (обн., ДВ, бр. …) се отменя.                                                  (repeal)
A law that is only mentioned is NOT a change and never matches, because it does not start the paragraph in
that form: "по реда на Закона за …", "съгласно …", "по смисъла на …", "в срока по …", "издадено по …".

Accepted variants: "§ …." / "§ __." placeholders in MPs' proposals, a leading quote („§ 91. …) when a report
quotes a new paragraph, OCR's "$" for "§" and "(Обн." / "(oбн." (Latin o), a law name wrapped onto the next line.
Deterministic, no AI. Tests: tests/test_lawrefs.py.
"""
import re

# the beginning of a law's name, in the forms used in amending paragraphs
_LAW = (r"(?:Закон(?:а|ът)?\s+(?:за|на)\s"
        r"|Кодекс(?:а|ът)?\s+(?:за|на)\s"
        r"|[А-Я][а-я]+(?:-[а-я]+)?\s+(?:процесуален\s+)?(?:кодекс|закон)(?:а|ът)?(?![а-я])"
        r"|Конституцията\b)")
# paragraph start: optional opening quote, § (or OCR's $), a number or a placeholder, then the dot; optionally a
# short bracket: an alinea number "(1)" or, in consolidated bills, the author "(Министерски съвет + ПГ ПП-ДБ)"
_PAR = r"^\s*[„\"“]?\s*[§$]\s*(?P<num>\d+[а-я]?)?\s*[.…_\-]{0,6}\s*(?:\([^()]{1,60}\)\s*)?"
# the official citation right after the name: a bracket that mentions the promulgation within its first words —
# "(обн., ДВ, бр. …", "(Обн. ДВ …", "(oбн." (Latin o), the short "(ДВ, бр. 70 от 2024 г.)", and forms copied from
# legal databases: "*(В сила от 01.01.2000 г. Обн. ДВ. бр.110 …", "(Попр. ДВ. бр.2 …, обн. ДВ. бр.275 …"
_CITE = r"\*?\s*\((?=[^()]{0,80}?(?:[ОоOo]бн\.|ДВ[\s,.]))"
_VERB = (r"(?:се\s+(?:правят|прави|изменя|изменят|допълва|допълват|отменя|отменят|създава|създават|заменя|заменят"
         r"|заличава|заличават)|думите|думата|в\s+чл\.|чл\.\s*\d)")

AMEND_CITED = re.compile(_PAR + r"В\s+(?P<name>" + _LAW + r"[^()]{0,250}?)\s*" + _CITE)
AMEND_VERB = re.compile(_PAR + r"В\s+(?P<name>" + _LAW + r"[^()]{0,250}?)\s+(?=" + _VERB + ")")
REPEAL = re.compile(_PAR + r"(?P<name>(?:Законът\s+за\s|Закон\s+за\s|Кодексът\s|[А-Я][а-я]+(?:-[а-я]+)?\s+"
                    r"(?:процесуален\s+)?(?:кодекс|закон)(?![а-я]))[^()]{0,250}?)\s*"
                    r"(?:\((?:[^()]|\([^()]*\)){0,3000}\)\s*)?се\s+отменя(?![а-я])")
# a line without the "§ N." number (some extracted texts lose the automatic numbering): only with the citation
BARE_CITED = re.compile(r"^\s*В\s+(?P<name>" + _LAW + r"[^()]{0,250}?)\s*" + _CITE)

_NEW_UNIT = re.compile(r"^\s*(?:[„\"“]?\s*[§$]|Чл\.|\d+\.\s)")


_SOFT_HYPHEN = re.compile("[­¬]")


def paragraphs(lines, max_join=3, max_chars=1500):
    """(index, text) for every line, with up to max_join following lines joined while they do not start a new
    unit (§ / Чл. / "1."), so a law name or citation wrapped by OCR is still seen whole. Soft hyphens
    ("процесуа¬лен") are removed and a word hyphenated at a line end is joined ("процесу-" + "ален")."""
    for i, line in enumerate(lines):
        text = _SOFT_HYPHEN.sub("", line)
        for nxt in lines[i + 1:i + 1 + max_join]:
            if _NEW_UNIT.match(nxt) or len(text) > max_chars: break
            nxt = _SOFT_HYPHEN.sub("", nxt)
            if re.search(r"[а-я]-$", text) and re.match(r"\s*[а-я]", nxt):
                text = text[:-1] + nxt.lstrip()
            else:
                text += " " + nxt
        yield i, text


def clean_name(name):
    n = re.sub(r"\s+", " ", name).strip(" ,.;:*")
    return n


def amendments(lines, allow_bare=False):
    """Every paragraph in `lines` that amends or repeals a law:
    [{"i": line index, "par": "§ 34" or None, "name": law name as written, "kind": "amend"|"repeal",
      "cited": bool (has the "(обн." citation), "line": the paragraph start}]"""
    if isinstance(lines, str): lines = lines.split("\n")
    out = []
    for i, text in paragraphs(lines):
        m = AMEND_CITED.match(text) or AMEND_VERB.match(text)
        kind = "amend"
        if not m:
            m = REPEAL.match(text); kind = "repeal"
        if not m and allow_bare:
            m = BARE_CITED.match(text); kind = "amend"
        if not m: continue
        name = clean_name(m.group("name"))
        if not name or len(name) > 250: continue
        num = m.groupdict().get("num")
        out.append({"i": i, "par": f"§ {num}" if num else None, "name": name, "kind": kind,
                    "cited": bool(re.search(_CITE, text[m.start("name"):m.end() + 40])),
                    "line": lines[i]})
    return out
