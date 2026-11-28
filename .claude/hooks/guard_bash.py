#!/usr/bin/env python3
"""PreToolUse hook for Bash. Exit code 2 blocks the command and shows the reason to the model.
Rules (see CLAUDE.md, non-negotiable rule 4 and the AI/keys section):
  1. No direct curl/wget to parliament.bg or dv.parliament.bg: ingestion goes through the throttled, cached pipeline/ fetchers.
  2. Never `git add` a .env file (or force-add ignored files with -f).
  3. `git commit` is refused while the staged diff contains something that looks like an API key.
"""
import json, re, subprocess, sys

try:
    cmd = (json.load(sys.stdin).get("tool_input") or {}).get("command", "")
except Exception:
    sys.exit(0)

def block(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)

# 1. direct downloads from parliament.bg
if re.search(r"\b(curl|wget)\b[^\n|;&]*parliament\.bg", cmd, re.I):
    block("Blocked: no direct curl/wget to parliament.bg. Use the pipeline/ fetchers (public GET, ~1 req/s, identifiable User-Agent, cached under data/raw/). See CLAUDE.md rule 4.")

# 2. staging secrets
if re.search(r"\bgit\s+add\b", cmd):
    if re.search(r"(^|[\s/])\.env(\.\w+)?(\s|$)", cmd):
        block("Blocked: .env files hold API keys and must never be staged.")
    if re.search(r"\bgit\s+add\b[^\n;&|]*\s(-f|--force)\b", cmd):
        block("Blocked: `git add -f` would stage ignored files (data/raw, .env). Stage the file explicitly after checking .gitignore.")

# 3. keys in the staged diff
if re.search(r"\bgit\s+commit\b", cmd):
    try:
        diff = subprocess.run(["git", "diff", "--cached", "-U0"], capture_output=True, text=True, timeout=20).stdout
    except Exception:
        diff = ""
    added = "\n".join(l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
    key = re.search(r"(sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_\-]{30,}|(?:API_KEY|SECRET|TOKEN)\s*[=:]\s*['\"]?[A-Za-z0-9_\-]{16,})", added)
    if key:
        block("Blocked: the staged diff contains something that looks like an API key (%s...). Remove it and keep keys in the untracked .env." % key.group(0)[:12])
sys.exit(0)
