"""Reads the full text of every paragraph listed in data/out/bills.json and writes data/out/excerpts.json.

Usage: python3 pipeline/excerpts.py [folder with the bill files, default data/raw/files]
No network. The folder is searched recursively for .docx and .rtf files named after the bill sign.
.rtf needs macOS textutil (same as pipeline/extract.py).

A paragraph is matched only if the stored 300-character quote is exactly the start of one line
of the file. If it is not found exactly once, nothing is written for that record.
"""
import hashlib, json, os, re, subprocess, sys, zipfile
from xml.etree import ElementTree as ET

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FILES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "data", "raw", "files")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
LIMIT = 700  # characters of the change shown on the page

# Where a paragraph ends: the next numbered paragraph, the next un-numbered "В <law> (обн." line,
# a transitional heading, or the closing block of the bill.
END = re.compile(
    r"^\s*(?:§\s*\d+[а-я]?\s*\."
    r"|В(?:ъв)?\s+[^„“]{0,160}?(?:[Зз]акон|[Кк]одекс)[^„“]{0,200}?\(\s*(?:[Оо]бн\.|ДВ)"
    r"|(?:Преходни|ПРЕХОДНИ|Заключителни|ЗАКЛЮЧИТЕЛНИ|Допълнителни|ДОПЪЛНИТЕЛНИ)\b[^.:]{0,60}$"
    r"|Законът е приет|ПРЕДСЕДАТЕЛ|МОТИВИ|М О Т И В И|Приложени[ея]\b)"
)


def docx_text(path):
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    return "\n".join("".join(t.text or "" for t in p.iter(W + "t")) for p in root.iter(W + "p"))


def rtf_text(path):
    return subprocess.run(["textutil", "-convert", "txt", "-stdout", path],
                          capture_output=True, text=True, check=True).stdout


def drop_citation(text):
    """Replaces the first balanced "(обн., ДВ, …)" with (…). Returns the text unchanged if it never closes."""
    m = re.search(r"\(\s*(?:[OОoо]бн\.|ДВ)", text)
    if not m:
        return text
    depth = 0
    for i in range(m.start(), len(text)):
        depth += {"(": 1, ")": -1}.get(text[i], 0)
        if depth == 0:
            return text[:m.start()] + "(…)" + text[i + 1:]
    return text


def shorten(lines):
    out, used = [], 0
    for line in lines:
        room = LIMIT - used
        if len(line) > room:
            if room > 60:
                out.append(line[:room].rsplit(" ", 1)[0] + " …")
            elif out:
                out[-1] += " …"
            return out, True
        out.append(line)
        used += len(line)
    return out, False


def main():
    with open(os.path.join(BASE, "data/out/bills.json"), encoding="utf-8") as f:
        bills = [b for b in json.load(f) if b["sign"].startswith("52-") and b["passengers"]]
    paths = {}
    for root, _, names in os.walk(FILES):
        for name in names:
            stem, ext = os.path.splitext(name)
            if ext.lower() in (".docx", ".rtf"):
                paths[stem] = os.path.join(root, name)

    result, missing = {}, []
    for b in bills:
        path = paths.get(b["sign"])
        if not path:
            missing += [(b["sign"], p["par"], "no file") for p in b["passengers"]]
            continue
        text = docx_text(path) if path.lower().endswith(".docx") else rtf_text(path)
        with open(path, "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        lines = text.split("\n")
        for p in b["passengers"]:
            starts = [i for i, l in enumerate(lines) if l.strip()[:300] == p["quote"]]
            if len(starts) != 1:
                missing.append((b["sign"], p["par"], f"{len(starts)} matching lines"))
                continue
            i = starts[0]
            block = [lines[i]]
            for line in lines[i + 1:]:
                if END.match(line):
                    break
                block.append(line)
            block = [re.sub(r"\s+", " ", l).strip() for l in block]
            block = [l for l in block if l]
            block[0] = drop_citation(block[0])
            after = block[0].split("(…)", 1)[-1] if "(…)" in block[0] else ""
            shows_change = "(…)" in block[0] and len(after.strip(" .,:") + "".join(block[1:])) > 8
            shown, truncated = shorten(block)
            result["|".join((b["sign"], p["par"], p["law"]))] = {
                "lines": shown, "truncated": truncated, "showsChange": shows_change,
                "file": os.path.basename(path), "sha256": digest,
            }

    with open(os.path.join(BASE, "data/out/excerpts.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
    print("records", sum(len(b["passengers"]) for b in bills), "excerpts", len(result),
          "show the change", sum(r["showsChange"] for r in result.values()), "not matched", len(missing))
    for m in missing:
        print("  ", *m)


if __name__ == "__main__":
    main()
