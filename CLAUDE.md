# Stowaway — "The stowaways in Bulgarian laws"

LiberHack Edition 2 (Burgas, 27–29 Nov 2026). Theme: "Technology for people (but punk)".
**Hard deadline: public repo link submitted by Sunday 29 Nov, 13:00.** Demo: 5 min on screen, no questions; the 5 finalists get 6 more minutes (5 of them jury questions).

**Language rule:** code, comments, docs and commits are in English. **The UI is in Bulgarian** (the audience is Bulgarian citizens). Bulgarian legal strings that the detector matches (e.g. "се правят следните изменения") stay in Bulgarian in code and tests.

## What the product does (one sentence)
It shows which laws are changed **through a different law** — hidden in the transitional and final provisions ("passengers") or added **between the first and second reading** — with the proposers, the document, the date, and a link to the original.

## Demo story (verified — see docs/FACTS.md)
The 2026 State Budget Act amends at least 20 other laws. One of them is the Gambling Act: § 34 of the transitional and final provisions creates a new licensed business — **affiliate operators who advertise gambling** (fee: €6,000 per year + 10% of their commission). In force from 1 Aug 2026 (except § 34 item 8, from 1 Jan 2027). On 11 Nov 2026 the Council of Ministers submits a bill that **would terminate** these licences from 1 Jan 2027 (§ 77). If adopted, a whole regime, introduced through the budget, would last 5 months.

## Non-negotiable rules
1. **Verified facts only.** Every claim in the UI carries: document number, date, link to parliament.bg / dv.parliament.bg, quote. No LLM-generated facts, no invented numbers. If it is not in `docs/FACTS.md` or in the ingested data, don't write it.
2. **Wording (UI is Bulgarian):** use "сигнал за проверка" (flag for review), "изменя друг закон" (amends another law), "предложение, подписано от" (proposal signed by). **Never** "нарушение" (violation), "незаконно" (illegal), "корупция" (corruption), "измама" (fraud). Do not claim that passengers in a budget act are either prohibited or permitted: the Constitutional Court struck down parts of two changes made through the 2026 budget (see docs/FACTS.md). The product never judges legality — the critique is about transparency.
3. Proposal ≠ adopted text. Always show status: submitted / withdrawn / adopted (adopted only if checked against the promulgated text).
4. Ingestion uses public GET requests only, ~1 req/s, an identifiable User-Agent, and a cache. **No calls to parliament.bg and no AI calls during the demo** — the API serves data already in the database; a static JSON snapshot is the fallback.
5. No user accounts, no write endpoints in the public API, no personal data except the names of MPs in their capacity as proposers.

## Architecture
```
                 ┌──────────────── api/ (ASP.NET Core 9) ────────────────┐
parliament.bg ─► │ Ingestion (BackgroundService, triggered manually)     │
 API + files     │  fetch → cache (SHA-256) → extract → segment → detect │
                 │  → classify → persist to PostgreSQL (EF Core)         │
                 │ REST API (GET only, read-only):                       │
                 │  /api/bills, /api/bills/{sign}, /api/cases/hazart,    │
                 │  /api/stats, /api/export.csv                          │
                 └───────┬──────────────────────────────▲────────────────┘
                         │ HTTP (internal)               │ JSON
                 ┌───────▼──────── ai/ (Python FastAPI) ─┴──┐
                 │ POST /ocr        scanned PDF → text (tesseract bul)   │
                 │ POST /summarize  quote → plain-language summary (LLM) │
                 │ POST /classify   paragraph → editorial/substantive    │
                 └───────────────────────────────────────────┘
web/ (Angular) ─► api/  ·  pages: /, /bill/:sign, /case/hazart, /ranking
```
- Text extraction from docx/rtf: headless LibreOffice called from .NET (`Process`), or DocumentFormat.OpenXml for docx.
- The detector (regex + dictionary) lives **in .NET**, is deterministic, and is covered by xUnit tests. AI does not extract facts.
- **AI runs only during ingestion**; results are cached in the database.
- Fallback: `GET /api/export/snapshot` writes everything as static JSON into `web/src/assets/data/`; Angular can run on it alone (feature flag `useSnapshot`) if the API goes down.

## AI — what it does and what it does NOT do
- `summarize`: 2–3 plain-language sentences on what a paragraph changes. Input is **only a verified quote**; output is shown with the label "AI резюме — провери в оригинала" (AI summary — check the original) and a link. Prompt: add no facts beyond the quote, make no legality judgement.
- `classify`: suggested class (editorial/legal-technical vs. substantive) with a confidence score; shown as "unverified" until a human confirms it (`VerifiedBy`).
- `ocr`: tesseract with `bul` (fallback `rus+eng`), 200 dpi.
- AI **never** produces numbers, dates, names or document numbers. Those come only from the parliament API and the document text.
- The LLM key lives in `ai/.env` (gitignored) — never in the repo or the frontend.

## Data sources (verified 28 Nov 2026)
Base: `https://www.parliament.bg/api/v1/` — JSON, no authentication.
- `archive-period/bg/L_Acts/{year}/{month}/1/0` — **use this to list bills**: all bills filed in a month (`t_id` = `L_Act_id`, `t_label`, `t_date`). It spans National Assemblies, so keep those whose sign (from `bill/{id}`) starts with `52-`.
- `coll-list/bg/3` — standing committees (`A_ns_C_id`, `A_ns_CL_value`).
- `com-acts/bg/{committee_id}/1` — a committee's bills (`L_Act_id`, `L_Act_sign`, `L_ActL_title`, `L_Act_date`). **Incomplete: on 28 Nov 2026 it missed 17 of 288 bills. Do not use it to list bills.**
- `bill/{L_Act_id}` — details. Key fields:
  - `file_list[].FILENAME` — bill text → `https://www.parliament.bg/bills/{NS}/{FILENAME}` (NS = first segment of the sign, e.g. 52). Formats: .docx/.rtf/.pdf.
  - `proposal_12_list[]` — **proposals between first and second vote**: `RN_DOC`, `DAT_DOC`, `imp_list` (proposers), `act_files[].FILENAME` (PDF — almost always **scanned**, needs OCR).
  - `activity[]` — stages (`L_Act_St2_name`: "зала първо гласуване" = plenary first vote, "зала второ гласуване" = plenary second vote…, `L_Act_St_date`).
  - `imp_list` — bill sponsors; `dist_list` — committees (lead/participating).
  - `L_Act_dv_iss`, `L_Act_dv_year`, `L_ActL_final` — State Gazette promulgation, if adopted.
- Coverage, 52nd National Assembly (snapshot 28 Nov 2026, grows daily): 288 bills, 53 with proposals between readings, 240 proposals (`-04-` numbers, all PDF). The same lists hold 2 other documents (e.g. the withdrawal 52-654-00-124) — do not count them as proposals. How many PDFs are scans has not been rechecked.

## Amending constructions (detector)
Count only: `§ N. В (Закона за …|… кодекс) (обн., ДВ …) се правят следните изменения/допълнения`, `… се изменя така`, `… се отменя`. Do not count mere references ("по реда на Закона за…" = "under the procedure of the Act on…") — they produce false flags. Normalise: grammatical case (Закона/Законът/Закон), OCR errors (ь↔ъ, Latin letters inside Cyrillic: o/о, p/р, 6/б in "бр."). Canonical name dictionary: `api/Stowaway.Core/laws_canon.json`.

## Classes
- `Main` — the law named in the bill title.
- `Passenger` — another law amended in the transitional/final provisions of the original bill.
- `AddedBetweenReadings` — another law that appears only in a proposal between readings (flag for review; rule: Art. 79(3) of the Rules of Procedure of the National Assembly, State Gazette 50/2026, amended 57/2026 — exception for editorial / legal-technical corrections; it also covers proposals outside the bill's subject scope).
- `Noise` — a mention, not an amendment.

## Stack
- **Backend:** .NET 9, ASP.NET Core Web API (minimal APIs), EF Core + Npgsql (PostgreSQL 17), migrations via `dotnet ef`, `HttpClientFactory` with Polly (retry, ~1 req/s rate limit), source-generated `Regex`, Serilog, xUnit + FluentAssertions. OpenAPI/Swagger in Development only.
- **AI service:** Python 3.12, FastAPI, `pytesseract` + `tesseract-ocr-bul`, `pdf2image`, LLM via the Anthropic API (Claude), `pydantic` for strict JSON output.
- **Frontend:** Angular 19 (standalone components, signals, `HttpClient`), SCSS, no UI library.
- **Infra:** `docker-compose.yml` (db, api, ai, web). License: MIT.

## Security (30% of the score)
- The API is read-only: GET only; the only user input is `sign`, validated with `^\d{2}-\d{3}-\d{2}-\d{1,4}$`.
- CORS restricted to the frontend origin; rate limiting middleware (`AddRateLimiter`); security headers (CSP, X-Content-Type-Options, Referrer-Policy).
- The AI service is not public — it listens only on the internal Docker network; ingestion endpoints are disabled in Production.
- Every document is stored with its SHA-256, shown in the UI so anyone can verify the text was not altered.
- Secrets only in env / user-secrets; run `dotnet list package --vulnerable` and `npm audit` before submission.

## Structure
```
api/
  Stowaway.Api/             Program.cs, Endpoints/, appsettings.json
  Stowaway.Core/            Domain (Bill, Proposal, AmendedLaw, Evidence), Detection/ (LawRefExtractor, Normalizer, Classifier), laws_canon.json
  Stowaway.Ingestion/       ParliamentClient, FileFetcher, TextExtractor, IngestionService
  Stowaway.Infrastructure/  AppDbContext, Migrations
  Stowaway.Tests/           xUnit: golden set + normalisation
ai/                         main.py (FastAPI), ocr.py, llm.py, prompts/, requirements.txt
web/                        Angular app
data/raw/                   cache of downloaded files (gitignored)
docs/                       FACTS.md PLAN.md
research/                   scripts and CSV from the 28 Nov feasibility check (Python, reference only)
```

## Environment: macOS on Apple Silicon (arm64)
- Install: `brew install --cask dotnet-sdk libreoffice`, `brew install node@22 tesseract tesseract-lang poppler`, Docker Desktop for Apple Silicon.
- PostgreSQL: `docker compose up -d db` (`postgres:17-alpine`, arm64 available) or `brew install postgresql@17`. Connection string in user-secrets: `dotnet user-secrets set ConnectionStrings:Db "Host=localhost;Port=5432;Database=stowaway;Username=stowaway;Password=<from .env>" --project api/Stowaway.Api`.
- All images in `docker-compose.yml` must be multi-arch (`postgres:17-alpine`, `python:3.12-slim`, `mcr.microsoft.com/dotnet/aspnet:9.0`). Do not set `platform: linux/amd64` — Rosetta emulation makes OCR very slow.
- tesseract in the ai container: `apt-get install -y tesseract-ocr tesseract-ocr-bul poppler-utils`. Locally on Mac, `bul` ships with `tesseract-lang`; check with `tesseract --list-langs | grep bul`.
- LibreOffice on Mac: `/Applications/LibreOffice.app/Contents/MacOS/soffice` — set in `appsettings.Development.json` (`TextExtraction:SofficePath`); in Linux containers it is `soffice`.
- Text columns (OcrText, Quote) use type `text`; index `LawCanonical`; optionally `pg_trgm` for fuzzy law-name search.

## Commands
```
docker compose up -d db ai                                 # Postgres + OCR/AI on :8000 (internal)
dotnet run --project api/Stowaway.Api -- ingest --ns 52    # download, extract, detect, write to PostgreSQL
dotnet run --project api/Stowaway.Api                      # API on :5080
dotnet test api/Stowaway.Tests                             # golden set, see docs/FACTS.md
cd web && npm ci && npm start                              # :4200
curl localhost:5080/api/export/snapshot                    # fallback static JSON
```

## Data model (EF Core)
- `Bill` (Sign PK, Title, SubmittedAt, Stage, DvIssue, MainLaw, SourceUrl, Sha256)
- `Proposal` (DocNumber PK, BillSign FK, Date, Status: Submitted/Withdrawn/Adopted, Url, Sha256, OcrText)
- `Person` (MpId, Name) ↔ `ProposalAuthor`
- `AmendedLaw` (Id, BillSign/DocNumber, LawCanonical, Paragraph, Class: Main/Passenger/AddedBetweenReadings/Noise, Quote, AiSummary?, AiClass?, AiConfidence?, VerifiedBy?)

## Golden set (tests must pass)
- 52-602-01-19 (2026 budget): Passenger includes "Закон за хазарта" (Gambling Act, § 34) and at least 20 laws in total.
- 52-602-01-66 (Gambling Act amendment, Council of Ministers, 11 Nov 2026): Main = Gambling Act; contains "Точка 3 се отменя" (item 3 is repealed) and § 77 (licences terminated from 1 Jan 2027).
- Proposal 52-654-04-155 on 52-602-01-29 (Foreigners Act): AddedBetweenReadings = "Закон за омбудсмана" (Ombudsman Act).
- Proposal 52-654-04-182 on 52-602-01-44 (Public Offering of Securities Act): AddedBetweenReadings = "Закон за държавния дълг" (Government Debt Act); that part has status Withdrawn (52-654-00-124, 2 Nov 2026, withdraws only item 3 — do not mark the rest of the proposal as withdrawn).
- 52-654-04-149, 52-654-04-204 must **not** produce AddedBetweenReadings (known false positives).
- 52-654-04-219 is **under review** (see docs/FACTS.md) — no test expectation until a person has checked it.

## Don't
Public procurement / contract amendments, OCR in the browser, LLM fact extraction (numbers, dates, names, document numbers), AI or parliament.bg calls during the demo, LLM key in the frontend, POST/PUT/DELETE in the public API, the word "нарушение" (violation).
