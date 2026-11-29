"""Full first-reading text vs full second-reading text of a bill, aligned line by line (offline, stdlib only).

Both documents come from the committee's second-reading report, which repeats the bill paragraph by paragraph:
  first reading  = every paragraph as submitted (billText),
  second reading = every paragraph as the committee proposes it: its new wording (rewritten), the submitted text
                   when it supports it unchanged, new paragraphs inserted, dropped paragraphs removed.
The two are aligned with difflib on normalized lines (pipeline/textnorm.py: case, quotes, spacing, punctuation,
numbers as digits or words, abbreviations, law-name case forms and the paragraph number at the start of a line are
ignored, so "3 месеца" -> "три месеца" or "§ 50." -> "§ 51." is not a change). The original text is kept for
display; changed words ("ls"/"rs" runs of [text, changed]) are also judged on normalized words. Inside a
changed block, lines are paired by similarity, not by position. Output rows:
  {"t": "eq", "lines": [...]}                              unchanged run
  {"t": "ch", "l": a, "r": b, "minor": bool, "u": i}      changed line (minor = only numbering/quotes/spacing)
  {"t": "del", "l": a, "u": i} / {"t": "ins", "r": b, "u": i}
"u" is the index of the report unit the line belongs to, so the page can mark high-level changes.
"""
import difflib

from textnorm import norm, word_segments

def key(line):
    """Comparison key (textnorm.norm, leading paragraph number ignored): spelling-only differences are equal."""
    return norm(line, True)

def second_reading(u):
    d = u["decision"]
    if d in ("rewritten", "new"):
        return u.get("committeeText") or []
    if d in ("not_supported", "dropped"):
        return []
    return u.get("committeeText") or u.get("billText") or []   # supported (or pending: decision not in the report)

def documents(units):
    a, b = [], []
    for i, u in enumerate(units):
        a += [(l, i) for l in u.get("billText") or [] if l.strip()]
        b += [(l, i) for l in second_reading(u) if l.strip()]
    return a, b

def _pair(al, bl):
    """Pair lines of a replace block by similarity, keeping order; unpaired lines become del/ins."""
    if len(al) * len(bl) > 40_000:            # very large blocks: no pairing, just removed then added
        return [("del", x, None) for x in al] + [("ins", None, y) for y in bl]
    out, j = [], 0
    kb = [key(y[0]) for y in bl]
    for x in al:
        best, bj, kx = 0.0, None, key(x[0])
        for k in range(j, len(bl)):
            sm = difflib.SequenceMatcher(None, kx, kb[k], autojunk=False)
            if sm.real_quick_ratio() <= best or sm.quick_ratio() <= best: continue
            r = sm.ratio()
            if r > best: best, bj = r, k
        if bj is not None and best >= 0.5:
            out += [("ins", None, y) for y in bl[j:bj]] + [("ch", x, bl[bj])]
            j = bj + 1
        else:
            out.append(("del", x, None))
    return out + [("ins", None, y) for y in bl[j:]]

def align(units):
    a, b = documents(units)
    sm = difflib.SequenceMatcher(None, [key(x[0]) for x in a], [key(y[0]) for y in b], autojunk=False)
    rows = []
    def ch(x, y, minor):
        ls, rs = word_segments(x[0], y[0])      # changed words, judged on normalized words, shown as written
        rows.append({"t": "ch", "l": x[0], "r": y[0], "ls": ls, "rs": rs, "minor": minor, "u": y[1]})
    def eq(line):
        if rows and rows[-1]["t"] == "eq": rows[-1]["lines"].append(line)
        else: rows.append({"t": "eq", "lines": [line]})
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for x, y in zip(a[i1:i2], b[j1:j2]):
                if x[0] == y[0]: eq(y[0])
                else: ch(x, y, True)                 # same after normalization: spelling/numbering only
            continue
        for t, x, y in _pair(a[i1:i2], b[j1:j2]):
            if t == "ch": ch(x, y, key(x[0]) == key(y[0]))
            elif t == "del": rows.append({"t": "del", "l": x[0], "u": x[1]})
            else: rows.append({"t": "ins", "r": y[0], "u": y[1]})
    return rows
