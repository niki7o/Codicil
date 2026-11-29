"""Last step for the signals (code only, no AI, no downloads). pipeline/signals.py calls finalize() before it writes;
`python3 pipeline/finalize.py` applies the same step to the already built signals.json files, for a checkout that
does not have the local caches needed to rebuild them. Running it twice gives the same result.

It reads only the committee report rows saved next to the signals (data/out/bills/{sign}.json):
  1. drops a "numbers" signal whose only difference is rounding (differences under 1; CLAUDE.md); one with rounding
     and another edit becomes a "rewrite" signal;
  2. completes a quote that stops before the change it announces, with the report's own next lines;
  3. adds "changes": the changed lines of a "numbers" signal, submitted text next to committee text;
  4. gives every law one name (pipeline/lawnames.py).
"""
import json
import os
import re
from decimal import Decimal

import lawnames

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BILLS = os.path.join(ROOT, "data", "out", "bills")
OUT = [os.path.join(ROOT, "data", "out", "signals.json"), os.path.join(ROOT, "web", "public", "data", "signals.json")]

NUM = re.compile(r"\d{1,3}(?:[  ]\d{3})+(?:,\d+)?|\d+(?:,\d+)?")
REF = re.compile(r"(?:§|чл\.|ал\.|т\.|буква|точка|алинея|член|параграф)\s*\d+[а-я]?(?:\s*(?:[-–,и]|до)\s*\d+[а-я]?)*", re.I)
LEAD = re.compile(r"^\s*(?:§\s*\d+[а-я]?\.|Чл\.\s*\d+[а-я]?\.|\(\d+\)|\d+[а-я]?\.)\s*")
CITE = re.compile(r"\((?:[^()]|\([^()]*\))*?(?:обн\.|ДВ[\s,.])(?:[^()]|\([^()]*\))*\)")
ANNOUNCES = re.compile(r":\s*$")        # any quote that ends with a colon announces a change it does not show


def _units(signal, cache):
    """The report rows of the signal's paragraph, from the report the signal cites. [] when not certain."""
    sign = signal["bill"]
    if sign not in cache:
        path = os.path.join(BILLS, f"{sign}.json")
        cache[sign] = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None
    stan = (signal.get("reportUrl") or "").rsplit("/", 1)[-1]
    found, own = [], []
    for report in (cache[sign] or {}).get("reports", []):
        if str(report.get("stan")) != stan:
            continue
        for i, unit in enumerate(report["units"]):
            if unit["label"] == signal["label"]:
                rows = [r for r in report["rows"] if r.get("u") == i]
                found.append(rows)
                if unit.get("ai") and unit["ai"] == signal.get("id"):
                    own.append(rows)
    if len(found) == 1:
        return found[0]
    return own[0] if len(own) == 1 else []


def _numbers(line):
    text = REF.sub(" ", LEAD.sub("", line))
    return [Decimal(n.replace(" ", "").replace(" ", "").replace(",", ".")) for n in NUM.findall(text)]


def _words(line):
    text = NUM.sub(" ", REF.sub(" ", LEAD.sub("", line))).lower()
    return [w for w in re.findall(r"[а-яa-z]+", text) if w not in ("лв", "лева", "евро")]


def _refs(line):
    """References and every other numbered token that _numbers() skips: they must not differ at all."""
    return [re.sub(r"[s ]", "", r.lower()) for r in REF.findall(LEAD.sub("", line))]


def _plain(line):
    """Drops differences of drafting style only, in an amending instruction ("думите „…“ се заменят с „…“")."""
    line = line.replace("a", "а")                                   # a Latin "a" typed inside a Cyrillic word
    line = re.sub(r"основния текст|текста преди т\.\s*1(?!\d)", "текста", line)
    if "заменят с" in line:                                          # the preposition inside the quoted old and new words
        line = re.sub(r"„\s*(?:от|до|на)\s+(?=\d)", "„", line)
        line = re.sub(r"думите\s+от\s+„", "думите „", line)
    return line


def _same_text(row):
    a, b = _plain(row["l"]), _plain(row["r"])
    return _words(a) == _words(b) and _refs(a) == _refs(b)


def rounded_numbers(rows):
    """True when every substantive changed line is a changed (not added or removed) line, each number is the same or
    moved by less than 1 from a fraction to a whole number, and at least one moved."""
    changed = [r for r in rows if r["t"] != "eq" and not r.get("minor")]
    rounded = 0
    for row in changed:
        if row["t"] != "ch":
            return False
        old, new = _numbers(_plain(row["l"])), _numbers(_plain(row["r"]))
        if len(old) != len(new):
            return False
        for a, b in zip(old, new):
            if a == b:
                continue
            if abs(a - b) >= 1 or b != b.to_integral_value() or a == a.to_integral_value():
                return False
            rounded += 1
    return rounded > 0


def only_rounding(rows):
    """True only when every substantive changed line has the same words and references, every number moved by less
    than 1 to a whole number, and at least one number did move. Added or removed lines mean it is more than rounding."""
    return rounded_numbers(rows) and all(_same_text(r) for r in rows if r["t"] == "ch" and not r.get("minor"))


def real_edits(rows):
    """The changed lines whose words or references differ beyond drafting style."""
    return [r for r in rows if r["t"] == "ch" and not r.get("minor") and not _same_text(r)]


def full_quote(rows, limit=700):
    """The committee's own lines from the start of the paragraph until the first concrete change. None if the rows
    do not hold one."""
    lines = []
    for row in rows:
        for line in ([row["r"]] if row.get("r") else row.get("lines", [])):
            line = CITE.sub("(обн., ДВ …)", line).strip()
            if not line:
                continue
            lines.append(line)
            if not line.endswith(":"):
                if len(lines) < 2:
                    return None
                text = " ".join(lines)
                if len(text) <= limit:
                    return text
                cut = lambda t, n: t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"
                middle = cut(" ".join(lines[1:-1]), limit // 3)
                return " ".join(x for x in (cut(lines[0], limit // 3), middle, cut(lines[-1], limit // 3)) if x)
    return None


def number_changes(rows, limit=3):
    out = []
    for row in rows:
        if row["t"] == "ch" and not row.get("minor") and _numbers(row["l"]) != _numbers(row["r"]):
            out.append({"ls": row["ls"], "rs": row["rs"]})
    return {"rows": out[:limit], "total": len(out)} if out else None


def finalize(signals):
    """Returns (signals, laws, report). Changes nothing it cannot read in the report rows."""
    cache, kept, report = {}, [], {"rounding": [], "to_rewrite": [], "quotes": [], "quotes_left": [], "changes": 0}
    for s in signals:
        rows = _units(s, cache) if s.get("reportUrl") else []
        where = f"{s['bill']} {s['label']}"
        if s["type"] == "numbers" and rows and only_rounding(rows):
            report["rounding"].append(where)
            continue
        if s["type"] == "numbers" and rows and rounded_numbers(rows):
            # something else changed too: keep it, but as a rewrite, and show the lines that really differ
            edits = real_edits(rows)
            s["type"] = s["kind"] = "rewrite"
            s["kind"] = "rewritten"
            s["what"] = f"Комисията предлага нова редакция на {s['label']}."
            s.pop("summary", None)          # written about the paragraph as a change of amounts
            s["changes"] = {"rows": [{"ls": r["ls"], "rs": r["rs"]} for r in edits[:3]], "total": len(edits)}
            report["to_rewrite"].append(where)
        quote = s.get("quote") if isinstance(s.get("quote"), str) else None
        if s["type"] == "law" and quote and ANNOUNCES.search(quote.strip()):
            better = full_quote(rows)
            if better and not ANNOUNCES.search(better):
                s["quote"] = better
                report["quotes"].append(where)
            else:
                report["quotes_left"].append(where)
        if s["type"] == "rewrite" and s.get("what", "").endswith("Разликите в числата са само от закръгляване."):
            s["what"] = f"Комисията предлага нова редакция на {s['label']}."      # cards built before 29 Nov, noon
        if s["type"] == "numbers":
            changes = number_changes(rows)
            if changes:
                s["changes"] = changes
                report["changes"] += 1
        kept.append(s)
    return kept, lawnames.apply(kept), report


def main():
    for path in OUT:
        data = json.load(open(path, encoding="utf-8"))
        signals, laws, report = finalize(data["signals"])
        data["signals"], data["laws"] = signals, laws
        counts = {}
        for s in signals:
            counts[s["type"]] = counts.get(s["type"], 0) + 1
        data["counts"] = counts
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(path + ".tmp", path)
        print(os.path.relpath(path, ROOT), counts, "laws:", len(laws))
        print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
