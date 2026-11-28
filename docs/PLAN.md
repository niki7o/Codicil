# Plan and work split (Sat 12:00 → Sun 13:00)

## Roles (for 4 people; with 3, merge roles 2 and 4)
| Role | Owns | First task (by 14:00) |
|---|---|---|
| 1. Backend (.NET) | Solution, EF Core model, ParliamentClient, ingestion, REST API, security | `dotnet new` solution + `ParliamentClient` loads all bills (288 on 28 Nov; list them with `archive-period`, see CLAUDE.md) into PostgreSQL |
| 2. Detector + AI | `LawRefExtractor` in .NET (xUnit golden set), Python FastAPI: OCR bul, summarize, classify | Start OCR of the proposals (240 on 28 Nov) in the background; detector passes the 52-602-01-19 test |
| 3. Frontend (Angular) | Gambling case page, bill page, ranking, timeline | Gambling page on mock JSON (schema below) |
| 4. Facts and pitch | Manual verification, FACTS.md, UI copy (Bulgarian), demo script, email to 2–3 journalists/NGOs | Verify the Rules of Procedure article number; re-read 52-654-04-122/116 in the original |

## Milestones
| By | Done when |
|---|---|
| Sat 14:00 | Gambling page works on mock JSON; `ParliamentClient` fills PostgreSQL; detector passes 2 golden tests |
| Sat 18:00 | `/api/bills`, `/api/cases/hazart`, `/api/stats` return real data; Angular wired to the API |
| Sat 22:00 | OCR (bul) of proposals in the DB; AI summaries cached; manual sample of 30 proposals labelled by two people |
| Sun 09:00 | UI polish, "Ask" button (FOI request / committee inquiry template), CSV export, security headers and rate limiting |
| Sun 11:00 | README, license, `docker compose up` works from a clean clone, snapshot JSON, backup video |
| **Sun 13:00** | **Repo link submitted** |
| Sun afternoon | Rehearse ×3 |

## API response schema
```json
// GET /api/bills/{sign}
{ "sign": "52-602-01-19", "title": "...", "date": "2026-07-01",
  "stage": "promulgated", "dv": "69/2026",
  "main": "Закон за държавния бюджет...",
  "passengers": [{ "law": "Закон за хазарта", "par": "§ 34", "quote": "...", "aiSummary": "...", "verified": true }],
  "between": [{ "doc": "52-654-04-122", "date": "2026-07-20", "by": ["Венко Сабрутев"],
                "laws": ["Закон за хазарта"], "class": "Passenger|AddedBetweenReadings",
                "status": "Submitted|Withdrawn|Adopted", "url": "https://www.parliament.bg/bills/52/52-654-04-122.pdf",
                "sha256": "..." }],
  "source": "https://www.parliament.bg/bills/52/52-602-01-19.docx" }
// GET /api/stats
{ "ns": 52, "bills": 288, "withPassengers": 0, "proposals": 240, "flagged": 0, "generatedAt": "..." }
```

## Demo (5 min)
1. (30 s) Screen: "2026 State Budget Act". "How many laws do you think the budget changes?" → counter climbs past 20.
2. (60 s) Click "Gambling Act": quote from § 34 — a new licensed business for advertising gambling.
3. (45 s) Timeline: 1 Jul submitted → 31 Jul State Gazette → 1 Aug in force → 15 Aug licence deadline → 11 Nov government submits repeal (a proposal) → 1 Jan 2027 proposed end ("if adopted").
4. (60 s) "Not a one-off": ranking of bills with passengers + proposals between readings (Ombudsman Act, Government Debt Act).
5. (45 s) How accurate we are (manual sample) and what we do not claim.
6. (40 s) "Ask" button → ready inquiry. Close with the event slogan: "Системата разчита на мълчанието ти. Вдигни шум!" ("The system relies on your silence. Make noise!")

## Risks
- OCR with the `bul` model is untested by us → start immediately; fallback `rus+eng` (tested, readable).
- Detector precision → show only manually verified cases as "confirmed".
- Venue network → API runs locally from a pre-filled DB; snapshot JSON and backup video as fallbacks.
