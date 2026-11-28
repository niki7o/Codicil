---
name: ui-wording
description: Use when writing or reviewing any Bulgarian text shown to users (UI strings, card text, RSS, README demo lines, pitch). Checks it against the project's wording rules and required disclaimers.
---

# Wording check for user-facing Bulgarian text

The product flags; it never accuses. Check every string.

**Use:** "сигнал за проверка", "изменя друг закон", "предложение, подписано от …", "подкрепено от комисията", "не е оценка на законосъобразността", "тематично свързано със законопроекта" (when true).
**Never:** нарушение, незаконно, корупция, измама, скрит/скрити (закони), прокарано, "пътник", "подхвърлен", any claim of intent, harm or illegality. A quote from an official document that contains such a word stays inside quotation marks with its source.

Required elements:
- Standing line on every signal card: "Автоматичен сигнал за преглед от човек. Не е оценка на законосъобразността."
- Status shown: proposal / supported by the committee / adopted in the plenary (with vote) / promulgated. "Adopted" only if checked against the stenogram or State Gazette.
- AI-made text carries "AI резюме — провери в оригинала" and is shown next to the quote and the diff, never alone. OCR text carries "прочетено автоматично от сканиран документ — провери в оригинала" with a link to the PDF.
- Every claim has: document number, date, link, quote.
- When an addition is topic-related to the bill, say so.

Process: list each string, mark OK/fix, propose the corrected Bulgarian. The PostToolUse hook `.claude/hooks/check_wording.py` already warns on forbidden words in `web/*.html|js|css` (not `index.html`); it cannot judge tone, so still read the text.
