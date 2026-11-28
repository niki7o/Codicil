---
name: verify-fact
description: Use before adding any claim to the UI, README, CONCEPT or EVIDENCE (a number, date, name, law, article, vote, status). Checks the claim against the primary document and records it with source, date and quote. Use whenever the project's "verified facts only" rule applies.
---

# Verify a fact before it is written down

Rule: nothing goes into the UI or docs unless it is in `docs/EVIDENCE.md` or in ingested data. AI output is never a source.

1. **State the claim in one sentence** with the exact number/date/name/article.
2. **Find the primary document**: committee report (`api/v1/com-stan/bg/{id}`), bill record (`api/v1/bill/{id}`), stenogram (`api/v1/pl-sten/{id}`), State Gazette (dv.parliament.bg), Rules of Procedure (`/bg/podns`, read in a browser, see the `rules-of-procedure` skill). Prefer the cached copy under `data/raw/`; if you must fetch, use the `pipeline/` fetchers (public GET, ~1 req/s), never curl to parliament.bg (a hook blocks it).
3. **Read the exact lines** around the claim (a few lines before and after) and copy a short verbatim quote. Check units ("хил. евро"), renumbering ("§ 5, който става § 3"), and whether the text is the bill's, the committee's or an MP's proposal.
4. **Classify** the result: ✅ verified in the primary document · 🟡 secondary source only (do not state as fact in the UI) · ❌ not verified.
5. **Record it** in `docs/EVIDENCE.md` under a new lettered section or the matching one: document number, date, link, quote, what it does NOT show. Correct any earlier wrong statement explicitly (as done for the fines rounding in section V.3).
6. **Wording**: use "сигнал за проверка", "изменя друг закон", "предложение, подписано от". Proposal ≠ adopted text; "adopted in the plenary" ≠ "in force".

If you cannot reach the primary document, say so and mark the claim 🟡 or ❌. Do not fill the gap from memory.
