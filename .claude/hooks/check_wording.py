#!/usr/bin/env python3
"""PostToolUse hook for Edit|Write. Warns (does not block) when UI source under web/ contains words the project forbids
(CLAUDE.md rule 2): нарушение, незаконно, корупция, измама, скрит/скрити. The generated web/static.html is skipped
because it embeds quotes from official documents, where such words can legitimately appear.
The warning is returned to the model as extra context and shown to the user."""
import json, os, re, sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
ti = data.get("tool_input") or {}
tr = data.get("tool_response") or {}
path = tr.get("filePath") or ti.get("file_path") or ""
norm = path.replace("\\", "/")
if "/web/" not in norm or os.path.basename(norm) in ("static.html", "data.json") or not re.search(r"\.(html|js|jsx|css)$", norm):
    sys.exit(0)
try:
    text = open(path, encoding="utf-8").read()
except Exception:
    sys.exit(0)

FORBIDDEN = re.compile(r"нарушени\w*|незаконн\w*|корупци\w*|измам\w*|скрит\w*", re.I)
hits = []
for i, line in enumerate(text.splitlines(), 1):
    for m in FORBIDDEN.finditer(line):
        hits.append("line %d: '%s'" % (i, m.group(0)))
if hits:
    msg = ("Wording check: %s contains words the project forbids in the UI (%s). Use 'сигнал за проверка', 'изменя друг закон', "
           "'предложение, подписано от'. If the word is a verbatim quote from a document, keep it inside a quotation with its source."
           % (os.path.basename(path), "; ".join(hits[:8])))
    print(json.dumps({"systemMessage": msg, "hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": msg}}, ensure_ascii=False))
sys.exit(0)
