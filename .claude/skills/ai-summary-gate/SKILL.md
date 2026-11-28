---
name: ai-summary-gate
description: Use when implementing or running the AI features: the plain-language summary of a rewritten paragraph (DeepSeek) and OCR of scanned PDFs (Gemini). Defines inputs, the programmatic gate, labels, key handling and the manual checks.
---

# AI summary and OCR: rules and gate

AI never produces facts. Numbers, dates, names, law names and article numbers come only from the documents.

## Summary (DeepSeek, at ingestion only, cached)
- Input: only the bill text and the committee text of one rewritten paragraph.
- Output: 1–2 Bulgarian sentences describing what changes. No legality judgement, no motives, no predictions, none of the forbidden words (see `ui-wording`).
- **Gate (code, before storing):** every number, date, law name and article in the summary must occur in the two input texts (after normalising spaces and case). Otherwise discard the summary; the card shows the diff only.
- Label next to quote and diff: "AI резюме — провери в оригинала". Never shown alone.
- Quality check: 20 summaries compared by hand with the source, result written in `docs/CONCEPT.md` section 7a, before anything is shown to the public. DeepSeek on Bulgarian legal text is unmeasured.

## OCR (Gemini, at ingestion only)
- Store with `source=ocr`; show with "прочетено автоматично от сканиран документ — провери в оригинала" and a link to the PDF.
- Numbers/law names from OCR are confirmed against the committee report text once the report exists; mismatches are flagged, not shown as facts.
- 10-document check first (exact match vs the report text); record the result in CONCEPT.md section 5. Tesseract `bul` (installed locally) is the offline fallback.

## Operations
- Call through an env-configured adapter: `AI_BASE_URL`, `AI_MODEL`, `AI_API_KEY`, `OCR_API_KEY`, `OCR_MODEL`. Take the current model names from the providers' documentation, not from memory.
- Keys only in the untracked `.env`. A hook blocks staging `.env` or a diff that looks like a key; `Read(.env)` is denied.
- Send only public documents, never personal data about the team or users.
- No AI call at demo time; results are read from the cached data.
