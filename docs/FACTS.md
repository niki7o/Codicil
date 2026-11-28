# Verified facts (28 Nov 2026)

Updated 28 Nov 2026. Status: ✅ verified in the primary document · 🟡 secondary source only · ❌ not verified, do not use.

Scans of the cited proposals are in `research/samples/pdf/` (source URLs and SHA-256 in `SOURCES.csv`).

## The gambling case (demo)
| # | Fact | Status | Source |
|---|---|---|---|
| 1 | The 2026 State Budget bill (No. 52-602-01-19) was submitted by the Council of Ministers on 1 Jul 2026; first vote 15 Jul 2026; second vote 23–24 Jul 2026 | ✅ | parliament.bg API `bill` (activity); text of the submitted bill |
| 2 | The transitional/final provisions amend other laws: **22 paragraphs in the submitted bill, 23 in the promulgated act** (incl. Labour Code, Judiciary Act, Radio and Television Act, Personal Data Protection Act, Tax and Social Insurance Procedure Code, Commerce Act, Gambling Act). "At least 20" holds for both | ✅ | Text of the submitted bill; State Gazette No. 69/2026. Counted paragraphs that open "В <law>" and change it |
| 3 | § 34 amends the Gambling Act: new item 3 in Art. 1 — "promotion of gambling games by affiliate operators" | ✅ | Bill text; promulgated text, State Gazette No. 69/31 Jul 2026 (dv.parliament.bg idMat=245041) |
| 4 | Fee: €6,000 per year + 10% of the results-based commission (new Art. 30a) | ✅ | Bill text and promulgated text, § 34, item 17 |
| 5 | Promulgated in State Gazette No. 69 of 31 Jul 2026; § 34 items 1–7 and 9–33, and § 35, in force from 1 Aug 2026. **§ 34 item 8 is in force from 1 Jan 2027** — do not say all of § 34 started in August | ✅ | Promulgated text, § 48, items 2 and 5 |
| 6 | Anyone with an existing promotion contract on 1 Aug 2026 had to apply for a licence by 15 Aug 2026 (the submitted bill used the date of entry into force as the reference date) | ✅ | Promulgated text, § 35; the final wording matches item III of 52-654-04-116 |
| 7 | 11 Nov 2026: the Council of Ministers submits Gambling Act amendment bill No. 52-602-01-66: § 1 "Точка 3 се отменя" (item 3 is repealed); § 77 "Издадените лицензи … на афилиейт оператори се прекратяват в сила от 1 януари 2027 г." (issued affiliate licences are terminated as of 1 Jan 2027); § 80: general entry into force 1 Jan 2027. **A proposal, not law** | ✅ submitted | Text of 52-602-01-66.rtf |
| 8 | The three gambling bills (52-654-01-128, 52-654-01-130, 52-602-01-66) passed first vote on 18 Nov 2026 and were merged into consolidated bill No. 52-653-01-51 (dated 19 Nov); 6 proposals between readings (20–26 Nov 2026) | ✅ | API `bill` (`union_list`) + `proposal_12_list`. ✅ Checked by eye: the same licence-termination text is in the consolidated draft as **§ 78** (not § 77); its general entry into force is § 81 (see EXAMPLES.md) |
| 9 | Between the budget readings, V. Sabrutev proposed (52-654-04-122) a new paragraph in the budget's transitional provisions with a broad ban on gambling advertising **with exceptions** (e.g. state lottery draws, limited facade advertising, small marks on sports kits for adults, the operator's official website). Do not call it a "full ban" without saying so | ✅ submitted; opening wording of the ban not found in the promulgated act | Scan of 52-654-04-122 |
| 10 | Between readings, K. Prodanov et al. (52-654-04-116) proposed changes to § 34 (banks/e-money institutions, NRA data sharing, affiliates) and to § 35 and others | ✅ submitted; the sampled bank/e-money, NRA data and § 35 wording is in the promulgated act (not compared in full) | Scan of 52-654-04-116 |
| 11 | Ministry of Finance expects ~€100m additional revenue in 2026 | 🟡 | SBC News, 25 Aug 2026 — do not state as fact on stage |

Notes:
- § 34 is in the **original government bill**, i.e. it was not added between readings. Say "in the original government bill" (UI: "в самия законопроект"), not "slipped in between readings". Do not use "hidden / скрит": project wording rule (CLAUDE.md).
- The end of the affiliate licences is only proposed. Always say **"if adopted"**; do not state that the regime lasts 5 months.

## Signers
| Document | Signers | Check |
|---|---|---|
| 52-654-04-116 | **Conflict.** API `imp_list` lists 7: K. Prodanov, Z. Markov, G. Chakarov, G. Grigorov, S. Vasilev, S. Kodzhabasheva, M. Sakaz. The proposal signature page also shows S. Belchev (8); the explanation page shows 7 | ❌ Resolve before showing the list; until then show "K. Prodanov and others" |
| 52-654-04-122 | V. Sabrutev | ✅ API + scan |
| 52-654-04-155 | P. Todorov, D. Georgieva, E. Denkov, Ts. Tsvetanov, K. Ivanov, S. Mitosheva, T. Barbolov, D. Balev (8) | ✅ API + 8 signatures on the scan |
| 52-654-04-182 | K. Prodanov, S. Kodzhabasheva, G. Grigorov, S. Belchev (4) | ✅ API + scan |

Never show a shortened signer list without "and others". Take spellings from the API, in Bulgarian.

## Other cases
| Case | Status |
|---|---|
| 52-654-04-155 on the Foreigners Act amendment (52-602-01-29) — new § 39 amends the Ombudsman Act | ✅ submitted. The bill passed second vote on 18 Nov 2026. The proposed § 39 became the committee’s § 38, ✅ **adopted in the plenary** (stenogram `pl-sten/11198`: 131 for, 18 against, 20 abstained; EVIDENCE J). ❌ Promulgated text not checked. The addition is thematically linked to the bill (EVIDENCE V.4) |
| 52-654-04-182 on the Public Offering of Securities Act amendment (52-602-01-44) — item 3 adds new §§ amending the Government Debt Act | ✅ submitted. 52-654-00-124 (2 Nov 2026) **withdraws only item 3** (the Government Debt Act part); it does not withdraw items 1–2. ❌ The act promulgated in State Gazette No. 104/2026 was not checked |

## Weapons Act amendment: two other laws added between readings (verified by hand; **not found by the pipeline**)
| Step | Fact | Status |
|---|---|---|
| First vote, 26 Aug 2026 | The consolidated text of 52-653-09-11 (§§ 1–25) amends no other law | ✅ https://www.parliament.bg/bills/52/52-653-09-11.pdf |
| Proposal, 9 Sep 2026 | 52-654-04-143, signed by Александър Иванов, Христо Гаджев, Стефан Мирев: new § 5а in the Spatial Development Act and new art. 85(2) in the Underground Resources Act | ✅ scan + API |
| Committee report, 12 Oct 2026 | Supports both and proposes them as §§ 33 and 34 (adds "част трета" to the § 5а wording) | ✅ `com-stan/bg/23980` |
| Plenary, 15 Oct 2026 | Creation of §§ 33 and 34 **adopted** in one block vote that also covered § 32 and the section heading: 156 for, 6 against, 5 abstained | ✅ `pl-sten/11188` |
| Promulgation | State Gazette No. 99 of 30 Oct 2026: both texts appear in the consolidated laws on lex.bg | 🟡 official gazette text not read |

Both additions concern underground storage of explosives, so they are thematically linked to the bill: say so. This is a "сигнал за проверка"; whether an exception under art. 79(3) applies was not assessed. The case is not in `bills.json` or `auto_cases.json`.

## Constitutional Court on the 2026 budget
Decision No. 17 of 20 Oct 2026, case 15/2026, State Gazette No. 99 of 30 Oct 2026: https://www.constcourt.bg/bg/act-10456
| Fact | Status |
|---|---|
| Rejected the request to declare the whole budget act unconstitutional | ✅ operative part |
| Declared unconstitutional parts of Art. 355 of the Labour Code, as amended by § 11, items 1–4 of the budget's transitional and final provisions | ✅ operative part |
| Declared unconstitutional part of Art. 218(2) of the Judiciary System Act, amended by § 21, item 1 | ✅ operative part |
| Test: a budget act may amend other laws only where the change is directly tied to that year's revenue and expenditure | 🟡 summary only, read the reasoning before quoting |

The word "хазарт" does not appear on the decision page. **Do not suggest the ruling covers § 34.**

## Under review — do not show
- **§ 44 of the promulgated budget amends the Public Enterprises Act** (incl. board size). The submitted bill mentions that Act but does not amend it. Not yet traced: who proposed it, at what stage, and whether an exception applies. At most a "сигнал за проверка".
- **52-654-04-219** adds a new paragraph amending the Corporate Income Tax Act; its authors call the proposal legal-technical, incl. editorial corrections. Not yet checked: whether bill 52-602-01-59, as passed at first vote, already amends that Act. Do not use it as a known false positive until a person has checked.

## Coverage (recounted from the API, 28 Nov 2026 — a snapshot, grows daily)
| Figure | Value | Status |
|---|---|---|
| Bills, 52nd National Assembly | **288** (179 `654-01`, 77 `602-01`, 22 `602-02`, 10 consolidated `653`) | ✅ parliament.bg/bg/bills showed 288 results; its rows give 288 unique IDs, all found in the monthly API lists |
| Bills with proposals between readings | **53** | ✅ all 288 fetched |
| Proposals (`-04-`) | **240**, numbers 1–240 with no gaps, each under one bill, all PDF | ✅ |
| Other documents in the same lists | 2 (52-654-00-124, 52-654-00-51) | ✅ |
| Bills with a State Gazette issue listed | 59 | ✅ API `L_Act_dv_iss` |
| All bills filed in calendar 2026 | **350** (288 in the 52nd + 62 others) | ✅ monthly API lists, January–28 November |
| Government legislative programme, July–December 2026 | 55 bills planned | 🟡 BNT, 29 Jul 2026 — planned, not filed |
| How many proposal PDFs are scans | — | ❌ not rechecked |

- Earlier counts (271 bills; 46 / 217, later 215) were too low: they used committee lists, which miss 17 bills.
- openparliament.io showed 146 bills for the 52nd Assembly; the reason for the difference is not known.

## Measured detector quality (OCR with the Russian model)
- 193 proposals analysed; 12 flagged; of 4 manually checked, 1 was real; 1 known case missed. **Precision is not established** — re-measure with the `bul` model and a manual sample.
- Consistent with `research/proposals_analysed.csv` (194 rows, 193 unique; 13 rows name another law, one of them the missed case added by hand). The detector was not rerun. That run covered **193 of the current 240** proposals. One "false signal" label (52-654-04-219) is under review.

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
