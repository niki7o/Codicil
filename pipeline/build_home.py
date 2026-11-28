"""Builds the static, offline pages in web/site/ from web/home.template.html and the committed JSON.

The search index holds only machine-extracted records. The three example cards in the template
are hand-written from docs/EVIDENCE.md sections J, L and V; change them only together with it.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from records import B, data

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
print("ok", {"pages": len(PAGES), "billsWithText": data["billsWithText"], "records": len(data["records"]), "laws": len(data["laws"])})
