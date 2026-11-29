# Evidence log (28 Nov 2026)

Everything here was read in the original document (page image or clean text), not inferred from OCR.
Status: submitted proposals only. **Whether any of them was adopted is not checked.**

## A. Original budget bill 52-602-01-19 (clean .docx, detector output)
Amends 21 other laws in its transitional and final provisions (detector), plus § 16, which amends the act amending the Administration Act. Includes the Gambling Act (§ 34). Full list: `data/out/bills.json`.

## B. Proposals between readings on the same bill that add laws NOT in the original (read by hand)
| Proposal | Date | New law amended | Page / wording | Proposers (as printed) |
|---|---|---|---|---|
| 52-654-04-95 | 20 Jul 2026 | Local Taxes and Fees Act (ЗМДТ) | p.1: "Създава се нов § …: В Закона за местните данъци и такси … се правят следните изменения" (arts. 44, 47, 46) | Stoyu Teodorov Stoev (digital signature) |
| 52-654-04-96 | 20 Jul 2026 | Personal Income Tax Act | p.1: "§… В Закона за данъците върху доходите на физическите лица … чл.18, ал.1: „7920 лева“ → „7300 евро“" | Цончо Ганев, Димо Дренчев, Георги Георгиев |
| 52-654-04-60 | 16 Jul 2026 | Family Allowances for Children Act; Social Security Code; Corporate Income Tax Act; Public Enterprises Act | p.3, items 12–15, each "Създава се нов § …: В Закона/Кодекса за …" | (proposers not on pages 1–3) |
| 52-654-04-112 | 20 Jul 2026 | Labour Code (already a passenger, § 11 of the original) | p.2–3, item 6: "В § 11 се правят следните изменения" – new art. 107a para. 19 | (not on pages 1–3) |

Earlier, by OCR + manual reading (see `docs/FACTS.md`): 52-654-04-122 (Gambling advertising ban in the budget's transitional provisions), 52-654-04-116 (changes to § 34).

## C. Other bills (see FACTS.md)
52-654-04-155 → Ombudsman Act (Foreigners Act bill). 52-654-04-182 → Government Debt Act (withdrawn).

## What this does and does not show
- Shows: on the 2026 budget bill alone, proposals between readings proposed **at least six more laws** (up to ten counting proposal 112's §§ 43а, 43б), on top of the 21 in the submitted bill. Documented, with page images. **One** of them reached the promulgated law (section D).
- Does not show: that most of them were adopted (only one law was); that it is unusual or improper (it is not claimed to be); how often it happens outside budget bills (only 2 confirmed non-budget cases so far).
- Open: Rules of Procedure article (the proposals themselves cite чл. 79, ал. 1); verify the exact limit on proposals touching other laws before displaying it.

## D. Adoption check against the promulgated budget law (State Gazette 69 / 31 Jul 2026)
Source: dv.parliament.bg idMat=245041 (cached in `data/raw/dv/`; text in `data/text/DV-69-2026.txt`). Method: the same "§ N. В Закона за …" detector on the promulgated text, diffed against the submitted bill.
- Submitted bill: 21 other laws (+ § 16). Promulgated law: the same 21 + § 16 + **one more: the Public Enterprises Act (§ 44)**, which was **not in the submitted bill**.
- § 44 (adopted text): art. 22 para. 2 (board size: three members; five by act of the Council of Ministers) and art. 27 (audit-committee pay only for held and minuted sessions, half a minimum wage per session). Entry into force: day of promulgation (§ 48, item 1).
- **Source of § 44: established in section E** (committee second-reading report).
- **Not adopted as separate §§ (not found in the promulgated text):** the new §§ proposed in 52-654-04-95 (Local Taxes and Fees Act), 52-654-04-96 (Personal Income Tax Act), 52-654-04-60 (Family Allowances, Social Security Code, Corporate Income Tax), and from 52-654-04-112 (Euro Introduction Act § 43а, Roads Act § 43б, Labour Code art. 107a para. 19 / art. 219a). Search method: regex for "§ N. В Закона за …" plus keyword search of the text; a different structure could have been missed — not read line by line.
- Gambling Act § 34 is in the promulgated law, in force 1 Aug 2026 except § 34 item 8 (1 Jan 2027) per § 48.

## E. Committee second-reading report (Budget and Finance Committee, 22 Jul 2026)
Source: parliament API `com-stan/bg/23158` (clean text, cached `data/raw/stan_23158.json`; text in `data/text/report2_52-602-01-19.txt`). Title: "Доклад второ гласуване на ЗДБРБ за 2026г., № 52-602-01-19". The text is marked "Проект!" (draft report); the adopted § 44 equals the committee's § 44 word for word.
The report lists every proposal as "Предложение на н.п. <names> (№ …)", quotes its text, and states the committee's position ("подкрепя" / "не подкрепя"). **No OCR needed.**

| Proposal | Proposers (as printed in the report) | Laws it would add | Committee position |
|---|---|---|---|
| 52-654-04-118 (items 2–3 of its Public Enterprises paragraph) | С. Белчев, М. Сакъз, С. Коджабашева, С. Василев, Г. Григоров, Г. Чакъров, З. Марков, К. Проданов | Public Enterprises Act | Item 1 withdrawn; "подкрепя по принцип" the rest. Committee itself then "предлага да се създадат нови § 44 и 45" → **adopted as § 44–45** |
| 52-654-04-112 (§§ 43а–43ж) | М. Димитров, В. Панчев, Б. Божанов, А. Симидчиев, И. Мирчев | Euro Introduction Act, Roads Act, Public Procurement Act, Public Enterprises Act, Road Traffic Act, Health Act | Не подкрепя |
| 52-654-04-60 | В. Сабрутев, С. Стоев, Н. Денков and others | incl. Public Enterprises Act (art. 21 para. 6 pay cap), Family Allowances, Social Security Code, Corporate Income Tax | Не подкрепя |
| 52-654-04-95 | (as printed in the report) | Local Taxes and Fees Act | Не подкрепя |
| 52-654-04-96 | (as printed in the report) | Personal Income Tax Act | Не подкрепя |

Also in the report: a proposal by S. Белчев "направено по реда на чл. 79, ал. 8, т. 2 от ПОДНС" (made at the committee sitting), which the committee supported.

Result: a law not in the submitted bill (Public Enterprises Act) was added between readings through a proposal by eight MPs and adopted; at least ten other new law-amending paragraphs from four other proposals were rejected by the committee.

## F. Second-reading reports on other bills (checked 28 Nov 2026)
Same method as section E (`com-stan/bg/{id}`, clean text).

| Case | What the proposal added | Committee position | Status |
|---|---|---|---|
| Proposal **52-654-04-23** (К. Проданов, С. Белчев, Г. Чакъров; 1 Jun 2026) on bill 52-654-01-44 (interim budget law, MP bill, first vote 27 May, second vote 3 Jun, State Gazette 52/2026). Read page 3 of the PDF: new § 3 amends the **Social Security Code** (art. 100 new para. 3 – sums included in pensions under § 7ж paras. 2–18 are not indexed; § 7ж para. 18 repealed; new § 22ш – amounts for pensions starting up to 30 Jun 2026 continue unchanged); § 4 – in force 1 Jul 2026 | The original bill had only a single paragraph (report: "параграф единствен, който става § 2"). The committee: "подкрепя предложението" and proposed the same § 3–4 under new "Заключителни разпоредби" (report 22532, 2 Jun 2026) | **Committee-supported; second vote passed 3 Jun; promulgated text of State Gazette 52/2026 NOT retrieved, so the final wording is unverified.** The "Covid supplements / 60 leva" description from the teammate's notes is not in the pages I read (1–4 of 7; the text names only § 7ж). |
| Proposal **52-654-04-20** (Б. Божанов, Н. Йорданова; 29 May 2026) on combined bill 52-653-123-8 (Criminal Procedure Code) | New §§ 39а–39в: Credit Institutions Act, Markets in Financial Instruments Act, Public Offering of Securities Act (court permission and reasoned requests) | Не подкрепя (report 22581, 15 Jun 2026; the block carries names, not the proposal number — matched via the proposers) | Rejected in committee |
| Proposals 52-654-04-1 and -4 on bill 52-654-01-39 | – | – | **Not checked**: bill 52-654-01-39 is not in our cache (our committee-list fetch missed it) |

Note the false-alarm rule: a proposer's explanation that a law was "left out" must be compared with the bill text, not trusted.

## G. Rule of Procedure seen in the committee reports (primary source)
Budget and Finance Committee, second-reading report 23149 (bill 52-602-01-17, NHIF budget 2026): for proposals 52-654-04-53 (Б. Божанов and group) and 52-654-04-45 (Н. Денков and group), which add the Public Procurement Act, the Medical Establishments Act and the Public Enterprises Act, the committee wrote: "Комисията на основание чл. 79, ал. 3 от ПОДНС прие решение за недопустимост на предложението, тъй като същото е извън предметния обхват на приетия на първо гласуване законопроект." So the scope rule (art. 79, para. 3 of the Rules) is applied by the committee itself. **Not enough to say what the Rules say in general**; read art. 79 at parliament.bg before quoting it.

Parser v2 (`pipeline/reports.py`), 49 reports downloaded so far: 912 proposal blocks; stance counts: rejected 505, supported 314, unclear 59, withdrawn 24, inadmissible 10. 37 blocks add a law that the bill did not amend (or, for bills without text, create a new §): 22 rejected, 6 supported, 5 declared inadmissible, 3 unclear, 1 withdrawn.

Correction: an earlier summary listed 10 "supported additions" on bill 52-602-01-13. Most were changes to paragraphs already in the bill (the bill file is a PDF, so the detector had no text and showed no passengers). Only new § 102 (Social Security Code) is a real new-law candidate there. Bills with no text file are now treated as "unknown" unless the report says a new § is created.

## H. Hand check of the committee-supported "new law" candidates (52nd Assembly, 28 Nov 2026)
Parser v2 flagged 12 bills with supported additions. Read in the report text, **7 bills** hold a real new-law addition that the committee supported; the other 5 were parser noise (references, changes to paragraphs already in the bill, or amendments to an earlier amending act).

| Bill | Added law | Proposer(s) as printed | Committee | Route |
|---|---|---|---|---|
| 52-602-01-19 (budget) | Public Enterprises Act | 52-654-04-118 (С. Белчев and 7 other MPs; corrected: Белчев alone only edited the transitional wording) | подкрепя → § 44–45; **adopted** (section D) | registered; edit under чл. 79, ал. 8, т. 2 ПОДНС |
| 52-602-01-29 (Foreigners Act bill) | Health Insurance Act | Б. Божанов (new § 39); Д. Балев (art. 34 para. 2) | подкрепя → committee § 37 | registered / ал. 8, т. 2 |
| 52-602-01-29 | Ombudsman Act | П. Тодоров и гр. (new § 39); П. Тодоров (amendment) | подкрепя → committee § 38 | registered / ал. 8, т. 2 |
| 52-602-01-6 | Act on protection of persons endangered in criminal proceedings | П. Тодоров (new § 35) | подкрепя | чл. 79, ал. 8, т. 2 |
| 52-602-01-13 (Credit Institutions Act) | Social Security Code | К. Проданов (new § 102) | подкрепя | чл. 79, ал. 8, т. 2 |
| 52-602-01-22 | Climate Change Limitation Act | Р. Петрова и гр. (new § 54) | подкрепя | not stated |
| 52-602-01-59 | Corporate Income Tax Act | К. Проданов, С. Белчев (new § 21) | подкрепя | not stated |
| 52-654-01-44 (interim budget) | Social Security Code (pensions) | К. Проданов и гр. (52-654-04-23) | подкрепя → § 3–4 | registered |

False positives from the parser (do not use): 52-602-01-34 (new § 7 only refers to the Civil Procedure Code), 52-602-01-43 and -3 (own-code or directive references), 52-602-01-65 and -44 (changes to paragraphs already in the bill), part of 52-602-01-59 (amendments to earlier amending acts).

**Not verified:** adoption in the plenary and the promulgated wording for all except the budget. The route "чл. 79, ал. 8, т. 2 ПОДНС" means proposed at the committee sitting (no registered proposal number).

## I. Adoption status of the six non-budget cases (from the parliament API, 28 Nov 2026)
Bill-level only: the second vote and promulgation are from the bill record. **Whether the added paragraph is in the adopted text is NOT verified** — dv.parliament.bg started answering "Server Unavailable" (HTTP 503) to our requests after the earlier issue lookups, so the State Gazette texts could not be read. Retry later, slowly, or read them by hand.

| Bill | Added law (committee-supported) | Second vote | State Gazette | Text check |
|---|---|---|---|---|
| 52-602-01-13 | Social Security Code (§ 102) | passed 9 Jul 2026 | 67/2026 | pending |
| 52-654-01-44 | Social Security Code (§ 3–4, pensions) | passed 3 Jun 2026 | 52/2026 | pending |
| 52-602-01-6 | Persons-endangered-in-criminal-proceedings Act (§ 35) | passed 8 Jul 2026 | 66/2026 | pending |
| 52-602-01-22 | Climate Change Limitation Act (§ 54) | passed 6 Nov 2026 | 104/2026 | pending |
| 52-602-01-29 | Health Insurance Act; Ombudsman Act (§ 37, 38) | passed 18 Nov 2026 | not promulgated yet | pending |
| 52-602-01-59 | Corporate Income Tax Act (§ 21) | passed 26 Nov 2026 | not promulgated yet | pending |

## J. Plenary second-reading votes (stenograms, `pl-sten/{id}` in the parliament API) — step 4 of the chain
The stenogram text is public JSON (`Pl_Sten_body`), cached in `data/raw/sten/`. It records what was put to the vote and the result. Not the promulgated text, but a primary parliament record.

| Case | Stenogram | What was voted | Result |
|---|---|---|---|
| 52-602-01-13, new § 102 (Social Security Code, art. 123а para. 2 item 5: "16 или 24" → "16 или 28") | 11149, 9 Jul 2026 | "създаването на нов § 102 по предложение на Комисията" voted together with other committee texts | **Adopted** — 173 present: 165 for, 8 against, 0 abstained |
| 52-602-01-22, new § 54 (Climate Change Limitation Act) | 11194, 6 Nov 2026 | "предложението за създаване на нов § 54 в редакция на Комисията" | **Adopted** — 165 present: 134 for, 11 against, 20 abstained |
| 52-654-01-44, committee § 3–4 (Social Security Code, pensions) | 11133, 3 Jun 2026 | A technical edit by К. Проданов removed item 1 (art. 100 para. 3, non-indexation) and item 2(b) (§ 22ш) from the committee's § 3, leaving only item 2(a): repeal of § 7ж para. 18 of the transitional provisions. Edit: 194 present, 121/27/46, adopted; then § 3 as edited: 188 present, 122/37/29, adopted; § 4: 192 present, 124/32/36, adopted | **Adopted, but much narrower than the proposal.** The non-indexation rule and § 22ш were NOT adopted. An opposition MP protested the procedure (stenogram). |
| 52-602-01-6, new § 35 | none | no stenogram id for the second reading in the bill record | not checked |
| 52-602-01-29, new § 37 (Health Insurance Act, foreigners with long-term residence) | 11198, 18 Nov 2026 | "създаване на нов § 37 по предложение на Комисията" | **Adopted** — 173 present: 140 for, 10 against, 23 abstained |
| 52-602-01-29, new § 38 (Ombudsman Act) | 11198, 18 Nov 2026 | "създаване на нов § 38 по предложение на Комисията" | **Adopted** — 169 present: 131 for, 18 against, 20 abstained |
| 52-602-01-59 (Corporate Income Tax Act) | 11202, 26 Nov 2026 | stenogram body is only 370 characters (not published in full yet) | not checked |

Consequence: the "pensions would stop being indexed" description is **wrong for the adopted text**. Do not use it. The promulgated text of State Gazette 52/2026 is still unread.

## K. Budget § 44–45 vote in the plenary (stenogram 11156, 24 Jul 2026, pasted by the team)
- "преминаваме към предложение за създаване на нов § 44 и § 45 по предложение на Комисията … Гласували 204 народни представители: за 112, против 52, въздържали се 30. Предложението е прието."
- Just before it, the proposal of В. Сабрутев and group for new paragraphs on the Public Enterprises Act (not supported by the committee) was voted twice and **not adopted**: 201 present, 64 for / 5 against / 132 abstained; on re-vote 199 present, 71 / 1 / 127.
- This closes the chain for the budget case: proposal 118 → committee § 44–45 → plenary vote 24 Jul → State Gazette 69/2026.

## L. Plenary stenogram 11149 (9 Jul 2026) — bill 52-602-01-13, new § 102

Source: https://www.parliament.bg/api/v1/pl-sten/11149 (read in full, 28 Nov 2026).

- Item: second vote on the bill amending the Credit Institutions Act (No. 52-602-01-13, Council of Ministers, 9 Jun 2026; first vote 19 Jun 2026). Rapporteur: Konstantin Prodanov, chair of the Budget and Finance Committee.
- Committee text read in the hall: "Комисията предлага да се създаде нов § 102" after a proposal by MP Konstantin Prodanov "направено по реда на чл. 79, ал. 8, т. 2 от ПОДНС" (no registered number). New § 102: in the Social Security Code, art. 123а para. 2 item 5, "16 или 24" → "16 или 28". The former § 102 becomes § 103 (transitional provisions).
- Vote: "Гласували 173 народни представители: за 165, против 8, въздържали се няма. Предложенията са приети и с това беше приет на второ гласуване Законопроектът…"
- Caveat: this was ONE block vote over §§ 1–103 as proposed by the committee (the chair listed the paragraphs in a single motion), so 165/8/0 is the vote on the whole block, not on § 102 alone. Show it that way.
- Observation (neutral, from the text): in this bill the committee supported art. 79(8)(2) proposals by the same MP on many paragraphs (not counted yet); the bill's own title concerns credit institutions, while § 102 amends the Social Security Code.
- Not checked: promulgated text (State Gazette 67/2026).

## M. Plenary stenogram 11148 (8 Jul 2026) — bill 52-602-01-6, new § 35
Source: `https://www.parliament.bg/api/v1/pl-sten/11148` (read 28 Nov 2026). Bill: amendment of the Ministry of Interior Act (Council of Ministers, no. 52-602-01-6).
- Committee report read to the plenary: "Предложение на народния представител Петър Тодоров, направено по реда на чл. 79, ал. 8. т. 2 от ПОДНС. Комисията подкрепя предложението. Комисията предлага да се създаде § 35: „§ 35. В Закона за защита на лица, застрашени във връзка с наказателно производство в чл. 14д, ал. 1 думите „чл. 71" се заменят с „чл. 71, ал. 1, 2, 3 и 8"."
- Vote (block vote, covers the title, §§ 1–34 and "създаването на § 35 по предложение на Комисията"): "Гласували 165 народни представители: за 155, против 1, въздържали се 9. Предложението е прието."
- Show as a block vote, not a vote on § 35 alone. The report is signed by the committee chair, who is also the proposer of § 35 — state both facts as they are, without comment.
- Promulgated text (ДВ бр. 66/2026): not yet read.

## N. Bill 52-602-01-59, new § 21 (Corporate Income Tax Act) — still open
Stenogram `pl-sten/11202` (26 Nov 2026) holds only the text of Rules art. 67(3): stenograms are published within 7 days (by 3 Dec 2026). Only the roll-call files (`/pub/StenD/…gv261126`, `…iv261126`) are online and they list votes, not the paragraphs. Do not claim adoption until the stenogram text is out.

## O. Rules of Procedure of the National Assembly, art. 79 (read 28 Nov 2026 at https://www.parliament.bg/bg/podns)
Edition on the site: "Обн. ДВ. бр.50 от 2 юни 2026 г. изм. и доп. ДВ. бр.57 от 23 юни 2026 г." **CLAUDE.md names "ДВ 60/2024" — that is not the edition on the site; do not cite it.** The pensions case (proposal of 1 Jun 2026, vote 3 Jun) may fall under the previous Rules; the cases from 30 Jun onward fall under the 2026 edition. Check the transition provisions before comparing.
Verbatim:
- Чл. 79, ал. 1: "Народните представители могат да правят писмени предложения за изменения и допълнения в приетия на първо гласуване законопроект … в 7-дневен срок от приемането на законопроекта …"
- Чл. 79, ал. 3: "Предложения, които излизат извън предметния обхват на приетия на първо гласуване законопроект, както и предложения, които се отнасят до законодателни актове, различни от тези, чието изменение или допълнение е предложено с приетия на първо гласуване законопроект, с изключение на такива, които се отнасят до редакционни или правно-технически поправки, не се разглеждат и гласуват по същество. Комисията се произнася за недопустимост с решение."
- Чл. 79, ал. 7: "По предложенията, внесени от народни представители, председателят на водещата комисия изисква становище от Министерския съвет или от съответния ресорен министър."
- Чл. 79, ал. 8, т. 2: докладът съдържа "предложенията на комисията по обсъждания законопроект, включително когато тя приеме такива по повод предложение на някои от нейните членове, направено по време на заседанията; предложенията на народните представители, с изключение на тези, които се отнасят до редакционни или правно-технически поправки, се аргументират."
- Чл. 80, ал. 2: "… Допустими са и редакционни или правно-технически поправки. Предложенията, които противоречат на принципите и обхвата на приетия на първо гласуване законопроект, не се обсъждат и гласуват по решение на Народното събрание."
What this means for wording: ал. 3 sets the rule (proposals touching other laws are not considered on the merits, except editorial / legal-technical ones); ал. 8 т. 2 is the route by which a committee's own proposal, made after a member's suggestion at the sitting, reaches the report — it is **not itself an exception**. The product may say "по реда на чл. 79, ал. 8, т. 2" because the report says so, and may show ал. 3 as the rule; it must not say the addition was forbidden, only "сигнал за проверка".

## P. The 17 "unclear" parser hits of the 52nd Assembly (hand check, 28 Nov 2026)
Filter: `data/out/report_proposals.json`, `stance = unclear` and `new_laws` not empty, bill starts with `52-` (31 hits in total, 17 in the 52nd). Result: **no new case**; two hits repeat cases already in `cases.json`.
| Hits | Bill (report) | What the report shows | Verdict |
|---|---|---|---|
| 3 | 52-602-01-34 (Civil Procedure Code; report 23631) | Velichkov / Petrov proposals reword § 7 (Advocacy Act), § 8 (Judiciary Act); the bill text itself already has § 7, § 8, § 9 (Advocacy Act, Judiciary Act, Private International Law Code) | noise — rewording of passengers already in the bill (the detector missed them, see below) |
| 1 | 52-602-01-18 (Social Security budget; report 23148) | Sabrutev proposal (52-654-04-46) to amend the Labour Code; "Комисията на основание чл. 79, ал. 3 от ПОДНС прие решение да не допусне за разглеждане и гласуване предложението." | noise — **not admitted**; a clean example of art. 79(3) working |
| 2 | 52-602-01-29 (Foreigners Act; report 23914) | Božanov (Health Insurance Act) and Todorov (Ombudsman Act) | already in cases.json (final report 24451) |
| 1 | 52-654-01-129 (Trade Register Act; report 23685) | the "new" law is the Trade Register Act itself (main law) | noise |
| 1 | 52-602-01-10 (Tax and Social Insurance Procedure Code; report 23423) | Prodanov rewords the bill's own § 25 (a passenger already in the bill) | noise |
| 1 | 52-602-01-63 (Personal Income Tax Act; draft 24554, final 24661) | Panev proposal: new item in art. 95(7) of the Higher Education Act. Final report: "Комисията не подкрепя предложението." | noise — **rejected** (a draft report has no stance, so the parser said "unclear") |
| 3 | 52-602-01-59 (Local Taxes and Fees Act; draft 24555, final 24666) | § 12/§ 13 reword the bill's own paragraphs; new § 21 of the Corporate Income Tax Act: "Комисията подкрепя предложението. Комисията предлага да се създаде § 21" | the КПО § 21 is the open case in section N (adoption not yet checked); the rest is noise |
| 1 | 52-602-01-61 (Accounting Act; draft 24735) | Prodanov rewords the bill's own § 31 (main law) | noise |
| 1 | 52-654-01-44 (interim budget law) | Social Security Code | already in cases.json |
| 1 | 52-602-01-65 (Corporate Income Tax Act; final 24665) | Dimitrov: Personal Income Tax Act § 52 — "Комисията не подкрепя"; Prodanov/Belchev reword § 52 → § 53, supported | noise — the bill's own § 52 already amends that act |
| 2 | 52-602-01-60 (VAT Act; final 24711) | Ganev: new § 99а (Tax and Social Insurance Procedure Code, art. 71и, 71к; Independent Financial Audit Act, art. 277а): "Комисията не подкрепя предложението." | noise — **rejected** |
Lessons: (a) a draft report ("проект второ гласуване") has no committee stance; always use the final report (`stan_list2_1`) — bills 59, 60, 63, 65 each have one; (b) `bills.json` shows `passengers = []` for bills 34, 59, 60, 61, 63, 65 although their texts contain "В Закона за …" paragraphs — the detector misses some forms and the "added between readings" class cannot be trusted for these bills until it is fixed or the hits are checked by hand; (c) a "new law" in a hit is often the bill's own main law or a rewording of an existing passenger.

### P.1 Detector fix (28 Nov 2026, `pipeline/detect.py`) — corrects lesson (b) above
Re-checking the six bills, only three had a real detector gap; the other three were right:
- **34 (Civil Procedure Code) and 63:** the heading was "Заключителни разпоредби" / "Заключителна разпоредба", but the detector knew only "Преходни и заключителни разпоредби", so nothing counted as a transitional/final paragraph. Fixed (regex now covers all three). Bill 34 now lists the Advocacy Act, the Judiciary Act and the Private International Law Code. Bill 63 still has none: its only other paragraph is the entry-into-force rule.
- **65 (Corporate Income Tax Act):** the extracted text lost the "§ N." numbers, so lines read "В Закона за … (обн., ДВ …". Added a fallback: after the heading, a bare "В <law> (обн.|ДВ …" line counts, but **only** when the text has no numbered "§ N. В <law>" paragraph after the heading (otherwise explanatory text such as the 2027 budget's motives creates false hits; the first attempt did and was rejected). Bill 65 now lists the Tax and Social Insurance Procedure Code and the Personal Income Tax Act; the paragraph shows "номерът не е в извлечения текст".
- **59, 60, 61:** correct as they were. Their "В Закона за изменение и допълнение на …" paragraphs amend earlier **amending acts**, which the detector excludes by design. My earlier sentence that these bills "contain passengers" was wrong for 59, 60, 61 and 63.
- **Law names:** the name used to be cut at the first comma ("Закон за защита на лицата", "Закон за признаване", "Закон за оръжията" …). It is now cut at "(", " се ", ":", " поради " or " и в ЗИД". Ten bills now carry the full official name.
Result: 188 → 215 passenger records in `data/out/bills.json`. Golden checks: the 2026 budget still lists the Gambling Act (§ 34). Not re-run: the xUnit golden set (the .NET project is not built yet).

## Q. Automatic chain `pipeline/auto.py` (28 Nov 2026) — no human step
Final committee report → proposals that add another law (the law is not in the bill's own text) → plenary stenogram of the second reading (id from the bill record; if the record has none, the sitting is found by the date) → the vote line next to "създаване на нов § N по предложение на Комисията". Output `data/out/auto_cases.json`: every row carries the report URL, the stenogram URL, the quoted vote line and the counts; `automatic: true`.
Test against the cases checked by hand: it finds on its own 52-602-01-6 (§ 35, block vote 155/1/9), -13 (§ 102), -19 (§ 44, 112/52/30), -22 (§ 54), -29 (§ 37 and § 38). It does **not** call the pensions case 52-654-01-44 adopted (the vote there was on a technical edit that removed most of the text) and the 59/§ 21 case is "stenogram not published". That is the intended behaviour: when the machine cannot find the exact vote, the status stays "committee supported, plenary vote not found".
Known limits: committee paragraph number is read from "Комисията предлага да се създаде § N" (2 rows have none); it checks the vote on the committee's text, not that the **promulgated** text is identical (ДВ is blocked for bots) — so the label is "приет в пленарна зала", never "в сила".

## R. Baseline: the 51st Assembly compared with the 52nd (28 Nov 2026)
Question: is "a law added to another bill between the readings" rare or common? Same method for both Assemblies, computed from cached parliament API data (`data/raw/bill`, `data/raw/stan`, `data/out/report_proposals.json`):
- Unit: a bill with a **final** second-reading committee report (`stan_list2_1`; draft reports excluded).
- A hit: a proposal in that report with the committee stance "supports", worded as creating a new § ("Създава се / Да се създаде … §"), whose § amends a law that is **not** the bill's main law (taken from the bill title) and is not an earlier amending act.

| | Bills with a final report | Bills with ≥1 hit | Share | Laws added (mentions) |
|---|---|---|---|---|
| 51st Assembly | 93 | 17 | 18% | 44 |
| 52nd Assembly (to 28 Nov 2026) | 49 | 5 | 10% | 5 |

What this does and does not say:
- It says the practice is **not new**: it appears in a tenth to a fifth of the bills that reach second reading, in both Assemblies.
- It does **not** say it is wrong or that it grew or shrank. The 52nd Assembly is still in session (49 bills have reached a final report; the 51st had its full term), and the wording rule undercounts proposals that are worded differently ("Параграф … се изменя така").
- For the 51st Assembly the bill texts are not downloaded, so the bill's own passengers cannot be excluded; only the main-law exclusion is applied. The 17 bills and 44 laws are **candidates**, not confirmed cases; adoption in the plenary was not checked for the 51st.
- The 52nd count here (5) is lower than the 8 candidates of `auto_cases.json` because that one also uses the bill text (the rule is stricter on one side, looser on the other). Do not mix the two numbers on screen.
- Safe sentence for the demo: "В 51-вото НС при около 1 от 5 законопроекта, стигнали до второ четене, комисията подкрепя предложение, което създава параграф в друг закон (кандидати, не са проверени един по един)." Do not say "всеки пети закон" without the word "кандидати".

## S. Precision check of the passenger detector (28 Nov 2026) — 30 random records

**Added 29 Nov 2026, as reported by the team:** the 30 records were checked both by AI and by hand. Who checked them by hand, when, and whether it was the same 30 with the same result is not recorded here yet. The method below describes the AI reading only. The check is about the submitted bill text, not the between-readings comparison.
Method: random sample (seed 28, `data/raw/open/sample30.json`) of 30 of the 215 passenger records in `data/out/bills.json` (52nd Assembly, `602` bills only: 99 of 288, so the sample says nothing about the other bill types). For each one the quoted paragraph and the lines after it in the bill text (`data/text/{sign}.txt`) were read: is it "§ N. В <law>", a law different from the bill's main law, after the transitional/final heading, followed by real amending items? Done by one reader (Claude), not by two independent people, so it is a first estimate.
**Result: 30 of 30 are correct amendments of another law** (two of them, 52-602-01-47 § 12 and 52-602-01-10 § 32, are the last paragraph before the closing line and amend the named law correctly). No false positive found in the sample; this does not prove 100% (95% upper bound on the error rate for 0 of 30 is about 10%).
**But relevance is a separate question, and it is the bigger finding:**
- 14 of the 30 sampled records come from one bill, 52-602-01-3 (a new anti-corruption law, 76 laws listed). Its paragraphs are mostly reference swaps ("думите „Закона за Сметната палата“ се заменят със „Закона за противодействие на корупцията …“"). That is a normal consequential amendment, not something added on the side.
- Other samples are of the same kind: 52-602-01-73 and -72 (agri-food chain act references), 52-602-01-75 (medical devices wording), 52-602-01-74 (Forestry Act bill, wording).
- The ranking "bills that amend the most other laws" therefore ranks consequential-amendment bills first. It must not be read as a list of suspicious bills.
- The budget case (52-602-01-19) is different in kind: its paragraphs add new rules (e.g. § 34 Gambling Act), not reference swaps — but the detector does not tell the two apart.
Consequence for the product: (1) rename the ranking to "законопроекти, които изменят други закони" with the sentence "най-често това са съпътстващи промени (смяна на препратки)"; (2) a deterministic split "само смяна на препратка / име" vs "нови или променени правила" is the missing piece (a text rule on the paragraph, not an LLM guess) — without it the ranking is misleading; (3) the strong examples are the cases in section Q and the budget § 34.

## T. Is a "who changed this law?" format worth building? (28 Nov 2026, from the 215 passenger records)
Method: for each record the paragraph body in the bill text was read by rule. "Reference swap" = every item is `думите „…“ се заменят със „…“` with a law name inside and nothing else (no create / repeal / rewrite); everything else = "substantive". The rule is crude (checked on 8 hand-read paragraphs, see below), so numbers are indicative.
- 215 records → **63 reference swaps, 152 substantive**. Of the 76 records of bill 52-602-01-3, 60 are swaps and 16 substantive.
- 146 different laws are touched; **110 have at least one substantive change; 29 have substantive changes through two or more different bills** (e.g. Judiciary Act 4 bills, Criminal Procedure Code 4, Social Security Code 4, Financial Supervision Commission Act 4, Health Act 4).
- Hand read of 8 "substantive" paragraphs: all are real new or rewritten rules. But most are **thematically adjacent**: the Social Security budget amends the Health Act (medical commissions of NOI); the Health Insurance Fund budget amends the Health Act (art. 82); a Criminal Procedure Code bill amends the Judiciary Act; a Food Act bill amends the Health Act (art. 37). This is ordinary practice, not a rider on an unrelated subject.
- What is unrelated by topic and was verified: the budget's Gambling Act § 34 (section FACTS) and the six committee additions of section Q (e.g. Ombudsman Act and Health Insurance Act inside a Foreigners Act bill; Social Security Code inside a Credit Institutions Act bill).
Conclusion: the law-centric view ("which bills changed this law") has real content — 110 laws, 29 with several routes — and answers the findability problem. It does **not** by itself show wrongdoing or even unusual practice; topical relatedness cannot be decided by a deterministic rule. The product is a tracker, with the unrelated cases highlighted only where the data shows them (section Q and the budget).

## U. Rules of Procedure: what a citizen / organisation can do (read 28 Nov 2026 at https://www.parliament.bg/bg/podns, ДВ 50/2026, изм. ДВ 57/2026)
The page is JS-rendered: plain HTTP fetch returns an empty shell; read it in a browser.
- Чл. 30, ал. 1: "Заседанията на постоянните комисии са открити. Заседанията се излъчват в реално време в интернет…"; ал. 2: комисиите могат да решат отделни заседания да бъдат закрити.
- Чл. 31, ал. 1: граждани могат да присъстват на заседанията на комисиите "при спазване режима на достъп в Народното събрание"; ал. 2: представители на граждански, синдикални, съсловни и браншови организации "може да представят писмени становища и по тяхна инициатива имат право да присъстват … и да вземат участие в разисквания по разглежданите проекти на актове … отнасящи се до предмета им на дейност"; "Становищата се публикуват на секцията на съответната комисия"; ал. 3: организациите, представили писмени становища, "се поканват да присъстват на заседанията на комисията".
- Чл. 73, ал. 8: "Граждани и юридически лица могат да представят писмени становища по законопроектите." ал. 9: публикуват се на секцията на водещата комисия. Read again 29 Nov 2026 (parliament.bg/bg/podns): ал. 8 itself names no stage; чл. 73 mixes stages (ал. 1 also covers second vote, ал. 11–12 are first reading only). So opinions may be sent at any stage, but no article obliges the committee to answer or act on them. Чл. 31, ал. 2–3 apply to any committee sitting on a draft act (no stage limit): organisations may send opinions and take part in the discussion, and those who sent opinions are invited to the sitting. Say "може да изпратите становище до комисията"; do not promise a reaction.
- Чл. 35 (протоколи): протоколите от обсъждането на законопроекти се публикуват не по-късно от 24 часа преди разглеждането на доклада в пленарната зала, освен ако комисията реши друго.
- Чл. 79, ал. 1-2: proposals between readings are made by MPs only, within 7 days of the first-reading adoption (the plenary may extend by up to 3 weeks or shorten to not less than 3 days); they are entered in the public register on the bill's information file.
Not found: any rule giving a deadline for citizens' opinions at the second-reading stage, or a rule requiring the second-reading report to be public a fixed number of days before the vote (only the 24-hour rule for committee protocols above). Do not claim either.

## V. Between-readings diff: three examples checked verbatim against the committee reports (28 Nov 2026)
Source reports (API text, read directly): budget 52-602-01-19 = https://www.parliament.bg/api/v1/com-stan/bg/23158 ; Credit Institutions 52-602-01-13 = .../com-stan/bg/22815 ; Foreigners 52-602-01-29 = .../com-stan/bg/24451 (dated 2026-11-17).
1. **Budget, +51,1 хил. евро (units "хил. евро" per the table header).** Proposal № 52-654-04-63 (Константин Проданов, Ангел Янчев, Ангел Георгиев, Елисавета Белобрадова, Красимир Вълчев, Ивайло Шотев, Фатима Йълдъс): in чл. 16, ал. 1, row 1.2 "10 346,7" increases by 51,1, row 1.2.2 "153,3" increases by 51,1, new row "1.2.2.4. Научен институт „Западни покрайнини“ 51,1"; report: "Комисията подкрепя предложението." Result in the committee table: чл. 16 row 1.2 = 10 397,8; чл. 1 row 1.2 "1 127 159,0" → "1 127 210,1" and row 1.2.2 "112 699,0" → "112 750,1". Report line: "във връзка с подкрепено предложение със сигнатура № 52-654-04-63 по чл. 16 предлага следната редакция на чл. 1". Parser flaw: word-level diff split numbers at thousand separators ("10 346,7" shown as "346,7"); the number layer must merge them.
2. **Credit Institutions, new § 102.** "Предложение на н.п. Константин Проданов, направено по реда на чл. 79, ал. 8, т. 2 от ПОДНС: Да се създаде нов § 102" → "Комисията подкрепя предложението." → "Комисията предлага да се създаде нов § 102". Text: in the Social Security Code, чл. 123а, ал. 2, т. 5 words "16 или 24" are replaced by "16 или 28".
3. **Foreigners, rounding of fines (§ 24 as example).** Bill: "от 51,13 евро до 511,29 евро" (ал. 1), "от 255,65 евро до 2556,46 евро" (ал. 2), "от 511,29 евро до 5112,92 евро" (ал. 3). Proposal of Красимир Иванов (чл. 79, ал. 8, т. 2): "от 51 евро до 511 евро", "от 256 евро до 2556 евро", "от 511 евро до 5113 евро". Differences are under 1 euro per figure (rounding). Earlier claim "changes fines by up to a few euros" was wrong; do not use it.
Not checked: the shift of deadlines in чл. 3, 86, 96 of the budget (typo "септмеври" seen in parser output only).
4. **Foreigners (report 24451, dated 2026-11-17), new § 37 and § 38 — checked verbatim.**
   - § 37, Health Insurance Act: proposal of Божидар Божанов (new § 39, adds чл. 33, ал. 1, т. 4д: foreign citizens with a long-term residence permit under чл. 24б of the Foreigners Act) and of Димитър Балев (чл. 34, ал. 2, т. 2д, insured "от датата на получаване на разрешение…", made по реда на чл. 79, ал. 8, т. 2). "Комисията подкрепя предложението." → "Комисията предлага да се създаде § 37" with both items.
   - § 38, Ombudsman Act: proposal of Петър Тодоров и гр.н.п. (new § 39; no register number in the report line), then Тодоров's own amendment (по реда на чл. 79, ал. 8, т. 2: "насърчава" → "насърчава защитата на"); both "Комисията подкрепя предложението." → "Комисията предлага да се създаде § 38". Text: new чл. 19, ал. 3 (Ombudsman acts as national monitoring mechanism for fundamental rights in screening and border asylum procedures, per чл. 10 of Regulation (ЕС) 2024/1356), new Chapter 4б чл. 28е–28и (periodic and unannounced on-site checks, access to documents and medical files, reports to the National Assembly, Council of Ministers and the European Commission).
   - Context for wording: both additions are thematically linked to the bill (the screening regulation; the long-term residence permit). They are not unrelated riders. The "сигнал за проверка" is that they are separate laws added by proposal between readings (чл. 79, ал. 3 rule), not that they are off-topic.

## W. The two "2 days" cases: report date vs plenary date (checked 28 Nov 2026 in cached API records)

| Case | Report (API `A_Cm_Stan_date`) | Plenary sitting (`Pl_Sten_date`) | Days | Caveat |
|---|---|---|---|---|
| Budget 52-602-01-19, new § 44 (Public Enterprises Act) | 22 Jul 2026, report id 23158 (text opens "Проект!") | 24 Jul 2026, stenogram 11156; § 44–45 vote 112/52/30 (EVIDENCE K) | 2 | No earlier draft report found in the cache; not proven that none exists. Report text says first vote 14 Jul, FACTS.md says 15 Jul: resolve before quoting. § 44 itself is still "under review" (FACTS.md) |
| Local Taxes and Fees 52-602-01-59, new § 21 (Corporate Income Tax Act) | **Draft 19 Nov 2026 (id 24555)**, final 24 Nov (id 24666) | 26 Nov 2026, stenogram 11202 (370 characters, vote not readable until 3 Dec) | 2 from the final report, **7 from the draft** | The vote on § 21 is not confirmed. "2 days" is true only from the final report |

What this does NOT show: when any draft became visible to the public (API dates only), or that the window is typical (the 8 cases are the passengers found, not a random sample).
**Wording for the stage:** do not say "2 days" without "from the final report". Safe: "от 7 до 47 дни от първия проект на доклад" is NOT yet verified for all 8; until it is, say "между 2 и 47 дни, в зависимост от случая" with the footnote.

### W.2 All cases: draft report, final report, plenary sitting (cached API, 28 Nov 2026)
"8 cases" in `auto_cases.json` = 8 added paragraphs in **7 bills** (Foreigners Act has § 37 and § 38 in one report). Days counted by calendar date.

| Bill, paragraph | Earliest draft that contains the added law | Final report | Plenary sitting | Days draft→sitting | Days final→sitting |
|---|---|---|---|---|---|
| 52-654-01-44, § 3 | none: draft 2 Jun lacks it | 2 Jun | 3 Jun | — | 1 (vote line not found) |
| 52-602-01-6, § 35 | none: draft 23 Jun lacks it | 26 Jun | 8 Jul | — | 12 |
| 52-602-01-22, § 54 | 2 Oct (MP proposal, decision still open) | 21 Oct | 6 Nov | 35 | 16 |
| 52-602-01-19, § 44 | none found in cache | 22 Jul | 24 Jul | — | 2 |
| 52-602-01-29, § 37–38 | 2 Oct (MP proposals, decision still open) | 17 Nov | 18 Nov | 47 | 1 |
| 52-602-01-13, § 102 | none found in cache | 30 Jun | 9 Jul | — | 9 |
| 52-602-01-59, § 21 | 19 Nov (MP proposal, decision still open) | 24 Nov | 26 Nov | 7 | 2 (vote unconfirmed) |

Final report → sitting: 1, 1, 2, 2, 9, 12, 16 days (median 2). A draft carries MP proposals with placeholders instead of committee decisions, so "draft → sitting" is an upper bound on the time to react. Dates are API report/stenogram dates, not proof of when a document was visible. Not a random sample.

## X. Pitch claims checked against the primary documents (29 Nov 2026)
Cached documents under `data/` (`data/text/DV-69-2026.txt`, `data/raw/bill/*.json`, `data/text/report2_52-602-01-13.txt`, `data/raw/sten/11149.json`).

| Claim in the pitch | Result | Evidence |
|---|---|---|
| Budget bill 52-602-01-19 submitted 1 Jul 2026 | ✅ | bill record `L_Act_date 2026-07-01` |
| New art. 30а(1) of the Gambling Act: annual fee **6 000 евро** + **10 на сто** of the commission "обвързано с резултати" | ✅ | submitted bill and promulgated text, § 34 item 17 |
| In force 1 Aug 2026 | ✅ | State Gazette 69, § 48 item 2: "§ 34, т. 1 – 7 и т. 9 – 33 … от 1 август 2026 г."; § 34 item 8 only from 1 Jan 2027 (item 5) |
| State Gazette No. 69 of 31 Jul 2026 | ✅ | header of the cached issue: "брой: 69, от дата 31.7.2026" |
| Bill 52-602-01-66 submitted 11 Nov 2026; § 77: affiliate licences terminated from 1 Jan 2027 | ✅ | bill record `L_Act_date 2026-11-11`; text of § 77. First reading adopted 18 Nov 2026, so "if adopted" is correct for the second reading. Whether § 77 is in the consolidated bill 52-653-01-51 is **not checked** |
| § 102 (52-602-01-13): proposal of MP К. Проданов under art. 79(8)(2), "Комисията подкрепя предложението", "да се създаде нов § 102" | ✅ | committee report 22815, 30 Jun 2026. The bill's own § 102 (transitional) becomes § 103: say "комисията предлага да се създаде нов § 102", not "във внесения текст го няма" |
| Vote 173 present, 165 for, 8 against, 0 abstained | ✅ | stenogram 11149, 9 Jul 2026; **block vote** over a long list of paragraphs |
| 9 days from report to plenary | ✅ | report 30 Jun, sitting 9 Jul |
| 1–16 days, median 2, 7 bills | ✅ with limits | section W.2; days are between report date and plenary sitting date (API dates), two of the seven votes unconfirmed, not a random sample |
| 68 of 69 bills of the 52nd Assembly that amend another law have a title naming none of the amended laws | ✅ (our count, reproducible) | `python3 pipeline/build_site.py` logic over `data/out/bills.json` (field `passengers`, made by `pipeline/detect.py`): 244 bills of the 52nd Assembly with text, 69 with at least one paragraph amending another law, 68 whose title mentions none of the amended laws (`titleSilent`). The one exception is 52-602-01-41 "Законопроект за потребителския кредит": its title is the name of the new law itself (the list also holds § 3 of that name), while the other laws it amends (Real-estate Credit Act, Credit Institutions Act) are not in the title. An earlier count with a module that excluded the bill's own law gave 69 of 69; the reproducible figure is 68 of 69. Hand check of three: 52-602-01-74 (Forests Act title; amends Fisheries, Hunting, Protected Areas Acts…), 52-602-01-8 (Criminal Procedure Code title; amends Military Police, State Agency for National Security, Ministry of Interior Acts…), 52-602-01-5 (title "… колективните инвестиционни схеми и на други п…"; amends BNB, Credit Institutions Acts…). Not in the web app. The detector precision (30 of 30, section S) is a sample, not a full check |
| "23 paragraphs amend other laws" in the promulgated budget | ✅ by the project detector | FACTS #2 / section D: 22 in the submitted bill, 23 promulgated (incl. § 16, which amends an amending act, and § 44, added later and still under review). A coarser independent regex gave 19 and 20: the number depends on the definition, so say "over twenty" |
| Rules of Procedure art. 31(2), 73(8) | ✅ recorded | section U (read in a browser on 28 and 29 Nov); not in the cache, not rechecked here |

### X.1 Additional checks (29 Nov 2026)
- **Rules of Procedure, read live in a browser at https://www.parliament.bg/bg/podns:** header "Обн. ДВ. бр.50 от 2 юни 2026 г. изм. и доп. ДВ. бр.57 от 23 юни 2026 г."; art. 31(2) ("Представители на граждански организации, синдикални, съсловни и браншови организации може да представят писмени становища …") and art. 73(8) ("Граждани и юридически лица могат да представят писмени становища по законопроектите."), art. 73(9): the opinions are published on the lead committee's page. Confirms section U.
- **Credit Institutions bill 52-602-01-13:** promulgated in State Gazette No. 67/2026 (bill record `L_Act_dv_iss 67`, `L_Act_dv_year 2026`); submitted 9 Jun 2026, first reading 19 Jun, second reading 9 Jul. Whether the text of § 102 matches the promulgated text is not checked.
- **Bill 52-602-01-66** (repeal of the affiliate licences): submitted by the Council of Ministers (text: "Решение № 855 на Министерския съвет", art. 87(1) of the Constitution); no State Gazette entry (`L_Act_dv_iss` empty), i.e. not promulgated. First reading adopted 18 Nov 2026.
- **Proposal 52-654-04-3** (the scan used as an illustration in an earlier draft of the deck): dated 22 May 2026, belongs to bill 52-654-01-38 (Competition Protection Act amendment); unrelated to the budget story.
