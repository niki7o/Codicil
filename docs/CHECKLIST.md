# Manual verification checklist (28 Nov 2026)

Goal: a second person confirms each case in `data/out/cases.json` against the primary documents. Nothing goes on screen until its boxes are ticked.

**How to check one item:** open the URL in a browser, press Ctrl/Cmd+F, paste the search phrase, compare with the "expected" column, tick the box, write your initials and the time. The parliament API URLs return JSON; the text is in the field `A_Cm_Stan_text` (committee report) or `Pl_Sten_body` (stenogram) — Ctrl+F still works. If a phrase is not found, write what you see instead and do not tick.

Base URLs: report `https://www.parliament.bg/api/v1/com-stan/bg/{ID}` · stenogram `https://www.parliament.bg/api/v1/pl-sten/{ID}` · bill page `https://www.parliament.bg/bg/bills/ID/{ID}`

---

## 1. Budget 2026 — Public Enterprises Act § 44 (bill 52-602-01-19)
| ☐ | Source | Search phrase | Expected |
|---|---|---|---|
| ☐ | Report [23158](https://www.parliament.bg/api/v1/com-stan/bg/23158) | `№ 52-654-04-118` | block "Предложение на н.п. Стефан Александров Белчев, Мариям … Проданов (№ 52-654-04-118)" |
| ☐ | same | `Комисията предлага да се създадат нови § 44 и 45` | followed by "§ 44. В Закона за публичните предприятия" (art. 22 para. 2 and art. 27) |
| ☐ | State Gazette 69/2026: https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=245041 (site may refuse bots; a browser usually works) | `§ 44. В Закона за публичните предприятия` | same two items; § 48 item 1 = in force on promulgation |
| ✔ | Plenary stenogram 24 Jul 2026 [11156](https://www.parliament.bg/api/v1/pl-sten/11156) (read, see EVIDENCE.md section K) | `нов § 44 и § 45` | "Гласували 204 … за 112, против 52, въздържали се 30. Предложението е прието." |

## 2. Credit Institutions Act bill — Social Security Code § 102 (bill 52-602-01-13)
| ☐ | Source | Search phrase | Expected |
|---|---|---|---|
| ☐ | Report [22815](https://www.parliament.bg/api/v1/com-stan/bg/22815) | `Да се създаде нов § 102` | "Предложение на н.п. Константин Проданов, направено по реда на чл. 79, ал. 8, т. 2 от ПОДНС" → "§ 102. В Кодекса за социално осигуряване … чл. 123а, ал. 2, т. 5 … „16 или 24" → „16 или 28"" → "Комисията подкрепя предложението." |
| ✔ | Stenogram [11149](https://www.parliament.bg/api/v1/pl-sten/11149) (9 Jul 2026; read, see EVIDENCE.md section L — block vote over §§ 1–103) | `нов § 102 по предложение на Комисията` | "Гласували 173 народни представители: за 165, против 8, въздържали се няма. Предложенията са приети" |

## 3. Renewables bill — Climate Change Limitation Act § 54 (bill 52-602-01-22)
| ☐ | Source | Search phrase | Expected |
|---|---|---|---|
| ☐ | Report [24062](https://www.parliament.bg/api/v1/com-stan/bg/24062) | `В Закона за ограничаване изменението на климата` | "Предложение на н.п. Румяна Петрова и гр.н.п." → new § … → "Комисията подкрепя предложението." |
| ☐ | Stenogram [11194](https://www.parliament.bg/api/v1/pl-sten/11194) (6 Nov 2026) | `създаване на нов § 54 в редакция на Комисията` | "Гласували 165 народни представители: за 134, против 11, въздържали се 20. Предложението е прието." |

## 4. Foreigners Act bill — Health Insurance Act § 37, Ombudsman Act § 38 (bill 52-602-01-29)
| ☐ | Source | Search phrase | Expected |
|---|---|---|---|
| ☐ | Report [24451](https://www.parliament.bg/api/v1/com-stan/bg/24451) | `В Закона за здравното осигуряване` | proposals of Божидар Божанов (§ 39) and Димитър Балев (art. 34 para. 2); "Комисията предлага да се създаде § 37" |
| ☐ | same | `В Закона за омбудсмана` | "Предложение на н.п. Петър Тодоров и гр.н.п." → "§ 39. В Закона за омбудсмана" → supported → "Комисията предлага да се създаде § 38" |
| ☐ | Stenogram [11198](https://www.parliament.bg/api/v1/pl-sten/11198) (18 Nov 2026) | `нов § 37 по предложение на Комисията` | "Гласували 173 … за 140, против 10, въздържали се 23. Предложението е прието." |
| ☐ | same | `нов § 38 по предложение на Комисията` | "Гласували 169 … за 131, против 18, въздържали се 20. Предложението е прието" |
| ☐ | Proposal PDF https://www.parliament.bg/bills/52/52-654-04-155.pdf | (read the page) | Ombudsman Act, new § 39, signers — fill in the signers' names: ____ |

## 5. Interim budget law — pensions (bill 52-654-01-44)
This is the case where the adopted text is **narrower** than the proposal. Check both sides.
| ☐ | Source | Search phrase | Expected |
|---|---|---|---|
| ☐ | Proposal PDF https://www.parliament.bg/bills/52/52-654-04-23.pdf, page 3 | `§ 3. В Кодекса за социално осигуряване` | art. 100 new para. 3 (no indexation); § 7ж para. 18 repealed; new § 22ш; § 4 in force 1 Jul 2026. Signers Проданов, Белчев, Чакъров |
| ☐ | Report [22532](https://www.parliament.bg/api/v1/com-stan/bg/22532) | `Комисията предлага да се създаде подразделение` | the same § 3–4 |
| ☐ | Stenogram [11133](https://www.parliament.bg/api/v1/pl-sten/11133) (3 Jun 2026) | `ще отпадне т. 1 и от т. 2 буква` | chair: from the committee's § 3, item 1 and item 2(b) drop; only item 2(a) stays; vote on the technical edit "за 121, против 27, въздържали се 46" |
| ☐ | same | `§ 3 по предложението на Комисията заедно с приетата техническа редакция` | "Гласували 188 … за 122, против 37, въздържали се 29. Предложението е прието." |
| ☐ | same | `Преминаваме към гласуване на § 4 по предложение на Комисията` | "Гласували 192 … за 124, против 32, въздържали се 36. Предложението е прието" |
| ☐ | State Gazette 52/2026 (issue of 8 Jun 2026) — find the law's § 3 | `§ 7ж` | adopted § 3 contains only the repeal of § 7ж para. 18 — **write down what is actually there: ____** |

## 6. Open cases
| ☐ | Case | What to find |
|---|---|---|
| ✔ | **52-602-01-6**, new § 35 (Act on protection of persons endangered in criminal proceedings; proposal by Петър Тодоров, чл. 79 ал. 8 т. 2). Report [22755](https://www.parliament.bg/api/v1/com-stan/bg/22755) | stenogram [11148](https://www.parliament.bg/api/v1/pl-sten/11148), 8 Jul 2026: block vote 165 present, 155 for, 1 against, 9 abstained (EVIDENCE.md section M). State Gazette 66/2026 text still unread |
| ☐ | **52-602-01-59**, new § 21 (Corporate Income Tax Act; Проданов, Белчев). Report [24666](https://www.parliament.bg/api/v1/com-stan/bg/24666) | stenogram [11202](https://www.parliament.bg/api/v1/pl-sten/11202) was only 370 characters on 28 Nov; re-open after 3 Dec (publication deadline, EVIDENCE.md section N) and look for the vote on the new § 21 (26 Nov sitting) |

## 7. General
| ☐ | Task | Done when |
|---|---|---|
| ✔ | Read art. 79 of the Rules of Procedure of the National Assembly (parliament.bg → Правилник) — paras. 3, 7, 8 | done — verbatim in EVIDENCE.md section O (edition ДВ 50/2026, not ДВ 60/2024 as CLAUDE.md says) |
| ✔ | Open the 17 "unclear" parser hits in `data/out/report_proposals.json` (filter `stance = unclear` and `new_laws` not empty) | done — all 17 checked, none new (EVIDENCE.md section P); the 59/§ 21 КПО one is the open case in section 6 |
| ☐ | Competition check: Lex.bg, Ciela, obshtestvo.bg — does any show who added a law to another law through a bill? | one sentence with what you found |
