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

## M3+M4 (F2): top bar + left column (Tarun chose M3+M4 before M2, DECISIONS T-3)
**Change script:** `design/build/m3m4_shell.py`, applied to M1 `b3bbb910…`. It refuses to run twice (checked: the second run exits with "M3+M4 already applied" and the file is unchanged). Every edit is an exact-count replacement.

**What changed** (in `app/market-desk.html` only):
- **M3 top bar** (54 px):
  - brand "Market Desk" with the subtitle;
  - the 9 existing tabs as `data-view-go` buttons (same ids, same document-level click handler);
  - a feed pill that is a read-only view of `LV` / `EX.rp`;
  - New York time, updated by a 1-second tick that touches only the pill and the clock.
  - Ask Claude (`.aitoggle`) and Month (`.mcal`) move from the sidebar nav into the bar unchanged.
  - The sidebar brand, nav and nav-collapse button are removed. `shell.navc` is forced off; the `sfpNavC` key is left alone.
- **M4 left column (U6, DECISIONS T-7):** above 860 px it is a **212 px card with 6 px gutters**, so the grid column is 224 px (6 + 212 + 6), as on the Week board and in spec §4.
  - Contents are unchanged: calendar, month stats, the green/red note, `Charts: <folder>`, Back up now. The calendar stays folded on the Chart tab.
  - Card paddings follow `design/mockup/gen2.py` `page_other()`:
    - calendar header 12/4/6 px with `space-between`;
    - four 24×24 glyph-only buttons (13 px);
    - title 13 px / 600, `nowrap`, with a `min-width:0` + ellipsis safety net;
    - days grid 7 × 26 px, padding 0 10, row gap 4;
    - stats 2×2, gap 6, `--soft` cells with radius 8;
    - footer 11 px with a top border.
  - The Chart-tab fold loses its own card border inside the card.
- **Heights:** all 9 `100vh` became `var(--mdh)` = 100vh − 54 px top bar − 28 px Mac drag strip (`.desk` only, applied as body padding). The old `.desk` paddings are neutralised.
- **Responsive:**
  - ≤ 1320 px: icon-only tabs (tooltips keep the names) and no subtitle.
  - ≤ 860 px: the existing phone layout, with a sticky compact top bar.
- **Not changed:** chart engine and LWC workarounds, drawings and their geometry, ICT/Zones/session rules, data and schemas, journal logic, Claude panel, tab contents, every `data-*` hook and handler.

**Superseded build `056793b9…`** (never committed).
- It read the board's "212" as the grid column *including* 12 px padding, so the calendar card was 187 px and the header 165 px.
- The `nowrap` title (≈102 px at 13 px) overflowed 39.3 px across the "›" next-month button. This happened at 1920, 1440 and 1280. The button still worked, but its glyph was covered.
- **Diagnosis:** 4 × 24 px buttons + 102–107 px title > 165 px.
- Evidence: `m3m4/superseded-056793b9/` (`calhdr_m3m4.png` and `.json`; its full run passed every automated check, which is why only the visual review caught it).
- **Fix:** T-7 geometry (Tarun: "Yes, option 1").
- **Title weight:** the board's `<b>` renders at the default 700. At 700, "September <year>" is up to 1.16 px wider than the 106 px slot and would be clipped in 13 of 192 months (2020–2035). At 600 (the lead's "13 px semibold", the spec's title weight) none is clipped, so 600 is used.

**Mac reference.**
- The cloud results (Linux Chrome) aren't comparable, so the same set was first run on M1 `b3bbb910` on this Mac. M1 was extracted from `HEAD` into the scratch folder; the repo file was not overwritten.
- Harness: Playwright 1.60.0 (venv, DECISIONS T-4), Google Chrome 158.0.8127.109 through `executable_path`, Python 3.9.6.
- Fake home outside the repo: `settings/app` = `{folder:"~/SFP Journal", lastBackup:"2026-12-15"}` (T-6).
- The test server ran only under `HOME=<fake home>`. Each script got a reset fake home and a freshly started server. srv/stop/reset were proven to refuse a foreign listener on 8765 (`m3m4/harness_proof.txt`).

**Results.** Level for every row: **browser test (test data), this Mac**. That is the same tier as "cloud application", never "actual Mac".

| Check | M1 on this Mac | Candidate `3ad3a78f` | Result |
|---|---|---|---|
| `mdtabs.py` shell test (9 tabs switch, content, calendar open/folded per tab, fold remembered after reload, month nav, day buttons, Back up now + folder, NY clock, feed pill, 54 px bar, card + gutters, no page scroll, no page errors) | n/a: fails at `.mdname` (no top bar in M1) | **51/51** | pass |
| **Intended test change** in `mdtabs.py`: "left column 212 px" (`#side` width) replaced by "left card 212 px (±4)" + "left gutter 6" + "gutter card→main 6" (T-7). Old 49 checks: 1 replaced by 3 = 51 | — | `m3m4/mdtabs-T7-test-change.diff` | recorded |
| Placement oracle `e2e.py` US500 + EURUSD × 15m/1H/D × load, zoom+pan, resize, panels, Focus, Replay, reload | 0.00 px, 38 checks, 0 errors | **0.00 px**, 38 checks, 0 errors; output identical to M1 except `ready_ms` | pass |
| `tf.py` (1m…M) | reference | byte-identical to M1 | pass |
| `err.py` (feed stopped, corrupt `live.json`, missing file, junk rows) | reference | byte-identical to M1 | pass |
| `empty.py` (no 1-minute prices, no price file, refresh) | reference | byte-identical to M1 | pass |
| Widths 1920/1440/1280/1180/960 (Chart tab) | n/a (M3-only selectors) | card 212 at x=6 at every width, 9/9 tabs fully visible, nav and bar overflow 0, page scroll 0, 0 errors. At 760 the phone layout scrolls 88 px, as before | pass |
| 9 tabs at 1440×900: dark scheme, Inter 4/4 weights, light surfaces, page errors | Week 4 light surfaces (known `.wkev.p1`, M2), others 0; 0 errors | `shots.json` identical to M1 | pass |
| D1 (new): Back up now on the test home (delete today's files, marker, click, `find -newer`) | toast "Backed up to ~/SFP Journal/backups"; new files: `backups/sfp-journal-2026-12-15.json`, `…trades-2026-12-15.csv`, `local-journal/journal-data.json` | same toast, same 3 files; CSV byte-identical; JSON identical except `saved` | pass |
| D2 (new): Week-tab calendar, current month / −1 / +1 / +1 (day, class, text, aria-label, `.mstat`), click on the 10th (`S.view`/`ws`/`day`/`month`) | reference | JSON equal in every field; click → `week` / `2026-12-07` / `2026-12-10` / `2026-12` | pass |
| calhdr (new): card + header at 1920/1440/1280/1180, 13 months each (all 12 names) | M1 1440: title fits; M1 1280: overflows 15.7 px (old 240 px sidebar) | card [6, top+6, 212], gutters L/R/T/B 6/6/6/6, radius 10; title never overlaps (min clearance 0.4 px), ellipsis never triggered, all 4 buttons 24×24 and on top | pass |
| 192-month title sweep (Jan 2020–Dec 2035, 1440) | — | 0 clipped | pass |
| V: left card vs `board-Week-1440.png` (board card x=6, w=212, 6 below the bar) | — | x=6, w=212, 6 px below the top bar (±0) | pass |
| Legacy `tabs.py` (sidebar nav collapse) | pass (collapse 64 / expand 268, fold kept, 0 errors) | stops: timeout on `[data-act="navc"]` | **obsolete by design** (button removed); replaced by `mdtabs.py`; result kept in `candidate-3ad3a78f/tabs.txt` |
| `app/journal.html`, baselines | — | `e371b8db…`, `890332de…`, `304eec7d…` unchanged | pass |

**Evidence:** `docs/market-desk/m3m4/`:
- `m1-mac-reference/` and `candidate-3ad3a78f/`: logs, JSON, 9 tab shots, width shots, calendar crops;
- `superseded-056793b9/`;
- `m3m4-tabs-before-after.png`: combined 9-tab sheet;
- `calhdr-board-vs-candidate.png`: board crop next to the superseded and candidate crops;
- `harness_proof.txt`.

Paths are scrubbed to `<work>`. No CSVs, journal data or test home are included. The harness scripts stay outside the repo (D-P5 pending).

**Effect on the chart width.** The grid column is 224 px. At 1440 the main area is 1216 px: 12 px narrower than the superseded 212 px column, 44 px wider than M1's 268 px sidebar. The Chart-tab chart box is 1114 px at 1440. Placement is still 0.00 px. The Chart-tab grid itself is M5.

**Known and accepted / open:**
- "SFP Journal" is still in `<title>`, toasts and install messages (renaming could create a second app on the Mac).
- The Chart-tab left column holds only the calendar fold and the footer until M9/M10.
- The toolbar Offline/Live pill stays until M7.
- **Dead code (unreachable, harmless):**
  - the `data-act="navc"` handler and the `sfpNavC` read/write;
  - `nb()` (the old nav button builder);
  - the `.brand` / `.nav` / `.navc` CSS.
- **1920:** the spec's 1920 values (left card 286, gutters 8, scaled type) are **not** applied. The same 212 + 6 is used at every width above 860. Lead/Tarun to decide; acceptance size is 1440 (decision I).
- **Under 1100:** the spec's 56 px strip is U11/M6. At 960 the card is still 212.
- **Inside the card,** compared with the board crop:
  - the first day row sits ≈5 px lower (weekday-label line height);
  - today's date is accent text, not a boxed cell;
  - the week highlight shows only on the Journal tab (existing logic).
  - These are styling differences to look at in M2/M13, not geometry.
- **Script docstring gaps from the reviewer**, now covered in the docstring: `.side` padding, the `.desk` overrides, the 1320/860 rules, and the Ask Claude/Month move.

**Not tested:**
- **Trade colours in D2:** the test journal has no trades (the backup CSV is header-only, and `.mstat` is "—/0" in every month), so green/red day colours and non-zero month stats are not compared.
- **Actual Mac** (Tarun's local or installed app, real files, Inter in the installed app).
- **Live cTrader.**
- **M1 baselines for `mdtabs`/`widths`/`calhdr`:** M3-only selectors.

**New SHA-256 `app/market-desk.html`:** `3ad3a78f6241fe927fb8d342ed8ba2eeed1ba40a1a6346f94c5427bc333d22e5` (script `eea31d1e…`).
