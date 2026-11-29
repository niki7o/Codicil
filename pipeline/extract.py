"""Turn downloaded bill files into plain text under data/text/.

  .docx / .odt / .rtf  -> extracted here (docx and odt are zip files with XML inside; rtf via macOS textutil)
  scanned .pdf         -> read by pipeline/ocr.py into data/ocr/; finished OCR texts are copied into
                          data/text/ here, so every later step finds one text per bill. Their provenance stays
                          in data/ocr/{name}.json (source=ocr); detect.py marks those bills textSource="ocr".
Existing texts are kept; run again after new downloads or OCR."""
import glob, json, os, re, shutil, subprocess, sys, zipfile
from xml.etree import ElementTree as ET

BASE = os.path.join(os.path.dirname(__file__), "..", "data")
RAW = os.path.join(BASE, "raw", "files")
OCR = os.path.join(BASE, "ocr")
OUT = os.path.join(BASE, "text")
os.makedirs(OUT, exist_ok=True)
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ODT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"

def docx_text(path):
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paras = []
    for p in root.iter(W + "p"):
        paras.append("".join(t.text or "" for t in p.iter(W + "t")))
    return "\n".join(paras)

def odt_text(path):
    # OpenDocument text: content.xml, one line per paragraph or heading (text:p / text:h)
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("content.xml"))
    paras = []
    for el in root.iter():
        if el.tag in (ODT + "p", ODT + "h"):
            paras.append("".join(el.itertext()))
    return "\n".join(paras)

def rtf_text(path):
    # macOS textutil handles rtf reliably
    return subprocess.run(["textutil", "-convert", "txt", "-stdout", path],
                          capture_output=True, text=True, check=True).stdout

n = 0
for fn in sorted(os.listdir(RAW)):
    base, ext = os.path.splitext(fn)
    out = os.path.join(OUT, base + ".txt")
    if os.path.exists(out): continue
    p = os.path.join(RAW, fn)
    try:
        if ext == ".docx": t = docx_text(p)
        elif ext == ".odt": t = odt_text(p)
        elif ext == ".rtf": t = rtf_text(p)
        else: continue
    except Exception as e:
        print("ERR", fn, e); continue
    open(out, "w").write(t); n += 1
print("extracted", n)

# finished OCR results (a .txt next to its provenance .json) for bills that have no other text
m = 0
for meta in sorted(glob.glob(os.path.join(OCR, "*.json"))):
    base = os.path.basename(meta)[:-5]
    src, out = os.path.join(OCR, base + ".txt"), os.path.join(OUT, base + ".txt")
    if os.path.exists(out) or not os.path.exists(src) or os.path.getsize(src) == 0: continue
    shutil.copyfile(src, out); m += 1
print("copied from OCR", m)
