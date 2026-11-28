#!/bin/bash
f="$1"; b=$(basename "$f" .pdf); out="ocr/$b.txt"; [ -s "$out" ] && exit 0
tmp=$(mktemp -d); pdftoppm -r 200 -png "$f" "$tmp/p" 2>/dev/null
for p in $(ls $tmp/*.png | sort); do tesseract "$p" - -l rus+eng --psm 4 2>/dev/null; echo; done > "$out"
rm -rf "$tmp"
