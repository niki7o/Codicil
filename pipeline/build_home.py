"""Builds the static, offline pages in web/site/ from web/home.template.html and the committed JSON.

The search index holds only machine-extracted records. The three example cards in the template
are hand-written from docs/EVIDENCE.md sections J, L and V; change them only together with it.
"""
import json, os, re

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def load(path):
    with open(os.path.join(B, path), encoding="utf-8") as f:
        return json.load(f)


bills = [b for b in load("data/out/bills.json") if b["sign"].startswith("52-")]
auto = load("data/out/auto_cases.json")
by_sign = {b["sign"]: b for b in bills}


def clean(text, limit=300):
    return re.sub(r"\s+", " ", text or "").strip()[:limit].strip()


# "(обн., ДВ, бр. ...)" is the long State Gazette history of the amended law, with one level of nesting.
CITATION = re.compile(r"\(\s*[Оо]бн\.(?:[^()]|\([^()]*\))*\)")
OPEN_CITATION = re.compile(r"\(\s*[Оо]бн\..*$")


def excerpt(text):
    """Quote with the citation history replaced by (…). Returns (quote, shows_the_change).

    The stored quotes are cut at 300 characters, often inside the citation; then only the opening
    is shown and the page says that the change itself is not in the excerpt.
    """
    full = clean(text, 1000)
    short, closed = CITATION.subn("(…)", full, count=1)
    if closed:
        after = short.split("(…)", 1)[1].strip(" .,:")
        return short, len(after) > 25
    short, cut = OPEN_CITATION.subn("(…)", full)
    return short, not cut


# Full paragraphs written by pipeline/excerpts.py. Without an entry the short stored quote is used.
FULL = load("data/out/excerpts.json")


def quote_fields(sign, p):
    full = FULL.get("|".join((sign, p["par"], p["law"])))
    if full:
        return {"quote": "\n".join(full["lines"]), "partial": not full["showsChange"],
                "truncated": full["truncated"], "sha256": full["sha256"], "file": full["file"]}
    short, shows = excerpt(p["quote"])
    return {"quote": short + " …", "partial": not shows, "truncated": True}


records = []
for b in bills:
    if not b["hasText"]:
        continue
    status = "параграф в текста на законопроекта, както е внесен"
    if b.get("dv"):
        status += f"; по законопроекта има обнародван закон (ДВ бр. {b['dv']}), окончателният текст на параграфа не е сверен"
    else:
        status += "; приемането не е проверено"
    seen = set()
    for p in b["passengers"]:
        key = (p["law"], p["par"])
        if key in seen:
            continue
        seen.add(key)
        records.append({
            "law": p["law"], "par": "" if p["par"].startswith("(") else p["par"].replace("§", "").strip(), "sign": b["sign"], "date": b["date"],
            "title": b["title"], **quote_fields(b["sign"], p), "status": "Внесен текст: " + status,
            "links": [["Текст на законопроекта", b["source"]]],
        })

STATUS = {
    "adopted_plenary": "Приет в пленарна зала (не значи, че е в сила)",
    "vote_line_not_found": "Подкрепено от комисията; гласуването за този текст не е намерено",
    "stenogram_not_published": "Подкрепено от комисията; стенограмата още не е публикувана",
    "rejected_plenary": "Отхвърлено в пленарна зала",
}
for a in auto:
    # A case without a verbatim vote line has no quote to show, so it is left out of the search.
    if not a.get("quote"):
        continue
    status = STATUS.get(a["status"], "Статусът не е проверен")
    if a.get("blockVote"):
        status += ", с блоково гласуване"
    # The two spellings of the Climate Act in the data refer to one addition.
    records.append({
        "law": a["addedLaws"][0], "par": a.get("committeeParagraph") or "", "sign": a["bill"],
        # The date shown is the bill's submission date, labelled as such on the page.
        "date": by_sign[a["bill"]]["date"], "title": a["billTitle"], "quote": "… " + clean(a["quote"], 400) + " …", "partial": False, "truncated": False,
        "status": "Добавка между четенията. " + status,
        "links": [["Доклад на комисията", a["reportUrl"]], ["Стенограма", a["stenogramUrl"]]],
    })

data = {
    "billsWithText": sum(1 for b in bills if b["hasText"]),
    "laws": sorted({r["law"] for r in records}),
    "records": records,
}
# "<" is escaped so that document text can never close the script element.
payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")

with open(os.path.join(B, "web/home.template.html"), encoding="utf-8") as f:
    template = f.read()
assert template.count("/*DATA*/null") == 1 and template.count("/*TITLE*/") == 1

# One template, one file per menu item: blocks between <!--@name--> and <!--@end--> go only into that page.
PAGES = {
    "home": ("index.html", "Trace — виж кои други закони се променят вътре"),
    "search": ("search.html", "Търси закон — Trace"),
    "examples": ("examples.html", "Примери — Trace"),
    "how": ("how.html", "Как работи — Trace"),
    "limits": ("limits.html", "Ограничения — Trace"),
}
BLOCK = re.compile(r"<!--@(\w+)-->\n?(.*?)<!--@end-->\n?", re.S)
assert {m.group(1) for m in BLOCK.finditer(template)} == set(PAGES)

os.makedirs(os.path.join(B, "web/site"), exist_ok=True)
for page, (filename, title) in PAGES.items():
    html = BLOCK.sub(lambda m: m.group(2) if m.group(1) == page else "", template)
    html = html.replace("/*TITLE*/", title)
    html = html.replace(f'data-page="{page}"', f'data-page="{page}" aria-current="page"')
    html = html.replace("/*DATA*/null", payload if page in ("home", "search") else "null")
    with open(os.path.join(B, "web/site", filename), "w", encoding="utf-8") as f:
        f.write(html)
print("ok", {"pages": len(PAGES), "billsWithText": data["billsWithText"], "records": len(records), "laws": len(data["laws"])})
