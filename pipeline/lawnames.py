"""One spelling per law, used only to NAME and GROUP laws. Quotes and bill titles are never changed.

`canon()` is applied to every signal at the single exit point of pipeline/signals.py, so a new way of building
signals cannot bring back "Закон за …" and "Закона за …" as two different laws.
"""
import re

# Spellings found in the documents themselves. Each pair was confirmed by the SAME State Gazette citation next to
# both spellings (29 Nov 2026). No fuzzy matching: "Закон за горите" and "Закон за водите" are different laws.
ALIASES = {
    "Закон за здравото осигуряване": "Закон за здравното осигуряване",                          # ДВ 70/1998
    "Закон за защитана класифицираната информация": "Закон за защита на класифицираната информация",  # ДВ 45/2002
    "Закон за Министерството за вътрешните работи": "Закон за Министерството на вътрешните работи",   # ДВ 53/2014
    "Кодекс на застраховането": "Кодекс за застраховането",                                     # ДВ 102/2015
}


def canon(name):
    if not name:
        return name
    n = re.sub(r"\s+", " ", name).strip().rstrip(".").strip()
    n = re.sub(r"^Законопроект\b", "Закон", n)        # a new law is named after its bill: "Законопроект за …"
    n = re.sub(r"^(?:Закона|Законът)\b", "Закон", n)
    n = re.sub(r"^(?:Кодекса|Кодексът)\b", "Кодекс", n)
    n = re.sub(r"(\d{4}) г$", r"\1 г.", n)            # keep the dot of "2026 г."
    return ALIASES.get(n, n)


def apply(signals):
    """Canonical names on every signal; returns the per-law summary that goes next to them."""
    for s in signals:
        s["law"] = canon(s.get("law"))
        s["laws"] = list(dict.fromkeys(canon(l) for l in (s.get("laws") or [s["law"]])))
    names = sorted({l for s in signals for l in s["laws"]})
    return [{"law": l, "count": sum(l in s["laws"] for s in signals),
             "types": _types([s for s in signals if l in s["laws"]])} for l in names]


def _types(rows):
    out = {}
    for s in rows:
        out[s["type"]] = out.get(s["type"], 0) + 1
    return out
