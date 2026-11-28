# Codicil UI plan

Structure and behaviour of every page. No colours (the frontend owner decides them), no sample data (every real value comes from the ingested data and EVIDENCE.md). Rules: `.claude/skills/ui-design/SKILL.md`, wording: `ui-wording`. UI language: Bulgarian.

## Principles for all pages
- One question per page, answered above the fold.
- Content first. No hero image, no carousel, no cards for their own sake, no animation.
- One column of about 880px for reading; a narrow side column only where it carries sources.
- Every fact on screen has a visible source (document number, date, link). Proposal is never shown as adopted.
- Keyboard, screen reader, 200% zoom, 375px and print work on every page (WCAG 2.1 AA).

## Site map
```
/                    Home: the story
/signali             Signals: what to look at
/zakonoproekt/{sign} Bill: the comparison (core page)
/signal/{id}         One signal: the citable page
/zakoni              Laws: pick a law, follow it
/kak-raboti          How it works and what we do not claim
(any other)          Not found
```
Global header on every page: product name (home link), links Сигнали · Закони · Как работи. Search is on the Signals page, not in the header. Global footer: data date, sources, licence, repository link, accessibility statement link. No more than that.

---

## 1. Home `/`: the story
**Question:** what is the problem, and what can I do here?
Read as a short page of five blocks, top to bottom, each a heading and one to three sentences. No numbers or examples unless they are real data loaded at build time.
1. **The problem.** Between the first and the second reading the committee proposes a new text. It can differ from the one that was submitted, and the difference is in long documents few people read to the end.
2. **What this site does.** It lines the two texts up and flags what a person should look at: another law is amended, numbers or dates change, a paragraph is rewritten.
3. **How, in three steps.** (1) we read the public documents of the National Assembly, (2) we compare them paragraph by paragraph, (3) every flag shows the quote, the change and the source.
4. **What we do not claim.** A flag is an invitation to read, not a judgement. We do not assess legality or intent. Link to `/kak-raboti`.
5. **Where to go.** Two plain links: „Вижте сигналите“ (`/signali`) and „Следете закон“ (`/zakoni`). One primary action only.

Optional, only if it can be generated from real data at build time: one real redline under block 2. If no verified case is available, leave it out; do not mock one.
**States:** static page, no loading or error state. If the data snapshot is missing, blocks 1–4 still render and block 5 explains the data is temporarily unavailable.

## 2. Signals `/signali`
**Question:** what should I look at?
Order:
1. Heading, one-line explanation, data date.
2. **Filter bar** (one row, labelled fields): search (bill sign or law name), type of signal, law, status. Active filters repeated as text with „изчисти“. A live region announces the result count.
3. **List of signals (decided: grouped by signal, not by bill)**: one row per signal separated by hairlines: label (law and paragraph), type, status, one plain sentence of what changed, then a quiet second line with bill name and sign linking to the bill page. A bill filter shows one bill only. Sorted newest first; the sort is stated in text. If one bill floods the list, collapse runs of more than three of its signals into one expandable row (build only if testing shows the problem).
4. Pagination (numbered links, no infinite scroll).
5. Standing line once, at the foot.
**States:** no results (say which filter removed everything, offer „изчисти“); empty dataset (say so and link to `/kak-raboti`); data unavailable (say so, link to parliament.bg).

## 3. Bill `/zakonoproekt/{sign}`: the core page
**Question:** what changed in this bill between the two readings, and can I prove it?
Order:
1. **Identity:** bill name, sign, date filed, link to the source, data date.
2. **Progress:** one row of verified stages only, each distinguishable without colour.
3. **Signals for this bill:** a short list, each linking to its comparison below. Heading states the count. Unparsed items are listed as „не успяхме да сравним“ with a link to the original.
4. **Comparison**, one section per flagged unit:
   - view switch: в текста / един до друг (state announced);
   - quote and redline (deletion struck through, insertion underlined);
   - numbers and dates table, before → after;
   - editorial changes collapsed into one expandable line;
   - facts: proposer, committee decision, status, thematic link to the bill (stated when true);
   - AI summary, collapsed, below the quote, labelled;
   - source line: document, date, link, SHA-256, permalink; copy citation, print.
5. **Sources** list for the whole bill.
6. Standing line.
**Layout:** single column; the sources and progress may sit in a side column on wide screens and fall below on phones.
**States:** bill without a committee report yet (say what is missing and what will appear); report is a draft (say placeholders remain); bill not found.

## 4. One signal `/signal/{id}`
**Question:** what exactly is this, so I can cite it?
The comparison block from the bill page (4 above) on its own, plus a link back to the bill and to the original document. Prints on one A4 sheet with the source line and the standing line. No navigation clutter. This page is what a journalist links or prints.
**States:** not found; unparsed unit (shows quote link only).

## 5. Laws `/zakoni`
**Question:** how do I follow one law?
Order: heading and one sentence; search box; list of laws (name, number of current signals, link to its signals); for each, the RSS link with a plain explanation of what RSS is and how to use it. No accounts, no email form.
**States:** no law found for the search; no signals for a law (still offers the feed).

## 6. How it works and limits `/kak-raboti`
**Question:** can I trust this, and what does it not do?
Sections, each short: what a flag is and is not; where the data comes from (public sources, how often, the data date); how the comparison is made; what AI does and does not do, and the labels used; measured accuracy and what is not measured yet; what is not covered; wording rules in plain language; the accessibility statement (what was tested, known gaps); licence, repository, how to report an error. Numbers here come from `data/out/eval.json`, never typed by hand.

## 7. Not found and errors
Plain page: what happened, one link home, one link to Signals. No humour, no illustration.

---

## Shared components (one design each, reused)
Header and footer · filter bar · signal row · status chip (dashed = proposal, solid = checked) · progress row · redline block · numbers table · facts list · collapsible (AI summary, editorial changes) · source line · standing line · pagination · empty and error message.

## Order of build
1. Bill page and signal row (the core), with real data.
2. Signals list and filters.
3. Home (story) and `/kak-raboti`.
4. Laws and RSS.
5. Print stylesheet, accessibility pass (keyboard, VoiceOver, axe), 375px and 200% zoom.

## Decisions
- URLs are Latin transliteration (as in the site map): Cyrillic slugs are percent-encoded when pasted into chats and emails, which hurts linking and citing.
- Signals list is grouped by signal, not by bill (see page 2).
- The home page shows one real redline only if the build step generates it from a case already checked in EVIDENCE V; otherwise it shows none. Never a mock-up.

## Open decisions
None.
