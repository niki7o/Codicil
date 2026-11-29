"""Last step for the signals (code only, no AI, no downloads). pipeline/signals.py calls finalize() before it writes;
`python3 pipeline/finalize.py` applies the same step to the already built signals.json files, for a checkout that
does not have the local caches needed to rebuild them. Running it twice gives the same result.

It reads only the committee report rows saved next to the signals (data/out/bills/{sign}.json):
  1. drops a "numbers" signal whose only difference is rounding (differences under 1; CLAUDE.md);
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
ANNOUNCES = re.compile(r"(?:изменения(?: и допълнения)?|допълнения|следните ?изменения|следната редакция)\s*:\s*$")


def _units(signal, cache):
    """The report rows of the signal's paragraph, from the report the signal cites. [] when not certain."""
    sign = signal["bill"]
    if sign not in cache:
        path = os.path.join(BILLS, f"{sign}.json")
        cache[sign] = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None
    stan = (signal.get("reportUrl") or "").rsplit("/", 1)[-1]
    found = []
    for report in (cache[sign] or {}).get("reports", []):
        if str(report.get("stan")) != stan:
            continue
        for i, unit in enumerate(report["units"]):
            if unit["label"] == signal["label"]:
                found.append([r for r in report["rows"] if r.get("u") == i])
    return found[0] if len(found) == 1 else []


def _numbers(line):
    text = REF.sub(" ", LEAD.sub("", line))
    return [Decimal(n.replace(" ", "").replace(" ", "").replace(",", ".")) for n in NUM.findall(text)]


def _words(line):
    text = NUM.sub(" ", REF.sub(" ", LEAD.sub("", line))).lower()
    return [w for w in re.findall(r"[а-яa-z]+", text) if w not in ("лв", "лева", "евро")]


def _refs(line):
    """References and every other numbered token that _numbers() skips: they must not differ at all."""
    return [re.sub(r"[s ]", "", r.lower()) for r in REF.findall(LEAD.sub("", line))]


def only_rounding(rows):
    """True only when every substantive changed line has the same words and references, every number moved by less
    than 1 to a whole number, and at least one number did move. Added or removed lines mean it is more than rounding."""
    changed = [r for r in rows if r["t"] != "eq" and not r.get("minor")]
    rounded = 0
    for row in changed:
        if row["t"] != "ch" or _words(row["l"]) != _words(row["r"]) or _refs(row["l"]) != _refs(row["r"]):
            return False
        old, new = _numbers(row["l"]), _numbers(row["r"])
        if len(old) != len(new):
            return False
        for a, b in zip(old, new):
            if a == b:
                continue
            if abs(a - b) >= 1 or b != b.to_integral_value() or a == a.to_integral_value():
                return False
            rounded += 1
    return rounded > 0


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
                text = " ".join(lines)
                if len(lines) < 2:
                    return None
                return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + " …"
    return None


def number_changes(rows, limit=3):
    out = []
    for row in rows:
        if row["t"] == "ch" and not row.get("minor") and _numbers(row["l"]) != _numbers(row["r"]):
            out.append({"ls": row["ls"], "rs": row["rs"]})
    return {"rows": out[:limit], "total": len(out)} if out else None


def finalize(signals):
    """Returns (signals, laws, report). Changes nothing it cannot read in the report rows."""
    cache, kept, report = {}, [], {"rounding": [], "quotes": [], "quotes_left": [], "changes": 0}
    for s in signals:
        rows = _units(s, cache) if s.get("reportUrl") else []
        where = f"{s['bill']} {s['label']}"
        if s["type"] == "numbers" and rows and only_rounding(rows):
            report["rounding"].append(where)
            continue
        quote = s.get("quote") if isinstance(s.get("quote"), str) else None
        if s["type"] == "law" and quote and ANNOUNCES.search(quote.strip()):
            better = full_quote(rows)
            if better and not ANNOUNCES.search(better):
                s["quote"] = better
                report["quotes"].append(where)
            else:
                report["quotes_left"].append(where)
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
