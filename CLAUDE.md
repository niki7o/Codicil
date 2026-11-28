# Codicil — flag changes between first and second reading

LiberHack Edition 2 (Burgas, 27–29 Nov 2026). Theme: "Technology for people (but punk)".
**Hard deadline: public repo link submitted by Sunday 29 Nov, 13:00.** Demo: 5 min on screen, no questions; the 5 finalists get 6 more minutes (5 of them jury questions).

**Language rule:** code, comments, docs and commits are in English. **The UI is in Bulgarian.** Bulgarian legal strings that the parser matches (e.g. "Комисията подкрепя текста на вносителя") stay in Bulgarian in code and tests.

Read first: `docs/CONCEPT.md` (what and why, decisions, open questions), `docs/EVIDENCE.md` (every verified fact, with source; sections A–V), `docs/FACTS.md`, `docs/HANDOFF.md`.

## What the product does
For a bill in progress it compares the text as submitted with the text the committee proposes for second reading, **flags** what a human should look at (another law is amended or added, numbers/dates change, a paragraph is rewritten), and shows the quote, the change and the source. Two purposes: **prevention** (an early flag for people who follow a law: NGOs/trade organisations, journalists, administration experts) and **public information** (plain-language summary with sources for any citizen). The software flags; a person decides. It never judges legality.

## Non-negotiable rules
1. **Verified facts only.** Every claim in the UI carries: document number, date, link to parliament.bg / dv.parliament.bg, quote. Numbers, dates, names, law names and article numbers come from the documents, never from an AI. If it is not in `docs/EVIDENCE.md` or the ingested data, do not write it.
2. **Wording (UI, Bulgarian):** "сигнал за проверка", "изменя друг закон", "предложение, подписано от", "подкрепено от комисията". **Never** "нарушение", "незаконно", "корупция", "измама", "скрит/скрити закони", "прокарано". Always say when an addition is thematically linked to the bill (e.g. Foreigners Act bill → Ombudsman Act, EVIDENCE V.4). Standing line on every card: "Автоматичен сигнал за преглед от човек. Не е оценка на законосъобразността."
3. Proposal ≠ adopted text. Show status; "adopted in the plenary" ≠ "in force"; "adopted" only if checked against the stenogram / promulgated text.
4. Ingestion uses public GET requests only, ~1 req/s, an identifiable User-Agent, and a cache. **No calls to parliament.bg and no AI calls during the demo**; the server serves data already in the database; a static JSON snapshot is the fallback.
5. No user accounts, no write endpoints, no personal data except the names of MPs as proposers.
6. Private information about the team or the user never goes into requests to outside services (headers, URLs, payloads).

## AI: what it does and does not do
- **Summary (DeepSeek, at ingestion only, cached):** 1–2 Bulgarian sentences on what a *rewritten paragraph* changes. Input is only the bill text and the committee text of that paragraph. Output must pass a programmatic gate: every number, date, law name and article in the summary occurs in the input, otherwise it is discarded. Shown with the label "AI резюме — провери в оригинала" next to the quote and the diff, never alone. No legality judgement. 20 summaries are checked by hand before launch (CONCEPT 7a).
- **OCR (Gemini, at ingestion only):** scanned PDFs (all 186 PDFs in `data/raw/files` have no text layer). Stored with `source=ocr`, shown with "прочетено автоматично от сканиран документ — провери в оригинала" and a link to the PDF. OCR numbers/law names are confirmed against the report text once it exists (the report is the ground truth). Accuracy unmeasured until the 10-document check is done. Tesseract `bul` is the offline fallback.
- Both models are called through an env-configured adapter (`AI_BASE_URL`, `AI_MODEL`, `AI_API_KEY`, `OCR_API_KEY`, `OCR_MODEL`); model names come from the providers' documentation, not from memory. Keys live only in an untracked `.env`. Only public documents are sent.
- AI never produces facts, and never decides whether a change is "implicit" or "hidden" (CONCEPT 4a).

## Data sources (verified 28 Nov 2026)
Base `https://www.parliament.bg/api/v1/`, JSON, no authentication.
- `bill/{L_Act_id}`: details, `file_list[]`, `proposal_12_list[]` (proposals between readings, PDFs, scanned), `activity[]`, `stan_list2[]`, `imp_list`, DV fields.
- `archive-period/bg/L_Acts/{year}/{month}/1/0`: **use this to list bills** (all bills filed in a month; `t_id` = `L_Act_id`). It spans National Assemblies, so keep those whose sign (from `bill/{id}`) starts with `52-`. `com-acts/bg/{committee_id}/1` is **incomplete** (on 28 Nov 2026 it missed 17 of 288 bills): do not use it to list bills (`pipeline/fetch.py` and `fetch_ns.py` still do; `fetch_all.py` scans ids).
- Coverage, 52nd Assembly (snapshot 28 Nov 2026, grows daily): 288 bills, 53 with proposals between readings, 240 proposals (`-04-` numbers, all PDF); the same lists hold 2 other documents (e.g. the withdrawal 52-654-00-124), which are not proposals. Of these, 186 bill PDFs and the 8 sampled proposal PDFs were checked and have no text layer. Proposal 52-654-04-219 is **under review** (docs/FACTS.md): no test expectation until a person has checked it.
- `com-stan/bg/{stan_id}`: committee report text (HTML in `A_Cm_Stan_text`). **For the final comparison the report is the source of truth: it repeats the bill text paragraph by paragraph, then the committee decision, the committee text and every MP proposal with its decision.** Drafts have placeholders ("подкрепя / не подкрепя") instead of decisions.
- `pl-sten/{id}`: plenary stenograms (published within 7 days; votes are read from them).
- Rules of Procedure: `https://www.parliament.bg/bg/podns`, edition ДВ 50/2026, изм. ДВ 57/2026. The page is JS-rendered: read it in a browser, a plain fetch returns an empty shell. Relevant: art. 79(1–3, 7, 8), 80(2), 30–31, 35, 73(8–9) (EVIDENCE O, U). The old "ДВ 60/2024" is wrong; do not cite it.

## Report parser (pipeline/diffreport.py)
Splits a second-reading report into units (§ / чл.): bill text → decision line (`подкрепя текста на вносителя`, `…и предлага следната редакция на`, `предлага да се създаде нов §`, `не подкрепя`, `предлага § N да бъде отхвърлен`, draft template) → committee text; MP proposals (`Предложение на/от н.п. …`) with decisions. Diff at paragraph level, then laws named (`§ N. В Закона за … (обн., ДВ …)`), then numbers/dates at word level (known flaw to fix: numbers with thousand separators are split, "10 346,7" → "346,7"). Anything it cannot place goes to `unparsed` and is counted; the UI shows a link instead of a guess.
Measured (rules written on 2026 reports, 2025 reports are the test; `pipeline/eval_diff.py` → `data/out/eval.json`): "structurally consistent" rewritten units 2026 89%, 2025 75%. One rule fix was made after the first 2025 run, so 2025 is not fully independent. No manual random sample yet (planned: 30 paragraphs). The "decision lines placed" percentage was removed: its numerator (parsed units + proposals) is not a subset of its denominator (decision lines), so `data/out/eval.json` gives 5945 / 5878 = 101.1% for 2026. It is not an accuracy figure for either year.
Count only real amendments (`§ N. В <закон> … се правят следните изменения / се изменя така / се отменя`), never mere references ("по реда на Закона за…"). Normalise grammatical case (Закона/Закон), OCR errors (ь↔ъ, Latin letters inside Cyrillic). Passenger detector accuracy: 30/30 on a random sample (EVIDENCE S).

## Stack (decision, see CONCEPT 7)
- **Ingestion CLI (offline, not reachable from the server):** Python 3 standard library (`urllib`, `re`, `difflib`, `sqlite3`), cache in `data/raw/` (gitignored), outputs JSON in `data/out/` and SQLite.
- **Server (planned):** Python FastAPI + uvicorn, **GET only, read-only**, SQLite opened read-only. Endpoints: `/api/bills`, `/api/bills/{sign}`, `/api/signals?law=&type=`, `/api/laws`, `/api/feed/{law}.xml`, `/api/stats`, `/api/snapshot`. Input validation: `sign` against `^\d{2}-\d{3}-\d{2}-\d{1,4}$`; per-IP rate limit; CORS limited to the page's origin; headers CSP, X-Content-Type-Options, Referrer-Policy.
- **Web:** vanilla JS served by the same server, Bulgarian UI, no build step, no third-party scripts, no cookies. Falls back to the static snapshot (`web/index.html` built by `pipeline/build_site.py`, works offline).
- **Tests:** `pytest` for the golden set and held-out evaluation. **Security (30% of the score):** `pip-audit` before submission; every document shown with its source URL and SHA-256.
- Dropped from the earlier plan: Angular, .NET, PostgreSQL, a separate AI service, the "rating by number of amended laws" (misleading, EVIDENCE S), the phrase "hidden laws".

## Status (28 Nov 2026)
Built: fetchers (`fetch*.py`, throttled, cached), `extract.py` (docx/rtf), `detect.py`, `reports.py`, `auto.py`, `dv_check.py`, `diffreport.py`, `eval_diff.py`, `build_site.py` + `web/template.html` (two static pages, generated by `build_site.py` into `web/index.html` (home) and `web/sravnenie.html` (tool), white and red-pen design per the `ui-design` skill; the home hero draws three real redlines from the parsed diffs; the tool page has four verified signal rows read from the parsed reports, a comparison browser with redline diff, a table of plenary-confirmed additions, measured accuracy and limits). Viewed in the in-app browser on 28 Nov at 1100px (light and dark) and 375px: no console errors, no sideways scroll. Not yet checked: print layout, Windows fonts, keyboard-only pass, side-by-side diff, collapsing of editorial changes. macOS blocks the preview server from serving `~/Desktop`: serve a copy of `web/index.html` from the session scratchpad.
Not built: FastAPI server, SQLite load, per-law RSS, signal classification into types, thousand-separator fix, AI summary, OCR, 30-paragraph manual check, 10-document OCR check.

## Verified examples to use in the demo (EVIDENCE V)
1. Budget 2026 (52-602-01-19), proposal 52-654-04-63: +51,1 хил. евро in four table rows plus a new row "Научен институт „Западни покрайнини"".
2. Credit Institutions (52-602-01-13), new § 102 amends the Social Security Code (чл. 123а, ал. 2, т. 5: "16 или 24" → "16 или 28"), proposal of MP К. Проданов under чл. 79, ал. 8, т. 2, supported by the committee.
3. Foreigners Act (52-602-01-29), new § 37 (Health Insurance Act) and § 38 (Ombudsman Act): thematically linked; the honest counter-example. Rounding of fines (differences under 1 euro) is not a flag.
Gambling chain (budget § 34 → ДВ 69/2026 → repeal bill 52-602-01-66 § 77): EVIDENCE A–F and docs/FACTS.md. § 34 item 8 is in force from 1 Jan 2027, not 1 Aug 2026; the end of the affiliate licences is only proposed: always say "if adopted" ("ако бъде прието").

## Project skills and hooks (`.claude/`, committed)
Skills (`.claude/skills/<name>/SKILL.md`): `verify-fact` (check a claim against the primary document, record in EVIDENCE), `add-case` (new verified example → signal card), `ui-wording` (Bulgarian text rules and disclaimers), `ui-design` (clean, professional visual brief for lawyers/journalists/administration: tokens, redline diff, signal row, print, accessibility), `report-parser` (dev/test discipline for `diffreport.py`), `evaluate-parser` (held-out numbers and the 30-paragraph manual check), `ai-summary-gate` (DeepSeek summary gate, Gemini OCR, keys), `rules-of-procedure` (how to read and cite ПОДНС; verified articles), `pre-submit` (checklist before commit/submission), `docs-sync` (keep README/CLAUDE/CONCEPT/PLAN/EVIDENCE consistent). `brainstorm-ideas` is an older, unrelated skill.
Hooks (`.claude/settings.json`, scripts in `.claude/hooks/`):
- `guard_bash.py` (PreToolUse, Bash): blocks `curl`/`wget` to parliament.bg (use the throttled `pipeline/` fetchers), blocks `git add` of `.env` and `git add -f`, and blocks `git commit` when the staged diff looks like it contains an API key.
- `check_wording.py` (PostToolUse, Edit|Write): warns when `web/*.html|js|css` (not the generated `index.html`) contains нарушение, незаконно, корупция, измама, скрит*.
- Permissions: `Read` of `.env` files is denied.
Local-only files stay ignored (`.claude/launch.json`, `settings.local.json`). Hooks load when a session starts: after pulling this repo, start a new session.

## Commands
```
python3 pipeline/fetch_all.py 166934 167669 && python3 pipeline/extract.py   # first and last bill id (52nd Assembly on 28 Nov 2026; raise the last id for newer bills); download, extract docx/rtf
python3 pipeline/detect.py && python3 pipeline/reports.py      # passengers; proposals in reports
python3 pipeline/auto.py                                       # plenary vote lines (stenograms)
python3 pipeline/diffreport.py --all                           # report → units + diffs (data/out/diff_all.json)
python3 pipeline/eval_diff.py                                  # held-out evaluation (2026 dev / 2025 test)
python3 pipeline/build_site.py                                 # writes web/index.html
```

## Don't
Public-procurement or contract amendments; claims of harm, intent or illegality; "implicit change" detection by AI; AI or parliament.bg calls during the demo; keys in the repo or the frontend; POST/PUT/DELETE in the public API; the words "нарушение", "скрит", "незаконно".
