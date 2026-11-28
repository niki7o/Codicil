# Verified facts (28 Nov 2026)

Updated 28 Nov 2026. Status: ✅ verified in the primary document · 🟡 secondary source only · ❌ not verified, do not use.

## The gambling case (demo)
| # | Fact | Status | Source |
|---|---|---|---|
| 1 | The 2026 State Budget bill (No. 52-602-01-19) was submitted by the Council of Ministers on 1 Jul 2026; first vote 15 Jul 2026; second vote 23–24 Jul 2026 | ✅ | parliament.bg API `bill` (activity); text of the submitted bill |
| 2 | The submitted bill amends at least 20 other laws in its transitional/final provisions (incl. Labour Code, Judiciary Act, Radio and Television Act, Personal Data Protection Act, Tax and Social Insurance Procedure Code, Commerce Act, Gambling Act) | ✅ | Text of 52-602-01-19.docx, counted by "§ N. В Закона … (обн." |
| 3 | § 34 amends the Gambling Act: new item 3 in Art. 1 — "promotion of gambling games by affiliate operators" | ✅ | Bill text; promulgated text, State Gazette No. 69/31 Jul 2026 (dv.parliament.bg idMat=245041) |
| 4 | Fee: €6,000 per year + 10% of the results-based commission (new Art. 30a) | ✅ | Bill text, § 34, item 17 |
| 5 | Promulgated in State Gazette No. 69 of 31 Jul 2026; affiliate provisions in force from 1 Aug 2026 | ✅/🟡 | parliament.bg `L_Act_dv_iss`=69; entry into force — kik-info.com, Innovires |
| 6 | Anyone with an existing promotion contract on 1 Aug 2026 had to apply for a licence by 15 Aug 2026 | ✅ | Promulgated text (lexalert, State Gazette 69; dv.parliament.bg) |
| 7 | 11 Nov 2026: the Council of Ministers submits Gambling Act amendment bill No. 52-602-01-66: § 1 "Точка 3 се отменя" (item 3 is repealed); § 77 "Издадените лицензи … на афилиейт оператори се прекратяват в сила от 1 януари 2027 г." (issued affiliate licences are terminated as of 1 Jan 2027) | ✅ | Text of 52-602-01-66.rtf |
| 8 | The three gambling bills passed first vote on 18 Nov 2026 and were merged into consolidated bill No. 52-653-01-51; 6 proposals between readings (20–26 Nov 2026) | ✅ | API `bill` + `proposal_12_list` |
| 9 | Between the budget readings, V. Sabrutev proposed (52-654-04-122) a new paragraph in the budget's transitional provisions with a full ban on gambling advertising | ✅ submitted / ❌ adoption | OCR of 52-654-04-122 |
| 10 | Between readings, K. Prodanov et al. (52-654-04-116) proposed changes to § 34 (banks/e-money institutions, NRA data sharing, affiliates) | ✅ submitted | OCR of 52-654-04-116 |
| 11 | Ministry of Finance expects ~€100m additional revenue in 2026 | 🟡 | SBC News, 25 Aug 2026 — do not state as fact on stage |

Note: § 34 is in the **original government bill**, i.e. it was not added between readings. Say "hidden in the budget", not "slipped in between readings".

## Other verified cases
| Case | Status |
|---|---|
| 52-654-04-155 (P. Todorov, D. Georgieva, E. Denkov) on the Foreigners Act amendment — new § 39 amends the Ombudsman Act | ✅ submitted |
| 52-654-04-182 (K. Prodanov, S. Kodzhabasheva, G. Grigorov) on the Public Offering of Securities Act amendment — new §§ amending the Government Debt Act; withdrawn by 52-654-00-124 on 2 Nov 2026 | ✅ |

## Measured detector quality (OCR with the Russian model)
- 193 proposals analysed; 12 flagged; of 4 manually checked, 1 was real; 1 known case missed. **Precision is not established** — re-measure with the `bul` model and a manual sample.

## Rule on proposals between readings
Rules of Procedure of the National Assembly, edition on parliament.bg on 28 Nov 2026: **State Gazette No. 50 of 2 Jun 2026, amended No. 57 of 23 Jun 2026** (not "No. 60/2024"). Read verbatim at https://www.parliament.bg/bg/podns — see `docs/EVIDENCE.md` section O.
- Art. 79(3): proposals outside the scope of the bill adopted at first reading, and proposals that concern other legislative acts than those the bill amends, are not considered or voted on the merits, except editorial or legal-technical corrections; the committee rules on inadmissibility by a decision.
- Art. 79(8)(2): the committee report contains the committee's own proposals, including those it accepts on a proposal of one of its members made during the sittings. This is the route, not an exception from (3).
- Art. 80(2): at second reading, editorial and legal-technical corrections are admissible; proposals contrary to the principles and scope of the bill are not discussed and voted by decision of the National Assembly.
- The pensions proposal (1 Jun 2026) predates the 2026 edition; do not apply this text to it without checking the transition.

## Baseline (EVIDENCE.md section R)
| | Bills with a final 2nd-reading report | Bills with ≥1 committee-supported proposal creating a § in another law |
|---|---|---|
| 51st Assembly | 93 | 17 (18%) — candidates, not individually checked |
| 52nd Assembly, to 28 Nov 2026 | 49 | 5 (10%) — still in session |
Status ✅ for the counts; ❌ for any claim that the practice grew, shrank or is improper.

## Automatically confirmed (EVIDENCE.md section Q)
Plenary second-reading votes found by `pipeline/auto.py`: 52-602-01-6 § 35 (155/1/9, block vote), -13 § 102 (165/8/0, block vote), -19 § 44 (112/52/30), -22 § 54 (134/11/20), -29 § 37 (140/10/23) and § 38 (131/18/20). "Adopted in the plenary" ≠ "in force".

## Do not use
Numbers from the "Contract Autopsy" document (832 amendments, 86 for Kirkovo, etc.) — they do not match the data (729 and 47 for Oct 2026).
