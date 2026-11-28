> **Superseded (28 Nov 2026, later the same day):** the product is now defined in `docs/CONCEPT.md`; the work plan is `docs/PLAN.md`; `CLAUDE.md` was rewritten and now matches what was built. Below is the earlier handoff, kept for the measured findings (window of 1–47 days, baseline 17 of 93 and 5 of 49). The "rating by number of amended laws" and "hidden laws" remain dropped. The product directions listed at the end are decided in CONCEPT.md.

# Handoff for a fresh start (28 Nov 2026)
Nothing from here has been published or pushed. The next session starts from the PROBLEM, not from the code.

## The problem, as far as the evidence supports it
A law can be changed (a) in the transitional/final provisions of a bill about something else, or (b) by a proposal that appears between first and second reading. A citizen, journalist or NGO that follows one law cannot find it by the bill title, and the public record is spread over bill page, committee report, stenogram and State Gazette.
**Measured window (the most useful finding, `data/out/auto_cases.json` + bill records):** between the public committee report and the plenary vote there are 1–47 days: Foreigners Act bill (Health Insurance Act, Ombudsman Act) draft report 2 Oct, vote 18 Nov = 47 days; renewables bill (Climate Act) 35 days; MVR bill (§ 35) 15 days; Credit Institutions bill (§ 102) 9 days; budget § 44 (Public Enterprises Act) final report 22 Jul, vote 24 Jul = 2 days; Corporate Income Tax § 21 final report 24 Nov, vote 26 Nov = 2 days. Caveat: API dates, not proof of when each draft became visible to the public.
**What is NOT evidenced:** harm to people; that the practice grew; that it is improper (Rules art. 79(3) forbids it on the merits except editorial/legal-technical, but the committee decides admissibility). Baseline: 17 of 93 bills (51st Assembly) and 5 of 49 (52nd, to 28 Nov) have a committee-supported proposal creating a § in another law — candidates, not checked one by one. Most paragraphs that touch other laws are thematically adjacent (budget → health/social laws) and reference swaps (63 of 215).

## Keep
- `docs/EVIDENCE.md` (A–T), `docs/FACTS.md`, `docs/CHECKLIST.md`: every verified fact, with source. Gambling chain (budget § 34 → ДВ 69/2026 → repeal bill 52-602-01-66 § 77) and the six plenary-confirmed additions.
- `pipeline/detect.py` (fixed), `reports.py`, `auto.py` (report → plenary vote, no human step), `fetch*.py`, `extract.py`: all work and are throttled/cached. `build_site.py` + `web/template.html`: static Bulgarian page, offline.
- `data/out/*.json` (bills 120, passengers 215, auto cases 8), the cache in `data/raw/` (gitignored).
- The measured answers: passenger detector 30/30 correct on a random sample (EVIDENCE S); art. 79 read verbatim (EVIDENCE O); the rule "adopted in the plenary ≠ in force".
## Drop or rethink
- The "rating by number of amended laws" (misleading, EVIDENCE S) and the claim "hidden laws". `CLAUDE.md` (Angular/.NET/PostgreSQL/AI service plan) is not what was built; ignore it unless the new product needs it.
## Product directions that follow from the evidence (to be argued, not decided)
1. **Early warning per law/topic:** subscribe to a law ("Закон за хазарта") or a topic and get notified when a committee report or bill puts a paragraph into it, with the days left before the plenary vote. Uses the measured window; needs scheduled ingestion and a notifier (email/RSS), no accounts if RSS.
2. **Law timeline:** one page per law: every bill and proposal that touched it, signers, stage, vote, ДВ. Answers "who changed this law?".
3. **Reader-facing "plain-language" note** (AI summary of the verified quote, labelled) — only after 1 or 2 work.
Open questions for the user/jury: who would actually use it (journalists, NGOs, trade associations — not tested with anyone); what a person does with the alert.
