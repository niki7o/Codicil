# UI mockups

Clickable mockups of every page in `docs/UI_PLAN.md`, built to the `ui-design` and `ui-wording` skills. Bulgarian UI, vanilla JS, no build step, no third-party code, strict CSP (`script-src 'self'`).

All content comes from the parsed reports: `extract.py` reads `data/out/*.json` and `data/raw/` and writes `data.js`. The only hand-picked parts are which units are shown and the two "thematically linked" notes (EVIDENCE V.4). Budget § 44 is left out because docs/FACTS.md lists it as under review.

```
python3 web/mockups/extract.py      # regenerate data.js after the pipeline runs
```
Open through a local server (CSP blocks `file://` scripts in some browsers), e.g. `python3 -m http.server` in this folder.

| File | Page (UI_PLAN) |
|---|---|
| `index.html` | 1. Home: the story, with one real signal (§ 102, 52-602-01-13) |
| `signali.html` | 2. Signals: working filters, live result count, "which filter emptied the list" |
| `zakonoproekt.html` | 3. Bill 52-602-01-13: stages, signals, § 102 / § 4 / § 75 comparisons (inline and side by side), sources with SHA-256 |
| `signal.html` | 4. One signal, citable and printable (§ 102) |
| `zakoni.html` | 5. Laws and RSS feed addresses |
| `kak-raboti.html` | 6. How it works, measured accuracy from `data/out/eval.json`, accessibility statement |
| `sastoyaniya.html` | Statuses, progress states, empty / partial / error states, AI and OCR labels |
| `404.html` | 7. Not found |

Palette: taken from the React front end (`origin/nikola-ux`, `frontend/src/styles.css`): paper `#FFFFFF`, ink `#0A0A14`, soft `#45455C`, wash `#EFF1F8`, mark `#D8DDEE` and ultramarine `#2B3F8C`, used for the redline, the pen marks and the primary button. Light only: the page is off-white `#FAFAFC`, and paper sheets and inputs are pure white `#FFFFFF`. Deletions are struck through, insertions underlined, so the diff reads in greyscale and print. Dashed chip = proposal, solid = checked against the stenogram or State Gazette.

Checked in the in-app browser (28 Nov 2026): 1280px, 375px (no sideways scroll on any page), keyboard focus and skip link, filters, view switch, no console errors. Not yet checked: print preview, VoiceOver, axe, forced colours, Windows fonts.
