"""Turn downloaded bill files (.docx/.rtf) into plain text under data/text/."""
import os, re, subprocess, sys, zipfile
from xml.etree import ElementTree as ET

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "files")
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "text")
os.makedirs(OUT, exist_ok=True)
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def docx_text(path):
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paras = []
    for p in root.iter(W + "p"):
        paras.append("".join(t.text or "" for t in p.iter(W + "t")))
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
        elif ext == ".rtf": t = rtf_text(p)
        else: continue
    except Exception as e:
        print("ERR", fn, e); continue
    open(out, "w").write(t); n += 1
print("extracted", n)
