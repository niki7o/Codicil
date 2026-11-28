---
name: ai-summary-gate
description: Use when implementing or running the AI features: the plain-language summary of a rewritten paragraph (OpenAI, pipeline/summarize.py) and OCR of scanned PDFs (Gemini, pipeline/ocr.py). Defines inputs, the programmatic gate, labels, key handling and the manual checks.
---

# AI summary and OCR: rules and gate

AI never produces facts. Numbers, dates, names, law names and article numbers come only from the documents.

## Summary (OpenAI, at ingestion only, cached) — `pipeline/summarize.py`
- Provider: OpenAI (team decision 28 Nov, replaces DeepSeek), Responses API, model from `AI_MODEL`.
- Input: only the bill text and the committee text of one rewritten paragraph.
- Output: 1–2 Bulgarian sentences describing what changes. No legality judgement, no motives, no predictions, none of the forbidden words (see `ui-wording`).
- **Gate (code, before storing):** every number, date, law name and article in the summary must occur in the two input texts (after normalising spaces and case). Otherwise discard the summary; the card shows the diff only. Implemented as `gate()` in `pipeline/summarize.py`, tested in `tests/test_summarize_gate.py`; rejected summaries are kept in `data/ai/summaries.jsonl` with their reasons (so they are not paid for again) but never shown.
- Label next to quote and diff: "AI резюме — провери в оригинала". Never shown alone.
- Reject unless proven (prompt `sum-v5`, current): a finding counts only if the model is certain and quotes the change word for word (for another law: from the committee's text). Otherwise `ai_flags.status = "rejected"` — no summary, not counted, tagged "— отхвърлено", data kept for a person to overrule. `verdict()` in `pipeline/summarize.py`, tests in `tests/test_summarize_gate.py`.
- Strict mode (prompt `sum-v4`): quotes in a summary must be verbatim in the source; no speculation words; every flag needs a verbatim `evidence` excerpt and `certain: true` to be shown; when in doubt the model must choose `substantive` / "amends another law" (never tag an uncertain change as harmless).
- False-positive flags (since prompt `sum-v3`): `change_type` and `amends_other_law` are suggestions from the model, stored with `verified_by: null` and shown as "(непотвърдено)" tags. They never hide, remove or reclassify a finding; a person confirms or rejects them. The AI does not decide whether a change is "implicit" or "hidden".
- Quality check: 20 summaries compared by hand with the source, result written in `docs/CONCEPT.md` section 7a, before anything is shown to the public. OpenAI model quality on Bulgarian legal text is unmeasured.

## OCR (Gemini, at ingestion only)
- Store with `source=ocr`; show with "прочетено автоматично от сканиран документ — провери в оригинала" and a link to the PDF.
- Numbers/law names from OCR are confirmed against the committee report text once the report exists; mismatches are flagged, not shown as facts.
- 10-document check first (exact match vs the report text); record the result in CONCEPT.md section 5. Tesseract `bul` (installed locally) is the offline fallback.

## Operations
- Call through an env-configured adapter: `AI_BASE_URL`, `AI_MODEL`, `AI_API_KEY`, `OCR_API_KEY`, `OCR_MODEL`. Take the current model names from the providers' documentation, not from memory.
- Keys only in the untracked `.env`. A hook blocks staging `.env` or a diff that looks like a key; `Read(.env)` is denied.
- Send only public documents, never personal data about the team or users.
- No AI call at demo time; results are read from the cached data.
