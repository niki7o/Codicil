"""Search records built from the committed JSON. Shared by the API in backend/ and scripts/export_snapshot.py.

The records hold only machine-extracted text; nothing here is written by hand.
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
            # Structured fields for the interface. "stage" and "dv" describe the whole bill, not this paragraph.
            "kind": "bill_text", "stage": b["stage"], "dv": b.get("dv"),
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
        "kind": "added", "stage": by_sign[a["bill"]]["stage"], "dv": by_sign[a["bill"]].get("dv"),
        "plenary": a["status"], "vote": a.get("vote"), "blockVote": bool(a.get("blockVote")),
        "proposers": a.get("proposers") or "",
    })

data = {
    "billsWithText": sum(1 for b in bills if b["hasText"]),
    "laws": sorted({r["law"] for r in records}),
    "records": records,
}


def stats():
    """Figures shown on the home page. Bills here are the 52-602 bills (submitted by the Council of Ministers)."""
    rows = data["records"]
    return {
        "assembly": 52,
        "billsWithText": data["billsWithText"],
        "billTextRecords": sum(r["kind"] == "bill_text" for r in rows),
        "addedWithVote": sum(r["kind"] == "added" and r["plenary"] == "adopted_plenary" for r in rows),
        "records": len(rows),
        "snapshotDate": "2026-11-28",
    }

