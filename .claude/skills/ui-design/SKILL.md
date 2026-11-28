---
name: ui-design
description: UX and UI brief for Codicil's Bulgarian web app: who it is for, what to display, the main features, information hierarchy, components, print and accessibility (WCAG 2.1 AA). Use for ANY UX or UI work in web/. Deliberately colour-free: the palette belongs to whoever builds the frontend. Clean, calm, professional, no generic "AI-generated" look.
---

# Codicil UX and UI

**Scope.** This skill covers structure, behaviour, typography, spacing, components, wording of the interface and accessibility. It does **not** define colours, palette or brand: the frontend owner chooses them. Wherever colour matters, this skill states the *rule* (contrast, never colour alone, no alarm semantics), not the value. Never add a palette, hex values or colour tokens to this file.

The audience is a lawyer, a journalist, an NGO analyst or a public servant. They read closely, quote, print and check sources. The product should feel like a **serious reference tool** (a law database, a court record), not a startup page. Typography, whitespace and clear structure do most of the work.

**The design must never read as an accusation** (CLAUDE.md rule 2). A flag is information, not an alarm: no warning triangles, no "danger" styling, no exclamation marks. Text rules are in `ui-wording`.

The "punk" of the theme lives in the substance (open data, every claim sourced, a hash on every document), not in decoration. One signature element is allowed: the monospaced source line on every item.

---

## 1. UX: who, what for, what first

### Users and their jobs
| User | Job | Needs within 30 seconds |
|---|---|---|
| NGO / trade-organisation analyst | Know early that a law they follow is being changed between readings | "Is anything about my law flagged? Where is the text?" |
| Journalist | Find a verifiable, quotable item | Quote, source link, date, who signed the proposal |
| Administration expert / lawyer | Check exactly what changed | The diff, the article numbers, the original document |
| Citizen | Understand in plain words | One sentence of what changed, and that it is a proposal |

### The one question each screen answers
- **Home:** what is this and what can I do right now (find a bill, see flagged changes, follow a law).
- **List of bills / signals:** which items need a human to look, newest and most relevant first.
- **One bill:** where it stands, what changed between first and second reading, with proof.
- **One signal:** the quote, the change, the source. Nothing else.

### What to display (information hierarchy)
Order on a signal, top to bottom. Anything lower is collapsed or secondary:
1. What it is, in one plain sentence from structured data (which law, which paragraph, what kind of change).
2. Status (proposal / supported by the committee / adopted in plenary / promulgated), with date.
3. The verbatim quote and, when valid, the diff.
4. Facts: proposer, committee decision, document number, date.
5. Source line: link, SHA-256.
6. Optional AI summary (labelled, below the quote, collapsed).
Hide by default: raw parser details, editorial-only changes (collapsed into "N редакционни промени"), anything unparsed (shown as a link to the original, never a guess).

### Candidate main features (for the team to decide; proposals, not commitments)
Rank by value to the users above and by what the data can honestly support. Decide the top 3–4 and cut the rest; a small tool that does these well beats a large one.
1. **Flagged changes feed:** signals across bills, filterable by type (changes another law, numbers/dates, rewritten paragraph) and by law. *Prevention use case.*
2. **Bill page with first-vs-second-reading comparison:** redline diff, side by side or inline. *The core.*
3. **Follow a law:** per-law RSS/Atom (no accounts, CLAUDE.md rule 5). *Prevention without a login.*
4. **Source and proof on every item:** document number, date, link, SHA-256, permalink, print view. *Trust.*
5. **Plain-language summary for citizens:** one or two sentences, passed the gate, labelled. *Public information; lower priority than 1–4.*
6. **Honest limits page:** measured accuracy, what is not covered, what "signal" means. *Trust, cheap to build.*
Do not build: accounts, comments, ratings or scores of bills/MPs, notifications requiring personal data, anything that judges legality or intent.

### Key flows (test each end to end before shipping)
- Arrive → see what changed recently → open a signal → read the quote and diff → open the original → copy a permalink or print.
- Arrive → search a law or bill number → bill page → comparison.
- Arrive → choose a law → get the feed link.
Each flow must work with keyboard only, on a phone, and with the data snapshot (no live calls).

### States every view must design
Loading is not needed for static data, but design **empty** ("няма сигнали за този закон" plus how to widen the filter), **partial** (some units unparsed: say how many, link to the originals), **error** (data not available: say so and link to the source), **no results** (suggest clearing filters). Never show a blank area or a spinner with no end.

## 2. Principles
- **One job per section.** If a section needs two ideas, split it.
- **Typography and whitespace before boxes.** Reach for a hairline, a heading or space before a card.
- **Every element earns its place.** Remove anything that carries no information.
- **Real data only.** Use the verified cases (EVIDENCE V), never invented examples or lorem ipsum.
- **Familiar beats invented.** A comparison looks like a legal redline; progress like a simple timeline; a source like a citation.
- **Density is allowed.** Professionals prefer one screen of information to three screens of air, if the hierarchy is clear.
- **Content first, controls second.** The text being compared is the interface.
- **Predictable.** Same component, same look and behaviour everywhere; no surprises on hover or focus.

## 3. Banned patterns (the "AI-generated look")
- Gradients, glassmorphism, glows, blurred blobs, neon, heavy shadows, parallax.
- Eyebrow labels (small uppercase text above a heading).
- Accent-coloured left borders on cards, quotes, callouts or list items.
- Boxes inside boxes; cards for everything; the "three or six feature cards with icons" grid; identical rounded cards in a row.
- Emoji as icons; stock illustrations; sparkle / magic-wand "AI" iconography; robot imagery.
- Standard marketing hero, centred slogan with two buttons, "trusted by" strips, fake statistics, testimonials.
- Filler copy ("Revolutionize", "Seamless", "Unlock", "Supercharge", "Powerful insights") and any sentence that could sit on any product's site.
- Gamification: scores, ratings, badges, points for bills or MPs.
- Alarm semantics: warning triangles, exclamation marks, flashing, pulsing, "urgent", "danger" styling for flags or statuses.
- Decorative motion: entrance animations, loops, count-up numbers, skeleton shimmer.
- Carousels, auto-playing anything, modals for content that can be a page, infinite scroll without a way to reach the footer.

## 4. Colour: rules only (no values here)
- Colour **never carries meaning alone**: every status, flag and diff mark also has a word, shape or text decoration.
- Flags and statuses use neutral, non-alarming styling. A reader must never feel accused.
- Text contrast at least **4.5:1** (3:1 for large text and UI components) in every theme, including secondary text on tinted fills.
- Light and dark both supported through `prefers-color-scheme`, using the same semantic tokens with different values.
- Pages use named tokens (CSS custom properties), never raw colour values inside components, so the frontend owner can change the palette in one place.
- Keep the number of colours small. If a colour is used, it means one thing.

## 5. Typography (Bulgarian, offline)
- **Cyrillic and Bulgarian letterforms are the first requirement.** Check every family with `lang="bg"` for Cyrillic coverage and for Bulgarian forms (`locl`) rather than Russian ones. Look at the rendered page, do not assume.
- **Offline and CSP:** the page ships under a strict CSP. No Google Fonts or CDN. Use a system stack, or self-host WOFF2 files (OFL licences only) and allow `font-src 'self'`. Test on macOS and Windows.
- Roles: **serif** for titles and key numbers, **sans** for body and UI, **mono** for document numbers, dates, hashes (`font-variant-numeric: tabular-nums`). One family per role at most. A system stack with generic fallbacks is acceptable.
- Hierarchy by weight and size steps, not many sizes: about 6 sizes in total, 2–3 weights. Secondary text is muted, not tiny.
- Body at least 16px; line length 52–70 characters; line height 1.5–1.65. Headings tight, `text-wrap: balance`.
- **Numbers** as in the source ("10 346,7"): decimal comma, space for thousands. Wrap each number in `<span class="num">` with `white-space: nowrap` so it never breaks across lines. Dates `дд.мм.гггг`. Quotation marks in quotes: „…“.
- All UI strings live in one place (`web/strings.bg.js` or one block at the top of the template) so a reviewer can read the whole wording at once.

## 6. Layout and separation
- Use a spacing scale (4/8/12/16/24/32/48/64) and one radius value; no ad hoc numbers.
- Separate with hairlines and space, not boxes. A list is rows divided by 1px rules.
- When grouping is needed, use **one** bordered container with hairline rows. Never a box per item, never a box inside a box.
- Reading column about 880px; a narrow side column for secondary information (bill progress, sources) that drops below on phones.
- Header: product name, one line on what the tool does, a link to "Как работи и какво не твърдим". Footer: sources and limits, licence, repository link. No marketing.
- Mobile first at 375px; nothing scrolls sideways except tables inside their own wrapper.

## 7. The signal row (not a card)
One signal = one row group separated from the next by a rule. Fields in this order:
1. **Title line:** law or paragraph label (e.g. „§ 102 · Кодекс за социално осигуряване“), then chips: `сигнал за проверка`, status, and when true `тематично свързано със законопроекта`.
2. **What changed:** one plain sentence from structured data (no AI).
3. **Quote:** verbatim, in a quiet block (indent and a neutral fill). No coloured left border. Under it, the source line.
4. **Diff** (section 8), only when the unit passed the structural check; otherwise „Не успяхме да сравним този параграф. Вижте оригинала.“ with the link.
5. **Facts** (`dl`, two columns): Предложение, подписано от · Решение на комисията · Статус · Документ · Дата.
6. **AI summary** (when present): collapsed under „AI резюме — провери в оригинала“, a quiet label (no sparkles), never above the quote.
7. **Source line** in mono: document number, date, link, SHA-256 (first 12 characters visible, full value in the page source and on focus/hover), and a permalink (`id` on the row) so people can cite it.
8. **Standing line:** „Автоматичен сигнал за преглед от човек. Не е оценка на законосъобразността.“ Once at the foot of a list; on every card when a single card is printed or shared.

## 8. Diff (redline)
Follow the legal redline convention and never rely on colour alone: **deletion is struck through, insertion is underlined**, and the text stays readable in black and white. Colour may reinforce this but is not required.
- Two views, switchable with a real control: **inline** (default) and **side by side** (внесен текст | текст на комисията). The control states which view is active.
- Editorial changes ("заглавие" → "наименование", "лв." ↔ "лева") collapse into „N редакционни промени“, expandable.
- Numbers and dates get their own mini-table: преди → след.
- Use `<ins>` and `<del>`; screen readers get visually hidden text „добавено“ / „изтрито“ around changes.

## 9. Status and bill progress
- Statuses are words with a shape, never colour alone: **внесено**, **подкрепено от комисията**, **прието в пленарна зала** (with the vote), **обнародвано** (with ДВ бр.), **оттеглено**. Visual rule: **dashed outline = proposal, solid = checked**. This enforces "proposal ≠ adopted".
- Progress of a bill is one timeline: done / current / to come, each distinguishable without colour (filled, ringed, hollow). Stages: внесен → първо гласуване → доклад на комисията → второ гласуване → ДВ. Show only stages we have verified.
- "Days between the public committee report and the vote" is plain text with the measurement caveat, never a countdown or progress bar.

## 10. Components
- **Chips:** at least 24px tall, icon + word. Variants: flag, status, quiet, "AI", "OCR".
- **Buttons:** one primary per view; quiet (1px border) for secondary; text link for the rest. Touch targets at least 44×44px (24×24px minimum on desktop per WCAG 2.2).
- **Filters:** one bar with labelled fields (законопроект | вид сигнал | закон). Every control has a visible label, not placeholder-only. The active filters are stated in text, with a "изчисти" control.
- **Search:** one input, labelled, works with bill sign (`52-602-01-29`) and law names.
- **Tables:** for lists of bills; sortable columns announce sort state (`aria-sort`), left-aligned, tabular numbers, a `<caption>`, horizontal scroll inside its own wrapper on phones.
- **Disclosure** (expand/collapse) uses `<details>` or a `<button aria-expanded>`.
- **Icons:** one small set, 20×20, one stroke weight, `currentColor`; decorative ones `aria-hidden`, informative ones have a text label.
- **Links** are recognisable without colour (underline).

## 11. Print and sharing
- `@media print`: white background, black text, no controls, chips kept as bordered words, links followed by their URL (`a[href]::after`), `break-inside: avoid` on a signal, source line and standing line always printed, A4 margins.
- Every signal has a permalink and opens alone (`#<id>`) with its source line. The data snapshot date is in the header ("данни към 28.11.2026").
- "Copy citation" produces plain text: quote, document number, date, URL.

## 12. Accessibility (a hard requirement, target WCAG 2.1 AA)
**Structure**
- Semantic HTML: `header`, `nav`, `main`, `section`, `footer`, `dl`, `table`, `ins`/`del`. One `h1` per page, logical heading order, no skipped levels. `<html lang="bg">`; set `lang="en"` on any English fragment. Unique, descriptive `<title>` per page.
- Skip link to `main` as the first focusable element. Landmarks labelled when there is more than one of a kind.
- Use real `button` and `a`; no clickable `div`s. Links say where they go ("Документ 52-654-04-63 на parliament.bg"), never "натиснете тук".

**Keyboard and focus**
- Everything operable by keyboard in a logical order; no traps; visible focus indicator on every interactive element (at least 2px, offset, meets 3:1 against its surroundings), never removed with `outline: none` without a replacement.
- Expanded/collapsed, selected and current states exposed with `aria-expanded`, `aria-pressed`, `aria-current`. Prefer native elements over ARIA.
- When content changes after an action (filter applied), announce it: an `aria-live="polite"` region stating "Намерени са 12 сигнала".

**Perception**
- Contrast per section 4; colour never alone; diff and statuses work in greyscale and in forced-colours (Windows High Contrast) mode (`@media (forced-colors: active)` check).
- Text resizes to 200% and reflows at 320px width without loss or horizontal scroll (WCAG reflow); no fixed heights on text containers; spacing survives user text-spacing overrides.
- No information in images only; any chart or diagram has a text equivalent or a table.
- Respect `prefers-reduced-motion`; default is no animation except a short (about 120ms) focus/hover transition.
- `[hidden] { display: none !important; }`.

**Forms and errors**
- Every input has a `<label>`; instructions before the field; errors are specific, in text, next to the field and linked via `aria-describedby`.

**Cognitive**
- Plain Bulgarian, short sentences, one idea per paragraph; define a term at first use ("второ четене"); consistent names for the same thing; no timeouts.

**Verify (do all, record the result)**
- Keyboard-only pass of every key flow (section 1).
- Screen reader smoke test (VoiceOver on macOS) on home, list and one signal.
- Automated check (axe or Lighthouse accessibility) with zero serious issues.
- 375px, 200% zoom, dark mode, forced colours, print preview.
- Publish an accessibility statement on the limits page: what was tested, what is known to fail.

## 13. Motion
None, by design. No entrance animations, no loops, no pulsing. A reference tool is still while it is read.

## 14. Copy
Plain, specific, short. Sentence case, no exclamation marks. Say what the document says, not what it means. Exact numbers and dates. Name things as users do ("доклад за второ гласуване", not internal jargon like "unit" or "passenger"). Delete any sentence that could sit on any product's site. Wording rules: `ui-wording`.

## 15. Review checklist
**UX**
- [ ] Each screen answers one question; the three-to-four main features are decided and everything else is cut.
- [ ] Key flows work end to end, by keyboard, on a phone, offline from the snapshot.
- [ ] Empty, partial, error and no-results states are designed.
- [ ] Hierarchy matches section 1: sentence, status, quote and diff, facts, source.
**UI**
- [ ] No banned pattern (section 3); no box that could be a hairline; nothing that carries no information.
- [ ] No palette in this skill; components use tokens only.
- [ ] Every status has a word and a shape; proposals dashed, checked items solid.
- [ ] Diff readable without colour; editorial changes collapsed; numbers in a before → after table.
- [ ] Every signal has quote, source line (number, date, link, SHA-256), permalink and the standing line.
- [ ] AI and OCR text labelled, below the quote, never alone.
- [ ] Cyrillic and Bulgarian letterforms correct on macOS and Windows; fonts work offline; CSP holds.
- [ ] Numbers do not wrap; dates `дд.мм.гггг`; decimal comma.
- [ ] Prints cleanly on A4; permalink opens one signal.
**Accessibility**
- [ ] All items under "Verify" in section 12 done and recorded.
- [ ] Wording passes `ui-wording`; none of the words banned in CLAUDE.md.
