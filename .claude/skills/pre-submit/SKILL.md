---
name: pre-submit
description: Use before committing, pushing or submitting the repo link (deadline Sun 29 Nov 13:00). Runs the checklist: secrets, wording, docs vs reality, clean-clone build, security items, demo readiness.
---

# Pre-submit checklist

Run from the repo root. Report each item as done / failed / skipped, with evidence.

1. **Secrets:** `git status`, `git diff --cached`; no `.env`, no keys. `.gitignore` covers `.env`, `data/raw/`, `data/text/`, large generated files, `web/index.html`. The Bash hook blocks staging `.env` and key-like diffs, but check anyway.
2. **No parliament.bg calls at demo:** the demo runs from the committed snapshot/data; no AI calls at runtime.
3. **Wording:** run `ui-wording` over `web/template.html`, README and any UI strings; forbidden words absent; standing disclaimer present on cards.
4. **Facts:** every number shown has a row in `docs/EVIDENCE.md`; nothing marked 🟡/❌ appears in the UI as fact.
5. **Docs match reality (`docs-sync`):** README and CLAUDE.md "Status" list only what is built; measured numbers equal `data/out/eval.json`; CONCEPT.md decisions up to date.
6. **Clean clone:** clone into a temp dir, follow the README commands, confirm they run (or that the README says what is missing). Do not claim a screen works if it was never opened in a browser.
7. **Security (30% of the score):** API (if built) is GET only, read-only DB, rate limit, CORS limited, headers (CSP, X-Content-Type-Options, Referrer-Policy); `sign` validated with `^\d{2}-\d{3}-\d{2}-\d{1,4}$`; `pip-audit` clean or findings listed; no third-party scripts, no cookies.
8. **License and attribution:** `LICENSE` (MIT) present; AI use disclosed in README (summaries, OCR, what is sent where).
9. **Demo:** the three verified cases open; timing under 5 minutes; backup screen recording; fallback snapshot works offline.
10. **Honest limits stated:** no evidence of harm; not a legality check; implicit effects not covered; accuracy numbers with how they were measured; no real user tested (unless that has changed).

Never commit or push without the user's explicit instruction.
