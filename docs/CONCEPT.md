# Concept: Stowaway — flag changes between first and second reading (DRAFT FOR REVIEW)
Status: draft written 28 Nov 2026 for the team to review. Nothing here is published. Facts marked **[verified]** are in `docs/EVIDENCE.md` (section letters in brackets); everything else is a proposal or an open question.
**Language rule:** this document, code, comments and commits are in English. The product UI is in Bulgarian.

## 1. One sentence
A tool with two purposes: (a) **prevention** — an early flag for people who follow a law, and (b) **public information** — anyone can see, in plain language and with sources, what changed in a bill between the readings. It compares the text of a bill as submitted with the text the committee proposes for second reading, **flags** the changes a human should look at (another law is amended, numbers or deadlines change, a paragraph is rewritten), and shows the exact quote, the change and the source. The software flags; a person decides.

It does not judge legality, intent or quality. Wording is "сигнал за проверка" (flag for review), never "нарушение", "скрит", "незаконно".

## 2. Why it might matter (and what is NOT shown)
- Between the first and the second plenary vote, MPs may propose changes and the committee writes the second-reading report. The report repeats the bill text paragraph by paragraph and lists the committee's decision, but it does **not** show what exactly differs from the submitted text. Following one law across bill page, report, stenogram and State Gazette is manual work. **[verified]** (reports read directly, EVIDENCE V)
- Measured window between public committee report and plenary vote: 1–47 days across the 8 cases checked (2 days in two of them). API dates, not proof of when a draft became visible. **[verified for dates only]** (HANDOFF, auto_cases.json)
- Rules of Procedure art. 79(3): proposals that concern other laws are not considered on the merits, except editorial / legal-technical ones; the committee rules on inadmissibility. **[verified]** (EVIDENCE O)
- **Not evidenced:** harm to people; that the practice is growing; that it is improper. Many additions are thematically linked to the bill (e.g. Foreigners Act bill → Ombudsman Act and Health Insurance Act, both tied to the screening regulation 2024/1356 and the residence permit). The product must say so.
- **Never tested with a real user.** Whether anyone would use it is an open question (section 9).

## 3. Users and what they do with a flag
| User | Reason to use it | Action available (from the Rules, verified in EVIDENCE U) |
|---|---|---|
| NGOs, trade / professional / union organisations | follow one law or sector | art. 31(2): may submit written opinions to the committee, are invited to sittings after submitting one, opinions are published on the committee page; art. 73(8): citizens and legal entities may submit written opinions on bills |
| Journalists | verifiable quote and link | committee sittings are public and streamed (art. 30); protocols published at least 24 h before the report is read in the plenary (art. 35) |
| Public administration (ministry / agency experts, legal advisers) | know if a law they apply is touched | internal: forward the flag to the legal department |
| General public (citizens) | understand what is being changed, in plain language, without reading the report | read the card and the source; share the link; art. 73(8): citizens may submit written opinions on bills |
The product gives each flag a "what you can do" line citing these articles. It does **not** write opinions for users and does **not** promise a deadline for second-reading opinions (not found in the Rules; unverified).

## 4. Signal types and the signal card
Unit of analysis: a paragraph (§ or art.) of the report. Then, inside it: laws named, then numbers/dates at word level.
1. **Another law amended / added by the committee** (primary). Example, verified: Credit Institutions bill, new § 102 amends the Social Security Code (art. 123a(2)(5): "16 или 24" → "16 или 28"), proposal of MP Konstantin Prodanov under art. 79(8)(2), supported by the committee. (EVIDENCE V.2)
2. **Numbers, amounts, deadlines changed.** Example, verified: 2026 State Budget, proposal 52-654-04-63 adds 51.1 thousand euro to four table rows and a new row "Научен институт „Западни покрайнини"". (EVIDENCE V.1)
3. **Paragraph rewritten.** Side-by-side with word-level highlighting. Editorial changes ("заглавие" → "наименование", "лв." → "лева") are collapsed into a counted list so they do not drown the flags.
4. **Honest counter-example:** Foreigners Act, new § 37 (Health Insurance Act) and § 38 (Ombudsman Act): thematically linked to the bill. Shown as a flag **with** the note that it is topic-related. (EVIDENCE V.4)
5. **Rounding of fines** (Foreigners Act § 24 etc.: 255.65 → 256 euro; differences under 1 euro) is shown only in the numbers layer, never as a flag. (EVIDENCE V.3)

Card fields: what changed (one sentence from structured data, no AI); quote from the report; diff (struck/green); who proposed ("предложение, подписано от …", art. 79 route); committee decision; status (proposal ≠ adopted text; "adopted" only if checked against the promulgated text); links (report, bill page) and SHA-256 of the source document; the rule for reference (art. 79(3)); "what you can do" (section 3). Footer on every card: "Автоматичен сигнал за преглед от човек. Не е оценка на законосъобразността."

### 4a. Implicit effects on other laws (limit, not covered)
A provision can affect another law without naming it (it covers something another law already regulates, changes a definition used elsewhere, or conflicts with another norm). This is legal interpretation: it needs the text of the laws in force, which this project does not hold, and a model working from memory could invent articles or laws. So the MVP does **not** claim to detect it.
What we do detect deterministically: explicit amendments (`§ N. В Закона за …`) and a low-priority signal "mentions another law or excludes its application" for phrases such as "независимо от", "не се прилага", "по изключение от" (measured on the 2026 reports: 6 of 806 paragraphs with committee text; references of the form "по реда на Закона за …" are not counted, they are noise).
Possible later, optional: an AI hypothesis "possible overlap with …", only with law names that exist in our own list of laws seen in the data, labelled as a hypothesis for a specialist, and only after a manual accuracy check. Not for the demo without that check.
Demo wording: "The tool flags explicit amendments and references. Implicit effects need a legal analysis and are not covered."

## 5. How it works (method)
1. Fetch committee reports (`api/v1/com-stan/bg/{id}`, HTML text), bill records and bill texts. Public GET, ~1 req/s, identifiable User-Agent, cache. No parliament.bg calls at demo time.
2. Split each report into units: bill text of § N → committee decision (`подкрепя текста на вносителя`, `подкрепя … и предлага следната редакция`, `предлага да се създаде нов §`, `не подкрепя …`) → committee text; MP proposals (`Предложение на/от н.п. …`) with their decisions.
3. Diff bill text vs committee text per unit; detect law names in new text (`§ N. В Закона за … (обн., ДВ …)`); extract numbers (merging thousand separators; a known flaw: "10 346,7" was split) and dates.
4. Classify: other-law / numbers / rewritten / editorial. Deterministic rules; no AI facts.
5. Publish as static JSON + static pages.
For the final second-reading comparison the source of truth is the report text, which repeats the bill text and the proposals, so that comparison needs no OCR. **OCR is nevertheless required** for bills in progress: measured 28 Nov 2026, all 186 PDFs in `data/raw/files` have no text layer (scanned images), 6 of the 99 `602` bills of the 52nd Assembly (of 288 bills in total; the other types are not in `bills.json`) have no text for that reason (52-602-01-9, -11, -12, -13, -77, 52-602-02-4), and proposals between readings (stage 2, the earliest signal) are scanned PDFs. Plan: run OCR at ingestion, store the text with a flag `source=ocr`, and show it with the label "прочетено автоматично от сканиран документ — провери в оригинала" and a link to the PDF. OCR numbers, dates and law names are never shown as facts unless confirmed against the report text once it exists (the report is the ground truth for the OCR check). Engine (team decision, 28 Nov): **Gemini** (multimodal, reads the scanned PDF directly), called at ingestion only, behind the same kind of env-configured adapter as the summary model (`OCR_API_KEY`, `OCR_MODEL`; the exact model name is taken from Google's documentation, not from memory). Its accuracy on Bulgarian legal scans is **unmeasured**: before any OCR text is shown, run it on ~10 scanned documents that also appear in a published report and score exact match of numbers, law names and articles against the report text; record the result here. Only public documents are uploaded. Tesseract (`bul`, installed locally) stays as an offline fallback and as a second opinion for the numeric check.

### 5a. Future bills, not only past ones
The software is meant for bills in progress, not only history. Coverage by stage: (1) bill submitted: other-law paragraphs in the bill text are detected today; (2) proposals after the first vote: scanned PDFs in the public register, **not covered yet; needs OCR (planned, section 5)**; (3) draft second-reading report (placeholders "подкрепя / не подкрепя"): shown without a decision; (4) final report: full comparison; (5) plenary vote / State Gazette: adoption checked only partly by hand.
Needs: scheduled ingestion (cron) so new reports appear; the demo runs from a committed snapshot. Parsing was measured on a different assembly (2025) at 75% structural consistency (a format check, not factual accuracy), so new formats may break parts; the parser must mark "not read" rather than guess. Rules of Procedure edition checked: ДВ 50/2026, изм. ДВ 57/2026.
What is not shown: when a draft report becomes public (open question 3), so "days of warning" is not claimed.

## 6. Measured quality (honest numbers)
Rules were developed on 2026 reports (52nd Assembly, 116 second-reading reports); 2025 reports (51st Assembly, 149) were the test. `pipeline/diffreport.py`, `pipeline/eval_diff.py`, `data/out/eval.json`.
- The "decision lines placed" percentage was removed: its numerator (parsed units + proposals) is not a subset of its denominator (decision lines), so `data/out/eval.json` gives 5945 / 5878 = 101.1% for 2026. It is not an accuracy figure for either year. One rule fix was made following the first 2025 run, so the 2025 figures below are not fully independent.
- Rewritten paragraphs whose bill text starts with its own number and whose committee text starts with a paragraph number ("structurally consistent"): 2026 89%, 2025 75%. For the rest the UI shows no diff, only a link.
- No manual random-sample check yet (planned: 30 paragraphs from 2025, compared by eye with the report). Many 2025 "reports" are drafts with placeholders ("подкрепя / не подкрепя"): nothing to compare.
- Three examples were checked verbatim against the report text (EVIDENCE V).

## 7. Tech stack (decision needed)
Constraint: ~20 h left, one working pipeline in Python, security counts for 30% of the score, demo must not call parliament.bg or AI.
| Option | For | Against |
|---|---|---|
| **A. Python pipeline + small read-only Python server (recommended)** | The parser that exists is reused as is; a thin GET-only API gives live filters, search by law and per-law RSS; SQLite means no separate database service; small attack surface if the server is read-only; a static JSON snapshot stays as fallback | one more moving part than a static site; "alerts" are an RSS feed, not push email |
| B. .NET API + PostgreSQL + Angular (the plan in the old CLAUDE.md) | looks like a "real" product | not what was built; rewrites a working parser; 20 h is too short; more attack surface |
| C. Python FastAPI + SQLite + small JS front | live filters, search | extra moving parts, little visible gain over A |
**Recommendation: A.**
- Ingestion (offline CLI, never reachable from the server): Python, standard library for fetch/parse/diff (current state), writes to SQLite (stdlib `sqlite3`); `pytest` for the golden set and the held-out evaluation.
- Server: Python FastAPI (+ uvicorn), **GET only, read-only**. Endpoints (proposal): `/api/bills`, `/api/bills/{sign}`, `/api/signals?law=&type=`, `/api/laws`, `/api/feed/{law}.xml` (RSS), `/api/stats`, `/api/snapshot` (static JSON export). The only user inputs are query parameters and `sign`, validated with `^\d{2}-\d{3}-\d{2}-\d{1,4}$`. The database is opened read-only.
- Web: vanilla JS served by the same server (no build step), Bulgarian UI, strict CSP, no third-party scripts, no cookies. Fallback: the page runs from the static snapshot if the API is down.
- Hosting/demo: runs locally or in one container (`python:3.12-slim`, multi-arch); the demo uses the committed database/snapshot and makes no calls to parliament.bg or AI.
- Scheduling (optional): cron or GitHub Actions re-runs ingestion and commits a new snapshot.
- AI: not used for facts. Used for one thing only, a plain-language summary of a **rewritten paragraph** (see 7a). OCR for scanned proposals is later and optional.
- Security: no user accounts, no write endpoints (GET only), per-IP rate limiting, CORS limited to the page's own origin, security headers (CSP, X-Content-Type-Options, Referrer-Policy), no personal data except MPs' names as proposers; every document shown with source URL and SHA-256; run `pip-audit` before submission; secrets (AI key) only in an untracked `.env`.
Dropped from the old CLAUDE.md: Angular, .NET, PostgreSQL, FastAPI AI service, rating by number of amended laws (misleading, EVIDENCE S), and the wording "hidden laws".

### 7a. AI summary of a change (proposal, to be reviewed)
Where: rewritten paragraphs only. "Another law added" and "numbers changed" cards use deterministic sentences built from the data (no AI), which is more reliable.
Rules:
1. Input is only the bill text and the committee text of one paragraph.
2. Output is 1–2 Bulgarian sentences describing what changes. No judgement of legality, no motives, no predictions, no words from the forbidden list.
3. Programmatic gate before display: every number, date, law name and article in the summary must occur in the input texts; otherwise the summary is discarded and only the diff is shown.
4. Label "AI резюме — провери в оригинала"; the quote and the diff are always shown next to it. The summary is never the only information.
5. Runs at ingestion time only, output cached in the data files; no AI call at demo time.
6. Quality check: 20 summaries compared by hand with the source, result recorded here before launch.
Model decision (team, 28 Nov): **DeepSeek** is the AI for the MVP. Notes: (1) call it through a thin adapter configured by env (`AI_BASE_URL`, `AI_MODEL`, `AI_API_KEY`) so the model can be swapped; (2) the current model name must be taken from DeepSeek's API documentation, not from memory; (3) quality on Bulgarian legal text is **unmeasured**, so the programmatic gate (rule 3) and the 20-summary manual check (rule 6) are mandatory before any summary is shown; (4) only text of public documents is sent, never personal data; (5) the key lives in an untracked `.env`, never in the repo or the page. OCR is a separate question (the chat API is text only as far as we know; unverified), to be settled by the OCR bake-off in section 5.

## 8. Scope for the hackathon (by 29 Nov 13:00)
Must: card screen for the three verified examples + free choice of other reports; honest counter-example; measured-quality panel; README/CLAUDE.md/docs; public repo.
Should: classification into the four signal types over all 2026 reports; per-law RSS; thousand-separator fix; 30-paragraph manual check.
Should (continued): AI summary for rewritten paragraphs under the gate in 7a, for the demo examples first.
Should (continued): OCR of scanned bills and proposals (stage 1 and 2) after the bake-off, so that bills in progress are covered; at least the 6 bills above.
Won't (state as future work): push notifications, law timeline across bills, accounts, legal advice.

## 9. Is it doable, and is there reason in it? (assessment for reviewers)
- **Doable:** yes for the scope above. The risky parts are already de-risked: the report parser runs on 265 reports and three examples are verified. The remaining work is presentation, classification rules and honesty about limits.
- **Reason:** moderate. Strong points: it saves real manual work (the diff does not exist anywhere in the public record), it is checkable (every flag has quote + link + hash), and it is non-accusatory. Weak points: no evidence of harm; the effective warning window is short or zero in some cases (2 of 6 measured); "prevention" is only true when a draft report is public days ahead; most differences are editorial and the editorial-vs-substantive split is heuristic; **no real user has been asked**.
- **Honest pitch:** "a tool that makes between-readings changes visible and checkable, for people who follow a law (early flag) and for the public (plain-language information with sources)", not "we stop bad laws".

## 10. Open questions for the team
1. Primary user for the demo story: NGO/trade organisation (has an explicit Rules route, art. 31(2)) vs ministry expert vs journalist?
2. Does parliament.bg already offer alerts per law? (not checked)
3. When does a draft second-reading report become public? Needed to claim any "days of warning".
4. Who can we show this to before 13:00 tomorrow (one journalist/NGO/lawyer)?
5. Do we show the "thematically linked" note automatically, and on what rule?
