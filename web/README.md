# Front end

React 19 + Vite, built to `docs/UI_PLAN.md` and the `ui-design` and `ui-wording` skills. Bulgarian UI, no third-party scripts, no cookies.

All content comes from the parsed reports: `scripts/build_web_data.py` reads `data/out/*.json` and `data/raw/` and writes `data/out/web.json`, which the API serves at `/api/web`, and a saved copy in `public/data/web.json` that the app uses when the API cannot be reached (it then says so on the page). The only hand-picked parts are which units are shown and the two "thematically linked" notes (EVIDENCE V.4). Budget § 44 is left out because docs/FACTS.md lists it as under review.

```
python3 scripts/build_web_data.py   # from the repo root, after the pipeline runs
cd web && npm ci && npm run dev     # http://localhost:5174
npm run build                            # web/dist, served by the backend or scripts/offline.py
```

| Route | File | Page (UI_PLAN) |
|---|---|---|
| `/` | `src/pages/Home.jsx` | 1. Home, with the 3D hero (§ 102, 52-602-01-13) |
| `/signali` | `src/pages/Signals.jsx` | 2. Signals: filters, live count, "which filter emptied the list" |
| `/zakonoproekt/{sign}` | `src/pages/Bill.jsx` | 3. Bill: stages, signals, § 102 and § 4 / § 75 side by side, sources with SHA-256 |
| `/signal/{id}` | `src/pages/Signal.jsx` | 4. One signal, citable and printable |
| `/zakoni` | `src/pages/Laws.jsx` | 5. Laws and feed addresses |
| `/kak-raboti` | `src/pages/How.jsx` | 6. How it works, measured accuracy, accessibility statement |
| `/sastoyaniya` | `src/pages/States.jsx` | Statuses, progress states, empty / partial / error states, AI and OCR labels |
| other | `src/pages/NotFound.jsx` | 7. Not found |

Shared pieces: `src/ui.jsx` (chips, signal row, source line, side-by-side diff), `src/layout.jsx` (header, footer, mockup bar), `src/strings.js` (all UI strings).

Palette: taken from the React front end (`origin/nikola-ux`, `web/src/styles.css`): paper `#FFFFFF`, ink `#0A0A14`, soft `#45455C`, wash `#EFF1F8`, mark `#D8DDEE` and ultramarine `#2B3F8C`, used for the redline, the pen marks and the primary button. Light only: the page is off-white `#FAFAFC`, and paper sheets and inputs are pure white `#FFFFFF`. Deletions are struck through, insertions underlined, so the diff reads in greyscale and print. Dashed chip = proposal, solid = checked against the stenogram or State Gazette.

Checked in the in-app browser (28 Nov 2026): 1366px, 375px (no sideways scroll on any page), keyboard focus and skip link, filters, view switch, no console errors. Not yet checked: print preview, VoiceOver, axe, forced colours, Windows fonts.
