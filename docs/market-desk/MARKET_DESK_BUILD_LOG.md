# Market Desk build log

Evidence levels, always kept separate:
- **cloud mockup:** generated design boards in Claude's cloud browser
- **cloud application:** the app running in Claude's cloud browser on test data
- **actual Mac:** the app on Tarun's Mac with real files
- **live cTrader:** the feed on Tarun's real account, compared with cTrader

## M0: working copy (authorised by Tarun 15 Dec 10:14 IST)
| Check | Result | Level |
|---|---|---|
| `app/market-desk.html` created with `cp -p app/journal.html` | done | — |
| Byte comparison (`cmp`) | **identical** | — |
| SHA-256 `app/market-desk.html` | `e371b8dbf8d6c6bcdac853db3d32e54665112f826c1bc5f04d79da3620b7cb04` = source | — |
| SHA-256 `app/journal.html` (unchanged) | `e371b8db…` | — |
| Baselines unchanged | `890332de…`, `304eec7d…` | — |
| All 9 tabs, nav collapse/expand, calendar fold, reload | pass, 0 page errors (`m0_tabs.txt`) | cloud application |
| Drawing/position placement oracle: US500 + EURUSD × 15m/1H/D × load, zoom+pan, resize, panels, Focus, Replay, reload | **0.00 px** max error everywhere, 0 page errors (`m0_e2e.txt`) | cloud application |
| Actual Mac | not tested | — |
| Live cTrader | not tested | — |

Production artifact not touched. No other file changed.

## Decisions A–J (Tarun, 15 Dec ~10:20 IST): all recommendations approved
| | Decision |
|---|---|
| A | F0 approved (spec, mockups, plan M0–M16, M6 8-state matrix) |
| B | U11 left-column collapse: **included** |
| C | ICT opening-time verticals: **meet 3:1** (α .40 → .81) |
| D | CBDR/ASIA/FLOUT box outline: **decorative** (1.12:1, equal to the fill) |
| E | Box watermark: **decorative** (1.26:1, unchanged) |
| F | Other U5 changes approved (fills matched to today, Zones blue labels `#5B8CFF`, stop fill .27) |
| G | U4 paint-time light ink for stored colours below 3:1 (data unchanged) |
| H | First launch: all panels open; each remembers its state |
| I | Acceptance size 1440×900 |
| J | Fill strength on dark = today's |

**Pace (Tarun):** one step at a time, carefully. Each step is pushed to GitHub with evidence for ChatGPT's review, and stops for Tarun's OK before the next.

## M1 (F1a): dark tokens + embedded Inter
**Change script:** `design/build/m1_tokens_font.py`. It is applied to the M0 copy and refuses to run twice.

**What changed** (in `app/market-desk.html` only):
- **Dark always (D2):** `color-scheme:dark`, including when the host theme says light. Each `light-dark()` pair keeps its light value, so this is reversible.
- **Token values:** dark side of 18 of the 22 existing variables set to the measured Market Desk values (spec §2). New tokens: `--page --bar --accf --sel --up --dn --chk --warn --plot --grid --ink-chart`.
  - **Contrast fixes found in this step:** `--faint` → `#7E8898` (was 4.04:1 on cards), `--los` (loss text) → `#FF5C66` (was 3.5–4.4:1 on tinted surfaces).
  - Candles keep `--dn` `#F23645`.
- **Font:** Google Fonts (Geist, Geist Mono) removed. Inter (OFL 1.1) is embedded as subset WOFF2 in 4 weights, ~105 KB raw. Source and licence: `app/fonts/`. Numbers use Inter with tabular figures, replacing the monospace font.
- **Unchanged:** font sizes, layout, logic, chart engine, drawings, data. Component sizes come in later phases.

| Check | Result | Level |
|---|---|---|
| `app/market-desk.html` SHA-256 | `b3bbb9104f382cfa2834ff90740dff33e1e697e05fd555e0f81301acb329e7b4` | — |
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`) | — |
| 9 tabs: dark scheme active, body Inter, all 4 Inter weights loaded, 0 page errors | pass (`m1/shots.json`, `m1/m1-tabs.png`, `m1/tab-*.png`) | cloud application |
| Remaining light surfaces | **Week tab: 4** `.wkev.p1` event cards (`rgb(238,242,253)`, hard-coded). Every other tab: 0. **M2 list.** | cloud application |
| Text-token contrast | All 8 text tokens ≥ 4.5:1 on bg/card/soft/tint (`m1/m1_contrast.txt`). Open: `--faint` on accent-tinted surfaces 3.8–4.3:1. M2 checks whether that combination is actually used. | calculation |
| All-tabs regression (`tabs.py`) | pass, 0 page errors | cloud application |
| Placement oracle (`e2e.py`, US500 + EURUSD × 15m/1H/D × load, zoom+pan, resize, panels, Focus, Replay, reload) | **0.00 px** max error in 38 checks, 0 page errors | cloud application |
| Studies tab | Shows `{"error":"not found"}` in a white frame: `board.html` only exists on the Mac. **Same on the unchanged build (M0)**, so not a regression. M2 note: the study board page has its own colours. | cloud application |
| Inter in the installed Claude app (artifact security policy for `data:` fonts) | **not tested** (falls back to the system font if blocked) | actual Mac: pending |
| Actual Mac / live cTrader | not tested | — |
