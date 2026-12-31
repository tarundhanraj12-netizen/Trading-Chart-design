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

## M2 (F1b): colour integration (Tarun's standing go-ahead, T-11)
**Change script:** `design/build/m2_colours.py`, applied to M3+M4 `3ad3a78f…` (exact-count `R()`, marker `MARKET DESK M2`; the second run exits "M2 already applied"). **New SHA-256: `bb218bca5ede2c488c1f556f9b376b50047c903a7f643c7684dde12cfca9fb07`.**

**What changed (colours only; no geometry, logic, LWC upgrade or stored data):**
- **Tokens:** every CSS colour literal in the chrome is a token. New tokens are `light-dark(<old light literal>, <spec dark token>)` (`--onacc --onup --knob --teal --tealt --red --redt --amb --ambd`), tints use `color-mix()`, so light values are kept. Filled accent controls (`.btn.pri .msg.u .rvg.on .wkr.pick` hints, `.rptag`) use `--accf` with `--onacc` text; filled green/red result pills use `--onup` text. `.wkev.p1` -> `var(--accs)`.
- **LWC (Chart, Chart desk, Charts):** `layout.background` = `--plot`, `textColor` = `--ink-chart`, grid = `--grid`, scale borders = `--line` (read through `MC()`, because `light-dark()` tokens do not resolve in `getPropertyValue`). `.exbox` and `.dk-stage` also use `--plot`. Drawing host ink/bg = `--ink-chart`/`--plot`.
- **U4:** stored drawing colours below 3:1 on `--plot` are painted `#D1D4DC` at paint time. `#131722` swatch shown light, labelled "Ink (shown light on dark charts)", still stores `#131722`.
- **U5 (approved):** I7 verticals .40 -> .81; I6/I8/I9 .10 -> .12 (I9 outline stays decorative, I10 watermark untouched); Z1 .12, Z2 .17, Z8 .09, Z10 .17; Zones blue labels `#5B8CFF` (lines unchanged); P2 stop fill .27 (default strength; a user-set posFill still applies to both).
- **Carry-forward:** `--faint` -> `--mut` only in `.tile.done` "—", out-of-month days in the highlighted week, and out-of-month days on result days.
- **Lead-accepted legibility additions** (needed for "text >= 4.5:1 / lines >= 3:1 on all 9 tabs"; 1, 2, 4 accepted, 3 accepted as revised):
  1. Label text of stored drawing colours below 4.5:1 (purple 3.07, blue 3.95) is painted in the same hue mixed toward `--ink-chart` until 4.5:1; the channel middle line (70 %) likewise to 3:1. Paint time only.
  2. Tag text (`drwTag`/`dkTag`) is white or `#05090E`, whichever is >= 4.5:1 on its fill (white on red/green was 3.6-3.9).
  3. (revised) Dimmed "past" rows/days and inactive impact chips: opacity 1, text `--mut`, subtle `--tint` fill, so they stay visibly dimmer than active/upcoming rows (their text was 2.2-3.5:1 at opacity .45-.6). Impact dots/flag icons are no longer dimmed. Crop: `m2/past-row-before-after.png`.
  4. Chart desk P/D overlay colours moved to the chart palette (`#f23645/#089981/#8B95A5`), because `#c62828/#2e7d32/#546e7a` were 3.1-3.7:1 on the dark plot.
- **Kept as they are (listed):** neutral black shadows/scrims (`rgba(0,0,0,..)`, `rgba(16,24,40,..)`), brand logo gradients and app-icon canvas, candle colours `#089981/#f23645` (audited as is; spec `#12C99B` is M15), drawing palette, fib level colours, event-type colours, ICT range-table `#1cac78/#ff4040`, ICT/Zones orange `#ff9800`, review mini-chart colours, lightbox `#fff` text, dead legacy `exPosSvg`, white `E` on the Earnings icon.
- **No exact token existed, mapped to nearest:** `#26a69a`->`--up`, `#1b7f75`->`--pro`, `#e0301e/#c62828`->`--dn`/`--los`, `#b36200/#b26a00/#f59e0b/#f08a24`->`--warn`, `#2962ff` (chrome)->`--acc`/`--accf`, `#089981` (chrome)->`--up`/`--pro`, `#131722` (tooltips/toasts)->`--soft`, `#7aa2ff`->`--acc`, `#e9eefc/#1f3fbf`->`--accs`/`--acc`, `#808080`->`--mut`, `rgba(124,92,255,.12)`->`--acc` 12 %, `rgba(128,128,140,.35)`->`--line2`, `#fff` knobs/text->`--knob`/`--ink`.

**Results.** Level for every row: **browser test (test data), this Mac.** Base = `3ad3a78f`, run with the same scripts. Evidence: `docs/market-desk/m2/` (`results/`, screenshots, `tests/`).

| Check | Base | Candidate | Result |
|---|---|---|---|
| U5 audit read from the candidate (`u5_audit.py`) | today on dark: 13 FAIL (contrast.json) | 35 items: 33 PASS, 2 decorative (I9, I10), **0 FAIL**, every value equals the approved proposal | pass |
| C scan, 9 tabs 1440x900 (text 4.5 / large 3, lines+icons 3, light surfaces) | 106 problems (text 90, lines 12, light surfaces 4) | **0 problems**, 0 light surfaces, 0 page errors | pass |
| G geometry (ICT all options + Zones + positions + 74 drawings x palette; Chart m15/1H US500+EURUSD, Chart desk), colour/opacity attributes stripped | reference | identical (613/613, 620/620 elements; `G_geometry_diff.txt`) | pass |
| S stored drawings/positions (219 docs incl. 8 x `#131722`) before vs after rendering all 9 tabs | — | byte-identical (sha 76a1e5a396e2c6d6 both), `#131722` still stored | pass |
| U4 paint | `#131722` painted `#131722` | painted `rgb(209,212,220)`; other 7 palette colours unchanged; swatch label "Ink (shown light on dark charts)" | pass |
| `e2e.py` placement | 0.00 px | 0.00 px, output identical except `ready_ms` | pass |
| `tf.py`, `err.py`, `empty.py` | reference | byte-identical to base | pass |
| `mdtabs.py` | 51/51 | 51/51 | pass |
| Widths, D1, D2, calhdr, `shots.py` | reference | identical; `shots.py` Week light surfaces 4 -> 0 (intended: `.wkev.p1`) | pass |
| R: `test_draw`, 3A `s3a s3b v3`, 3B `s3c`, price scale `s2 s2b s3`, `smoke1` (older scripts, path-adapted copies) | reference | output identical to base (ids and timestamps masked) | pass |
| Frozen SHAs | — | journal `e371b8db…`, baselines `890332de…`, `304eec7d…` unchanged | pass |

**Known limitations**
- Studies tab shows a white iframe page (`{"error": "not found"}` on test data, also in the base). It is outside the DOM scan; the scan cannot see it. Its content is not colour-integrated here.
- LWC canvases cannot be scanned; their colours are checked by the option values and screenshots, the U5 audit covers the overlays.
- The ICT watermark and box outline are below threshold by decision (D, E); the scan reports 6 watermark texts as decorative.
- Not tested: actual Mac app (Inter, drag strip), light theme (kept reversible only by design), 1920 width, Review/Insights with states beyond test data, the Chart-desk dialogs and popovers open (hover/menus), live-feed states.

**M2 revision after lead review (addition 3):** new SHA `bb218bca…fb07`. Re-test (browser test, test data, this Mac): contrast scan 9 tabs 0 problems (0 light surfaces, 0 errors), `mdtabs.py` 51/51, 9 tab shots re-taken. e2e/G/S/R not re-run: the revision is CSS colour/opacity only (6 rules), geometry and logic untouched.

## M5 (F3): Chart-tab grid at the 1440 board sizes
Patch script: `design/build/m5_grid.py`, applied to `bb218bca` (M2 HEAD `2cf7704`). New SHA-256 of `app/market-desk.html`: `682026ee8e3bb9b23c00cd262fe1436ca878315eca1992918ad0d799e903164a`. Frozen SHAs unchanged (journal `e371b8db`, baselines `890332de`, `304eec7d`).

**What changed** (Chart tab only; `execHtml` containers and CSS): `.exw2` is a grid, 6 px gutters, rows toolbar 48 / chart row / bottom 190, columns main + right 290. Rail 44 + 6 gap + chart card. Left column unchanged (212 + 6, M3+M4). The 1440 values apply at every width above 860 px (1920 values: M16, T-10).
**Region content before M7-M14:** toolbar row = existing toolbar; rail slot = the existing rail node stretched to 44 x full height; chart card = existing `.exbox` mounted by `exMount` (unchanged); right column = existing Panels aside (Session rules, Be active, Zones), unchanged inside; bottom panel = **interim: empty until M14 (lead T-13)**, a bordered card with no text and no controls; the area under the right column stays empty until M13.
**Panels toggle** (button, `]`, `sfpExSide`): kept; shows/hides the right column; default is now open (only a stored explicit off keeps it closed). The e2e "panels open" step now toggles open -> closed, so its label flips: both states are measured (0.00 px) across the load and panels steps. Retired in M11.
**Focus:** logic unchanged; CSS drops the grid to one full-window cell and hides the bottom panel. **Not changed:** chart engine, overlays, drawing geometry, logic, other tabs.

**Measuring:** the test build runs in the Mac `.desk` shell, which has a 28 px drag strip above the top bar. V is measured at viewport 1440x928 (strip + 1440x900 app area), tops relative to the top bar. One literal 1440x900 viewport run for reference: chart card 864x556, plot 800x526 (28 px shorter, as expected).

| V region (1440x900 app area) | board | app | delta |
|---|---|---|---|
| top bar | 54 high | 54 | 0 |
| left | 212 x 834 | 212 x 834 | 0 |
| toolbar row | 1210 x 48 | 1210 x 48 | 0 |
| rail | 44 x 584 | 44 x 584 | 0 |
| chart card | 864 x 584 | 864 x 584 | 0 |
| plot (LWC paneSize, excl. scales) | 796 x 554 | 800 x 554 | +4 w (at the +-4 limit; LWC auto price-scale width 64 vs 68; engine untouched) |
| right | 290 x 584 | 290 x 584 | 0 |
| bottom | 914 x 190 | 914 x 190 | 0 |

| Check | Result | Level |
|---|---|---|
| V (above) | pass; plot at the +-4 limit | browser test (test data) |
| Focus on/off (key, button + Esc): boxes, logical range, price range | identical | browser test (test data) |
| e2e placement, US500+EURUSD m15/h1/d1 | 0.00 px everywhere (load, zoom+pan, resize, panels, Focus, replay, reload) | browser test (test data) |
| G: overlay + drawing SVG dumps, 5 views (base box forced to 864x584 so plot is identical) | identical (613/613/620/620/620 nodes); S stored drawings identical | browser test (test data) |
| tf, err, empty | identical to base except toolbar height 40 -> 48 (intended) | browser test (test data) |
| mdtabs 9 tabs | 51/51, same as base; shots metrics identical | browser test (test data) |
| test_draw, s2, s3, s3a, s3b, s3c, smoke1 | no errors; only layout-dependent numbers differ (pane height, click points, drag prices, Chart text length) | browser test (test data) |
| s2b, v3 | **obsolete assumptions** (default Panels off; hard-coded click x beyond the narrower chart): failed in the unmodified scripts (kept: `results/s2b_cand.txt`, `v3_cand.txt`). Replacements `t/m5/s2b_m5.py`, `v3_m5.py` set `sfpExSide` to explicit off: identical to base except layout numbers, toolbar 48, random id | browser test (test data) |

**Known limitations / untested:** phone layout (<= 860 px) hides the bottom card, untested; widths other than 1440/1920 and 1500 (s2b) not measured; 1920 uses 1440 values (M16); right-column text is cramped at 290 px (content unchanged until M12/M13); Studies is an iframe. Evidence: `docs/market-desk/m5/` (main sheet `shots/m5-chart-board-before-after.png`: board, after, before, Focus after).

## M6 (F3): independent collapse of the left, right and bottom panels
Patch script: `design/build/m6_collapse.py`, applied to `682026ee` (M5 HEAD `9028b74`). New SHA-256 of `app/market-desk.html`: `4d38161e5d827d585225943c2488bbd0209ebf0769016c168597bbdcc1a52f52`. Frozen SHAs unchanged (journal `e371b8db`, baselines `890332de`, `304eec7d`). Evidence: `docs/market-desk/m6/` (`results.md`, `logs/`, `tests/`, `shots/`).

**What changed** (Chart tab only; markup, CSS and three click handlers; every change goes through the existing `render()` path, so `exMount` re-attaches the same chart box and the existing `ResizeObserver` / LWC `autoSize` resizes the chart; no new resize code):
- **Left column -> 56 px strip** (shell grid column 68 = 56 + 2 x 6 gutters). Key `sfpExL` (`"1"` = collapsed). Collapse chevron (`<<`) at the top right of the left card; `>>` expands.
- **Right column -> 40 px strip** (full height down to the bottom, as the boards). The existing Panels toggle (toolbar button, `]`, key `sfpExSide`) is now this collapse (T-14). A stored `""` = right-collapsed (unchanged meaning); anything else = open. A chevron (`>`) at the top right of the panel and `<` on the strip call the same action as the toolbar button.
- **Bottom panel -> 36 px bar**. Key `sfpExB`. Chevron at the right end of the card (`v` open, `^` collapsed), as the boards.
- All three independent, each with its own key; first launch all open (decision H).
- **Interim strip contents (T-14, only features that exist today; every control has a native `title` tooltip):** left strip = expand, Calendar (re-opens the column with the calendar fold open, the existing `sfpSideCal` fold), Back up now (the existing `backup` action; tooltip carries the last-backup date and folder). Right strip = expand only. No MARKETS / FLOW / LINKS (M9, M10) and no Context / Drawings / Layers / Today's Focus icons (M11 to M13). The bottom bar has the chevron only (content comes in M14).
- **Focus** is unchanged logic; the three flags are untouched by it and the grid rules for `focus` win over the new classes.
- **Not changed:** chart engine, overlays, drawings, logic, stored data, other tabs.

**Narrow windows (spec 7) NOT implemented; deferred to M16 (reported to lead).** "Under 1280 the right column becomes an overlay opened from a toolbar button" and "under 1100 the left column becomes the 56 px strip" need state logic (a default-collapsed rule per width and a `matchMedia` re-render for the left strip markup), not CSS alone. Behaviour below 1440 is as in M5 (grid kept above 860 px; phone layout hides the bottom card).

**Plot sizes (T1, 1440x900 app area; limit +-4):**

| L R B | board | expected | app (US500) | delta | app (EURUSD) | delta |
|---|---|---|---|---|---|---|
| 0 0 0 | Desk-1440 | 796x554 | 800x554 | +4 x 0 | 794x554 | -2 x 0 |
| 0 0 1 | Desk-1440-collapsed | 796x708 | 800x708 | +4 x 0 | 794x708 | -2 x 0 |
| 0 1 0 | Desk-1440-right | 1046x554 | 1050x554 | +4 x 0 | 1044x554 | -2 x 0 |
| 0 1 1 | Desk-1440-both | 1046x708 | 1050x708 | +4 x 0 | 1044x708 | -2 x 0 |
| 1 0 0 | U11-left | 952x554 | 956x554 | +4 x 0 | 950x554 | -2 x 0 |
| 1 0 1 | U11-left-bottom | 952x708 | 956x708 | +4 x 0 | 950x708 | -2 x 0 |
| 1 1 0 | U11-left-right | 1202x554 | 1206x554 | +4 x 0 | 1200x554 | -2 x 0 |
| 1 1 1 | U11-all | 1202x708 | 1206x708 | +4 x 0 | 1200x708 | -2 x 0 |

Widths carry M5's +4 (LWC auto price-scale width), at the limit; heights are exact.

| Check | Result | Level |
|---|---|---|
| T1-T7 in all 8 states x (US500, EURUSD) x (15m + one rotated timeframe: 5m, 1H, D, W, M all covered) = 32 combinations | all pass (T3 0.00 px at load and after a 1180x760 resize; T5 no overlap/clip/off-screen, right panel scrolls on purpose; T6 drawing bar clear of legend, price scale, panels; T7 Focus restores flags, boxes, plot, ranges) | browser test (test data) |
| T4 reload in each state | same 3 flags (and keys) and plot | browser test (test data) |
| T8 strip tooltips (6 states with a strip) | every strip control has a `title`; no tooltip element over the chart after hovering the strip; a trend line is started and finished at once, then deleted. **Native OS tooltips are not in the DOM, so Playwright cannot see them; only the DOM-level conditions are proven** | browser test (test data) |
| S1 (36 paths from all open), S2 (36 paths from all collapsed) | 216 steps each, 0 failures; T1/T3/T5 at every step | browser test (test data) |
| S3 200 seeded toggles + reload | 0 failures; final reload T4 ok | browser test (test data) |
| S4 Replay running / drawing selected / mid-drag | Replay keeps its bar, selection and bar survive, drag completes cleanly (stored = memory, no leftover drag state). Note: the dragged drawing ends under the pointer in the new layout (time shifts with the width change) | browser test (test data) |
| S5 toggle, timeframe/asset change, toggle back | 0 failures, 0.00 px | browser test (test data) |
| G overlay + drawing SVG dumps (5 views) vs M5 | byte-identical; S stored drawings byte-identical (76a1e5a3...) | browser test (test data) |
| V + Focus (`layout.py`), mdtabs 9 tabs | identical to M5 (800x554 plot, regions 0 delta); 51/51, no page errors | browser test (test data) |
| tf, err, empty, test_draw, s2, s3, s3a, s3b, s3c, smoke1, shots | output identical to M5 | browser test (test data) |
| e2e US500+EURUSD m15/h1/d1 | 0.00 px everywhere; only `ready_ms` differs | browser test (test data) |
| s2b_m5, v3_m5 | identical to M5 except layout-dependent numbers (s2b: Focus `from` 779.6 -> 776.4 because the right panel now starts as a 40 px strip, not absent; v3: random ids) | browser test (test data) |

**Known limitations / untested:** narrow-window rules (above); 1920 (M16); native tooltip rendering; strip contents are interim (T-14); the bottom bar and right strip show only a chevron until M11 and M14; tests ran at 1440x900 only (plus a 1180x760 resize for T3); Studies is an iframe; real Mac app not tested.

## M7 (F5): the Chart-tab toolbar row as separate cards
Patch script: `design/build/m7_toolbar.py`, applied to `4d38161e` (M6 HEAD `db8455c`). New SHA-256 of `app/market-desk.html`: `c860fe24b00dcb23fe6d3fe2305c16e6ddf7fee819efd7f0ca44c7b4097d294a`. Frozen SHAs unchanged (journal `e371b8db`, baselines `890332de`, `304eec7d`). Evidence: `docs/market-desk/m7/` (logs, shots, tests).

**What changed** (Chart tab toolbar markup + CSS; four tiny state/handler edits; no chart engine, overlay, drawing, logic, other-tab or stored-data change):
- Asset `<select>` -> asset button (symbol, "cTrader CFD", chevron, 176 x 48) opening a list. Each row is the existing `data-exsym` switch (the same handler the pick pills used). The existing `change` listener for the old select is left in place (harmless).
- Timeframes: one segmented card, all 8 (`data-extf`, active = accent fill).
- Price scale card (`Auto`/`Manual`, existing menu `exScHtml`: Auto, Fit visible / week / trading day / London / New York, Reset). `exPsUi` now writes the label into its own span (was the button's first text node).
- Replay, ICT, Zones, Layers (icon), Undo, Focus cards. ICT and Zones open the existing rows of the Layers panel on their own (`exLayHtml("ict" | "zn")`); the Layers icon still opens the whole panel unchanged. Same toggles, same state, two ways in.
- Undo card calls the existing `dkUndo()` (new `data-act="exundo"`), exactly what Cmd/Ctrl+Z does.
- Spec "Buttons": surface.2 fill, border.strong, radius 8, hover +4% white, active accent.soft + accent text, 2 px accent focus ring. Heights are the board's (40 buttons / 48 asset and Focus), not the spec's 32 (the board and spec disagree; board wins for V).
- Menus (asset list, scale, ICT, Zones, Layers, "...") share the existing "one open at a time, close on outside click / Escape" rules (`S.exAs` added next to `S.exLay/exSc/exMore`; ICT and Zones reuse `S.exLay` with the values `"ict"` / `"zn"`).
- Below a 1180 px container the Replay / ICT / Zones text labels hide (icons stay) so the row keeps one line at a 1280 window. (The old `max-width:1440px` rule that hid the Replay label is gone.)

**Mapping: old control -> where it is now**

| Old control | Now |
|---|---|
| Asset `<select>` | Asset button + list (`exas`; rows `data-exsym`) |
| Starred pick pills ("USOIL SHORT", "US100 SHORT", with session dot) | Merged into the asset list: starred first, star, session dot (suggested London / NY), LONG / SHORT bias tag, tick on the current asset. One extra click vs a pill. The list does not start loading price files for assets the old toolbar did not load (checked: err / empty tests) |
| 8 timeframe buttons | Segmented card, same `data-extf` |
| "Auto ▾" price-scale button + menu | Price-scale card (icon, Auto/Manual, chevron), same menu and Alt+R |
| "Layers ▾" | Layers icon card, whole panel unchanged |
| (no separate ICT / Zones menus existed: they were rows inside Layers) | ICT ▾ and Zones ▾ cards show those rows; Layers still has them |
| Replay (⏪) | Replay card (`exreplay`), Shift+arrows unchanged |
| Refresh ↻ | Icon card, right side, `exrefresh` |
| Status note ("No 1-minute prices yet", "Weekend...", "No cTrader prices for X", "Loading prices...") | Kept, same place (fills the gap before the right-hand cards) |
| Toolbar Offline / Live / Replay pill (`#exLive`) | **Removed.** Top-bar pill (`mdFeed()`) is the same state from the same `LV` / `EX.rp`: both give Offline (+ last time), Replay; verified in all three states. Wording differs only for Live: toolbar "● Live", top bar "Live · cTrader" |
| "⋯" More (remove this asset's fibs) | Icon card, right side, unchanged menu |
| Compare / Memory slots (`.exslots`, aria-hidden, empty) | Kept (empty, `display:none` while empty) |
| Focus ⤢ | Focus card, far right, `exfocus`, F key |
| Panels ⟩ toggle | **Removed from the toolbar.** Since M6 the right panel has its own collapse chevron / strip button (`exside`) and the `]` key is unchanged |
| (no Chart-tab toolbar undo existed; rail undo button + Cmd/Ctrl+Z) | New Undo card -> `dkUndo()`. Rail undo button kept |

**V (1440, toolbar boxes, x / width; board = pixel edges of `board-Desk-1440.png`, +-1 px):** asset 224/176 vs 224/176; timeframes 408/286 vs ~408/287; Auto 702 vs 703; Replay 807 vs 808; ICT 905 vs 905; Zones 1001 vs 1002; Layers 1115 vs 1116; Undo 1338 vs 1338; Focus 1386 vs 1386; all y/heights equal (asset 60/48, buttons 64/40, timeframes 67/34, Focus 60/48). Worst delta 1.3 px. Not on the board and added: refresh (1242) and "..." (1290) cards. Note: a re-render of `gen2.py` with the machine's own font gives card widths 2-3 px narrower and Layers at 1106 (8 px off); the PNG is the reference used here. Board asset flag icon is not drawn (no flag art in the app; M9).

**Results (all `browser test (test data)`, 1440x928 viewport = 1440x900 app area, fake home, 8765 test server only)**

| Check | Result |
|---|---|
| Every control exercised: `ctrl.py` runs 55 actions in base (`4d38161e`) and candidate and compares a state snapshot after each (sym, tf, bars, price-scale mode and range, visible range, replay time / bar count / playing, Layers / ICT stores, Drawings flag, Focus, undo history, drawing SVG size, right panel) | **55 / 55 snapshots identical.** Covers: asset switch x3 (13 rows both), 8 timeframes, Auto + all 6 Fit items + Reset, axis drag then menu Auto, Alt+R, Replay pick / start / step fwd x2 / back / Shift+Right / Shift+Left / play / pause / exit / toggle, ICT toggle + ICT setting + back, Zones toggle + All zones + back, Layers: Drawings, Positions, ICT, draw a line then Undo button, Cmd+Z, refresh, "..." menu (fib-clear item present), Focus by button / Escape / F, `]` twice, menus close on Escape and on outside click |
| Feed pill equivalence | Offline: `Offline` = `Offline`; Replay: `Replay` = `Replay`; forced Live: top bar "Live · cTrader" (toolbar text did not redraw in that forced test, same `LV` source) |
| V +-4 px | pass (worst 1.3 px) |
| e2e US500, EURUSD m15 / h1 / d1 | 0.00 px everywhere; only `ready_ms` differs from M6 |
| mdtabs | 51 / 51, 0 page errors |
| tf, err, empty, shots, test_draw, s3a, s3b, s3c | output byte-identical to the M6 run |
| layout (V + Focus), geom (G / S) | identical to M6 (800x554 plot; stored drawings unchanged) |
| s2, s3 | identical after removing the " ▾" from the price-scale label (intended) |
| s2b_m5 | identical except the label, and the **"3 future buttons" probe: 48 / 48 -> 48 / 102 at 1500 and 1280** (see limitations) |
| v3_m5, smoke1 | v3: random id only; smoke1: Chart view text length 2945 -> 2822 (toolbar wording) |
| T1 + T5 (+T2, T3, T4, T6, T7, T8) in states 000 and 111, US500 / EURUSD, 4 combos each (`matrix_sub.py`) | all pass; plots 800x554 / 1206x708 as M6; no toolbar overlap, every control inside the row; stored data identical |

**Intended test changes** (`docs/market-desk/m7/tests/intended_test_changes.diff`; assertions kept; copies of the old tests live in `t7`, base results come from the existing M6 run of the same SHA):
1. Every `pg.select_option("[data-exsel]", X)` (18 files) -> open the asset list and click the row (`[data-act="exas"]`, `[data-exsym="X"]`), then move the mouse off the chart (the open list leaves the pointer on the chart and the legend would show a hovered bar).
2. `old/s2.py` step 10: the conditional click on a `US100` pill now opens the list first (the pill no longer exists).
3. `err.py`: the "toolbar:" text reads the top-bar pill (`#mdFeed span`) because the toolbar pill is gone.
4. New: `m7/ctrl.py` (+ `compare.py`), `m7/vshot.py`, `m7/matrix_sub.py` (matrix at 000 / 111 only).

**Known limitations / for the lead**
- **Room for the future Compare / Memory slot buttons.** At the board's 1440 layout the row is full by design; with three extra buttons the row wraps to two lines (102 px) at 1500 and 1280 where M6 stayed at 48. The 3-button probe in `s2b_m5` is informational; whoever builds those slots needs a decision (shrink, hide labels earlier, or a second row).
- Narrow windows (< 1280, spec 7) still M16. Below a 1180 px container only the text labels hide; the row wraps instead of overlapping.
- The asset list is two clicks where the pills were one. Starred assets are on top and tagged; the watchlist (M9) is the quick way later.
- Asset button has no flag icon; Layers popup right-aligned to its button so it stays on screen.
- Not tested: 1920; native tooltip rendering; touch; light theme (dark only).

## M8 (F6): the Chart-tab drawing rail as an attached card
Patch script: `design/build/m8_rail.py`, applied to `c860fe24` (M7 HEAD `d3b036f`). New SHA-256 of `app/market-desk.html`: `c92f8c7776f50bfe2d92e2289919ddcc5c0802a4f1d614b5b7089885573c7bab`. Frozen SHAs unchanged (journal `e371b8db`, baselines `890332de`, `304eec7d`).

**What changed** (the `.exrail` node: `drwRail` markup order/separators + icon set, and CSS; no tool, engine, overlay, drawing-geometry or stored-data change):
- The rail is a card as on the board: `--card` fill, 1 px `--line` border, radius 10, 44 px wide, full chart height (224,114 / 44 x 584 at 1440, identical to the board), 8 px top padding, 2 px gap. It was already a separate 44 px column since M5; M8 restyles it.
- Tool buttons 32 x 32, radius 8, 16 px icons (1.5 px stroke, round caps), `--ink2` ink; hover +4% white; active = accent.soft fill + accent ink; 2 px accent focus ring.
- Groups with 20 px hairline separators, as on the board: pointer | trend-line group | rectangle, Fibonacci, long/short | range tools, text | magnet, hide, undo, delete selected, remove all. Render order only (`drwRail` draws the same 6 `DT_GRP` groups, rectangle/channel group before Fibonacci). 12 buttons + 4 separators, so the last button lands where the board's last one does.
- Flyout carets kept (the small corner triangle on a group button, restyled 9 px for the 32 px button); flyout panel re-skinned (card fill, `--line2` border, radius 10). Opens to the right of the rail over the chart, as before.
- The Chart desk tab's rail (same `drwRail`) keeps its own icons, order and separators: the new behaviour applies only when the rail node is `.exrail`.
- `drwBar` and `exBarPlace`: **no change needed.** The bar lives in the chart card (the rail is outside it), and stayed clear of the legend, price axis, time axis, toolbar and panels (below).

**Icon substitutions.** From the board's set (`design/mockup/build.py IC`): pointer, trend line, ray, horizontal line, rectangle, Fibonacci, long and short (both use the board's `pos` icon, the label tells them apart), price range (the board's `measure`), text, magnet, hide (`eye`), remove all (`trash`), undo. **No board equivalent, current icon kept (scaled to 16 px):** extended line, horizontal ray, vertical line, arrow, channel, date range, delete selected (also the lock icon in `drwBar`, unchanged). The board's "..." (more) button is **not** added: nothing is hidden, so it would be a dead control (spec: "for anything that doesn't fit").

**V (1440, vs board-Desk-1440 gen2 geometry):** rail card 224,114 / 44 x 584 vs 224,114 / 44 x 584 (0 px); first tool (pointer) 230,123 / 32 x 32 vs 230,123 (0 px); last tool (remove all) 230,541 vs 230,541 (0 px); separators 20 x 1 at x 236. Chart card moved 0 px (274,114 / 864 x 584).

**Results (all `browser test (test data)`, 1440x928 viewport = 1440x900 app area, fake home, 8765 test server only; logs in `docs/market-desk/m8/logs/`)**

| Check | Result |
|---|---|
| Every tool draws: 15 tools (6 group leads and every flyout item) each create 1 drawing/position, select it, show `drwBar`, and delete via the rail "Delete selected" (`rail.py`) | pass for 14. `text`: created, selected, bar shown; after the text is committed (Enter) nothing is selected, so "Delete selected" has nothing to delete: **identical in base** (diagnosed with a probe; existing behaviour, not changed) |
| Rail state snapshot base (`c860fe24`) vs candidate (all drawings, selection, bar, magnet, hide, undo, clear prompt) | identical apart from the `made` timestamp on long/short |
| Magnet, hide toggle on/off; undo; clear opens its prompt | as base |
| `drwBar` clear of legend, price axis, time axis (inside chart card), toolbar, panels, rail: all 8 M6 states x US500 / EURUSD x 15m + a rotating 2nd TF (`m6/matrix.py`, T6) | 32 / 32 true |
| Matrix T1 (plot sizes), T2, T3, T4, T5, T7 (Focus), T8 in all 8 states | all pass; stored data identical; 0 page errors |
| e2e placement US500, EURUSD m15 / h1 / d1 | 0.00 px everywhere (output identical to M7 except `ready_ms`) |
| G (`geom`) / S stored drawings | identical to M7 |
| V rail card + first / last tool within +-4 px | 0 px (above) |
| tf, err, empty, mdtabs (51 / 51), shots, test_draw, s2, s2b_m5, s3, s3a, s3b, s3c, smoke1, layout | output identical to the M7 run |
| v3_m5 | identical except the random id of the stored text drawing |
| `ctrl.py` (55 toolbar actions, state snapshot after each) | 55 / 55 identical to the M7 candidate run |

**Tests added** (`docs/market-desk/m8/tests/`): `rail.py` (every tool + flyout shots), `vrail.py` (V), `side.py` (before/after composer), `run_m8.sh` (M7 runner + matrix, ctrl, rail), `ctrl.py` (M7 copy, writes to `m8`). Screenshots: `docs/market-desk/m8/shots/` (`rail_board_before_after.png`: board / before / after; `fly_{trend,rect,long,prange}_before_after.png`; `chart_tab_after_M8.png`).

**Known limitations**
- The trend group's lead button shows the last-used tool of that group (existing `DRW.grp` behaviour), so after a session it may show the arrow's current-style icon rather than the board's trend icon.
- Flyout items in the trend / channel / date-range groups mix board-set icons and current ones (see substitutions).
- The flyout opens over the chart legend area (as before).
- Not tested: 1920; light theme (dark only); touch; the Chart desk tab's own rail was only covered by the existing R tests (it keeps its old icons).

**Draft commit message**
```
M8 (F6): drawing rail as an attached card (44 px card, 32 px tools, 16 px board icons, grouped)

Chart-tab rail restyled as a card as on board-Desk-1440: card fill/border/radius 10,
32 px tool buttons, 20 px group separators, flyout carets, accent active state,
16 px line icons from the board set (tools without a board equivalent keep their icon).
Render order/separators and CSS only: drwRail click logic, drwBar/exBarPlace, DT, DT_GRP,
DT_PAL, drawing geometry and stored data unchanged. Chart desk rail unchanged.

Tests (browser test, test data): every tool draws/selects/shows drwBar/deletes (state identical
to base); drwBar clear in all 8 M6 states on US500+EURUSD (32/32); e2e 0.00 px; G/S identical;
V rail card and first/last tool 0 px vs board; R identical to M7; ctrl 55/55; mdtabs 51/51.
app/market-desk.html sha256 c92f8c7776f50bfe2d92e2289919ddcc5c0802a4f1d614b5b7089885573c7bab

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
```

## M9 (F3): the MARKETS watchlist (expanded card and collapsed strip)
Patch script: `design/build/m9_watchlist.py`, applied to `c92f8c77` (M8 HEAD `81c2972`). New SHA-256 of `app/market-desk.html`: `ad02d55b3378ec7725299bb02df7c8c48e653198222f0de0ad18338f8bf26576`. Frozen SHAs unchanged (journal `e371b8db`, baselines `890332de`, `304eec7d`). Diff vs M8: 72 insertions, 2 deletions (the two `return` lines of `exLStrip` and `sideHtml` that gain one call each). Evidence: `docs/market-desk/m9/` (`logs/`, `shots/`, `tests/`).

**What changed** (Chart tab left column only):
- **Expanded:** a MARKETS section at the top of the left card (header "MARKETS", then one row per `assets()` entry; 11 on the default list, 13 in the test home, see below). Row = flag badge, symbol, Tarun's weekly bias mark, last price, % change. The current asset has the `select.row` fill and the 2 px accent bar. Calendar fold and footer stay below until M10.
- **Collapsed strip (M6):** MARKETS label (9 px) and one 44 x 32 row per asset: flag, short code (9.5 px, 600), bias mark top right (short = down mark `#FF5C66`, long = up mark), native tooltip with symbol, price, change and bias. The list scrolls inside the strip (scrollbar hidden), so rows are never clipped; Calendar and Back up now stay pinned below.
- **Click:** every row is a `data-exsym` button, so it runs the existing delegated handler of the M7 asset list. No new click code.
- **Data (no new loads):** price = last close of the cached 15m series `DK.data[a].m15` (live candles reach it through `lvMerge`); % change = that price against the previous trading-day close in the cached D1 series (day buckets as `lvMerge`: `floor((t+25200)/86400)`). An asset with no cached data shows a neutral "—" (no change text). The card itself loads nothing. A 1.5 s timer refreshes the visible numbers in place (text only, no `render()`), so live ticks and background loads show.
- **Background fill (lead T-17):** the same timer (`mdWlFill`) loads the not-yet-cached watchlist assets, **one at a time, in idle time** (`requestIdleCallback`), through the EXISTING loader `dkLoadData` (same 5 CSVs per asset: 15m, 5m, 1m, 4H, D1, same cache `DK.data`; the loader has no partial mode, so no smaller set was possible). It starts only when the chart has painted (`EX.bars.length>0`), the current asset is cached and not loading, no Replay is running and the Chart tab is the view; it never starts while another asset (or the current one) is loading, and skips if the tab changes before its idle slot. Assets with no files are remembered (`MDWF`) and keep the dash, with no page error and no retry. No `render()` is triggered by a fill.
- **Build dependency:** `m9_watchlist.py` reads the flag SVGs from `design/mockup/build.py` and `design/mockup/gen2.py` at build time. Both are committed.
- **Bias:** `(plans(weekOf(nyToday()))[a]||{}).bias`, the same value the Chart tab and the asset list use. long = up mark, short = down mark, wait / empty = no mark. Never derived from price.
- **Not changed:** chart engine, overlays, drawings, plans / bias logic, session rules, stored data, other tabs.

**Substitutions / decisions**
- **Flags:** the board's SVG flag set (`design/mockup/build.py` + the extra flags in `gen2.py`) is embedded as is: US, EU, GB, JP, AU, OIL, AU (Australia), CH, CA, NZ, DXY. The index badges (500 / 100 / 30) are the board's. A custom asset not in that set (e.g. GER40 added on the Week tab) gets a neutral two-letter circle badge instead of a flag.
- **"+" button of the board: not drawn.** The only add-asset action lives on the Week tab (`data-act="addasset"` inside its own edit state); nothing on the Chart tab can add an asset, so a "+" would be a dead control.
- **Short codes** (strip, as `gen2.py`): US500 = 500, US100 = 100, US30, XAUUSD = XAU, USOIL = OIL, EURUSD = EUR, USDxxx = xxx (JPY, CHF, CAD), other XXXUSD = first 3 letters; custom assets = first 3 letters.
- **Collapse chevron** (`lcb`, unchanged since M6) sits where the board's "+" is; it was not moved.
- **Price decimals** follow the asset's own data (`D.dec`): USOIL shows 78.208 where the board mock shows 78.21.
- **Asset count:** the test home's asset list has 13 entries (the default 11 plus USDCAD and DXY), so 13 rows are shown there. All 13 fit at 1440x900 without scrolling (card 413 px of 834).

**Which assets show data in the test home:** all 13 (every asset has data files there). Opening the Chart tab (US500) shows USOIL, US100 and US500 at once only if already cached; the other rows fill in one by one within about 15 s of the first paint (22 s wait used for the shots). Assets without files keep the dash (`nodata.py`: GBPUSD 15m file moved away, row stays dash, requested once, no page error, the other 12 rows filled).

**Cost of the background fill (`timing.py`, 5 runs each, fresh page per run, test server on this Mac):**

| | base `c92f8c77` | candidate |
|---|---|---|
| time to first chart paint (reload to `EX.bars>0`), runs | 802, 662, 862, 690, 949 ms (median 802) | 553, 523, 613, 546, 630 ms (median 553) |
| e2e `ready_ms` (6 values) | 54 84 55 66 51 51 | 57 81 53 68 67 54 |
| CSV reads per run | 39-44 | 89-94 (+50 = 10 assets x 5 files) |
| CSV bytes per run | 11.7-12.0 MB | 14.3-14.5 MB (+2.6 MB) |
| extra request paths (net log) | - | 50, all `readFile` of `<code>_{15m,5m,1m,4H,D1}_ET.csv` in `data_live`; no other URL, no new format |

The current asset is not slowed: candidate paint was not slower than base (the candidate runs ran second, so file-cache warmth may help it; the point is no slowdown beyond noise). `ready_ms` is within noise. Extra cost = 50 file reads / 2.6 MB per Chart-tab open, spread over about 15 s, plus each cached asset being merged by `lvTick` every second while live (existing behaviour for cached assets).

**D (source cross-check; `watch.py`)**
- 13 / 13 rows (price text, % text, bias) equal values recomputed in the test from `DK.data` (own implementation of last close and previous D1 close) and the stored plan `S.weeks[weekOf(today)].plans`. After the background fill all 13 rows have data (every asset that has files shows price + change; assets without files keep the dash).
- Week tab cross-check: for every asset the Week tab's bias button (`data-wbias`) equals the row's mark (13 / 13); S.ws is the current week.
- Bias edit on the Week tab (US30 none to long, US500 short to none): the card shows US30 long / US500 no mark; the strip shows the long mark; US500 set back to short: strip mark colour `rgb(255,92,102)` = `#FF5C66`.
- Live in-place refresh: changing the cached last close of US500 updates the row text within 1.5 s with 0 extra `render()` calls.
- 58 PASS lines, 0 fail (`logs/watch.txt`).
- **Request log** (`net_base.json`, `net_cand.json`; every POST body, `live.json` excluded, Chart tab opened on US500, 16 s): base 33 distinct requests / 62 total; candidate 83 distinct / 109 total. All 50 extra paths are `readFile` of the 5 loader CSVs of the 10 other assets; the 33 base requests are all still present. (This replaces the first-build comparison, which was identical by design before T-17.)

**Click (`click.py`):** for all 13 assets, a watchlist row gives the same state snapshot as the M7 asset-list row (symbol, timeframe, bar count, visible range, price range, legend, scale, stored selection keys, drawing SVG size, localStorage `sfpExSym`/`sfpExTf`, menu flags), in the expanded state (13 / 13 identical) and in the strip state (13 / 13 identical). Replay / fib state reset as the list does (same handler).

**V (1440x900 app area, vs board-Desk-1440 / board-U11-left; `vwl.py`; board numbers from `gen2.py`, limit +-4 px):**

| Item | Board | App | Delta |
|---|---|---|---|
| Left card | 6,60 / 212 wide | 6,60 / 212 wide | 0 |
| Header (14 + 24 + 8) | first row top 107 | first row top 107 | 0 |
| Rows (all 13) | top 107 + 28 i, x 13, 198 x 28 | same | 0 |
| Row columns | icon 18, name 42, price right 162, change right 206 | same | 0 |
| Fonts | 12 / 12 / 11 | 12 / 12 / 11 | 0 |
| Selected row | `#11263C` | `#11263C` | 0 |
| Strip card | 56 wide | 56 wide | 0 |
| Strip rows (all 13) | first top 120, 44 x 32, pitch 34, x 12 | same | 0 |
| Strip code / flag / label | 9.5 px / 16 (14 first flag of a pair) / 9 px | same | 0 |
| Strip at 560 px high | scrolls, never clips | list scrolls to the last row inside its box; Back up now still visible | n/a |

Screenshots (`shots/`): `left_expanded_board_before_after.png` and `left_strip_board_before_after.png` (board / before M8 / after M9), `chart_tab_after_M9.png`, `chart_tab_strip_after_M9.png`. The board lists US500, USOIL, US100, XAUUSD first; the test home lists assets in its own settings order (EURUSD first), so rows differ in order only.

**R (all `browser test (test data)`; logs in `logs/`; compared with the M8 logs of the same base `c92f8c77`):**

| Check | Result |
|---|---|
| layout (V + Focus), geom (G / S), mdtabs (51 / 51), e2e (US500, EURUSD m15 / h1 / d1), tf, empty, matrix (8 states T1-T8), ctrl (55 toolbar actions), rail (every tool), shots, test_draw, s2, s2b_m5, s3, s3a, s3c, smoke1 | output byte-identical to the M8 run (e2e: `ready_ms` ignored) |
| e2e placement | 0.00 px everywhere |
| err | **line 4 differs (obsolete precondition, replaced; see below)**; all other lines identical |
| s3b, v3_m5 | identical except the scrubbed path text in s3b and the random id of the stored text drawing in v3_m5 |
| M6 matrix T1 / T5 in states 100 and 000 (inside the 8-state matrix) | pass; plots 800x554 (US500) / 794x554 (EURUSD) in 000, 956x554 / 950x554 in 100, as M8 |

**Obsolete test, replaced (`err.py` step 4):** the test removed `NZDUSD_15m_ET.csv` after the page had loaded, then selected NZDUSD and expected "No cTrader prices" and 0 bars. With the background fill NZDUSD is already cached by then, so the chart shows the cached bars (the same thing the base does for an asset visited in the last 60 s). The replacement moves the file away BEFORE the page loads (all assertions unchanged); its output is identical to the M8 `err.txt` for all 6 steps (`logs/err_replacement.txt`; the run's own `logs/err.txt` keeps the old-precondition result).

**Intended test changes** (`tests/intended_test_changes.diff`, copies of the M8 tests under `t9/`): the existing tests click `[data-act="exas"]` and then `[data-exsym="X"]`. Since M9 the same attribute is on the watchlist rows, so that selector matches two elements (Playwright strict mode). The click selectors were scoped to the asset list, `.exas [data-exsym=...]` (36 changed lines plus the err.py change above; the diff covers 27 files, the rest are the `out/m9` path changes); assertions unchanged. `ctrl.py`, `rail.py`, `vrail.py` write to `out/m9`.

**Failures and unlogged probes (reported plainly)**
- First `vwl.py` run (kept as `logs/vwl_run1_FAIL_obsolete_flag_expectation.txt`): 7 FAIL lines. The test expected a 16 px first flag on every strip row; the board draws the first flag of a currency pair at 0.86 x 16 = 14 px (`gen2.py sym()`), and the app does the same. Expectation fixed; 76 PASS, 0 fail.
- An early `click.py` run overlapped in time with a regression run on the single test server and reported a strip DIFF (`logs/click_run_overlapped_with_regression_DIFF.txt`); not valid evidence. `click.py` was re-run alone after the T-17 change: 13 / 13 identical in both states (`logs/click.txt`).
- The first M9 build (before T-17, SHA `8fac4332`) was fully tested too (regression byte-identical to M8, D 56 PASS, V 76 PASS, click 13 / 13); its logs were replaced by the T-17 build's, which re-ran D, V, click and the whole regression.
- `err` step 4 changed with T-17 (above), diagnosed as a test precondition, not a regression.
- Unlogged probes: `t9/probe.py`, `probe2.py`, `probe3.py` (DOM geometry, request listing), two screenshot probes, and the first strip-screenshot script (3 s wait, showed only one filled row; replaced by `stripshot.py` with a 22 s wait). Output not kept.

**Known limitations / not tested**
- Rows fill in over about 15 s after the first paint (one asset at a time); until then they show the dash. Time and cost on the real Mac with the real data folder (more or larger files) are untested.
- % change uses the previous D1 close of the cached series; its definition (session day, 17:00 ET roll) follows the app's own D1 labels and has not been compared with cTrader's daily change. Not tested live.
- Custom (non-board) assets use the neutral badge.
- Native tooltip rendering (only the `title` text is checked); 1920; touch; the narrow-window collapse rule (still M16).
- The collapse chevron stays where M6 put it, not at the board's "+" position.
- Evidence is browser test (test data) only.

**Draft commit message**
```
M9 (F3): MARKETS watchlist in the left column (expanded card + collapsed strip)

Chart tab left column: a MARKETS section above the calendar fold (rows of flag badge,
symbol, weekly-bias mark, last price, % change) and the same assets with short codes and
bias marks in the 56 px strip (32 px rows, 9.5 px codes, short mark #FF5C66, native tooltips,
scrolls inside the strip). Rows are data-exsym buttons: the M7 asset-list handler runs.
Price and change read DK.data (cached/live candles), bias only plans(). After the first
chart paint the uncached assets are loaded one at a time in idle time with the existing
loader dkLoadData (no render, never while another load runs; assets without files keep a dash).
The board's "+" is not drawn (no add-asset action on the Chart tab). Chart engine, overlays,
drawings, plans and other tabs unchanged. The patch script needs design/mockup/build.py and
gen2.py (flag SVGs) at build time.

Tests (browser test, test data): D 13/13 rows equal DK.data / plans() / Week tab incl. a bias
edit, all 13 filled; first paint not slower (median 553 vs 802 ms), +50 CSV reads / +2.6 MB
per open; click: row == asset list for 13 assets, expanded and strip; V rows 0 px vs board;
R identical to M8 except err step 4 (obsolete precondition, replaced); e2e 0.00 px; M6 matrix pass.
app/market-desk.html sha256 ad02d55b3378ec7725299bb02df7c8c48e653198222f0de0ad18338f8bf26576

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
```

## M2W: Week, Charts, Calendar, Studies finish pass (requested by Tarun 15 Dec ~23:05 IST; on a branch for review, not on `main`)
**Scope (Tarun):** the Week tab first, then the tabs before the Chart tab. The Chart tab, Chart desk, Journal and every tab after them are **not touched**.
**Team:** manager (scope contract), designer (design brief), coder (change script), reviewer (approved, no blocking findings), tester (jsdom harness).
**Change script:** `design/build/m2w_week_tabs.py` (refuses to run twice; every replacement count-checked).

**What changed** (in `app/market-desk.html` only):
- One CSS block (179 rules) at the end of the main style block, every selector rooted at `.wk2` (Week), `.chw`/`.chg` (Charts), `.ec` (Calendar) or `#studyEl` (Studies). No shared rule, no `:root` token, no nav or sidebar rule changed. Colours only from the M1 tokens.
- **Week:** the light leftovers are gone (`.wkev.p1` trigger cards, `.wkr.bk` backup badge, the off-system blue pick badge). The 4 weekend steps are a status stepper (number circle, green when done) instead of button-like pills. The grading table gets a visible title ("Bias and grade") with the pick rule under it, 32 px rows, the selected row in `--sel` with a 2 px accent bar, green/red bias buttons (colour = direction, spec §2). Plan card, picks, rules, triggers and week-so-far use the spec's type scale, radii and button sizes. The 1400 px width cap is removed.
- **Charts:** chart cards sit on the page like the Desk board; asset tabs are one segmented bar with styled bias tags and an amber star; the feed status is a pill; chart grid/text/borders use token-equal colours and Inter. **Candles unchanged** (`#089981` / `#f23645`, same as the Chart tab).
- **Calendar:** impact filters read as toggles (off = dimmed icon, not a faded pill), the asset filter is a segmented control, softer day headers, "Now" badge in `--accf` (contrast 2.9 → 5.9:1), the Be-active list gets a panel.
- **Studies:** frame only (gutter + bordered 10 px-corner iframe). `board.html` is not in this repo.
- **Copy:** "Execution" → "Chart" where it names the tab (Open in Chart, Star the picks for Chart, starred in Chart). Chart-pack names like "Execution · 1H + 15m" stay.
- **Unchanged:** all logic, grading/pick rules, data, stored fields, every `data-*`/`aria-*` hook, control count and order.

| Check | Result | Level |
|---|---|---|
| `app/market-desk.html` SHA-256 | before `b3bbb910…e7b4`, after `d12fac66eaef0fb54a6a9f32dde5b1ed9dce4a362b2e97c74a0666b942bf377f` | — |
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`) | — |
| Chart, Chart desk, Journal, Review, Insights + every sidebar | **byte-identical** rendered HTML before/after | jsdom (`tests/jsdom`) |
| Week, Charts, Calendar, Studies | no hook lost or changed, same controls in the same order; only intended copy changed | jsdom |
| Page errors, all 9 tabs | 0 | jsdom |
| CSS scope lint | PASS: 179 added, 0 changed/removed, 0 unscoped, no `:root` change | static |
| JS syntax (`node --check`) | pass | static |
| Text contrast (token pairs) | all ≥ 4.5:1 (lowest: backup badge 4.59) | calculation |
| **Pixel screenshots / placement oracle** | **not tested**: no real browser in this cloud workspace | — |
| Actual Mac / live cTrader | not tested | — |

Known low items (reviewer): Week button hover is very subtle; at ~1100–1300 px with the sidebar open the weekly-profile buttons wrap to two rows (also before); a non-today "auction" tag chip is invisible on the day-header band (text still readable).

## Merge of PR #2/#3 (Claude Duet): GitHub `main` into the M2–M9 line (DECISIONS T-18, T-21)
**Why:** PR #2 (M2W, `637f311`) and PR #3 (Week timeline, `07ffc8a` + `ab83aba`) were built on M1, so `main` and the M2–M9 line diverged in `app/market-desk.html` and this log. This merge commit has `main` (`15dc8db`) as its second parent. Both histories above are kept unchanged.

**How `app/market-desk.html` is built** (reproducible from the repo root):
1. start from the M9 build `ad02d55b…` (`git show 8148289:app/market-desk.html`);
2. `python3 design/build/m9m_merge_m2w.py`: M2W's script ported to M9 → `db750eed719da239168838fe1a3f0b8f895440ca315fee8a6c6b0f4aeb756903`;
3. `python3 design/build/m9m2_week_timeline.py`: PR #3's 10 hunks, byte for byte, plus 4 shell adaptations → **`9539ccd4f1db7146c21fa27e98b0f38892d9d31af5018a312bada3a62b1c2c98`**.

Both scripts refuse to run twice and stop if an anchor is not found exactly once. The overlaps, what won and why: `docs/market-desk/m9m/OVERLAPS.md`. In short: Week/Charts/Calendar/Studies content is main's; the top bar, Chart tab and left column are M3–M9's; not ported: M2W's hex chart colours in `chMount` (M2 tokens kept, so the Charts axis text stays `#D1D4DC`); adapted to the shell: `100vh` → `var(--mdh)` (4 rules) and the week timeline's width/height formulas (old 268 px sidebar → 224 px left column; height below the 54 px top bar and the 28 px Mac drag strip).

| Check | Result | Level |
|---|---|---|
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`), before and after | — |
| Rebuild from M9 with the two scripts | same SHA `9539ccd4…`; second run of each script refuses | static |
| Change set vs the PRs | merged − M9M = PR #3's diff except the 4 listed adaptations; M9M − M9 = M2W's diff except `chMount` colours and 2 heights | static |
| `tests/jsdom/run_all.sh`, base = M9 | **PASS**: Chart tab (`exec`), Chart desk, Journal, Review, Insights and the left column on all 9 tabs byte-identical to M9; Week matches `plan_hooks.json`; Charts hooks/controls/order unchanged; 0 page errors; csslint PASS (372 added rules, all scoped, 0 changed/removed, no `:root` change, 0 new colour literals) | jsdom (test data) |
| Week, Charts, Calendar, Studies vs main's app (`15dc8db`) | **byte-identical** rendered HTML (plan, plan.wsel-2nd, charts, charts.chsym-2nd, cal, cal.asset-EURUSD, study) | jsdom (test data) |
| `run_all.sh`, base = main | FAIL as expected, **only** from the shell: the left column on 9 tabs (M3+M4), the Chart tab (M5–M9), Journal `—` colour (M2 carry-forward), and csslint flags M2–M9's own unscoped CSS. The harness was not changed; the merge is checked against M9 for those parts instead | jsdom (test data) |
| `tests/jsdom/week_timeline.js` | **PASS 97/97** (unchanged test) | jsdom (test data) |
| 9 views rendered | 0 page errors, 0 console errors | jsdom (test data) |
| Timeline geometry at 1440×900 (ad-hoc jsdom render with that window size) | lanes 745 px wide (main 701: +44 = 268 → 224 px left column); main lane 336 px tall in Mac-app mode (main 418: −82 = top bar + drag strip) | jsdom (computed attributes only) |
| Contrast audit `design/audit/contrast.py` | runs without a browser: 0 FAIL in the proposed set; I9/I10 decorative by decision (D, E); `contrast.json` unchanged. It audits the chart colour table, which this merge does not change | calculation |
| V ±4 px, e2e 0.00 px placement, screenshots, Week fit at 1440/1920 | **not run here (no browser)** | — |
| Actual Mac / live cTrader | not tested | — |

## M10: workflow, quick links, calendar fold, footer (Chart-tab left column)
**Branch** `claude/m10-workflow` from the PR #2/#3 merge `2cb2004`. **Base** `9539ccd4f1db7146c21fa27e98b0f38892d9d31af5018a312bada3a62b1c2c98` → **result** `69d4c74806068dcc8b4a16d010cdf0dcba3d184277caa3c9e5f08dd003e890e8`, built by `python3 design/build/m10_workflow.py` (asserts the base SHA, exact-count replacements that stop on any miss, refuses a second run, prints the result SHA). 107 lines added, 5 changed. Only the Chart tab (`exec`) left column and the collapsed left strip change; `sideHtml()` returns the old calendar + footer unchanged on every other tab.

**What is on the column** (below the M9 MARKETS card), read-only, no new state, ticks or storage except the fold:
| Item | Data source | Click |
|---|---|---|
| 1 Weekly bias | `plans(this week)[asset].chk.bias`; sub-line = plan bias | Journal, this week, asset selected (same state as the Journal tab path) |
| 2 Weekly profile | `chk.profile`; sub-line = `wprof` (Not yet / Low formed / High formed) | same |
| 3 News trigger | `chk.news`; sub-line = next `beActive` release (only when the news calendar is loaded) | same |
| 4 Execution | done when the Week tab's trade list (`S.trades` + `deskTrades()`, this week) has a trade for the asset | same |
| 5 Review | done when every one of those trades has a process grade (`process` / desk grade) | same |
| New journal entry | Journal + the existing new-trade form (new `data-mdgo` handler, copy of the `newtrade` action) | — |
| Weekly plan / News calendar / Study library | `data-view-go` plan / cal / study: the top bar's own path | — |
| Calendar fold | existing month calendar in `<details>`; open state in `localStorage sfpSideCal`, survives re-render, asset switch and reload | — |
| Footer | Charts folder text; Back up now = existing `backup(true)` | — |

States: done / current (first not done) / open. Bias is never read from price. Execution refreshes in place when positions arrive (1.5 s check, rebuilds only on change).

**Strip (collapsed, 56 px):** after MARKETS, FLOW (5 numbered circles, same states and clicks) and LINKS (the 4 link icons). Only when collapsed; every button has a handler.

**Reviewer should-fix:** `wtCentreW()` now reads the left column's real width (`grid-template-columns`, fallback 224) and `wtHeights()` reads `--mdtop` / `--mddrag` (fallbacks 54 / 0) instead of 224 / 54 / 28. Same numbers in jsdom.

| Check | Result | Level |
|---|---|---|
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`), before and after | — |
| Rebuild from `2cb2004` | same SHA `69d4c748…`; second run refuses; wrong base refused | static |
| `tests/jsdom/m10_workflow.js` | **PASS 220/220**: all 12 assets' steps equal the Journal ticks + Week tab trade list; ticking in the Journal updates; links equal the top bar (state and rendered page), 0 data writes; strip only when collapsed, order fixed; fold kept over re-render/reload; backup json + csv byte-identical to base (stubbed `desk.fs`); timeline width/height identical to base at 1440×900, 1920×1080, 1280×800, with and without `desk` | jsdom (test data) |
| `tests/jsdom/run_all.sh` vs base | FAIL as expected: only `exec.side.html` differs (27 outputs compared, Week/Charts/Calendar/Studies byte-identical); csslint flags M10's 44 new rules only because that lint enforces M2W's Week-tab scopes; the rules are scoped to `.side .md*` / `.lstrip .ls*`, 0 changed/removed, 0 colour literals, no `:root` change | jsdom (test data) |
| `tests/jsdom/week_timeline.js` | **PASS 97/97** (base also 97/97) | jsdom (test data) |
| 9 tabs | 0 page errors, 0 console errors | jsdom (test data) |
| V ±4, e2e 0.00 px, screenshots, contrast in a browser | **not run here (no browser)** | — |
| Actual Mac / live cTrader | not tested | — |

Outputs: `docs/market-desk/m10/` (paths replaced by `<work>` / `<repo>`).

## M10b: Charts tab axis labels in the dimmer grey (Claude Duet, 16 Dec 2026)
- Tarun chose "Dimmer grey" for the Charts tab axis text (PR #2's #BBC4CE) over M2's #D1D4DC.
- `design/build/m10b_charts_axis.py`: `chMount()` reads the existing token `--ink2` (dark value #BBC4CE) instead of `--ink-chart`; Charts tab only (decision T-22). Also the M10 review's timer fix: `mdFlowLive()` skips while the window is hidden or keyboard focus is inside a workflow group. Base `69d4c748…` → `136c608bbc1a81ea4d08e525350332a88e8d6d14d9249a1e0132f16dd4f014ed`.
- Checks (jsdom, test data): m10_workflow 220/220, week_timeline 97/97.
- Evidence: jsdom, test data; the rendered colour itself needs a browser (not run here).

## M10c: Calendar tab as one reading list, no chart (Claude Duet, 16 Dec 2026)
**Branch** `claude/m10c-calendar` from `claude/m10-workflow` `6f162a4`. **Base** `136c608bbc1a81ea4d08e525350332a88e8d6d14d9249a1e0132f16dd4f014ed` → **result** `c6686b38d3dabe501bc969dafcc9b81e72529aff00a881a5d12f4167b08ab848`, built by `python3 design/build/m10c_calendar.py` (asserts the base SHA, exact-count replacements and SHA-checked region cuts that stop on any miss, refuses a second run, prints the result SHA). Decision T-20. Port of the approved round 3 reference build (`trading-chart-design` `1431b8e`, branch `claude/calendar-list`) onto the M10 shell: the 54 px top bar and 212 px left column win; the Calendar's Markets and Be active columns sit inside the main area, and the layout reads the shell's sizes at run time (`mdSideW()`, the Claude column from `grid-template-columns`, the main area's own width and padding).

**What changes:** view `cal` only. One `MARKET DESK CALENDAR LIST` CSS block rooted at `.ec` (tokens only), replacing the M2W Calendar rules; the Calendar JS from `ecHtml` to the start block; `render()` takes the Claude panel's class from `elAiHidden()`; the `aihide` action ends the Calendar's Focus first. New storage key `mdCalUi` only (columns, folded sections, day folds); `sfpCal` and every other key unchanged. Not changed: `beActive`, `activeHtml`, `wkGrade`, grading, quick check, news-to-asset rules, `ecLoad`/`ecSync`, every other tab.

**The 14 review/test fixes:**
| # | Fix |
|---|---|
| 1 | Focus never writes `S.aiHide`/`sfpAiHide`; hidden = `S.aiHide || (view cal && Focus)`, used by `render()` and the layout; `aihide` guarded; Focus is not saved and ends when the tab is left or the page reloads |
| 2 | Day strip: scrolls the main area when it scrolls, else the window (≤860 px), allowing for the sticky top bar |
| 3 | Earnings in the now line read "ACN before the open" / "after the close", no countdown from the 09:29 / 16:01 sort keys |
| 4 | Expand on a strip during Focus ends Focus, so Claude is back as it was before Focus |
| 5 | The now line wraps (no ellipsis) |
| 6 | One column opened by hand at a time; the other folds for room; if the list would still be under 560 px (1440 with Claude shown) the opened column lays over the list |
| 7 | Header: one row when it fits the list's measured width, else the impact toggles take a second row (`.two`) |
| 8 | Minute tick only on the Calendar: rewrites the now line in place; the tab alone (not `render()`) when a release passed, the day or the window state changed |
| 9 | Folded lines include USOIL's tagged Crude row; a name with no result shows once (FOMC) |
| 10 | The folded Be active strip describes the viewed week ("Out that week", "N windows") |
| 11 | A past day with only a holiday names it in its folded line |
| 12 | `run_all.sh` runs `calendar_list.js`; `render.js` adds the open-columns snapshot `cal.open-EURUSD` |
| 13 | An earnings row with no company reads "ACN earnings" |
| 14 | `compare.js` checks the Calendar against the base render with a reviewed list (`cal_hooks.json`) instead of comparing the build with itself |

Harness: `csslint.js` also checks every rule of the Calendar block is rooted at `.ec`, and ends with `process.exitCode` (one run of `m10_workflow.js` lost csslint's last line). `cal-old.html` for `calendar_list.js` comes from `6f162a4`.

| Check | Result | Level |
|---|---|---|
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`), before and after | static |
| Rebuild from `136c608b` | same SHA `c6686b38…`; second run refuses; wrong base (`9539ccd4`) refused | static |
| `tests/jsdom/calendar_list.js` | **PASS 248/248**: rows field by field and Be active windows equal the old Calendar for All + 12 assets × Low off/on × this, last and next week (USOIL's Crude tagged Low the one addition); Focus / Claude rule; auto-fold and overlay at 1300 and 1440; now line by clock; minute tick; fixes 2–13; text ≥ 11 px; no colour literals; width estimates at 574, 828, 1000 px and 1920 with Claude shown | jsdom (test data) |
| `tests/jsdom/run_all.sh` vs base | **PASS**: 29 outputs, only `cal.main`, `cal.asset-EURUSD`, `cal.open-EURUSD` differ (lost hooks/text all reviewed in `cal_hooks.json`); every other view and every sidebar byte-identical; csslint 0 fail, 0 new colour literals, 211 Calendar rules all rooted at `.ec` | jsdom (test data) |
| `tests/jsdom/m10_workflow.js` (vs pre-M10 `9539ccd4`) | **217/220**: every workflow, link, fold, backup and timeline check passes; the 3 fails are its CSS-scope checks, which allow only M10's left-column selectors, so the Calendar block (checked by csslint above) fails them by design | jsdom (test data) |
| `tests/jsdom/week_timeline.js` | **PASS 97/97** | jsdom (test data) |
| 9 tabs | 0 page errors, 0 console errors | jsdom (test data) |
| V ±4, e2e 0.00 px, screenshots at 1440 and 1920, real overflow | **not run here (no browser)** | — |
| Actual Mac / live data | not tested | — |

Outputs: `docs/market-desk/m10c/` (paths replaced by `<work>` / `<repo>`).

## M10d: remove the Chart desk and Charts tabs; Chart tab axis in the dimmer grey; desk-only workflow rows open Review (Claude Duet, 16 Dec 2026)
**Branch** `claude/m10d-tabs` from `c15f984` (M10c). **Base** `c6686b38d3dabe501bc969dafcc9b81e72529aff00a881a5d12f4167b08ab848` → **result** `e3d1835b19d8b02c6abba59631f859825b24538bfdc1685a503b59d1e76ee045` (review round 1; first build `ea17609a…`), built by `python3 design/build/m10d_tabs.py` (asserts the base SHA, exact-count replacements and one SHA-checked region cut that stop on any miss, refuses a second run, prints the result SHA). Decision T-23 (Tarun's three messages of 16 Dec and his pick "Open Review").

**What changes**
| Area | Change |
|---|---|
| Top bar | 7 tabs: Week, Calendar, Studies, Chart, Journal, Review, Insights (`MD_TABS`); the Charts and Chart desk icons go |
| Other ways in | Week tab and Journal 4H / 1H / 15m buttons: `data-godesk` → `data-goex`, opening the **Chart tab** on that asset and timeframe (`EX.sym`, `EX.tf`, `sfpExSym`, `sfpExTf`, as the Chart tab's own buttons); Review's per-trade "Chart desk" button and its handler removed ("Execution" stays); the Chart tab's double-click on a position no longer jumps to the desk (`exPDbl` and the adapter's `dbl` removed); the Charts tab's `data-chsym` handler removed |
| Saved view | `sfpView` `desk` or `charts` → `exec` (the Chart tab), chosen because both were chart views and the Chart tab is the one chart left; the stored value is not rewritten |
| `render()` | no `desk` / `charts` branch (`#dk` stays in the page, hidden, because the kept desk code refers to it); `mdFeed()` counts only the Chart tab |
| Charts tab code | removed: `CH_PACK`, `CH`, the `sfpChSym` read, `chRows`, `chHtml`, `chBuild`, `chMount`, `chSet`, `chVal`, `chLiveDraw`, `chTag` and their calls in `lvTick()`; **kept** `chRes()` (the Chart tab's W / M candles). CSS: the "Charts (14 Dec 2026)" rules and M2W's "Charts" rules (41 rules) removed; the selector lists shared with Week / Calendar rules (`.wk2 .btn,.ec .btn,.chw .btn` …, the 1800 px `.wk2 h2,.chw .chct b`) left whole |
| Chart desk code | **kept, unreachable**: the desk UI (`dkBuild`, `dkShow`, `dkUi`, `dkClick`, `dkKey`, `dkMakeChart` …) is woven through the shared position code (`dkPut`, `dkSnap`, `dkUndo`, `dkKeepRes`, `dkFind`, `dkToast`), so it was not cut; its inert `S.view==="desk"` checks stay. `DK`, `DK.pos`, `dkSubscribe`, `dkLoadData`, `deskTrades()`, the live feed and backup unchanged |
| Chart tab axis | `exMount()`: `layout.textColor` = `MC("--ink2")` (#BBC4CE) instead of `MC("--ink-chart")`; nothing else (drawings `H.ink`, `u4()`, overlays, legend, ICT / Zones keep `--ink-chart`) |
| Workflow | `mdFlow()` marks a desk-only week (every trade from `deskTrades()`); rows 4 and 5 (and strip circles) then carry `data-mdgo="review"`, tooltip "opens the Review tab (this week)", and open Review on this week with its mistake filter cleared; otherwise unchanged; `mdFlowSig` includes the target so a live refresh re-targets |
| Copy | Chart tab toast "Position deleted · ⌘Z undoes"; Review's and Insights' empty lines name the Chart tab |
| Review fix: closed positions | The removed desk's `dkLoad()` ran `dkKeepRes` on the loaded symbol's positions; without it a position saved with no `res` never reached `deskTrades()`. `exKeepRes(sym,D)` runs the same pass (same function, same stored `res`) from `exSetData()`, i.e. after `exMount()`'s load, its 60 s refresh and the refresh button, once per load (key: symbol, load time, position count) |
| Review fix: `data-goex` | `exSetSym()` / `exSetTf()` hold the Chart tab's asset switch (stop replay, clear replay pick, fib and drawing selection, clear the series, autoscale on, `S.exAs` off, save `sfpExSym`) and timeframe switch; the `data-exsym` / `data-extf` handlers call them (same effect: `exSetSym`'s body is the old handler's text) and so do the Week / Journal 4H / 1H / 15m buttons, which before only set `EX.sym` / `EX.tf` |
| M10c follow-ups (Calendar) | sync note "Copied from your Mac Tue 12:55" in 24-hour time (`hourCycle:"h23"`, device time as before); `elBadge` fallback text without `font-size="8"` (takes `.ec .wt-bdgt`, as `wtBadge`); an earnings row with no company name gets the title "TICKER earnings" (the visible text's fallback), not " (TICKER) earnings"; `docs/TECH_DEBT.md` #16 (unused `container-type` on `.el-main`) and #17 (35 dead unscoped `.ec-*` rules) |

Storage: no schema or stored-data change; `sfpChSym`, `sfpDeskSym`, `sfpDeskTf`, `sfpDeskAi` stay in storage, unread.

**Harness** (`tests/jsdom`): `render.js` renders the app's `MD_TABS` views (7 here, 9 on the base); `compare.js` lists the base's `desk.*` / `charts.*` snapshots as **retired** (7 snapshots, not silently dropped) and applies the reviewed M10d substitutions (`M10D_SUBST`) to the base before the byte comparison of out-of-scope tabs; `csslint.js` allows removing a rule only when each selector starts at a Charts-tab class unused outside `<style>`; `plan_hooks.json` rewritten for `data-godesk` → `data-goex` (base render with that rename = candidate render, `bytecompare.txt`); `m10_workflow.js` C checks judge only M10's own CSS block (was 217/220 on M10c because it rejected the Calendar block) and take the per-view list from `MD_TABS`; new `m10d_tabs.js`.

| Check | Result | Level |
|---|---|---|
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`), before and after | static |
| Rebuild from `c6686b38` | `e3d1835b…` (review round 1; was `ea17609a…`); a second run refuses ("M10d already applied") | static |
| `tests/jsdom/m10d_tabs.js` (vs M10c) | **PASS 123/123** (review round 1; 95 before). New: **K** a GBPUSD position saved without `res`: after opening the Chart tab (or switching it to GBPUSD) its `res` is the base's after opening the Chart desk, one write, `deskTrades()`, Week list, `wkGrade`, workflow, Journal, Review identical and Insights byte-identical (the base's Chart tab alone leaves it uncounted); **G** replay playing on US100, the Week tab's EURUSD 1H button → no replay, same `#main` / `#side` / saved keys as the Chart tab's own asset + 1H buttons; **C** Calendar sync note 24-hour, no `font-size="8"`, title "ZZQ earnings". K and G against the first M10d build: 8/20 (the checks tell the builds apart). Earlier checks: 7 tabs on every view; no hook targets `desk`/`charts` on 11 page states; 23 navigation clicks all land on the 7 tabs; source has no path to either view; saved `desk`/`charts` → Chart tab, 0 errors, keys untouched; `deskTrades()`, Journal, Review, Insights (whole page byte-identical), Week-tab trade lists, `wkGrade` and workflow states identical to M10c with 3 closed desk positions; axis `textColor` = `MC("--ink2")` (rgb 187,196,206 vs `--ink-chart` 209,212,220), every other option identical; desk-only EURUSD rows 4/5 → Review this week (same page as the top bar), other assets byte-identical rows → Journal; live re-target within 1.5 s. Run against M10c itself: 58/95 (the checks tell the builds apart) | jsdom (test data) |
| `tests/jsdom/run_all.sh` vs M10c | **PASS**: 21 snapshots compared, 18 byte-identical, `review.main` byte-identical after the reviewed text substitution, `plan.*` match `plan_hooks.json`; 7 `desk`/`charts` snapshots retired; 0 page errors on 7 views; csslint 0 fail (41 Charts rules removed, all on unused Charts classes; 0 added, 0 changed, 0 new colour literals; 211 Calendar rules rooted at `.ec`); `calendar_list.js` 248/248 | jsdom (test data) |
| `tests/jsdom/m10_workflow.js` (vs pre-M10 `9539ccd4`) | **PASS 221/221** (was 220 checks; the CSS "nothing removed or changed" check is now two: M10's 44 rules all added, nothing in M10's scopes removed/changed). Same file on M10c: 221/221. With a stray rule injected into M10's block it fails | jsdom (test data) |
| `tests/jsdom/week_timeline.js` | **PASS 97/97** | jsdom (test data) |
| `tests/jsdom/calendar_list.js` | **PASS 248/248** (in `run_all.sh`); no check changed: its sync-note check accepts any time, and its log now shows "Tue 12:55" | jsdom (test data) |
| 7 views | 0 page errors, 0 console errors | jsdom (test data) |
| V ±4, e2e 0.00 px, screenshots (top bar, the Chart tab's axis grey), R regression | **not run here (no browser)** | — |
| Legacy Playwright scripts that open the Chart desk or the Charts tab (`tests/harness/s3b.py`, `s3c.py`, `smoke1.py`, run by `reg.sh` (the R regression), as is `tests/test_draw.py`; `eur_s3c.py`, `tabs.py`, `snap3.py`, `snap3h1.py`, `eur_snap3.py`, `eur_test_draw.py`, `old11.py`, `tests/prof.py desk`) | obsolete for their desk / Charts steps; not run here (no browser). A grep of `tests/` for the two tabs finds no others | — |
| Actual Mac / live data | not tested | — |

Outputs: `docs/market-desk/m10d/` (paths replaced by `<work>` / `<repo>`).

## M11: right panel shell with Context, Drawings and Layers tabs; collapsed strip; Panels toggle retired (Claude Duet, 16 Dec 2026)
**Branch** `claude/m11-right-panel` from `bb30643` (M10d). **Base** `e3d1835b19d8b02c6abba59631f859825b24538bfdc1685a503b59d1e76ee045` → **result** `ff0a7bc6d8b126134bd799b072b2a28b9a588a79f0c3b535d5765c4713397688` (review round 1; first build `7de06c6c…`), built by `python3 design/build/m11_right_panel.py` (asserts the base SHA, exact-count replacements that stop on any miss, refuses a second run; F0 §5 row M11).

**What changes** (Chart tab right column only; the column keeps its M5/M6 box in all 8 collapse states, so the plot is unchanged)
| Area | Change |
|---|---|
| Open panel | A tab bar as on board-Desk-1440: **Context · Drawings · Layers**, then the collapse chevron (`data-act="exside"`, as before) over one tab panel. The tab is remembered under its own new key `sfpExRTab` (`ctx` / `drw` / `lay`; first launch and unknown values: Context) |
| Context tab | The panel's existing content, built by the same code and byte-identical: Session (rules), Be active this week, Zones (`#exZones`, the All zones list) and the starred-assets note. Kept rather than left out: it is what the panel shows today, and the board places session rules here (Sessions card). M12 / M13 replace it with the Market Context, ICT Everything and Sessions cards; nothing new is invented for it (T-14) |
| Drawings tab | The stored drawings of the chart's asset (`DK.drw`, the `drawings` collection, read only), stored order, all timeframes (drawings are stored per asset): swatch = `u4(stored colour or tool default)` (the colour the chart paints, U4), tool name (`DT`), the drawing's own label. Row = **jump and select**: drawings store times and prices, no timeframe, so the chart keeps its timeframe when that timeframe's candles reach the drawing, else switches to the nearest timeframe whose candles do (`exSetTf`, as the toolbar's timeframe buttons; next coarser first); then, only if the drawing's time span is out of view, `timeScale().setVisibleLogicalRange` centres it at the current zoom (or fits it if wider), its times placed by the existing `drwL`; then `drwSel` (as a click on it). View only: no drawing, geometry or stored value changes. A horizontal line (no time) and Replay: select only. Bin = `drwSel` + `drwDelete` (as select + Del: `dkSnap`, `dkDrop`, toast, ⌘Z undoes). With drawings hidden the rows have no actions and the existing Drawings switch (`data-exlay="drw"`) is shown. A 1 s check (as M10's workflow) refreshes the list and the strip count, only when a signature changed (`DRW.ver`, the selection, the hide flag, the asset, the timeframe; as `mdFlowLive`). Positions are not listed (own collection; bottom panel in M14). Not built: per-drawing show/hide (spec §5): it would need a new stored flag; deferred in PLAN.md, pending Tarun |
| Layers tab | `exLayHtml()` (the old toolbar Layers pop-up's function) laid out in the panel, role `group` instead of a pop-up `dialog`. One text change in that function: "Every zone, listed in ~~Panels~~ **Context** › Zones". An opacity slider's % label now updates every copy (the ICT menu and the tab can show together) |
| Strip (collapsed) | expand (as before), divider, **Context**, **Drawings** (badge = the asset's drawing count, tooltip "Drawings · N on SYM"), **Layers**; each opens the panel at that tab (`sfpExSide` + `sfpExRTab`). Today's Focus (M13) and the vertical weekly bias (M12) not added: no feature behind them in this panel yet (T-14) |
| Panels toggle | Retired: no "Panels" label or floating M6 button left; `]`, `data-act="exside"` and `sfpExSide` keep their meaning (T-14) |
| Toolbar | F0 §5 "Layers moved": the Layers icon (same button and place, keyboard-reachable, `aria-label="Layers"`, title "Layers (right panel)", marked `on` while the panel shows Layers) opens the right panel at the Layers tab through the strip's path (`exRtSet("lay",true)`: expands a collapsed panel, closes any toolbar menu); one live copy of the Layers controls. Removed as unused: the pop-up branch (`S.exLay===true`, never set now), the icon's `aria-haspopup` / `aria-expanded`, the CSS rule `.tblay .exlayp`. ICT / Zones menus unchanged |
| CSS | One new `<style>` block `MARKET DESK M11` (31 rules), every selector rooted at `.exw2 .exrpn` / `.exw2 .exside.exstrip`, tokens only. The panel's class is `exrpn` (first build: `exrp`, which is the Replay bar's unscoped class: position absolute, centred at bottom 36 px, z-index 6, nowrap; a browser would have pulled the panel out of the grid). Every class M11 adds is absent from the base file (`--line`, `--ink`, `--ink2`, `--acc`, `--accs`, `--accf`, `--onacc`, `--sel`, `--soft`, `--mut`, `--dn`) |

Storage: no schema or stored-data change; one new UI key `sfpExRTab`.

**Harness** (`tests/jsdom`): `compare.js` compares `exec.*.main.html` with the right-panel element cut out (rest byte-identical after one reviewed base-side substitution, `M11_TB`: the toolbar Layers icon without its pop-up attributes and with the new title) and requires the base panel's content (without its M6 button) to equal the Context tab byte for byte (`MD_M11=strict` turns it off); `csslint.js` lets an added rule through only inside the `MARKET DESK M11` block and only when every selector is rooted at the right panel / strip (a stray rule in the block fails twice), and lets `.tblay .exlayp` go only while the toolbar's Layers wrapper holds no pop-up; `run_all.sh` prints the M11 block / removal lines; new `m11_right_panel.js` (its time-scale stub can keep and record a logical range, opt-in).

| Check | Result | Level |
|---|---|---|
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`), before and after | static |
| Rebuild from `e3d1835b` (clean copy) | same SHA `ff0a7bc6…`; a second run refuses ("M11 already applied"); the M10c file is refused (base SHA mismatch) | static |
| `tests/jsdom/m11_right_panel.js` (vs M10d) | **PASS 74/74**. **S** no "Panels" left; `exLayHtml` = base but the one text; Context built by the base code; one M11 CSS block, no colour literals; the 16 classes M11 introduces (CSS selectors + JS class attributes) are absent from the base, the 9 it reuses are listed; panel = `aside.exside.exrpn`, `.exrp` still the Replay bar's; no path opens the old pop-up (`exLayHtml()` called once, `S.exLay` only false / ict / zn, no CSS rule). **L** the tab opened by the toolbar icon: markup = base toolbar menu (9 controls); 20 changes in sequence: after each, same controls and states, same localStorage, same db as the base toolbar menu; stored keys equal; one live copy; the icon from 6 states (open on Context / Drawings, right collapsed, all collapsed, ICT menu open, Zones menu open) lands on Layers (expanded, keys, menus closed, a second press keeps it, same panel as the strip / tab path); ICT menu + tab → one slider updates both labels. **D** as before (list, names, swatches, 6 timeframes, EURUSD, select = `drwSel` on the base chart, delete / ⌘Z = base, hidden, ≤ 1 s refresh, empty asset). **J** extra drawings 4 / 40 days back and a horizontal line, recording time scale: dA in view → no scroll; dG out of view → 15m kept, range moved to its bars at the same zoom; dH older than the 15m / 1H / 5m candles → 4H via `exSetTf`, range on it; hline → select only; back to dA from 4H → 4H kept, scrolled; from 1m (no 1m candles) → 5m; every jump selects with the drawing bar; stored drawings / positions byte-identical, 0 writes; 0 errors; signature gate in the 1 s check. **C** as before (collapse, strip, keys, 16 pages × Focus, grid). Against the first build `7de06c6c`: 50 pass, 24 fail (the class clash, the pop-up path, the Layers icon and the tab it should open, the jump, the signature gate, and the C checks that look for `aside.exrpn`) | jsdom (test data) |
| `tests/jsdom/run_all.sh` vs M10d | **PASS**: every snapshot byte-identical except `exec.main.html`, which is byte-identical outside the right panel after the reviewed toolbar Layers icon substitution, with the base panel's content = the Context tab byte for byte; `plan.*` match `plan_hooks.json`; 0 page errors on 7 views; csslint 0 fail (31 added, all in the M11 block rooted at the right panel; 1 removed, `.tblay .exlayp`; 0 changed; 0 new colour literals); `calendar_list.js` 248/248 | jsdom (test data) |
| `tests/jsdom/m10d_tabs.js` (vs M10c) | **PASS 123/123** | jsdom (test data) |
| `tests/jsdom/m10_workflow.js` (vs pre-M10 `9539ccd4`) | **PASS 221/221** | jsdom (test data) |
| `tests/jsdom/week_timeline.js` | **PASS 97/97** | jsdom (test data) |
| 7 views | 0 page errors, 0 console errors | jsdom (test data) |
| V ±4 against the board right panel (tab bar, strip), e2e 0.00 px placement, screenshots, §5a T1–T8 pixel parts (plot sizes, overlap, tooltips), R regression, contrast of the tab / strip text in a browser | **not run here (no browser)** | — |
| Actual Mac / live data | not tested | — |

Outputs: `docs/market-desk/m11/` (paths replaced by `<work>` / `<repo>`).

## M11W: the Week tab matches the approved design C round 3b (Claude Duet, 16 Dec 2026; DECISIONS T-24)
**Branch** `claude/week-match` from `2c7273d` (main, M11). **Base** `ff0a7bc6d8b126134bd799b072b2a28b9a588a79f0c3b535d5765c4713397688` → **result** `49e152d25ff442574cc5d5889145076ecae34cd0e1b9b04ecce23c030782f723`, built by `python3 design/build/m11w_week_match.py` (asserts the base SHA, exact-count replacements, refuses a second run).

**Why:** Tarun compared the merged Week tab with the approved mockup at 1440 × 900: the shell's 212 px card column was shown beside the Week tab's own Markets column (centre squeezed), there was no Month card under Markets, and the Rules column started folded (first-visit default was ≥ 1800 px).

| Area | Change |
|---|---|
| Shell on the Week tab | `render()` toggles class `wkw` on `#shell` while `S.view==="plan"`; above 860 px `.shell.wkw.dkwide` has one grid column and `.shell.wkw .side` is not displayed. `sideHtml()` still renders (output unchanged). Other tabs unchanged. At ≤ 860 px (stacked shell) the side stays, so the top bar's Month button still opens its calendar on the Week tab |
| `mdSideW()` | 0 on the Week tab, so `wtCentreW()` (lanes, 4H chart, Today strip wrap) uses the full window: 880 px centre at 1440 with both columns open |
| Month card | Under Markets in the left column, as design C: section `month` (in `WT_SECS`, state in `mdWeekUi.off`), "Month · December 2026", previous / next month on the existing `data-mon` handler (`S.month`; the side column's month moves with it), Month · Trades · Win rate · Avg trade from the new shared `mdMonth()` (same filter and `stats()` that `sideHtml()` now also uses; its output is byte-identical), the Month value also in the other unit, Charts folder, `data-act="backup"` Back up now with the last backup date. Collapsed strip unchanged (keeps its backup button). Left column label "Markets and month" |
| Right column default | First visit: open from 1280 px (was 1800). `mdWeekUi` gains `v:2`; a stored layout without it is migrated once at ≥ 1280 px (rc true, or the rc that Focus restores; lc / focus / off kept; saved). Narrower: not migrated, not saved, so the first wide visit migrates. `wtSave` became a function declaration so the migration can save |
| CSS | New `<style>` block `MARKET DESK M11W` (13 rules): 2 `.shell.wkw` rules inside `@media(min-width:861px)`, 11 Month card rules rooted at `.wk2`, tokens only, no colour literals |

Storage: no schema change; `mdWeekUi` gains `v`.

**Harness** (`tests/jsdom`): new `week_match.js`; `csslint.js` allows the `M11W` block's `.shell.wkw` rules (only inside `@media(min-width:861px)`; the block's other rules must be rooted at `.wk2`); `run_all.sh` prints the M11W block line; `plan_hooks.json` rewritten from the M11W render (reviewed: `plan.*.main.html` equals the M11 render once the Month card and the label are taken out, except the timeline SVG, drawn 224 px wider); `m10_workflow.js` G now expects `wtCentreW` = base + 224 and equal `wtHeights` except where the base's Today strip wrapped and M11W's does not, with `v:2` layouts.

| Check | Result | Level |
|---|---|---|
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`), before and after | static |
| Rebuild from `ff0a7bc6` (clean copy) | same SHA `49e152d2…`; a second run refuses ("M11W already applied"); the M10d file is refused (base SHA mismatch) | static |
| `tests/jsdom/week_match.js` | **PASS 64/64** (A side column per tab, `mdSideW`, `wtCentreW` 880, 860 px rules; M Month card = side stats for Dec / Nov, month buttons, collapse + reload, backup, strip; L first visit 1440 / 1280 / 1200, migration, v:2 kept, narrow not migrated, Focus) | jsdom (test data) |
| `tests/jsdom/run_all.sh` vs M11 (`ff0a7bc6`) | **PASS**: 21 snapshots, 19 byte-identical (every `*.side.html`, Calendar, Studies, Chart, Journal, Review, Insights); `plan.*` match the rewritten `plan_hooks.json`; 0 page errors on 7 views; csslint 0 fail (13 added, 0 removed, 0 changed, 0 new colour literals); `calendar_list.js` 248/248 | jsdom (test data) |
| `tests/jsdom/week_timeline.js` | **PASS 97/97** | jsdom (test data) |
| `tests/jsdom/m10_workflow.js` (vs `9539ccd4`) | **PASS 221/221** (G updated, above; was 218/221 with the old G, which failed by design) | jsdom (test data) |
| `tests/jsdom/m10d_tabs.js` (vs M10c) | **PASS 123/123** | jsdom (test data) |
| `tests/jsdom/m11_right_panel.js` (vs M10d) | **PASS 74/74** | jsdom (test data) |
| Preview smoke (`smoke4.js`, preview built from this file in a scratch folder) | 7 views render, 0 page errors, no undefined / NaN text | jsdom (test data) |
| 1440 × 900 screenshots against the mockup, contrast, real browser layout at 1280 / 860 | **not run here (no browser)** | — |
| Actual Mac / live data | not tested | — |

## M12: Market Context and ICT Everything cards (right panel, Context tab) (16 Dec 2026)
**Branch** `claude/m12-context` from `36487d2` (M11). **Base** `ff0a7bc6d8b126134bd799b072b2a28b9a588a79f0c3b535d5765c4713397688` → **result** `29765372f9d413573a9a78b99a34acaa00cde110791f3550706e4f054fad00d3` (after the review fixes; first build `0a215a6d…`), built by `python3 design/build/m12_context.py` (asserts the base SHA, exact-count replacements that stop on any miss, refuses a second run; F0 §5 row M12).

**What changes** (the Context tab of the Chart tab's right panel, and the collapsed strip; nothing else)
| Area | Change |
|---|---|
| Market Context card | Top of the Context tab. Read only, for the chart's asset, each value from what the app already computes: symbol icon (`mdSym`), symbol, "cTrader CFD"; **bias tag** = Tarun's weekly plan bias (`plans(weekOf(nyToday()))[sym].bias`: ↑ Weekly long / ↓ Weekly short / Weekly wait; no tag without one; never from price); **price** and **% change** = the MARKETS row (`mdWlRow`: last 15m close, change against the D1 close before the price's New York trading day); **Weekly high / low** = the Week tab's week so far from Sunday 17:00 (`wtLane`; its cache is dropped when a live tick has moved the last close, so it is recomputed by the same function); **Daily high / low** and **PDH / PDL** = the 15m high / low of the Zones overlay's own trading day and the weekday before it (17:00 New York roll, weekends skipped; `wlDays` + `wlSvg`'s `rg`), so the card's PDH / PDL are the PDH / PDL lines the chart draws; in **Replay** every value (price, %, week so far, day, previous day) is taken up to the replay candle, with a "Replay Mon 12-14" tag; **Weekly profile** = the workflow's line (`mdFlow(sym)[1].sub`: Low formed / High formed / High / low not formed yet, from the plan). Missing values show "—". While the asset loads: "Loading prices…"; with no files: "No cTrader prices for SYM" (the chart's own words); the profile row stays. Refreshed by a 1 s check that rewrites the body only when its HTML changed |
| ICT Everything card | Below it. "Show on the chart" = the ICT menu's switch (`data-exlay="ict"`, same handler, `sfpExLay`; "Shown on 30 min and below" above 30m, as the menu). A two-column tick list of the 15 `ICTO` items in board order (CBDR box, ASIA box, FLOUT box, SD lines, Weekly open, Monthly open, Day of week, Range table, 08:30 / 09:30 / 13:30 opening prices, Session fill, Asia 20–00, London 03:00, Equities 09:30; each with the menu's full label as its title) and SD count: `data-ictk` / `data-ictn`, so the existing change handler does the work (same `ICTO`, same `sfpIct`, same redraw). That handler now ends with `exIctSync()`, which ticks every open copy (toolbar ICT menu, Layers tab, card) from the one `ICTO`, so two live copies cannot disagree. "Range profile today" = the chart's range table "Suggested SD" (CBDR / ASIA / FLOUT), read from that table (shown only when the chart shows it: FX, ICT on, Range table on, 30 min and below); a MutationObserver on the chart box's own `.extbl` updates it at once |
| Strip | The weekly bias as vertical text at its foot ("US500 · LONG"; long / short only; text, not a control) |
| CSS | One new `<style>` block `MARKET DESK M12` (45 rules), every selector rooted at `.exw2 .exrpn` / `.exw2 .exside.exstrip`, tokens only (`--soft`, `--card`, `--page`, `--line`, `--ink`, `--ink2`, `--mut`, `--acc`, `--chk`, `--pro`, `--pros`, `--los`, `--loss`, `--dn`, `--warn`). All 22 new classes start `mx` and are absent from the base file (first draft used `sh` / `lg` / `wt` for the tag; `wt` is the Week tab's class and `.ex .sh` a base rule, so they were renamed `mxgs` / `mxgl` / `mxgw`, `mxss` / `mxsl`) |

**Left out:** the absolute point change beside the % (the app computes none); Defaults and the ICT strength slider (they stay in the ICT menu and the Layers tab). The spec's "ICT items that are on" is built as all 15 items with their ticks, so an off item can be turned on. Nothing new is computed: no bias from price, no signals, scores or predictions.

Storage: one new UI-only localStorage key, `sfpExCards` = `{"mc":true|false,"ict":true|false}` (the cards' open / closed state, spec §5 "Cards … state remembered"; as `sfpExRTab` / `mdCalUi`); first launch both open, written only when one is opened or closed. No schema change.

**Review fixes (16 Dec, amended into the M12 commit)**
| Finding | Fix |
|---|---|
| Must-fix: the card's day numbers did not match the chart. It read the D1 file (the broker's day edges; with no D1, `dkResample` splits at midnight), while the only PDH / PDL on the chart is the Zones overlay (`wlSvg`: the chart's candles, 17:00 roll, weekends skipped, previous day = `rg(PD-7h, PD+17h)`) | `wlSvg`'s day finding (two lines) moves unchanged into `wlDays(T)` → `[D, PD]`; `wlSvg` calls it (its output byte-identical to the base: called directly on 258 cut-offs × 3 assets, and the chart box with every zone drawn, live and in Replay); the card calls it with the last 15m candle and takes the 15m high / low in `[D-7h, D+17h)` (today) and `[PD-7h, PD+17h)` (previous day), `wlSvg`'s `rg` on `D.m15`. The D1 file now only feeds the % (as MARKETS). The card uses `D.m15` on every timeframe; the Zones overlay uses the chart's candles (5m on 5m), so on 5m they agree when the 5m and 15m files hold the same highs and lows (they come from the same cTrader prices) |
| Should-fix 1: Replay | While `EX.rp` is on, the card uses the 15m rows up to `EX.rp.t` (as `exCornerHtml`): price and % (`mdWlRow`'s maths, `exMcPx`), the replay week so far (`wtLane`'s window; "—" when the 15m file starts after that week's Sunday, where `wtLane` would use 4H closes), the day and previous day; a `.rptag` "Replay Mon 12-14" (the corner's tag). The bias tag and profile stay this week's plan (the bias `wlSvg` draws with in Replay). Back to live when Replay stops |
| Should-fix 2: the card deletes entries from `WT.lane` | Kept, documented: `WT.lane` is the Week tab's per-asset memo of `wtLane(a, mon)` (key: week, data load, 15m length), so a live tick that only moves the last close leaves it stale. The card deletes that asset's entry when its `px` differs from the last close, and `wtLane` rebuilds it from the same `DK.data`. Harmless: the cache is read only through `wtLane`, which rebuilds any missing entry; nothing keeps the old object; the Week tab then shows the same lane with the newer price. Not done in Replay |
| Should-fix 3: card state remembered | `sfpExCards` (above); the cards read it (not `S.exSec`, which the base handler still writes) |


**Harness** (`tests/jsdom`): `compare.js` lets `exec.*.main.html` (M11 base) differ only by the two cards at the top of the Context tab and the strip's bias; everything else in the page and the panel byte for byte (`MD_M12=strict` turns it off); `csslint.js` lets added rules through only inside the `MARKET DESK M12` block, rooted at the right panel / strip; `run_all.sh` prints the M12 block line; new `m12_context.js` (its chart stub can draw: `geo`). First `run_all` run failed on `exec.side.html`: the range profile appeared on the 1 s tick, which made the page change late, so the harness's settle ran into the watchlist's background fill (one more MARKETS row priced than the base snapshot). Fixed in the app by the observer on `.extbl` (the profile now follows the range table at once); the left column is byte-identical.

| Check | Result | Level |
|---|---|---|
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`), before and after | static |
| Rebuild from `ff0a7bc6` (clean copy) | same SHA `29765372…`; a second run refuses ("M12 already applied"); the M10d (`e3d1835b`) and M10c (`c6686b38`) files are refused (base SHA mismatch) | static |
| `tests/jsdom/m12_context.js` (vs M11) | **PASS 82/82**. **S** one M12 CSS block, no colour literals; 22 new classes, 2 ids and 20 names absent from the base, 10 reused classes are the base's (`rptag` the corner's); 14 functions byte-identical to the base (`exLayHtml`, `ictSvg`, `exOverlay`, `mdWlRow`, `wtLane`, `mdFlow`, `plans`, `exRsHtml`, `exX`, `exSetData`, `exLaySave`, `mdSym`, `mdWlLive`, `mdWlFill`); `wlSvg` = base with its day finding moved unchanged into `wlDays`; the ICT change handler = base + `exIctSync()`; one new localStorage key (`sfpExCards`); the bias read from `plans()` only; the card's days = `wlDays` + `wlSvg`'s `rg` on `D.m15`. **D** 12 asset × timeframe cases: price, %, weekly, daily, PDH / PDL equal to values worked out in the test (days with calendar dates) and to the app's `mdWlRow` / `wtLane`; profile, tag; XAUUSD same card on 5 timeframes; loading, no files; D1 rows of 11, 14, 15 Dec removed → day numbers unchanged. **Z** card PDH = Zones "PDH buy-stop raid" (XAUUSD, US30: short) and card PDL = "PDL sell-stop raid" (US500, EURUSD: long) on 15m and 5m; files cut at Mon 14 Dec 16:45 and 18:00 with spikes: Sunday 18:00 and Monday 16:45 count in Monday, Monday 18:00 in Tuesday, before the roll the previous day is Friday; 8 more card = Zones cases. **Replay** (picked through the chart's click handler) at Mon 03:00, Fri 10:00, Mon 16:45: every value = the candles up to the replay candle, PDL = the Zones label in Replay, tag "Replay Mon 12-14", the Fri week "—"; Replay stopped → the live card. Tag / plan / strip / range profile as before. **T** unchanged (15 items × 2 ways, SD count, switch, Defaults, Layers tab). **G** 22 states × 2 cases byte for byte as before; `wlSvg` called directly in base and candidate, every hour from Thu 10 Dec to Tue 15 Dec 08:00, long and short, XAUUSD / US500 / EURUSD: 774 calls, 0 differ; "All zones" on, 5 live and 3 Replay cases: chart box and Zones list byte for byte. **R** 6 pages = base; card order; `sfpExCards`: first launch open and nothing written, kept across a tab switch, a re-render and two reloads, a broken value → both open; 0 page errors | jsdom (test data) |
| `tests/jsdom/run_all.sh` vs M11 | **PASS**: every snapshot byte-identical except `exec.main.html`, which differs only by the two cards at the top of the Context tab; `exec.side.html` byte-identical; `plan.*` match `plan_hooks.json`; 0 page errors on 7 views; csslint 0 fail (45 added, all in the M12 block rooted at the right panel; 0 removed; 0 changed; 0 new colour literals); `calendar_list.js` 248/248 | jsdom (test data) |
| `tests/jsdom/m11_right_panel.js` (vs M10d) | **PASS 74/74** | jsdom (test data) |
| `tests/jsdom/m10d_tabs.js` (vs M10c) | **PASS 123/123** | jsdom (test data) |
| `tests/jsdom/m10_workflow.js` (vs pre-M10 `9539ccd4`) | **PASS 221/221** | jsdom (test data) |
| `tests/jsdom/week_timeline.js` | **PASS 97/97** | jsdom (test data) |
| 7 views | 0 page errors, 0 console errors | jsdom (test data) |
| V ±4 against board-Desk-1440 (both cards, strip bias), e2e 0.00 px placement, screenshots, contrast of the tags in a browser | **not run here (no browser)** | — |
| Actual Mac / live data | not tested | — |

Outputs: `docs/market-desk/m12/` (paths replaced by `<work>` / `<repo>`).

**Rebuilt on week-match (16 Dec 2026; DECISIONS T-25).** The M12 commit was cherry-picked onto branch `claude/m12-m13` from the week-match build (PR 8, `0bc562f`). `design/build/m12_context.py` now asserts base `7b93f96442cb91cd84e82579cd6df957fdc52a0328ed284f35bdde5eef58e7bc` → result `65399da1649be81d72d22459dd91f5af349ce25030e3c97f7da35fac3da09474`. One anchor moved: the M12 `<style>` block now goes after the `MARKET DESK M11W` block (the M11 block is no longer the last one before `</head>`); every other replacement matched its exact count unchanged. A second run refuses ("M12 already applied").

| Check | Result | Level |
|---|---|---|
| Rebuild from `7b93f964` (clean copy of the week-match file) | `65399da1…`; second run refuses | static |
| `tests/jsdom/m12_context.js` (vs week-match `7b93f964`) | **PASS 82/82** (`docs/market-desk/m12/m12_context.week-match.txt`) | jsdom (test data) |
| Full regression on this branch | run with M13, see § M13 | — |

## M13: Sessions card and Today's Focus (right panel, Context tab); Chart tab MARKETS rows no longer overlap (16 Dec 2026; DECISIONS T-25)
**Branch** `claude/m12-m13` (M12 rebuilt on week-match, commit `6e5827f`). **Base** `65399da1649be81d72d22459dd91f5af349ce25030e3c97f7da35fac3da09474` → **result** `2e8f3642ba274955491c3022c8ebe4cf54a67a5b1d932705467a168125d98e01`, built by `python3 design/build/m13_sessions_focus.py` (asserts the base SHA and that its 13 classes and 9 names are absent, exact-count replacements that stop on any miss, refuses a second run; F0 §5 row M13). M12 and M13 go to Tarun as one PR to save his credit (T-25).

| Area | Change |
|---|---|
| Sessions card | Replaces the Context tab's Session rules block. London 02:00–05:00 ET and New York 07:00–10:00 ET side by side; the one that applies is highlighted ("Today", "Next trading day" on Saturday / Sunday) = the panel's own suggestion `exSugg(cur.R)` (New York when a rule hits). Then the base's header line, the rule rows and the legend, same text: each row icon ✓ / ! / ✗ / – and its label, with the detail **under** the label at full width (was a 18 / 150 / 1fr grid that wrapped the detail one word per line). Rows are `cur.R`, which `execHtml` builds as before (`exRules` for the chart's asset and today); "Reading the rules…" while there are none |
| Today's Focus card | Today's column of the Be active grid that `slActiveHtml` builds, read from its own HTML: per starred asset (the chart's asset first) its name and bias tag, the session (London / "Avoid London → New York"), rule hits and warnings, the 30-minute windows with their events, "Out" days. A line when the chart's asset is not starred; the grid's own line when nothing is starred or the calendar is loading; a line on a day without a column. Read only, no checkboxes |
| Be active this week | The same grid, byte for byte, in its own card, closed at first |
| Cards | `<details class="mxc">` like M12's (same header, chevron); open / closed state in M12's `sfpExCards` (keys `ses`, `tf`, `ba`, written only once one of them is toggled; M12's own writes unchanged). Order: Market Context, ICT Everything, Sessions, Today's Focus, Be active this week, Zones |
| Replay | Both cards stay today's (as the Market Context card's bias and profile); while Replay is on a line in each says so ("Replay on Mon 12-14: these are today's rules (Tue 12-15), not the replay day's"); a 1 s check shows / hides it |
| MARKETS rows (Chart tab left column) | CSS only (HTML byte-identical). The M9 row was icon \| name \| 54 px \| 40 px; in Inter "21,000.00" is ≈ 61 px and "−0.24%" ≈ 43 px, so price and % ran over the name and each other (Tarun's 1440 screenshot). Now `auto max-content minmax(0,1fr) auto`, gaps 2 px, row and list padding 2 px (were 5 and 6), the left column's own scrollbar hidden (it still scrolls): the name always shows in full (its own column), the % takes its width, the price takes the rest, right-aligned, and is clipped with an ellipsis only if it cannot fit (a real-browser render at 1440 showed the earlier name-ellipsis grid cutting names); price and % `min-width:0`; the bias arrow 3 px after it (`vertical-align:middle`); font sizes unchanged (12 / 12 / 11 px), tabular figures as before |
| CSS | One new `<style>` block `MARKET DESK M13` (41 rules): 37 rooted at `.exw2 .exrpn`, 4 at `.mkl .mkr`; tokens only; 13 new classes `mz*`, absent from the base |

Not changed: `exRules`, `exRulesFor`, `exSugg`, `beActive`, `slActiveHtml`, `ecNear`, `exData`, the watchlist functions, the M12 cards (all byte-identical); stored data and schemas; no new storage key.
**Left out (T-25):** Asia in the session bar (Tarun trades London and New York only); the spec's "windows done / total" count, the one-trade-a-day status and the strip's Today's Focus icon (not in the M13 brief); the replay day's own rules (new computation).

**Harness** (`tests/jsdom`): new `m13_sessions_focus.js`; `compare.js`, `csslint.js`, `run_all.sh`, `m11_right_panel.js` (S, the Context tab's content line) and `m12_context.js` (R, the base's old blocks cut) know M13 (README). First runs of the new test failed on the test itself (a regex for jsdom's `minmax(0px, 1fr)`, 12 rows with DXY, the watchlist's background pricing still running when the left columns were compared, `EX` not being a page global, the Be active section's class when it shows only a line, the fonts' path); fixed in the test, not the app.

| Check | Result | Level |
|---|---|---|
| `app/journal.html`, baselines | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`), before and after | static |
| Rebuild from `65399da1` (clean copy) | `2e8f3642…`; a second run refuses ("M13 already applied") | static |
| `tests/jsdom/m13_sessions_focus.js` (vs `65399da1`) | **PASS 24/24**. **S** 41 rules, tokens only, rooted; 13 new classes absent from the base; 19 functions byte-identical; `execHtml` = base with only the two lines replaced; no new key. **M** left column HTML byte-identical (12 rows, after both pages priced every row); every row 4 cells, `min-width:0`, ellipsis, font 12 / 12 / 11 px = base; width budget from the embedded Inter fonts: every name + arrow fits (least spare 1.9 px; at a −10.00% move EURUSD / GBPUSD / AUDUSD / XAUUSD would be clipped by 1.5–3.8 px with an ellipsis, never overlap). **D** 24 asset × date cases (6 assets; Mon, Tue, Thu, Sat): rule rows, header, legend = the base panel's; highlight = `exSugg` (New York 18, London 6). **F** 12 cases: Today's Focus = today's cells of the base's grid, chart's asset first, not-starred note; Be active grid byte for byte; no-starred line. **C** `sfpExCards`. **P** Replay. **R** 5 pages = base; 0 page errors | jsdom (test data) |
| `tests/jsdom/m12_context.js` (vs week-match `7b93f964`) | **PASS 82/82** | jsdom (test data) |
| `tests/jsdom/m11_right_panel.js` (vs M10d) | **PASS 74/74** | jsdom (test data) |
| `tests/jsdom/m10d_tabs.js` (vs M10c) | **PASS 123/123** | jsdom (test data) |
| `tests/jsdom/m10_workflow.js` (vs `9539ccd4`) | **PASS 221/221** | jsdom (test data) |
| `tests/jsdom/week_timeline.js` | **PASS 97/97** | jsdom (test data) |
| `tests/jsdom/week_match.js` | **PASS 64/64** | jsdom (test data) |
| `tests/jsdom/run_all.sh` vs M11 (`ff0a7bc6`) | **PASS**: compare 0 fail / 0 warn / 0 review (`exec.main.html`: the right panel = the base's with the five cards; `exec.side.html` byte-identical); 0 page errors on 7 views; csslint 0 fail (101 added: M12 45, M13 41, M11W 15; 0 removed; 0 changed; 0 new colour literals); `calendar_list.js` 248/248 | jsdom (test data) |
| Preview smoke (`smoke4.js`, preview built from this file in a scratch folder) | 7 views render, 0 page errors, no undefined / NaN text | jsdom (test data) |
| 1440 × 900 screenshots (Chart tab MARKETS, right panel cards), V ±4, contrast | **not run here (no browser)** | — |
| Actual Mac / live data | not tested | — |

Outputs: `docs/market-desk/m13/` (paths replaced by `<work>` / `<repo>`).

## M14 + M15 (+ M16 QA at 1440) · branch claude/m14-m16 from main 3a755bd

- **M14 bottom panel** (`design/build/m14_bottom_panel.py`, 2e8f3642… → 77d9f0f0…). The M6 chevron and its key `sfpExB` are unchanged; the panel gains a tab bar (Positions · Trades · Journal · Plan · News) and this week's R and $ on the right. Every value is read from what the app already has: open positions with `dkOutcome()` (the chart's own result), this week's journal trades, the week's review and trade notes, the Week tab's plan per asset, and this week's medium / high releases for the chart's asset from the Calendar's lines. A trade with R and no $ counts R × the risk in $ from the account settings, as the position tool does. Only the chosen tab is stored (`sfpExBt`). A tab click on the collapsed panel expands it.
- **M15 chart legend** (`design/build/m15_chart_legend.py`, 77d9f0f0… → 46f6e098…). CSS only: 12.5 / 500, tabular figures, symbol in the primary ink. The last-price pill and level / zone labels are untouched.
- **Tests.** `m14_bottom_panel.js` 16/16 (source, data per tab, empty state, the R × risk fallback, collapse and reload, the three buttons, the rest of the page byte-identical to main on 5 pages, 0 errors). `run_all`: compare 0 fail (compare.js cuts the new bottom-panel content, `MD_M14=strict` turns it off), csslint 0 fail with M14 / M15 block checks, calendar 248/248. `m10_workflow` 221/221. Frozen files unchanged.
- **M16 QA.** Real browser at 1440 (preview build): bottom panel open on Positions and News, then collapsed; no fixes needed. Not done: 1920, the left / right collapse combinations, the Mac run. Open design point: spec §3 puts Today's Focus in the slot under the right panel, beside the bottom panel; it sits in the Context tab since M13, so that slot is empty.

## M16 Today's Focus slot · branch claude/m16-focus from main 27da281

- **Change** (`design/build/m16_focus_slot.py`, 46f6e098… → 32451182…). With the right panel and the bottom panel both open, the Today's Focus card leaves the Context tab and sits in `section.exftf` at grid column 2, row 3, beside the bottom panel (spec §3; Tarun said "Move it" on 2026-12-16). With either panel collapsed it stays in the Context tab as before; Focus mode hides the slot; at ≤860px it stacks under the right panel. The card's HTML (`exTfHtml`) and its open / closed key (`sfpExCards` tf) are unchanged. CSS block "MARKET DESK M16", 4 rules rooted at `.exw2 .exftf`, tokens only.
- **Tests.** `m16_focus_slot.js` 8/8 (CSS block; card in the slot and byte-identical to main's; no slot with the bottom panel or right panel collapsed; slot kept on the Drawings tab; closing it is kept after reload; 4 pages equal main after undoing the move; 0 page errors). `m10_workflow.js` 221/221. `run_all.sh`: csslint PASS (M16 4 rules), calendar 248/248; compare: `exec.main.html` equal to the base once the move is undone (new `m16()` step in `compare.js`, `MD_M16=strict` turns it off). `exec.side.html` differs only in the GBPUSD MARKETS row's price (loaded or not when the page is captured); M16 doesn't touch MARKETS, and a fresh render of main (46f6e098) today gives the same `exec.side.html` byte for byte.
- **Real browser at 1440** (preview build): bottom panel open on News, Today's Focus under the right panel; with the bottom panel collapsed the card is back in the Context tab.
- Frozen files unchanged (`e371b8db…`, `890332de…`, `304eec7d…`).

## CI1 — shared pieces (T-58) · branch feat/chart-interactions

CI = chart interactions: these four sections are named, not numbered, because parallel work on main took M36 to M42 while they were built.

Numbering note (older wording, kept): built as "M36 / T-50" on main `f78baad`; main then took M36 / M37 and T-50 / T-51 for its perps work, so this is CI1 (CI2 right-click menu, CI3 symbol search, CI4 drawing selection) under T-58. The first baseline below was taken on the pre-perps build `27676fc2…`; later comparisons use `fd4fb5af…` (main with perps).

> Written on the pre-integration base (the CI1 build `2770896e…`, main `f78baad` + the shared pieces); its tables keep that base's SHAs and numbers. The final numbers on main `81b89a8` are in the Integration section below.


**What changed** (`design/build/ci1_shared.py` + `.css` + `.js`, `fd4fb5af…` → `2770896e9d9a9c300b61f2ee8733450b77af26b6ef1450fa12f3ee019b765c6d`). Nothing visible on its own: no menu, dialog or toolbar opens until CI2–CI4 call it.
- `mdMenu` (one context menu / popover for all three features), `mdDlg` (centred dialog shell), `mdFtb` (floating toolbar shell + grip drag), `mdKeys` (one keyboard registry on `e.code`, typing guard, `onLetter` hook), `exAt` / `exPxFmt` / `exLastPx`, `drwPatch`, `MDX` slots and the `/* MD SLOT CI2|CI3|CI4 JS|CSS */` anchors. One CSS block `MARKET DESK CI1` rooted at `#mdLayer` / `.mdpop` / `.mddbk` / `.mddlg` / `.mdftb`, tokens only (`color-mix` for shadows).
- Five reviewed edits to existing code: `drwList` (skips `hid`, `tfs` without the chart's timeframe, orders by `z`), `drwOne` (`txt`, `lw`, `ls`), `render()` (`mdMenu.sync()`, closes a menu when the tab changes), `exMount` (one `contextmenu` listener on the chart box). A drawing without the new fields is drawn byte for byte as before; nothing is rewritten by loading. `tpl` is stored only (no look of its own).
- `mdProbe()`: one function the block declares so the tests and the benchmark can reach the block-scoped state; nothing in the app calls it.
- Does not change: trading logic, sessions, ICT / Zones, LWC workarounds, stored geometry, any existing key (the page's own keys run first and keep priority; keys the page owns are display-only in the registry), live feed, server, Studies, Journal.

| Check | Result | Level |
|---|---|---|
| Frozen SHAs (`journal.html` e371b8db…, baselines 890332de…, 304eec7d…) | unchanged before and after | static |
| Rebuild from `fd4fb5af…`; second run | `2770896e…`; "CI1 already applied" | static |
| `tests/jsdom/ci1_shared.js` | **PASS 156/156**: build minus the two blocks and 4 line edits = base byte for byte; CSS rooted, no colour literal, all classes new; slots once; menu (items, keys, submenus, viewport flips, closes, balanced listeners); dialog; grip drag (one move per frame); registry and letter hook; `exAt` / `exPxFmt` incl. HL:BTC and HL:PEPE; right-click routing; 13 drawing types × 6 selections + older fields + long / short positions byte-identical to base; `hid` / `tfs` / `z` / `lw` / `ls` / `txt`; `drwPatch` + ⌘Z restores the exact object; nothing written on load; no new timer, one new document `keydown`, no extra idle rAF | jsdom (test data) |
| `tests/perf/ci1_browser.js` | **PASS 16/16** in real Chrome 1440 × 900: `exPxFmt` = the real chart's `priceFormatter` = `toFixed(dec)` for EURUSD 5, USDJPY 3, US500 2, XAUUSD 2; `exAt`; menu and submenu inside the window, flip at the corner; Esc closes only the menu; ArrowDown skips disabled / separator; `lw 4` + dashed reach the SVG; ⌘Z restores; right-click without handlers not prevented; 0 errors. Perps symbols: not run in Chrome (no perps data in the fake world); covered in jsdom | browser test (test data) |
| 7 views rendered in jsdom, base vs CI1 | every snapshot byte-identical (incl. errors.json) | jsdom (test data) |
| `run_all.sh` vs M11 base (the harness's own reference) | same 22 compare failures as on `fd4fb5af…` (stale reference for the Studies / Week tab; list identical); csslint PASS, "CI1 block: 26 rules, all rooted…"; calendar 248/248 | jsdom (test data) |
| Regression, every script, `fd4fb5af…` vs CI1 | identical result and identical failing lines for all (table below) | jsdom (test data) |
| Chart lag benchmark, 5 runs each, back to back (`bench-base.json`, `bench-ci1.json`) | `--compare` **PASS**: p95 frame 16.7–16.8 ms both; scripting ms crosshair 98.8 → 104.0, pan 348.6 → 383.2 (+9.9 %), zoom 25.9 → 26.7, drag 270.6 → 268.0, idle 19.9 → 18.6; long tasks equal | browser test (test data) |
| Same, repeated (`…-rerun.json`) | base vs base2: pan +7 %, drag +5 % with no change at all; CI1 vs base2: crosshair +12.6 ms, drag +33 ms → `--compare` **FAIL**. Diagnosis: machine drift between sequential runs (the later run was slower in both pairs). The code path that runs per frame / per move is the same plus a few property reads in `drwList` / `drwOne` | browser test (test data) |
| Alternating A/B, 7 runs each (`--vs`, `bench-base-alt.json`, `bench-ci1-alt.json`) | `--compare` **PASS**: crosshair 113.6 → 117.7 ms, pan 393.4 → 377.0, zoom 25.0 → 25.3, drag 292.5 → 309.1 (+5.7 %), idle 18.4 → 18.2; p95 frame equal; long tasks equal. This is the number to quote | browser test (test data) |
| Actual Mac / live data | not tested | — |

Regression scripts (base `fd4fb5af…` = CI1, same failing lines in each; "pre-perps" = `27676fc2…`): the pre-existing failures are old per-milestone checks whose reference no longer matches the app, not CI1 regressions.

| Script | pre-perps | fd4fb5af (perps) | CI1 |
|---|---|---|---|
| m10_workflow | 217/221 | 215/221 | 215/221 |
| m10d_tabs | 116/123 | 115/123 | 115/123 |
| m11_right_panel | 71/74 | 70/74 | 70/74 |
| m12_context | 75/82 | 75/82 | 75/82 |
| m13_sessions_focus | crash (line 218) | crash (line 160) | crash (line 160) |
| m14_bottom_panel | 14/16 | 14/16 | 14/16 |
| m16_focus_slot | 4/8 | 4/8 | 4/8 |
| m17_watch | 27/29 | 27/29 | 27/29 |
| m18_week_live | 13/15 | 13/15 | 13/15 |
| m20_calendar_fold | crash (`.open` of null) | same | same |
| m21_m23 | 20/21 | 20/21 | 20/21 |
| m24 | skip (M34) | skip | skip |
| m27 / m28_rr / m30_studies / m31_import / m34_board | 6/6, 33/33, 2/2, 38/38, 49/49 | same | same |
| week_match / week_timeline / calendar_list | 64/64, 97/97, 248/248 | same | same |
| m35_perps (new on main) | n/a | 34/34 | 34/34 |
| tests/marketdata, tests/mac_app (3) | n/a / pass | pass | pass |
| ci1_shared (new) | n/a | n/a | 156/156 |

Diagnosis of the pre-existing failures (one line each): they check a milestone against a base from its own day (M10–M21 compare files, DOM hooks and text that M17–M34 and the perps have since changed on purpose), and `run_all`'s `compare.js` still holds the pre-M24 Studies contract. None is touched here.

Screenshots (Chart tab, 1440 × 900, demo pieces only, `docs/market-desk/ci1/`): `menu-at-cursor.png` (menu with a submenu, shortcuts, separators, checked / disabled / danger rows), `menu-flip-bottom-right.png`, `floating-toolbar-shell.png`, `dialog-shell.png`, `drawing-lw4-dashed.png`, `chart-before.png`. The demo text only imitates the screenshot's layout.

Limitations: the menu's look follows the described TradingView layout, not Tarun's screenshots (not visible to the builder). `drwKey` is unchanged: every store change already bumps `DRW.ver`, and the timeframe is in the key through the step, so `hid` / `z` / `tfs` need no extra key part. A hidden drawing is still listed by the Drawings tab (CI4 decides). `mdKeys` entries for keys the page owns (Option+R, Esc, Delete, f, l, s, ⌘Z) show a glyph but never run; CI2's Option+R item must call the existing reset.

## CI2 — Chart right-click menu (T-58)

> Written on the pre-integration base (the CI1 build `2770896e…`, main `f78baad` + the shared pieces); its tables keep that base's SHAs and numbers. The final numbers on main `81b89a8` are in the Integration section below.

**What changed** (`design/build/ci2_chart_menu.py` + `.js` + `.css`, `2770896e…` → `019a65fdb8ceb1abbe62b94f13c478209e1b64ee0d65990f04a12bab5b2cae49`). Every byte is inside the CI2 slots of the CI1 block (the slot comments are kept, the code sits just above them); no other line of the app is edited.
- **Menu** `MDX.chartMenu(e, at)`: Reset chart view (⌥ R, the page's own reset) · Copy price P · Paste (⌘ V → `MDX.paste(at)`, disabled until CI4 defines it and something is copied) · Add alert on SYM at P… (⌥ A) · Sell 1 SYM @ P limit|stop (⌥ ⇧ S) · Buy 1 SYM @ P stop|limit (⌥ ⇧ B) · Add order on SYM at P… (⇧ T) · Lock / Unlock vertical cursor line by time · Table view · Object tree · Chart template ▸ · Remove N indicators (only when ICT / Zones are on) · Settings… . Six separators as in the layout. P is read from the pointer in the drawing layer's own coordinates and written with `exPxFmt`; SYM is the display name (BTC-PERP for perps). Both sides of the order pair are always listed; below the last price the pair reads Buy limit / Sell stop.
- **Planned orders**, never orders: Sell / Buy and the Add order dialog place a planned short / long with the M28 code's own click defaults (stop 1.5 × recent candle size, target 2R, same stored fields), entry = P, selected so the M28 bar shows, undoable (⌘Z), saved as a position. The dialog has no side preselected (Place stays disabled until Buy or Sell is picked), Entry / Stop / Target, 1R · 1.5R · 2R · 3R, and M28's wrong-side messages. No request is made anywhere.
- **Alerts** `MDX.addAlert({sym, price, label, did})` (CI4's contract): stored in `settings/chart` `alerts` [{id, sym, price, label, did, at}], drawn per symbol as a dashed line with a bell label at the right edge (an SVG overlay in the chart box, redrawn only when the drawing engine's own render key changes), click or right-click the line → Edit… / Remove, listed under "Alerts" in the Object tree, ⌘Z restores removals / edits. Nothing notifies; no monitor / server change.
- **Object tree** `MDX.objectTree()` opens the M11 Drawings tab; every row gains show / hide (`hid`), lock (`lock`) and delete; hidden rows stay listed, dimmed, with an eye-off icon. **Chart template** ▸ saves `{chs, ict, lay}` under `settings/chart` `chartTpl` (alerts and templates are not inside a template), loads through CHS / ICTO / EXLAY and the page's own save keys, × deletes. **Remove N indicators** turns ICT / Zones off through EXLAY (page's key) and ⌘Z restores. **Settings…** (`MDX.chartSettings`) opens the Chart tab's own settings: the right panel's Layers tab. **Table view**: the visible candles, newest first, 60 rows in the page at a time (scroll-windowed). **Vertical line**: localStorage `mdVLock` {symbol: bar time}, per symbol, follows its candle on pan / zoom / timeframe.
- **Mechanics.** Three function bindings are reassigned inside the slot: `drwRender` (also draws the alert / vertical-line overlay from the existing render loop; no loop of its own), `exDrwHtml` (Drawings tab rows + Alerts group), `dkUndo` (one extra history entry kind for alerts / Remove indicators). One `crosshair` subscription stores the last pointer point (one assignment). One `click` listener on `#main` for the new row buttons. No timer, no observer, no network.
- **Does not change**: trading logic, sessions, ICT / Zones calculations, LWC workarounds, stored geometry, existing keys, drawings and positions.

Finding on CI1 (**fixed in the integration**: `exAt` now measures from the drawing layer and `mdAt` is gone): `exAt` measures from the chart box's border edge, the drawing layer sits 1 px inside it, so `exAt(...).price` is 1 px (about 2 ticks on EURUSD 15m) off the crosshair's price. CI2 recomputes the pointer from the drawing layer (`mdAt`); CI3 / CI4 should do the same if they use `exAt` for a price.

| Check | Result | Level |
|---|---|---|
| Frozen SHAs | unchanged (`e371b8db…`, `890332de…`, `304eec7d…`) | static |
| Patch script: applied to CI1 build, second run, `--stack` on CI1 | `019a65fd…`; "CI2 already applied"; same SHA | static |
| `tests/jsdom/ci2_chart_menu.js` (new) | **PASS 137/137**: build minus the two CI2 chunks = the CI1 build byte for byte; CSS rooted at `.mddlg`, tokens only; no timer / observer / network in the code; every label for EURUSD 5 / USDJPY 3 / US500 2 / XAUUSD 2 decimals and BTC-PERP; shortcut column; Paste enable rule; limit / stop pairing above and below; position entry exact, M28 defaults, saved, selected, ⌘Z; keys ⌥⇧S ⌥⇧B ⇧T ⌥A (cursor price, last price, tool on, typing); Add order dialog validation and R buttons; alert create / edit / remove / reload / per symbol / undo / `MDX.addAlert`; vertical line lock / reload / per symbol / timeframe; table rows = visible candles, window ≤ 60 of 2,500; object tree hide / lock / delete + undo, geometry untouched; Reset, Copy (+ textarea fallback), Settings, Remove indicators + undo, template save / load / delete round trip; arrows / Enter / Esc; no fetch / XHR; 0 page errors | jsdom (test data) |
| `tests/perf/ci2_browser.js` (new) | **PASS 45/45** in real Chrome 1440 × 900: real right-click, labels = the scale's price under the pointer, menu inside the window, arrows + Enter + clipboard, Esc, below / above last price, Sell placed with the drawn entry line on the scale (**0.00 px**), ⌥⇧S / ⌥⇧B / ⇧T / ⌥A with the real pointer, alert line on its price (**0.00 px**) also after a pan, click → Edit / Remove, ⌘Z; vertical line on its candle after a pan and after ⌥R (**0.00 px**); table view; Object tree hide / undo; Settings; Remove indicators + ⌘Z; template save / load; menu opens in 0.9 ms; no request after start-up; 0 errors | browser test (test data) |
| `tests/jsdom/ci1_shared.js` | PASS 156/156 once its X6 check was made to remove the CI2 / CI4 handlers first (obsolete as written: with CI2 the chart menu exists; replaced, old result kept: X6 failed 155/156 before the edit) | jsdom (test data) |
| Full regression, every script, CI1 vs CI2 | identical result and failing lines for all (table below). The M12 failing line lists `mdVLock` among the keys read (that check was already failing) | jsdom (test data) |
| csslint | PASS (0 fail, 0 new colour literals); CI1 block 46 rules, all rooted | static |
| Chart lag benchmark, 7 alternating runs each (`bench-ci1-alt.json`, `bench-ci2-alt.json`, `bench-compare.txt`) | `--compare` **PASS**: crosshair script 104.3 → 113.4 ms (+8.7 %, the one added crosshair subscription), pan 376.7 → 373.8, zoom 25.3 → 25.8, drag 288.6 → 284.7, idle 19.3 → 19.7; p95 frame 16.7–16.8 ms both; long tasks equal. Benchmark world has no alerts or locked line | browser test (test data) |
| Actual Mac / live data / perps in Chrome | not tested | — |

Regression table (CI1 = CI2 in every row; "same lines" = identical FAIL lines in the logs): m10_workflow 215/221, m10d_tabs 115/123, m11_right_panel 70/74, m12_context 75/82, m13 crash line 160, m14 14/16, m16 4/8, m17 27/29, m18 13/15, m20 crash, m21_m23 20/21, m24 skip, m27 6/6, m28_rr 33/33, m30 2/2, m31 38/38, m34 49/49, week_match 64/64, week_timeline 97/97, calendar_list 248/248, shim_pull / mac_cal_feed / mac_ct_import ok, m35_perps 34/34, ci1_shared 156/156, **ci2_chart_menu 137/137** (new). `ci1_shared` P3 (idle rAF count) is jittery when five scripts run at once (68 vs 74 once); alone it passes (70 vs 70, 68 vs 70, twice).

Screenshots (`docs/market-desk/ci2/`, Chart tab 1440 × 900, test data): `menu-above-last-price.png`, `menu-below-last-price.png`, `alert-dialog.png`, `alert-line.png`, `alert-menu.png`, `sell-placed.png`, `add-order-dialog.png`, `vertical-lock.png`, `table-view.png`, `object-tree.png`, `template-submenu.png`, `template-save.png`.

Limitations: Paste does nothing until CI4 defines `MDX.paste`; the alert line has no drag-to-move and no notification (by design); a perp's menu was checked in jsdom only (no perps data in the Chrome world); the template list shows × as a text glyph in the shortcut column (the shared menu has no per-row button); templates are not undoable; the planned position is invisible if the Positions layer is off.

Stacking notes for the lead: non-slot anchors edited: **none**. Top-level names added (check for clashes with CI3 / CI4): `mdSymName mdCpt mdChFor mdOv mdOvK mdAV mdVLc mdPress mdUndoPush mdUndo0 mdCur mdIdle mdAlerts mdAlertsSet mdOvRefresh mdAlertEdit mdAlertRemove mdForm mdAlertDlg mdWrapRender mdOvEl mdOvDraw mdOvClick mdAlertMenu mdPlace mdOrderDlg mdVLockToggle mdTpl mdTplSave mdTplLoad mdTplDel mdTplSaveDlg mdTplOpen mdTplHook mdTplClick mdTplItems mdIndCount mdRemoveInd mdCopy mdOrderSides mdAt mdWhen`. Reassigned bindings (CI4 must not replace them blindly, wrap them): `drwRender`, `exDrwHtml`, `dkUndo`. The page keeps function declarations block-scoped, so tests reach them only through `MDX.ci2` (`cpt`, `render`, `vlock`, `CHS`, `ICTO`, `EXLAY`, `dkRd`, `mdAlerts`).
README note for tests/jsdom: `ci2_chart_menu.js <candidate> <CI1 build 2770896e…>`; `tests/perf/ci2_browser.js <app.html> <outdir>` needs `MD_LWC`.

## CI3 — Symbol search dialog (T-58)

> Written on the pre-integration base (the CI1 build `2770896e…`, main `f78baad` + the shared pieces); its tables keep that base's SHAs and numbers. The final numbers on main `81b89a8` are in the Integration section below.

**What changed** (`design/build/ci3_symbol_search.py` + `.js` + `.css`, `2770896e…` → `a9310b2ac2f8b9db82441ecdf8c40db7ae9eb0167786cfdfbd8db230c7413273`). Fills the CI3 JS / CSS slots of the CI1 block.
- `MDX.openSearch(initialText)`: an `mdDlg` (640 wide, header hidden, layout from Tarun's screenshot, Market Desk dark tokens): search icon, autofocused box with the caret at the end, `Clear` (hidden when empty, refocuses), filter chips, rows (icon from `mdSym` / the perp lettered circle, symbol with the typed letters in bold, full name with the match marked, badge FOREX / FUTURES / CRYPTO / INDEX / STOCK / COMMODITY, source on the right in ink2).
- `mdSymTable()`: one data-driven table: the watchlist's cTrader markets (`assets()`; FX pairs Forex, US500 / US100 / US30 / DXY Indices, XAUUSD / USOIL Commodities, default Futures), the Hyperliquid perps once `PV.list` exists (`HL:<coin>`, shown `<coin>-PERP`, "<coin> perpetual", Crypto, source Hyperliquid), and `MDX.symSources` (functions returning rows: a future source just adds rows). Chips = All + the categories that have rows, in the order Forex, Futures, Crypto, Indices, Stocks, Commodities; any other category is appended.
- Ranking: exact symbol, symbol prefix, prefix of a word in the name, inside the symbol, inside the name; ties: cTrader first, then perps in the perps list's own order. Case-insensitive; punctuation ignored for the symbol (`eur/usd`). One pass, at most 60 rows drawn, input redrawn once per frame (rAF).
- Keyboard: up / down (scrolls into view), Enter opens through the page's own `data-exsym` delegate (same path as a MARKETS row), Esc / backdrop close, Tab cycles box / Clear / chips, left / right on a chip moves and selects it, a letter typed on a chip goes to the box. Mouse: hover highlights, click opens.
- Empty box: `Recent` (localStorage `mdSymRecent`, 8, newest first, ids no longer in the table left out). With a chip on and an empty box the chip's own symbols follow Recent (deviation from "nothing else": a chip would otherwise open on an empty list). No results: one muted line `No symbols match "<q>"`.
- Opens: any plain letter nothing owns (`mdKeys.onLetter`; the letter is put in the box and the keydown is prevented, so it is not typed twice; page-owned plain f, l, s never reach it, drawing tools are Option+letter so h t j v etc. DO open it), and a mouse press (pointerdown, button 0) on the symbol name in the chart legend (now a `<button>` that looks the same: `all:unset`, cursor only; pointerdown because the button is re-made on every live tick; the following click is swallowed; keyboard activation still works).
- Perps list: merged when the perps code has it (`pvMarkets`, its own 30 s cache; asks once per open if nothing is loading, else waits up to ~6 s for the fetch the page already started; never per keystroke; no new endpoint).
- Does not change: trading logic, sessions, ICT / Zones, LWC workarounds, stored data, drawings, positions, the perps code, live feed, server, Studies, Journal.

Non-slot anchors edited (exact old text, for overlap checks):
1. `exSetSym`: `}EX.sym=a;S.exAs=false;try{localStorage.setItem("sfpExSym",EX.sym)}catch(x){}}` gets `mdSymNote(a);` before `EX.sym=a` (every symbol change feeds Recent: MARKETS rows, search, watched-zone and Week buttons).
2. `exLegend`, two identical strings (count 2): `'<b>'+esc(pvIs(EX.sym)?pvName(EX.sym):EX.sym)+' \u00b7 '+EX_TF[EX.tf][0]+'</b>` (the name becomes a button inside the `<b>`).
3. `exLegend`: `const el=EX.lgEl||(EX.box&&(EX.lgEl=EX.box.querySelector(".exlg")));` binds one click listener on the legend element (no document / window listener).

| Check | Result | Level |
|---|---|---|
| Frozen SHAs (journal e371b8db…, baselines 890332de…, 304eec7d…) | unchanged | static |
| Rebuild from `2770896e…` / second run | `a9310b2a…` / "CI3 already applied" | static |
| `tests/jsdom/ci3_symbol_search.js` | **PASS 85/85**: chips with / without perps and with a fake source (Futures, Stocks, Bonds), table rows, ranking, 60-row cap, highlight markup, no-results line, one redraw per frame, keyboard and Enter = MARKETS-row state (EX.sym, EX.tf, view, stored keys), perps path (`/api/perps/chart?coin=BTC`), Recent persistence / cap / unknown ids / damaged value, Clear, Esc, backdrop, chips (Tab, left / right), plain letters (h t j v e g x open; f l s, Option / Cmd / Ctrl, digits, other inputs, tool on, other tabs do not), legend button, no listener left on window / document, late perps | jsdom (test data) |
| `tests/perf/ci3_browser.js` | **PASS 20/20** in Chrome 1440 × 900: real typing e, u over the chart opens "eu"; rows / badges / source; arrow + Enter switches EURUSD → GBPUSD (state, storage, legend, Recent); the legend name is hit-testable and opens on pointerdown even when a live-tick redraw re-makes the legend before the release (B3a); Esc, focus not stuck; Crypto chip lists the stubbed perps in order; f / l / s / Option+H / other field do not open; 8 keystrokes over 300+ rows: 60 rows, < 50 ms each, no long task; 0 errors | browser test (test data) |
| Chart lag, alternating A/B vs CI1 (`bench-ci1.json`, `bench-ci3.json`, 9 runs) | `--compare` **PASS**: script ms crosshair 104.6 → 98.8, pan 320.3 → 305.0, zoom 23.5 → 21.6, drag 255.9 → 232.8, idle 18.1 → 16.5; p95 frame equal; long tasks equal. An earlier 7-run pass (`*-run1.json`, `bench-compare-run1-fail-pan-noise.txt`) FAILED on pan only (309.6 base vs 355.0 cand, with the base run unusually low: base pan ranged 276-380 ms between runs on a machine shared with other test runs); the change touches no pan code path (one pointerdown listener on the legend). The 9-run repeat passes in every scenario | browser test (test data) |
| csslint | PASS; "CI1 block: 54 rules, all rooted at the shared popover shells" (no new root needed) | jsdom |
| `m35_perps` 34/34, `calendar_list` 248/248, `m27` 6/6, `m28_rr` 33/33, `m30_studies` 2/2, `m31_import` 38/38, `m34_board` 49/49, `week_match` 64/64, `week_timeline` 97/97, shim_pull / mac_cal_feed / mac_ct_import OK, `test_hyperliquid.py` 13 OK | same as the CI1 table | jsdom / python |
| Pre-existing failures: m10_workflow 215/221, m11 70/74, m13 crash, m14 14/16, m16 4/8, m17 27/29, m18 13/15, m20 crash, m21_m23 20/21 | identical counts to CI1 | jsdom |
| **Differences from the CI1 table** (all caused by the intended legend / exSetSym edits; kept with their reason) | `m12_context` 75 → 70 (the five chart-box / strip byte comparisons against a milestone-12 build now see `<button …>` inside the legend; the first differing byte moved to the legend); `m10d_tabs` 115 → 114 (`exSetSym's body is the base's data-exsym handler`: it now also calls `mdSymNote`); `ci1_shared` 156 → 151: S6 (slot CI3 is filled) and S8 (build minus CI1 blocks = base: it now has the CI3 edits), and M10b / K9 / K11b (they type a plain letter and expect nothing to happen; the letter now opens search by design) | obsolete by the intended change |
| Replacement for those checks | ci3 O1–O10 (letters), O7–O8 + B3 (legend button and click), K5–K6 (Enter = row state), M1 (Recent from exSetSym), P2 (no leftover listener) | jsdom / browser |
| Actual Mac / live data | not tested | — |

Screenshots (1440 × 900, `docs/market-desk/ci3/`): `search-eu.png` (typed "eu"), `search-gbp.png`, `search-recent.png` (empty box), `search-crypto.png` (Crypto chip with stubbed perps rows), `search-many.png` (300+ rows capped).

Limitations / notes: the jsdom run needs perps stubbed (the PERPS section fetches the list at render, so 17 rows appear unless a test turns it off); no flags row for futures / stocks (no such data in the app); the legend button is re-created on every legend redraw (each live tick); the delegate sits on the persistent `.exlg` element and opens on pointerdown, so this cannot lose a press. The dialog's header close button is hidden (Esc, backdrop). `pointer-events:auto` and `all:unset` are inline on the legend button because the legend's own CSS rules are outside the CI1 block's roots.

### Obsolete checks (intended change) and their replacements
| Obsolete check | Why | Replacement |
|---|---|---|
| `m12_context`: 5 strip / chart-box byte comparisons (US500, XAUUSD, USOIL, NZDUSD strips; EURUSD m15 and US500 m5 22-state overlays; All zones; 6 pages) vs the M12 build | the legend now holds `<button class="mdsn" data-mdss …>` | ci3 O7, B3, B3a |
| `m10d_tabs`: "exSetSym's body is the base's data-exsym handler" | `exSetSym` also calls `mdSymNote(a)` | ci3 M1 (Recent fed by exSetSym), K5-K6 (same state as a MARKETS row) |
| `ci1_shared` S6 (slots once each), S8 (build minus CI1 blocks = base) | slot CI3 filled, CI3's three edits present | `ci3_symbol_search.py` exact-count replacements; applies to CI1 and refuses a second run |
| `ci1_shared` M10b, K9, K11b (a plain letter reaches the hook / the page, nothing opens) | a plain letter now opens search (hook has a subscriber) | ci3 O1-O10, B1, B3e, B5 |

## CI4 — Drawing selection, handles, floating toolbar, drawing right-click menu (T-58)

> Written on the pre-integration base (the CI1 build `2770896e…`, main `f78baad` + the shared pieces); its tables keep that base's SHAs and numbers. The final numbers on main `81b89a8` are in the Integration section below.

**Change** (`design/build/ci4_select.py` + `ci4_select.js` + `ci4_select.css`, CI1 build `2770896e...` -> see the SHA below). Branch `claude/ci4-drawing-select` on `1bbe7a7` (feat/chart-interactions, CI1). Fills the slots `/* MD SLOT CI4 JS */` and `/* MD SLOT CI4 CSS */` and edits 10 small anchors outside them (listed below). Stored geometry, the drawing engine's maths, ICT, Zones, sessions, Replay, live feed and positions are unchanged. No broker calls, direction is never inferred.

- **Handles.** A selected rectangle has 8 handles (4 corners a / b / c / d plus 4 edge midpoints et1 / et2 / ep1 / ep2) drawn last (on top of every drawing, positions included), hollow circles in the selection token, 12 px grab targets (smaller on a rectangle under 48 px: radius max(7, min side / 4)). Edge bands resize one side. Cursors nwse / nesw / ew / ns / move. The 4 px drag threshold and the magnet rules are kept; a locked drawing can be selected, not moved or resized. Every other non-position type keeps its own handles plus a 12 px grab circle.
- **Axis highlights.** Translucent bands on the time axis and price axis with start / end dates ("Mon 09 Feb '26") and top / bottom prices (`exPxFmt`). DOM overlays updated in `drwRender` only while a drawing is selected; hidden on deselect, off-screen, or in Replay when the drawing is not visible.
- **Floating toolbar** (the old selection bar element, class `mdftb`, draggable by its grip): template, line colour, fill colour, text, width (1-4 px), style, settings, add alert (only when `MDX.addAlert` exists), lock, delete, more. Positions keep the M28 bar; the Desk host keeps the old bar.
- **Right-click menu** (`MDX.drawingMenu`): Add alert (Option A), Template, Visual order, Visibility on intervals, Object tree (when CI2 provides it), Clone (Cmd Drag), Copy (Cmd C), Lock, Hide, Remove, Settings.
- **Clone / Copy / Paste.** Cmd-drag clones (one undo step, the copy is selected); the menu's Clone offsets a few bars; `MDX.clip`, `MDX.copy(id)`, `MDX.paste(at?)` with Cmd C / Cmd V, same symbol only.
- **Settings dialog** (`MDX.drawingSettings`): Style, Coordinates (times as ET, prices), Visibility. Apply is one `drwPatch`.
- **Keys.** Delete and Backspace with a menu or popover open only close it (the selected drawing is not removed). Esc as before. Option A needs a selected drawing; CI2's Option A (price at the cursor) needs none. CI4 registers it through the new `mdKeys.addFirst` so the selection wins when both could match.
- Optional stored fields used (never a schema change): hid, z, tfs, lw, ls, txt, tpl, fc. Fill colour is its own optional stored field `fc` (absent = fill derived from the line colour exactly as before, so untouched drawings keep byte-identical SVG); the fill popover is its own 8 colours plus "same as the line" and the fill opacity; the settings dialog has the same row; templates carry `fc`; undoable, saved. Templates live in `CHS.drwTpl[type][name]`, saved with `chsSave()`.

**Old selection bar -> new toolbar.** type name: dropped (tooltips and the menu name it); colour swatches `data-dbc`: line-colour popover; label / text input: T button (inline `txt` input, always shown for a text drawing); line / fill / default opacity: line and fill popovers; fib 0.705 / Extensions chips: kept for fib; Watch (rectangle): kept for rectangle; lock, delete: buttons.

**Non-slot anchors edited (exact old text).**
1. `function drwHd(H,d,k,x,y,c){return'<circle class="pt"` (adds a 12 px grab circle: `mdHit`)
2. `hd("a",x1,y1)+hd("b",x2,y2)+hd("c",x1,y2)+hd("d",x2,y1)}` (rectangle handles: `mdRectHd`)
3. `if(H.sel!==o.id)drwSel(H,o.id);H.justSel=true;if(o.lock)return;` (a right-click / ctrl-click selects but starts no drag)
4. `l0:G.Lx(x),c:JSON.parse(JSON.stringify(o)),moved:false};H.a.lock(true)}` (marks a Cmd-drag clone)
5. `/* MARKET DESK M28: no move before 4 px */const d=g.d,c=g.c,` (clone starts after the threshold)
6. `else if(g.k==="d"){d.t2=q.t;d.p1=q.p}}` (edge handles et1 / et2 / ep1 / ep2)
7. `let s="";for(const d of drwList(H,G.sym))s+=dkIsPos(d)?drwPosSvg(H,G,d):drwOne(H,G,d,false);if(H.draft)s+=drwOne(H,G,H.draft,true);` (handles last)
8. `if(!G){if(H.svg.innerHTML)H.svg.innerHTML="";return}` and `H.svg.innerHTML=s}` (axis highlights)
9. `if(!o||DRW.hide){el.hidden=true;el.innerHTML="";return}el.hidden=false;const pos=dkIsPos(o);` (drwBar: toolbar for non-position drawings on the Chart tab)
10. `const b=e.target.closest("button");if(wzBarEvt(H,o,e,b))return;/* MARKET DESK M17 */` (toolbar buttons first)
11. `return{add(id,d){R.set(id,Object.assign({},d))},owned,` (adds `mdKeys.addFirst`)
12-15. the four fill attributes in `drwOne0` (rectangle `fill="'+c+'" fill-opacity="'+fa(".18")`, channel `...fa(".10")`, text box `...opF(tf)`, range boxes `fill="'+col+'" fill-opacity="'+fa(".12")`): the colour becomes `md39Fc(d,c)` (= `fc` when set, else the same value as before)

Stacking: the script applies to CI2's build (`6046084`) with `--stack`; CI2 wraps `drwRender`, whose source text my edits keep, so both orders work. Option A: see above.

**Results.**

| Check | Result | Level |
|---|---|---|
| `ci4_drawing_select.js` (source, handles, axis, toolbar, menu, order / intervals / hide / lock / clone / copy / paste / keys, settings, fill colour fc T9c-T9h / D9c-D9f / R1-R3, unselected SVG byte-identical to CI1, persistence) | PASS 248/248 | jsdom (test data) |
| same, on the CI4-over-CI2 stack | PASS 248/248 | jsdom (test data) |
| Delete / Backspace with a popover or menu open only closes it, the drawing stays | PASS: T35 (Delete, colour popover), T36 (Backspace, width menu), T38 (Backspace in the text input), T40 (Delete with nothing open still removes); browser R5c (popover), R5e (menu), R6e (right-click menu) | jsdom and browser test (test data) |
| `ci2_chart_menu.js` on the stack | 136/137; the one failure is S2 "build minus the CI2 chunks is the base", obsolete by design once CI4 is stacked | jsdom (test data) |
| `tests/perf/ci4_browser.js` (real Chrome: hit testing, strict placement oracle (below), drags, undo, Cmd-drag clone, grip drag, popovers, Delete / Backspace with popover or menu open, menu rows, lock / hide, Option A, Cmd C / V, settings, all 13 types) | PASS 60/60, also on the CI4-over-CI2 stack | browser test (test data) |
| **Strict placement oracle**, drawing geometry: after corner b, edge ep1, edge et2, body move and Cmd-drag clone (magnet off), the stored time / price equal the engine's own mapping of the release pixel (`drwPt` / the move maths) with 0 difference | PASS, 0 difference (R4-oracle, 5 checks) | browser test (test data) |
| same, the pixel the stored point maps back to vs the release pixel | **price axis**: at most half a price tick (corner 0.20 px, edge 0.01, body 0.20, clone 0.03; one EURUSD tick is 0.44 px here), the tick rounding every drawing has. **Time axis: not 0.00**: 1.60, 0.00 (price-only edge), 1.30, 0.50, 3.20 px. Diagnosis: Lightweight Charts 4.1.3's `coordinateToLogical` and `logicalToCoordinate` are not inverses (sampled across the plot: -1.9 to +1.7 px saw-tooth, about half a bar spacing); `drwGeo`, `drwPt` and `lgX` are byte-identical to CI1, so every drawing has this. The checks assert the residual equals LWC's own round-trip error at that pixel (difference below 1e-6), i.e. the drawing adds none. A true 0.00 px time round trip would need a change to the protected LWC workarounds; not done | browser test (test data) |
| Axis bands and labels vs `G.X` / `G.Y` of the drawing's own points, client px | bands: style values equal to 0.0005 px (CSS number serialisation); laid-out boxes and label centres within 0.014 px (Chrome layout unit 1/64 = 0.0156 px). **Not exactly 0.00**, measured max 0.014 px (R2s, R2t, R2u); `docs/market-desk/ci4/oracle-run.txt` | browser test (test data) |
| `ci1_browser.js` | PASS 16/16 | browser test (test data) |
| `ci1_shared.js` | 149/156; 7 obsolete by design: S6 (CI4 slots consumed), S8 (11 anchors), W1 selected d0 / d3 / d6 / d9 / d11 (a selected drawing now has a 12 px grab circle). Replaced by ci4 S9, S11, U2-U4 | jsdom (test data) |
| csslint | PASS (0 fail, 0 new colour literals); CI4 rules rooted at `.mdftb`, `.mddlg` | jsdom |
| M10-M21, m24-m35, week, calendar, mac_app, marketdata | equal to the CI1 table (m10 215/221, m10d 115/123, m11 70/74, m12 75/82, m13 crash, m14 14/16, m16 4/8, m17 27/29, m18 13/15, m20 crash, m21 20/21; the rest pass) | jsdom (test data) |
| Bench on the FINAL build `30a5b28b...`, 7 alternating runs vs CI1, `--compare` (seldrag = body and edge drag with the rectangle selected) | PASS; p95 frame 16.7-16.8 ms in every scenario, 0 long tasks on CI4; script ms CI1 -> CI4: crosshair 77.5 -> 77.5, pan 287.2 -> 284.8, zoom 18.0 -> 17.7, drag 211.1 -> 214.7, seldrag 179.4 -> 115.6 (CI1 drags a corner, CI4 an edge handle), idle 11.5 -> 11.6; `bench-*-alt*` files | browser test (test data) |
| `run_all.sh` | compare 31 fail / 13 warn / 1 review, the list identical to the same run on the CI1 build (stale Studies / side references); csslint PASS; calendar 248/248 | jsdom (test data) |
| Actual Mac / live data | not tested | - |

`tests/jsdom/m11_right_panel.js` "row click selects dA" is changed: the bar is now the floating toolbar, so it checks selection plus bar shown (byte-equality with the base kept for builds without CI4). `chart_bench.js` gains the `seldrag` scenario.

Screenshots (`docs/market-desk/ci4/`, 1440 x 900, test data): selected-rectangle, clean-selected-rectangle, clean-menu-open, clean-fill-popover, menu-open, cmd-drag-clone, toolbar-colour-popover, toolbar-width-style-text, settings-style, settings-coordinates.

New SHA-256 of `app/market-desk.html`: `30a5b28b406ecf62a551e98b05400627c52f348da838a339de8d90b3f8221405`. Stacked on CI2 (`6046084`): `e3d9c50e51e45237d454aaa5caf9e74d3bd87fe88592b64a1cbc43360166aa65` (ci4 jsdom 248/248, ci4 browser 60/60, ci2_chart_menu 136/137: only its S2 "build minus CI2 chunks is the base", obsolete once CI4 is stacked).

**Limitations.** Text edits write `txt` and are undoable. The visibility submenu closes on each toggle (the dialog has checkboxes). A hidden drawing returns only through undo or CI2's object tree. Paste without a position lands on the same place. No jsdom check yet for the small-rectangle radii (covered by browser R3).

## Integration: Chart interactions CI1–CI4 on main `81b89a8` (T-58, 23 Dec 2026)

CI = chart interactions. The four milestones are **named, not numbered**: main kept taking milestone and decision numbers while they were built (M36 to M43 and T-50 to T-57: perps in every tab, the grouped Markets card, `mkName`, price history, every market from every tab). They were first built as M36 to M39 / T-50, then renumbered once (M38 to M41 / T-52); that numbering clashed again, so they are now CI1 shared pieces, CI2 chart menu, CI3 symbol search, CI4 drawing selection, decision **T-58** (main's T-50 to T-57 untouched; main's own files and markers keep their numbers). The patch scripts were applied to main's `app/market-desk.html` in the order CI1, CI2, CI3, CI4 (`--stack` for the last three). The four sections above were written on the older base `2770896e…`; their tables keep that base's SHAs and numbers. The final numbers are below.

**SHA chain (`app/market-desk.html`)**

| Step | Script | SHA-256 |
|---|---|---|
| main `81b89a8` (M43) | | `77e941c59b5223c7b6f22ca2ac1858e4d45889356118179bb8e354d58d58781a` |
| CI1 shared pieces | `design/build/ci1_shared.py` | `1be6129ed356ecf68af20fa21b5af96356813119ecd191bed25d9de11748ab6c` |
| CI2 chart menu | `design/build/ci2_chart_menu.py` | `2642c2433f27c51a0e5629c8ac485ddd08f32eb6d46e0b4bed8e89047a5e0f2e` |
| CI3 symbol search | `design/build/ci3_symbol_search.py --stack` | `0e1d2f3746db2f89480b20c41e3368a102f5609ceb477f67ad14c239dfec2a4a` |
| **CI4 drawing selection (final)** | `design/build/ci4_select.py --stack` | `2da15915d53c4b438bde9c9a5980062ceac4c43df561f9c52d94c04a45e6663d` |

This table is the chain after the final-review fixes (24 Dec, below). Before them: CI2 `08c4a249…`, CI3 `9c27a727…`, final `a5325364…`; the results and benchmark further down that name `a5325364…` / `508edd44…` are from those builds.

Each script refuses a second run; every exact-count replacement matched on main's file on the first try (no anchor of ours was touched by M38 to M43 of main). Frozen files unchanged before and after: `journal.html` `e371b8db…`, baselines `890332de…`, `304eec7d…`. Live feed, `mac-app/`, `marketdata/`, `local-app/`, Studies and Journal code: not touched.

**What changed in the integration itself** (each lives in the owning script or test, not in a hand edit of the HTML)
1. **Main's decisions applied** (they win over the original brief):
   - T-51: no company or exchange name on screen. Symbol search's right-hand column says **CFD** (cTrader markets) or **Perp**; every row icon is `mkIcon(a,28)`.
   - T-52: the chips are the Markets card's own groups, in its order (`WL_G`: Indices, Commodities, Crypto, Stocks, Forex, More; "This week" is not a chip), and each market's group comes from the card's `wlGroup` (so a market sits under the same name in both places). Chips stay data-driven: the groups that have rows, then any other category a future source adds. The old "Futures" chip is gone with the old fixed list.
   - T-53: every market printed as text in our UI goes through `mkName` (the chart menu labels, the alert and order dialogs, toasts, the table view title, the alert labels and the Object tree's captions, the drawing toolbar and its menus, copy / paste toasts). A perp reads "Nasdaq 100" or "BTC-PERP", never `HL:xyz:XYZ100`. Our open states are scanned for `HL:` in new test blocks (ci2 Z1 / Z2, ci4 Z1 / Z2); main's `m39_no_codes.js` (2/2) cannot open our menus and dialogs.
   - T-55: a perp that is the same contract as one of his markets (`pvCt`: Nasdaq 100 = US100, gold = XAUUSD, the FX pairs) is not listed in search a second time: his market is the row (the perp on the chart stays, as in the Markets card). Brent has no twin, so it has its own row (group Commodities). Search words (`find`) are the perps list's own: NK / Nikkei find Japan 225, BR finds Brent.
2. **Review fix (a):** `exAt` measures from the drawing layer's rect (as `drwLocal` does; the chart box when the layer has no size). The menu's private `mdAt` workaround is gone; results are identical (ci2 jsdom, ci2 browser R3b: `exAt` price = the crosshair's price, 0 difference).
3. **Review fix (b):** the floating toolbar's "…" icon is three round dots.
4. **Review fix (c):** the Drawings tab swatch fallback colour is the base's `"#2962ff"`; ci2 S4b / S4c check it.
5. **Name clash found by stacking:** CI2's `const mdSymName` and CI3's `function mdSymName` cannot share a scope (SyntaxError, the whole script dies). CI2's helper is `mdCurName` (now `mkName(EX.sym)`). `node --check` of every stage's script is part of the rebuild.
6. **Lag fixes found by the benchmark:**
   - With stored alerts or a locked vertical line present, the overlay was rebuilt on every drag and pan frame. The first benchmark with alerts failed on "seldrag" (216 → 269 ms, +25 %); after a partial fix a re-run failed on pan and seldrag (+15 %). The overlay has three keys now: the alert lines are built once per set of alerts, width and height, and a price-scale change only moves each with a `transform` (they used to be rebuilt as markup); the locked vertical line has its own key (adds the time range). ci2 A5 / A6c / A6d test it. An earlier A6c passed vacuously: the tests' `EXPOSE` hands out an unwrapped copy of `drwRender`, so the test never reached the overlay. The tests now go through the page's own wrapper (`MDX.ci2.soft()`).
   - While a drawing is being dragged or drawn (`H.drag` / `H.draft` / `H.place`) the overlay does no key work at all: the chart cannot pan or zoom then. This is what brought the with-alerts "seldrag" run back under the threshold: two runs on the first M42 base failed it at +14 to +16 % (210 → 243 ms and 246 → 280 ms; zoom +13 % once), and the run after the change passed. ci2 V2b / V2c test it (same DOM node during the drag; redrawn on the first render after it).
   - With no alerts at all: the selection's axis highlight (`mdAx`) wrote the same style and text values on every drag frame; it writes only a changed value now (`md39Sp` / `md39Tx`), which took the selected-drag script time from +11 % to under +10 % over main (the rest is the extra handles and the 12 px hit circles).
   - The failed runs were made on the earlier base (bd4ebe3) and are not carried over to this one; they are on the local backup branch `backup/chart-interactions-m38-41` (`docs/market-desk/m41/final/obsolete-run1` to `obsolete-run6`).
7. `tests/perf/chart_bench.js` gains `--extra alerts` (5 stored alerts and a locked vertical line) and picks the biggest free rectangle by geometry.

**Fixed after integration (CI2, T-53):** the bottom panel's Positions table (main's code) printed a perp position's raw code (`<td class="sy">` + `esc(s)`), so a planned order placed on a perp showed `HL:xyz:XYZ100` there. `ci2_chart_menu.py` now wraps that one cell's symbol in `mkName` (one exact-count replacement; `mkName(x)` is `x` for his own markets, so forex is unchanged). This is the only change to the app since `508edd44…`; it is in the panel's HTML builder, not in any per-frame code. ci2 Z1 no longer skips the cell (the `info` line is gone), new S1b checks the edit, and new Z3 (twice) places a planned order on a perp and checks the bottom panel shows "Nasdaq 100" / "BTC-PERP" and no `HL:`. Negative control: with the cell put back to `esc(s)`, ci2 fails S1b, Z1 ×2 and Z3 ×2 (145/150). The `BASE` pins in the CI2, CI3 and CI4 scripts held a mistyped CI1 SHA (a run without `--stack` would have refused); they now hold `1be6129ed356…` and each script applies to the CI1-only build.

**Obsolete checks (intended change), each with its replacement** (nothing else in the existing tests was touched)

| Check | Why it failed on the final build | Replacement |
|---|---|---|
| `ci1_shared` S6 (each slot once) | CI3 / CI4 use their slots up | accepts a used-up slot of an applied milestone, never a repeat (and the regex now reads `CI\d+`) |
| `ci1_shared` S8 (build minus CI1 = base byte for byte) | CI3 / CI4 make their own reviewed edits | S8 runs on the CI1-only build (4th argument); the siblings' edits are covered byte for byte by ci2 S2 and ci4 S11 / S12 / U |
| `ci1_shared` M10b, K9, K11b | a plain letter now opens search by design | the page's search is switched off in those pages so the registry's own hook is still tested; ci3 O1–O10 test the letters |
| `ci1_shared` W1 ×5 (selected drawings) | CI4 adds a 12 px transparent grab circle to a selected drawing | W1 strips exactly that circle from the candidate; ci4 U2–U4 test it |
| `ci1_shared` X6, `ci1_browser` B5 | CI2 / CI4 define the handlers | handlers removed first, put back after |
| `ci1_browser` B3 | `exAt` now measures from the layer | B3 measures from the layer |
| `ci2_chart_menu` S2 | stacked | base = the build without CI2 (CI1 + CI3 + CI4) |
| `ci2_chart_menu` L2 for `HL:xyz:XYZ100` | the chart's own name is `mkName` ("Nasdaq 100"), not `pvName` ("Nasdaq 100 perp") | label expects "Nasdaq 100" |
| `ci4_drawing_select` base | stacked | base = the build without CI4 (CI1 + CI2 + CI3) |
| `m11_right_panel` "row click selects dA" | the old selection bar is now the floating toolbar | selection and bar shown; byte equality kept for builds without CI4 |
| `m12_context` 5 byte compares | the legend's symbol name is a `<button class="mdsn">` | the candidate side reads that button back as its text (`NBTN`); ci3 O7, B3, B3a test the button |
| `m10d_tabs` "exSetSym's body is the base's" | CI3 adds `mdSymNote(a)` for the Recent list | that call is removed before comparing; ci3 M1 tests it |
| `ci3_symbol_search` T1, T3, H2, K11; `ci3_browser` B1b, B2, B4b | the right column says CFD / Perp (T-51) | updated to CFD / Perp |
| `ci3_symbol_search` C1–C4, E9b, E10, P3; `ci3_browser` B2, B4e | the chips are the Markets card's groups in its order (T-52); "Futures" is gone | new expected chip lists; E9b / E10 pick the Forex chip by its name |
| `ci3_symbol_search` N1–N7; `ci3_browser` B4d, B4f | T-55: the Nasdaq 100, gold and euro perps are his markets and are not listed twice | the block now uses Brent (no twin), Japan 225, Tesla, BTC; new N2b / N2c (twin hidden, the one on the chart stays), B4h (NQ finds nothing) |
| new | T-53 | ci2 Z1 / Z2, ci4 Z1 / Z2 (no `HL:` on screen with our menus, dialogs, toolbar and toasts open), ci3 N8 (no company name) |

**Results, final build `a5325364929264bd11d52bc215aae496f53aff37028cae0c3e70db745e1e8bd6` (re-run on it: the four ci jsdom suites, the four `*_browser.js`, m14_bottom_panel, m28_rr, m35_perps, m38_watchlist, m39_no_codes, csslint; the other rows, the lag benchmark and the screenshots are from `508edd44…`, which differs only in that one cell) vs main `81b89a8` (`77e941c59b5223c7b6f22ca2ac1858e4d45889356118179bb8e354d58d58781a`)**: jsdom test data, the same fake world; the main column is the reference run of the same scripts on main's file.

| Script | main 81b89a8 | final | Same failing checks as main |
|---|---|---|---|
| m10_workflow | 215/221 | 215/221 | yes |
| m10d_tabs | 113/123 | 113/123 | yes |
| m11_right_panel | 68/74 | 68/74 | yes |
| m12_context | 63/82 | 63/82 | yes (main's grouped Markets card, M38, changed its byte compares; the old failures are main's) |
| m13_sessions_focus | crash line 163 | crash line 163 | yes (pre-existing) |
| m14_bottom_panel | 14/16 | 14/16 | same two checks; the first differing byte now lies in the legend, so the BAD offset in the message differs |
| m16_focus_slot | 4/8 | 4/8 | same, as m14 |
| m17_watch | 27/29 | 27/29 | same, as m14 |
| m18_week_live | 13/15 | 13/15 | yes |
| m20_calendar_fold | crash | crash | yes (pre-existing) |
| m21_m23 | 20/21 | 20/21 | yes |
| m24 (skip, M34) | skip | skip | |
| m27, m28_rr, m30_studies, m31_import, m34_board | 6/6, 33/33, 2/2, 38/38, 49/49 | same | |
| m35_perps, m36_perps_markets, m37_every_tab | 34/34, 15/15, 71/71 | same | |
| m38_watchlist, m39_sources, m39_no_codes, m40_history, m42_everywhere, m43_history_paging (main's) | 29/29, 12/12, 2/2, 30/30, 36/36, 20/20 | same | (m40_history and m43_history_paging compare with the build without that milestone; for the final build the base is that build plus our stack, made by running ci1 to ci4 on it) |
| week_match, week_timeline, calendar_list | 64/64, 97/97, 248/248 | same | |
| shim_pull, mac_cal_feed, mac_ct_import, marketdata (`test_hyperliquid.py`, `test_candle_store.py`), `tests/live_feed` | ok | ok | |
| csslint (vs main) | PASS | PASS (CI1 block: all rooted at the shared shells) | |
| **ci1_shared** | n/a | **157/157** (stacked, 4th argument = the CI1-only build) | |
| **ci2_chart_menu** | n/a | **150/150** (base = build without CI2) | |
| **ci3_symbol_search** | n/a | **98/98** | |
| **ci4_drawing_select** | n/a | **250/250** (base = build without CI4) | |
| **tests/perf/ci1_browser** (Chrome 1440 × 900) | n/a | **16/16** | |
| **ci2_browser** | n/a | **46/46** (placement oracle 0.00 px) | |
| **ci3_browser** | n/a | **25/25** | |
| **ci4_browser** | n/a | **60/60** (placement oracle: stored point = the engine's own mapping of the release pixel, 0 difference) | |
| run_all.sh (compare / csslint / calendar vs the harness's own M11 reference) | compare 37 fail / 23 warn / 1 review (main moved the Markets card, so the reference list grew) | the same list, line for line after stripping offsets; csslint PASS (the same 1 literal as main); calendar 248/248 | yes |

The 14 failing pre-existing scripts are old per-milestone comparisons against bases from their own day; they fail the same way on main (listed, not fixed). Nothing new fails; the only differences are the replaced checks above.

**Lag benchmark** (`tests/perf/chart_bench.js`, 9 alternating runs, final vs main, on this Mac with macOS background indexing running, which alternation cancels; `--compare` thresholds: p95 frame or script time worse by more than 10 % and 2 ms, or more long tasks). Files in `docs/market-desk/ci4/final/`.

**The benchmark world (60 drawings and positions, 6,000 candles)**

| Scenario | p95 frame ms, main → final | script ms, main → final | long tasks |
|---|---|---|---|
| crosshair sweep | 16.7 → 16.7 | 92.8 → 93.1 | 0 → 0 |
| drag-pan | 16.7 → 16.7 | 336.4 → 326.7 | 0 → 0 |
| wheel-zoom | 16.7 → 16.7 | 23.9 → 24.9 | 0 → 0 |
| drag a rectangle and a handle | 16.8 → 16.8 | 248.8 → 259.2 | 1 → 1 |
| **seldrag** (rectangle selected: handles, axis highlights, toolbar; drag its body and an edge handle) | 16.8 → 16.8 | 225.5 → 244.1 | 0 → 0 |
| idle 3 s | 16.7 → 16.8 | 17.8 → 17.1 | 0 → 0 |
| `--compare` | | | **PASS** (`bench-compare.txt`) |

**Same, with 5 stored alerts and a locked vertical line (`--extra alerts`)**

| Scenario | p95 frame ms, main → final | script ms, main → final | long tasks |
|---|---|---|---|
| crosshair sweep | 16.7 → 16.7 | 96.4 → 97.5 | 0 → 0 |
| drag-pan | 16.7 → 16.7 | 333.0 → 338.4 | 0 → 0 |
| wheel-zoom | 16.7 → 16.7 | 23.1 → 24.9 | 0 → 0 |
| drag a rectangle and a handle | 16.8 → 16.8 | 267.7 → 260.0 | 1 → 1 |
| **seldrag** (rectangle selected: handles, axis highlights, toolbar; drag its body and an edge handle) | 16.7 → 16.7 | 240.9 → 261.6 | 0 → 0 |
| idle 3 s | 16.8 → 16.7 | 16.9 → 17.7 | 0 → 0 |
| `--compare` | | | **PASS** (`bench-alerts-compare.txt`) |

Note on "seldrag": main has no edge handles, so its run drags a corner of the selected rectangle and the final build an edge handle; the two do different work, so the lower number is not a like-for-like speed-up. The same rectangle is dragged in both builds (the biggest one by geometry; the press point moves only if an alert line covers it).

**Screenshots**, 1440 × 900, headless Chrome, test data, `docs/market-desk/ci4/final/`: `menu-above-last-price.png`, `menu-below-last-price.png` (chart menu), `search-eu.png`, `search-indices.png` (Indices chip: his indices with CFD, then the perps with Perp), `search-crypto.png`, `selected-rectangle.png` (handles, axis highlights, toolbar), `menu-open.png` (drawing menu), `table-view.png`, `object-tree.png`, `alert-line.png`, plus `alert-dialog`, `alert-menu`, `add-order-dialog`, `sell-placed`, `vertical-lock`, `template-*`, `settings-*`, `toolbar-*`, `clean-*`, `cmd-drag-clone`, `search-gbp / many / recent`. CI1's demo pieces are in `docs/market-desk/ci1/`.

**Known limits.** (1) After a drag, a stored point maps back to the screen within about ±1.9 px of the release pixel on the time axis (up to 3.2 px for a clone): Lightweight Charts 4.1.3's coordinate conversions are not exact inverses; the protected `lgX` workaround is not changed (DECISIONS T-58). (2) Alerts do not notify: they are stored price lines drawn on the chart. (3) Perps were not run in Chrome with real data: the Chrome tests stub the perps list in the server's own format. (4) Not tested: the actual Mac app, live cTrader data, live perps prices. (5) A watched zone or alert on a perp still gets no notification (the monitor reads cTrader prices only, T-49). (6) main's own "cTrader CFD" caption in the asset menu and the Context card is left as main has it.

**Evidence level:** browser test (test data) and jsdom (test data). Nothing here is an actual-Mac result.

### Final-review fixes (24 Dec 2026)

All in `design/build/ci2_chart_menu.py` / `.js`; CI1, CI3 and CI4 are unchanged. Rebuilt from `81b89a8` with the four scripts; the committed app equals that output. No `BASE` pin changed (they hold the CI1-only SHA, and CI1 did not change).

1. **Chart templates could delete drawing templates (high).** A template now stores, and loads, only the chart-appearance keys `ict`, `zones`, `posFill` (the Layers tab's strength sliders). Load merges them into the current settings; a slider the template left at the standard goes back to the standard. `drwTpl`, `alerts`, `chartTpl`, `drw` (defaults for new drawings, a drawing setting) and any other key are untouched, including when an older template holds them. ICT ticks and layer switches are saved and loaded as before.
2. **A planned order was not in the Positions tab until the next re-render.** No panel-only refresh existed (only `render()`), so `exBpLive()` rewrites the bottom panel alone and keeps its collapse button and scroll. Called after placing from the menu / Add order, after delete and after undo. **Main's risk reward tool had the same gap**; the same call at the end of its placing gesture fixes it.
3. **Raw perp codes** in the Trades and Journal tabs and the News tab's empty message now go through `mkName` (Positions already did; Plan already did).
4. **Alert lines during a drag:** when the price-scale key changes mid-drag (a live tick rescales), the built lines are moved with their transforms; nothing is rebuilt. The locked vertical line still waits for the end of the drag.

| Check (test data) | Result | Level |
|---|---|---|
| `ci2_chart_menu` (new: F1–F7 templates, B0–B6 panel, Z4–Z6 codes, A18–A21 rescale) | 182/182 | jsdom |
| the new checks against the previous build `a5325364…` | fail (F2 crashes the run; with F removed, B1–B5, Z4, Z5, A19, A20 fail) | jsdom negative control |
| `ci1_shared` / `ci3_symbol_search` / `ci4_drawing_select` | 157/157, 98/98, 250/250 | jsdom |
| `ci1_browser` / `ci2_browser` / `ci3_browser` / `ci4_browser` | 16/16, 46/46, 25/25, 60/60 | headless Chrome |
| m28_rr / m35_perps / m38_watchlist / m39_no_codes | 33/33, 34/34, 29/29, 2/2 | jsdom |
| m14 / m10d / m11 / m12 | 14/16, 113/123, 68/74, 63/82; the same failing checks as main | jsdom |
| `csslint` vs main | PASS | jsdom |
| `run_all.sh` | compare 28 fail / 23 warn / 1 review, identical line for line to the previous build `a5325364…` on the same reference; main: 27, the one extra being `exec.main.html` (the legend's symbol button, CI3). csslint PASS, calendar 248/248. The count differs from the 37 above because this run's reference was rendered from the M11 build `ff0a7bc6…`; the earlier reference was not kept | jsdom |
| Actual Mac, live cTrader, live perp prices | not tested | - |


**Lag benchmark on `2da15915…`** (9 alternating runs vs main `81b89a8`, this Mac, headless Chrome, test data). **The plain run passes. The run with 5 alerts and a locked vertical line does NOT pass.** The machine was not quiet: Spotlight and other macOS indexing and a user background program were running (load average 2.4 to 4).

| Run | plain | with alerts | File (`docs/market-desk/ci4/final/`) |
|---|---|---|---|
| 1 (final vs main) | FAIL: crosshair script 84.2 → 102.0 ms | FAIL: seldrag script 188.6 → 213.6 ms (+13 %) | `bench-compare-run1.txt`, `bench-alerts-compare-run1.txt` |
| 2 (final vs main, quieter start) | **PASS** | **FAIL**: seldrag script 208.2 → 231.5 ms (+11 %), idle 16.0 → 18.9 ms | `bench-compare.txt`, `bench-alerts-compare.txt` |
| previous build `a5325364…` vs final, alerts | | FAIL: seldrag 251.9 → 282.3 ms (+12 %) | `bench-alerts-ab-vs-a5325364.txt` |
| main vs previous build `a5325364…`, alerts (none of these fixes) | | FAIL: zoom 22.6 → 26.0 ms, idle 16.1 → 18.3 ms (seldrag +9 %) | `bench-alerts-a5325364-vs-main.txt` |

p95 frame time is 16.7 to 16.8 ms and the long-task count equals main's in every run. In the last run of each pair above:

| Scenario (script ms, main → final) | plain (run 2) | with alerts (run 2) |
|---|---|---|
| crosshair | 94.6 → 101.8 | 78.4 → 81.3 |
| pan | 367.6 → 377.0 | 302.8 → 322.7 |
| zoom | 26.0 → 26.3 | 24.7 → 25.1 |
| drag | 277.6 → 271.8 | 231.1 → 222.0 |
| seldrag | 240.4 → 256.3 | 208.2 → **231.5** |
| idle | 18.6 → 20.6 | 16.0 → **18.9** |

What is known about these fixes: an instrumented run shows the new mid-drag transform executes 0 times in the benchmark (the price scale does not change there); what does run is one string split per drag frame, measured at 0.8 µs. So the fixes do not explain a 20 to 30 ms difference. Not established: whether the with-alerts seldrag overhead against main (+9 to +13 % in today's runs, +8.6 % in the 508edd44 run) is above the threshold or noise. It needs a re-run on an idle machine. The 508edd44 files are kept as `bench-*-508edd44.*`.

## CI perf (T-58): per-frame work while dragging with alerts

Final `e5736309c36e7d841911bc92db003546868acf97ffe7489f5d123de4441717f7` (was `2da15915…`), rebuilt from main `81b89a8` through ci1, then ci2 / ci3 / ci4 `--stack`. Evidence: browser test (test data) on this Mac. Files: `docs/market-desk/ci4/final/perf/`.

**Changed (`ci4_select.js`, `ci2_chart_menu.js`):**
- Axis bands and labels are placed and sized by `transform` only (no `left` / `top` / `width` / `height` writes during a drag).
- A label's text node is kept and its value changed. Replacing it inserted a node on every drag frame and invalidated the page's `.main:has(...)` rule (194 invalidations per scenario before, 0 after).
- The alert / locked-line overlay wrapper returns after a few comparisons when the chart, alerts and lock are unchanged.
- Three assertions that read the bands' `style.left / width / top / height` (`ci4_drawing_select` A1, A2; `ci4_browser` R2u) now read the same numbers from `transform`.

**Not changed:** the rectangle's handles are still part of the drawing SVG that the engine rewrites with `innerHTML` on every drag frame (not "transform only"). A kept handle layer would need its own SVG and hit testing, or a re-append that still costs a style recalculation.

**Profile (self time of CI1-CI4 functions, as a share of main's sampled script time for the same scenario; gate 5 %):**

| Scenario | Before (`2da15915`) | After |
|---|---|---|
| seldrag, alerts + lock | 9.65 ms (4.0 %) | 11.65 ms (4.2 %) |
| idle, alerts + lock | 1.43 ms (11.6 %) | 0.22 ms (1.2 %) |
| seldrag, plain | not profiled | 9.07 ms (3.5 %) |
| idle, plain | not profiled | 0.06 ms (0.4 %) |

The seldrag shares come from different run sets (main 243 ms before, 279 ms after), so the two columns are not an A/B of each other: seldrag self time did not measurably fall. The figures also leave out the engine's `drwRender` (+5 to +17 ms against main across the profiles), which parses the 16 extra handle elements CI4 adds. Counting that as ours, seldrag is above 5 % (about 7 % in the plain profile).

**Alternating bench (`--vs main`, 9 runs; load average 2.6 at the start, 3.6 at the end):**

| Run | seldrag script ms, main → final | idle script ms | Verdict |
|---|---|---|---|
| plain | 242.4 → 275.3 (+13.6 %) | 16.4 → 17.2 | **FAIL** (1: seldrag script) |
| alerts + lock | 243.7 → 218.6 (−10.3 %) | 16.8 → 16.1 | PASS |

The plain failure is not passed off as noise: the plain profile also shows final slower (sampled script +13.8 ms, +5.3 %). The bench's +33 ms is larger than that, and single runs differ by −36 to +77 ms, so how much of it is noise is not known. **The lag gate is not met in full.**

**Tests on `e5736309`:** ci1 157/157, ci2 182/182, ci3 98/98, ci4 250/250, m28_rr 33/33, m39_no_codes 2/2, csslint PASS (jsdom); ci1 16/16, ci2 46/46, ci3 25/25, ci4 60/60 browser (headless Chrome). Placement oracles 0.00 px. Frozen SHAs unchanged. Not tested: actual Mac, live cTrader; the m14 / m10d / m11 / m12 suites and `run_all.sh` were not re-run.

## SB1: Studies board, edit on double-click, copy/paste, groups, Arrange, picture bar (24 Dec)

`design/build/sb1_board_edit.py` on `e5736309…`. New SHA-256 `8f89d9b5e2c7b9f201b222f1090454eeb551bb92e5428d4ccc71c29ecd8d7345`. Studies board code only.

**Changed:** double-click on a sticky, text or shape edits it (cause of the bug: the canvas's pointer capture sent `dblclick` to the canvas); copy, cut and paste within and across boards; group / ungroup (⌘G, ⇧⌘G) with proportional resize; an Arrange popover (align, distribute, group) for two or more items; a bar under one picture (Replace, Crop, Preview). Stored items gain only the optional `g` and `crop` fields.

| Check | Result | Level |
|---|---|---|
| `sb1_board_edit.js` | 85/85 | browser test (test data), jsdom |
| `m34_board.js` | 49/49 | browser test (test data), jsdom |
| `csslint.js` against `e5736309…` | PASS, 0 fail; 2 new colour literals (box shadows, as the board's own) | static |
| Headless Chrome: edit by double-click, ⌘C/⌘V, group, crop, preview covers the app, no page errors | pass | browser test (test data) |

**Known limits:** arrows hold no text on this board, so there is no arrow label to edit (double-click on an arrow now does nothing). A grouped picture has no picture bar until ungrouped. Replace removes the old picture's caption and crop. Group resize does not change font sizes or pen widths. Not tested: actual Mac, Safari, the file picker dialog itself, a system-clipboard image from another app. No bench.

## WL1: the Markets column is resizable and hides by drag (Chart, Week, Calendar) (24 Dec)

`design/build/wl1_resize.{py,js,css}` on `8f89d9b5…` (marker `MARKET DESK WL1`, refuses twice). New SHA-256 `0c40d98351fb9259b61f01eab2a12329a496d6c645fc8a0eb1fcab4794d68e54`.

**Changed:** a drag handle on the Markets column's edge on Chart, Week and Calendar. One width for all three (`sfpWlW`; unset = each tab's own default, 212 / 236 px). No minimum: rows hide columns as it narrows; below 60 px the column hides completely (`sfpWlW` = 0, `sfpWlLast` = width before), only the grab edge stays. Double-click: hidden → last width, else the default. Dragging the folded strip's edge opens it with its own button. Widest: half the window, keeping the chart 480 px and the Calendar list 560 px. Chart rows add the absolute change from 320 px (price minus the previous close the percentage already uses). The existing collapse buttons are unchanged. With no stored width the render is the same as before.

| Check | Result | Level |
|---|---|---|
| `wl1_resize.js` (drag, hide, restore, clamp, persistence, default render identical, one width write per frame) | 46/46 | browser test (test data), jsdom |
| `wl1_browser.js` (real mouse, Chrome 1440×900; screenshots in `docs/market-desk/wl1/`) | 19/19 | browser test (test data) |
| `m38_watchlist` | 29/29 | jsdom |
| `m35_perps`, `m36_perps_markets`, `calendar_list` | 34/34, 15/15, 248/248 | jsdom |
| `week_timeline`, `week_match` | 97/97, 64/64 | jsdom |
| `m11_right_panel` | 63 passed, 11 failed on base and final; the failing check names are identical | jsdom |
| `chart_bench.js --vs` base, 7 runs, final build (`--compare`) | PASS | browser test (test data) |
| `csslint.js` against the base (with the new WL1 block allow-list) | PASS, 0 fail, 0 new colour literals | static |

**Known limits:** not used on narrow windows (Chart and Week ≤ 860 px, Calendar ≤ 900 px, where the columns stack). On Week and Calendar the "window edge" of a hidden column is where the column started, inside the page padding. Very narrow Week and Chart columns truncate headers and footer text. Studies, Journal, Review and Insights have no Markets column. Not tested: actual Mac, live cTrader, touch.

**Bench note:** a 5-run compare on an intermediate build (`91799a20…`) failed two lines (crosshair script +10.5 ms; one new long task in seldrag). The final build no longer reads layout inside `render()` and passed 7 runs.

**Final amend:** CSS only since `24a9d323…` (two `:is()` selector lists written out, an END marker), lint allow-list added. Rerun on `0c40d983…`: csslint, `wl1_resize` 46/46, `wl1_browser` 19/19, `m38` 29/29, `m11`. The other rows and the bench are from `24a9d323…`.

## WD1: remove a market from the Markets column on every tab (25 Dec)
Base main `3bfdb01` (`0c40d983…`), script `design/build/wd1_remove.py` (+ `.js`, `.css`), result `c48a6a0f90a3bf81075fddd371aa053185ac23b17cef7b09610b6bd9c7b5c953`. Decision WD1 in DECISIONS.md.

| Check | Result | Evidence |
|---|---|---|
| wd1_remove (new) | 33/33 | jsdom, test data |
| csslint vs base (WD1 allowance for the Undo note only) | PASS, 0 new colour literals | jsdom |
| m35 / m36 / m38 / m42 / week_timeline / ci3 | 34/34, 15/15, 29/29, 36/36, 97/97, 98/98 (same as base) | jsdom |
| wl1_resize / m37_every_tab | 43/46, 69/71: only their "same HTML as before" lines, now different by the bins alone | jsdom |
| All 7 tabs, bins stripped, vs base | identical | jsdom |

**Not tested:** the hover look in a real browser (no browser could be downloaded in the cloud sandbox); the actual Mac.

## PN1: the side and bottom panels resize and hide by drag (25 Dec)

`design/build/pn1_panels.{py,js,css}` rebased onto main `a5f3601` (app `c48a6a0f…`, with WD1) (marker `MARKET DESK PN1`, refuses twice, base-SHA check). New SHA-256 `44ba7d91fff9efd5a75a33dfa4ff18f61311ef31d4ceae34a98ff4bb7136ebe6`.

**Changed:** the WL1 divider pattern on the right panel's left edge (Chart, Week, Calendar) and on the Chart bottom panel's top edge. One right width (`sfpRpW`; unset = 290 px Chart, 256 / 300 px Week and Calendar), one bottom height (`sfpBpH`; unset = 190 px). No minimum; below 60 px the panel hides and only the grab edge stays. Double-click: hidden restores the last size, shown resets to the default. Dragging a collapsed panel's edge opens it with its own button. Limits: chart at least 480 px wide and about 240 px high, Week centre 480 px, Calendar list 560 px (CSS clamps; nothing is measured in `render()`). While the bottom panel is hidden, Today's Focus moves into the right panel, as when it is collapsed. With nothing stored the render is unchanged.

| Check | Result | Level |
|---|---|---|
| `pn1_panels.js` | 48/48 | browser test (test data), jsdom |
| `pn1_browser.js` (real mouse, Chrome 1440×900; screenshots in `docs/market-desk/pn1/`) | 21/21 | browser test (test data) |
| `wl1_resize.js`, `wl1_browser.js` | 46/46, 19/19 | jsdom, browser test (test data) |
| `week_match`, `week_timeline`, `m38_watchlist`, `calendar_list` | 64/64, 97/97, 29/29, 248/248 | jsdom |
| `m11_right_panel` | 60 passed, 14 failed on main and on PN1; the failing check names are identical | jsdom |
| `csslint.js` against main (with the new PN1 block allow-list) | PASS | static |
| `chart_bench.js --vs` main, 5 runs, first run | FAIL (drag script +47.7 ms, seldrag +25.7 ms; per-run values spread 175 to 334 ms in both builds) | browser test (test data) |
| `chart_bench.js --vs` main, 5 runs, second run, same build | PASS (drag +15.6 ms, seldrag +6.1 ms) | browser test (test data) |

**Known limits:** not used on narrow windows (Chart and Week up to 860 px, Calendar up to 900 px). The Calendar at 1440 px with the side panels open can only widen the right column to about 298 px (the list keeps 560 px; the left column folds by itself, as before). Today's Focus beside the bottom panel follows its height and is hidden with the right panel. The chart's 240 px minimum assumes a one-line toolbar when the stored height is applied. Not tested: actual Mac, Safari, touch.

**Rebase:** the table above was run on the pre-rebase build `5ba5980f…` (base `0c40d983…`). The reruns on the rebased build are listed under KS1 below. Only the CSS insertion anchor changed (WD1's CSS now follows WL1's).

## KS1: plain L and S open symbol search instead of the risk-reward tools (25 Dec)

`design/build/ks1_s_key.py` on the rebased PN1 build `44ba7d91…` (marker `MARKET DESK KS1`). New SHA-256 `f957626bae44ffcd144ebcbf76fbbba81ae303097c546b08b9cdb5e685bd6934`.

**Changed (Tarun's request):** the page's plain `l` / `s` shortcut for the long / short position tools is removed, and `l` and `s` now reach the type-to-search like every other letter. The "L" and "S" hints are gone from those tools' tooltips. `f`, the toolbar buttons and Alt+Shift+B / S are unchanged.

**Replaced checks (obsolete by this change):** `ci1_shared` K7b and K9b and `ci3_symbol_search` O2 and `ci3_browser` B5 asserted that `l` and `s` were the page's own keys; they now assert that only `f` is, and that `l` and `s` open search.

| Check | Result | Level |
|---|---|---|
| `ks1_s_key.js` | 11/11 | jsdom |
| `ci3_browser.js` | 25/25 | browser test (test data) |
| `csslint.js` against PN1 | 0 fail | static |
| `ci3_symbol_search.js`, `pn1_panels.js` (its default-render compare now ignores the removed hints) | 98/98, 48/48 | jsdom |
| `ci1_shared.js` | 156/157; P2 fails on main too (WL1's resize listener). PN1 adds one document click and one window resize listener to the same count, by design | jsdom |
| `ci2_chart_menu.js` on PN1 and KS1 | 181/182; S2 (CI1-stack byte comparison) fails on both | jsdom |

The table above was run before the rebase.

**Reruns after the rebase onto main `a5f3601` (final build `f957626b…`)**

| Check | Result | Level |
|---|---|---|
| `pn1_panels`, `ks1_s_key`, `wd1_remove`, `ci3_symbol_search` | 48/48, 11/11, 33/33, 98/98 | jsdom |
| `wl1_resize` | first 45/46 (default render differs from base only by the removed L / S hints); compare updated as in `pn1_panels`: 46/46 | jsdom |
| `pn1_browser` | 21/21 | browser test (test data) |
| `csslint` against main | PASS, 0 fail | static |
| `chart_bench --vs` main, 5 runs, first run | FAIL: crosshair script +14.6 ms (drag -33.9 ms) | browser test (test data) |
| `chart_bench --vs` main, 5 runs, second run, same build | FAIL: drag script +26.5 ms (crosshair +1.5 ms) | browser test (test data) |

The bench is not a clean pass. p95 frame time and long tasks are unchanged in every run; the failing script-time line moves between runs and per-run values of the two builds overlap. Not tested: actual Mac.

## CA1: get_chart_state in the Claude connector (27 Dec 2026), connector 1.4.0

**What changed**
- New read-only tool `get_chart_state(symbol, timeframe="15m")`, listed only while chart pictures are on. It reads the running app in the pictures' read-only browser with the app's own functions (`STATE_JS` in `connector/chart_picture.py`).
- App: one patch, `design/build/ca1_state.py`, adds `mdState()` (read-only references; nothing in the app calls it). No behaviour, CSS or storage change.
- **Bug found in CP1 and fixed:** the app's script sits in a `{ }` block, so `EX` / `S` are not page globals and `get_chart_picture`'s ready check could only time out. It now uses `mdProbe()`. Reproduced with `main`'s `chart_picture.py` (timed out), fixed one draws the picture.

**`app/market-desk.html` SHA-256:** `0175aeed884d3a4533f47c7c6ffd6de7d19e4698a3f8b1f33b6f01cd016b0199` (base `f957626b…`).

**After review (amended):** without a news calendar that loads and reaches today, the news rules say "not checked" with a warning; a manual exit has no exit time; the size cap drops the oldest alerts; `could_not_read` is deduplicated and capped; `--pictures test` also reads the chart once; `tests/connector/real_chart_state.py` is the page comparison, rerunnable where Playwright is installed.

| Check | Result | Level |
|---|---|---|
| `python3 -m unittest discover -s tests/connector` | 65 run, OK, 1 skipped (MCP SDK not installed) | unit, browser stand-in |
| `python3 -m unittest discover -s tests/server` | 19/19 | unit |
| `real_chart_state.py`, real headless Chrome, test copy of the Mac app, with a good, a stale and a missing calendar (incl. a manual exit) | 15/15 each | browser test (test data) |
| `market_desk_mcp.py --pictures test` on the same app | picture and chart state OK | browser test (test data) |
| `ci4_drawing_select` (base: the build before CI4; `main` also 250/250) | 250/250 | jsdom |
| `m28_rr`, `pn1_panels`, `ks1_s_key` | 33/33, 48/48, 11/11 | jsdom |
| `csslint` against `main` | PASS, 0 fail | static |

Node 22.24.0 (checksum verified), jsdom and Lightweight Charts 4.1.3 were put in the session scratch folder; nothing in the repo. The real runs drove the installed Google Chrome over DevTools through a scratch stand-in for Playwright (Python Playwright is not installed), with the page clock pinned to 16 Dec 2026 10:00 New York.

**Limits:** ICT ticks, Layers switches and Hide drawings live in each browser's local storage, so the tool reports the app's defaults, not what is ticked in Tarun's own window. The running app and the connector folder both need this version. Not tested: actual Mac, the cloud server, perps.

## CL2: price history on the cloud server (27 Dec 2026), connector 1.4.1

Found in QA on the cloud server: the `data_live` price files end 11 Dec (nothing refreshes them there), and the chart read no history because `hsOn()` allowed only 127.0.0.1 and localhost.

**What changed** (`design/build/cl2_history.py`; base `0175aeed…`)
- `hsOn()`: history is read when the page carries `window.SFP_LOCAL` (set only by `local-app/shim.js`, which only Market Desk's server's page has), at any address. 127.0.0.1 and localhost count as before. The Claude artifact and `file://` read nothing.
- `hsBridge()`: the chart took only the store's newest 5000 candles per timeframe, so 1m (about 3.5 trading days) would still have had a hole after the files. Older 1m, 5m and 15m pages are now read until they meet the files.
- `hsGet()`: a full store's newest page is read again after an hour, so a page left open for days gets no new hole. This also applies on the Mac (one extra request an hour).
- Connector: `get_candles` for cTrader markets also reads `GET /api/history` (files, then kept candles before and after them, then the live feed; 1H, 4H and D before the files are the kept candles of that timeframe). Without the app, as before.
- Merge precedence in the app (`hsAdd`), session rules, ICT, Zones, drawings and per-frame chart paths are unchanged.

**`app/market-desk.html` SHA-256:** `78643c53698eace9e9d73e460346506a34d4f906ba987e279a26e8403f0d0fc7`.

| Check | Result | Level |
|---|---|---|
| `unittest discover -s tests/connector` (4 new tests) | 69 run, OK, 1 skipped | unit |
| `unittest discover -s tests/server` / `marketdata` / `mac_app` | 23 / 47 / 14, all OK | unit |
| `cl2_history` (new; page built with the real shim: 127.0.0.1, sslip.io https, artifact, `file://`, a gap longer than a page) | 18/18; base fails 6 of the new checks | jsdom |
| `m40_history` (base: the build before M40), `m43_history_paging` | 30/30, 20/20 | jsdom |
| Connector `candles()` through the real `mac-app/server.py` and candle store on a spare port | kept candles follow the file on every timeframe | test data |
| `ci3`, `ks1`, `wd1`, `sb1`, `pn1`, `wl1`, `m21_m23`, `m27`, `m28`, `m30`, `m31`, `m34`, `m35`, `m36`, `m37`, `m38`, `m39` (both), `m42`; `m24` skips itself | PASS | jsdom |
| `ci2`, `ci4`, `m10d`, `m11`, `m13`, `m14`, `m16`, `m17`, `m18`, `m20` (checks written against older builds) | FAIL, same failed checks before and after CL2 | jsdom |
| `m10_workflow`, `m12_context` | not finished (300 s limit) on both builds; the failures printed before it match | jsdom |
| `ci1_shared` | not run (needs a fourth, stacked-build argument) | |
| Frozen SHA-256 (`journal.html`, both baselines) | unchanged | |

**Limits:** only the Chart tab's market reads history (as since M43), so the Week tab and other views still show the files plus the live feed's last 24 hours, with the same gap on the server. Nothing here refreshes the `data_live` files. Not tested: the cloud server, a real browser, actual Mac, live cTrader.

## RR2: the long / short position tool like TradingView's (28 Dec 2026)

Tarun's ask, with screenshots of TradingView's Long / Short Position tool. Base: main `47d719f`, app `78643c53…`.

**What changed** (`design/build/rr2_position.py`, with `rr2_position.js` / `.css`)
- On hover or selection: a Target label and a Stop label (distance in price, %, ticks, Amount) and a centre box (Open or Closed PnL, Qty, Risk/reward ratio). The PnL is the risk in $ times `dkOutcome`'s R (an open position: at the loaded candles' last close), so it agrees with the R tag. Without a risk in $ in the account settings, Amount, PnL and Qty are left out.
- Handles at target, entry and stop (left edge) and a width handle (right edge). The entry handle changes the entry price alone (kept between stop and target) and the time. Dragging the box still moves everything.
- Price-axis labels for target, entry and stop, and the price and time bands, while selected.
- The floating toolbar for positions: target and stop fill colours, with the M28 price boxes, 1R to 3R, lock and delete.
- Three optional stored fields, written only by a user action: `te` (end of the box), `tfc`, `sfc` (fill colours). A position without them sits where it did; not selected or hovered it is byte-identical to the base.
- Hover adds one group over the drawings; it redraws nothing else, and is off while a mouse button is held.
- Not changed: `dkOutcome`, `dkRiskUsd`, `dkLots`, stored geometry, session rules, LWC workarounds, shortcuts.
- The connector's `chart_labels` for a position now carry these label lines (it reads the app's own renderer).

**Where it differs from TradingView:** Amount is the money won or lost at that level (TradingView shows the account balance after it); Qty is in lots; the app's outcome tag (+0.50R, Target hit) stays at the right of the box.

**Checks changed because of the intended change:** `ci4_drawing_select` H25, A16, T41, U6; `ci4_browser` R0; `m28_rr` G1 (four handles). `csslint` allows the RR2 block rooted at `.mdftb.rr2tb`.

**`app/market-desk.html` SHA-256:** `3cc08f045b20dff4da24e5aa38c6e04ef7a9eb6db715e47cb6d3a16ff32e03ed`.

Node 22.24.0 (checksum verified), jsdom, puppeteer-core and Lightweight Charts 4.1.3 were put in the session scratch folder; nothing in the repo.

| Check | Result | Level |
|---|---|---|
| `rr2_position` (new) | 75/75 | jsdom |
| `rr2_browser` (new; real mouse; handles at G.X / G.Y of the stored points, 0.00 px, also after zoom and on 1H) | 20/20 | browser test (test data) |
| `ci1` to `ci4`, `pn1`, `wl1` browser tests | 16/16, 46/46, 25/25, 60/60, 21/21, 19/19 | browser test (test data) |
| `ci3`, `cl2`, `ks1`, `m21_m23`, `m27`, `m28`, `m30`, `m31`, `m34`, `m35`, `m36`, `m37`, `m38`, `m39` (both), `m40`, `m42`, `m43`, `pn1`, `sb1`, `wd1`, `week_match`, `week_timeline`, `wl1`, `csslint`; `m24` skips itself | PASS | jsdom |
| `calendar_list`, `ci2`, `ci4`, `m10`, `m10d`, `m11`, `m13`, `m14`, `m16`, `m17`, `m18`, `m20` (written against older builds, run here with main as the base) | FAIL; the same checks fail on main against itself (`m14`, `m17`, `m18` print different offsets or gradient numbers) | jsdom |
| `m12_context` | not finished (420 s limit) on both builds | jsdom |
| `ci1_shared` | not run (needs a fourth, stacked-build argument) | |
| `render` + `compare` against main | same result as main against itself (34 fail, 25 warn, 1 review). One run under parallel load added an `exec.side` price-loading difference that a second, sequential run did not | jsdom |
| `unittest` connector / server / marketdata / mac_app; `shim_pull` | 69 (1 skipped) / 25 / 47 / 14 OK; ok | unit |
| Lag, plain, `chart_bench --vs` main, 9 alternating runs | COMPARE PASS | browser test (test data) |
| Lag, `--extra position` (a position selected, plus `posdrag`), 9 runs | **FAIL, 1 line**: crosshair script 69.3 to 91.1 ms (p95 frame unchanged, no long task). All other lines pass, `posdrag` 219.9 to 219.3 ms | browser test (test data) |
| Lag, control `--extra position-nobar` (the selection's toolbar hidden in both builds), 9 runs | COMPARE PASS (crosshair 89.9 to 92.4 ms) | browser test (test data) |
| Frozen SHA-256 (`journal.html`, both baselines) | unchanged | |

**The failing lag line:** the floating toolbar sits lower and takes a different part of the sweep's path than the old bar. In one counted run the chart itself got 111 of the pointer moves against 66 on main, so Lightweight Charts redraws its crosshair more often. With the toolbar hidden in both builds the difference is gone.

**Load:** the other programs on the Mac kept the load average between about 2.1 and 4.4 during the benchmarks. Each began below 2.8 except the control (3.35), so the "below 3" condition held at the start of the first two only, not throughout.

**After review (same day):** a width drag no longer resets or recomputes the stored result; the centre box's PnL now comes from `dkOutcome`'s R (the loaded candles' last close), so it agrees with the outcome tag; a `te` not after `t` is ignored; with the entry handle a sideways move leaves the price alone and the magnet snaps only on a mostly vertical move; the dark swatch is named "Ink"; a price-axis label that would sit on the last-price label is moved beside it; `ci4_browser` R0 requires three axis labels again. The table's test counts are for this build; its three lag lines are for the build before the review. Re-run on `3cc08f04`, 5 alternating runs: plain COMPARE PASS; `--extra position` FAIL on the same single line (crosshair script 79.5 to 104.0 ms, p95 frame unchanged), every other line passes. Load was 2.7 at each start and about 3.0 at the end.

**Not tested:** actual Mac, live cTrader, perps, the cloud server, `tests/connector/real_chart_state.py` (needs Playwright).

## SV1: use the server app only (29 Dec 2026)

Scripts only; `app/market-desk.html` is unchanged (`3cc08f04…`). `server/copy-from-mac.sh --no-history`;
`mac-app/use-server.sh` and `pull-backup.sh` (new); the launchers open `~/Market Desk/server-url` when it exists.

| Check | Result | Level |
|---|---|---|
| `unittest` `tests/mac_app` (13 new: throwaway HOME; `launchctl`, `ssh`, `scp`, `curl`, `open`, `pkill` are stand-ins) | 27/27 | unit |
| `unittest` `tests/server` (3 new for `--no-history`) | 28/28 | unit |
| Frozen SHA-256 (`journal.html`, both baselines) | unchanged | |

**Not tested:** real `launchctl`, real SSH to the server, the daily job at 23:30, a real server backup, Chrome opening the
server address, the new server tests on Linux.

**SK4 (29 Dec 2026):** `mdesk doctor`'s Nasdaq check now sends the app's own earnings request (API path and headers) instead of `/`, which Nasdaq never answers from the server; app unchanged; `tests/server` and `tests/mac_app` pass (unit); not re-run on the server.

## DH1: deep chart history on the cloud server (31 Dec 2026)

`marketdata/candle_store.py`, `mac-app/server.py` and one line of `connector/chart_picture.py`; `app/market-desk.html` is
unchanged (`3cc08f04…`). The code is shared, so the Mac app gets the same changes when it is next installed.

**Cause (server, read-only).** The history API, paging and the chart work: forex (all 13 codes full), BTC and SOL page back
past 100,000 15m candles in a real browser on the server. But 124 of the 134 kept perps had no candles at all (ETH, ADA
among them). The back-fill read coins in the order they were opened, each with up to two years of 1m, so a coin opened
later waited for hours. BTC's and SOL's own long history was stored only that day (10:50 and 11:08 UTC). xyz:AMD is short
because Hyperliquid serves no more (15m from 5 November, daily from December 2025). `md_login.py` carries no app data
(it answers only the sign-in and `/auth/check`), so it is not involved.

**Fix.** The perp whose history the chart reads is filled first; then perps not read yet; then the others in turn, each
pass going on where the request budget ran out. Every Binance read is now 5000 candles (before: 15000), so a running back-fill soon
gives way to the chart's coin; a full two-year back-fill takes more passes. A new coin's first reads may use more of the budget, always leaving 300 weight free for another chart's own load. A `/api/history`
answer for a new coin, or for a page of older candles the back-fill has not stored yet, is held up to 8 s (at most 4 at a
time).

**After review.**
- Only reads that add something count; an empty first read is left an hour (a failed one 10 minutes), and a coin with
  nothing from 15m to daily leaves 5m and 1m alone too. A perp with an empty timeframe or an unknown name no longer holds up the rest.
- `/api/history` puts a perp first only for the page's own fetch (`Sec-Fetch-Site: same-origin`; the connector's reads
  have no such header, its chart pictures send `X-MD-Reader`), and only a perp already kept: the history route stores no
  new name. A browser too old to send the header gets the back-fill order without the priority.
- A page that can't be delivered is not held once a read begun after the request has finished.

| Check | Result | Level |
|---|---|---|
| `unittest` `tests/marketdata` (16 new) | 62/62 | unit |
| `tests/perf/dh1_browser.py`, ETH opened after 60 perps, on `8039b57` | no history; chart stays at 2017 candles (from 10 Dec), as on the server | browser test (test data) |
| The same on this change | history on the first open; scrolling back reaches 19,996 candles (from June 2026) | browser test (test data) |
| Reviewer's starvation probes (10 good perps beside empty, part-empty and unknown ones) | 10/10 filled in each case | unit (fake sources) |
| Two new Hyperliquid perps within a minute | both charts get all six timeframes | unit (fake sources) |
| Real Binance from this Mac, scratch store, 4 perps queued, ETH then ADA (3 runs) | the 8 s answer had 15m and 1H in 6 of 6 opens (with 15000-candle pages: 15m in 2 of 6); 15m to daily all stored within 28 s | scratch run, public prices |
| `unittest` server / mac_app / connector / monitor | pass | unit |
| Frozen SHA-256 (`journal.html`, both baselines) | unchanged | |

**Known limitations.** Until the back-fill has gone round, a perp not opened since has no long history; opening it fills
it. A chart that got an empty first answer reads again within 2 minutes (within 3 if the answer was partial: the app checks its
60 s and 120 s waits only on its 60 s timer); after an empty older page it waits 2 minutes. 134 kept perps at up to about 100 MB each could
use some 14 GB of the server's disk (42 GB free on 31 Dec).

**Not tested:** the change on the server (not deployed), the public https address (Caddy), the jsdom history tests (no
Node on this Mac; the app is unchanged).

## DH2: a timeframe with nothing stored is read first (31 Dec 2026)

`marketdata/candle_store.py` and its tests; `app/market-desk.html` is unchanged (`3cc08f04…`). The code is shared with the Mac app.

**Cause (server, read-only, after DH1 was deployed).** ETH had 15m, 5m and 1m, stored by the code before DH1, and no 1H, 4H or
D. DH1's front tier was per coin ("not read yet"), so ETH no longer counted as new, and its missing timeframes waited their
turn beside years of 15m, 5m and 1m.

**Fix.**
- Order: the chart's perp (its missing timeframes first, then filled to the end, as DH1), then every kept perp's timeframes
  with nothing stored (perps with no candles at all first), then the others in turn.
- Within a perp: what is missing, then the hourly catch-ups (15m first, as before), then the back-fill from D to 1m. 15m, 5m
  and 1m go further back only once D, 4H and 1H need no more (Binance; Hyperliquid has nothing older). The one exception is
  the timeframe the chart on screen is waiting for older candles of.
- A history answer for a perp with a missing timeframe is held (up to 8 s), as a new perp's is.
- A missing timeframe the source had nothing for twice since the start then waits its perp's turn, so dead markets can't
  hold up the back-fill. An empty answer counts. A failure counts only if the same source has answered other reads since that
  timeframe last failed (so an outage doesn't count), and "too many requests" (429) never does. The counts are in memory only:
  no new stored value, no schema change.

| Check | Result | Level |
|---|---|---|
| `unittest` `tests/marketdata` (13 new) | 75/75 | unit |
| `tests/server`, `tests/mac_app`, `tests/connector` (1 skipped), `tests/monitor` | 29, 27, 69, 33: pass | unit |
| DH1 starvation probes A to D, A2, A4 | 10/10 filled in each | unit (fake sources) |
| Probe A3 (catch-up of 10 perps after 2 h, sampled at 300 passes) | 9/10 (DH1: 10/10); 10/10 at 400 passes: missing timeframes go before catch-ups | unit (fake sources) |
| Probe E (two new Hyperliquid charts within a minute) | all six timeframes each; 847 of 900 weight, as DH1 | unit (fake sources) |
| `tests/perf/dh1_browser.py` | 3/3 pass; scrolls back to 24,996 candles | browser test (test data) |
| Unopened ETH (Binance) beside 130 empty Hyperliquid perps: daily stored after (simulated) | 129.1 min before these fixes, first pass (0.0 min) after | unit (fake sources) |
| Frozen SHA-256 (`journal.html`, both baselines) and `market-desk.html` | unchanged | |

**After review (three low findings and the optional one, all fixed).**
- A source whose budget is used up, or that is filling the chart's perp, no longer ends the pass: the other source's perps are
  still read. Each source has its own turn.
- Failures no longer count as a dead market on their own (the rule above).
- A history answer is held for every missing timeframe, also while 15m is being left alone.
- A 1H, 4H or D due a catch-up holds back 15m, 5m and 1m's back-fill in that pass too.

**Known limitations.** Within one source, catch-ups and deeper back-fill of other perps wait until that source's missing
timeframes have been read. On the server, with about 130 kept perps empty, the estimate from the request budgets is up to a few
hours for Hyperliquid's and about half an hour for Binance's. A partly filled perp comes after the empty ones of its source
unless it is opened, which puts it first.

**Not tested:** the change on the server (not deployed), real Binance or Hyperliquid, the actual Mac.

## DH3: two faults found on re-review of the DH2 review fixes (31 Dec 2026)

`marketdata/candle_store.py` and its tests; `app/market-desk.html` is unchanged.

1. **The chart's perp waited behind the other source's whole list** (it was skipped only for its own source). Now, while the
   chart's perp is being filled (it made progress, or its budget is used up), the other source gets one perp or 3 seconds, then
   the pass starts again from the chart. The other source's turn moves on with every read. A pass in which a budget runs out
   ends after 60 seconds, so that source is read again once it has room.
2. **Perps that only ever fail held their source** (nothing answered, so nothing counted). A missing timeframe whose read failed
   4 times since it last succeeded now waits its perp's turn too, whatever the source answered ("too many requests" still never
   counts). What a source had answered is remembered per source. This corrects the DH2 note that nothing else waits in that case.

**Known limitations.** An outage of about 40 minutes or more now moves the missing timeframes it was asked for back to the
normal turn until they are next read. The other source's turns cost the chart's perp some speed (table below). When no budget
runs out, one pass can still walk a source's whole list; a chart interrupts it when it needs a read.


| Check (fake sources unless noted) | DH2 first version (`1b832e2`) | DH3 |
|---|---|---|
| `unittest` marketdata / server / mac_app / connector / monitor | | 78, 29, 27, 69 (1 skipped), 33: pass |
| `tests/perf/dh1_browser.py` (browser test, test data) | | 3/3, scrolls back to 24,996 candles |
| Hyperliquid chart perp beside 130 empty: all six timeframes; done | 63 s; 1.2 min | 69 s; 2.5 min |
| Binance chart perp (ETH): all six timeframes; last candle read | 18 s; 39.8 min | 21 s; 49.5 min |
| Other perps' requests while ETH filled | 4 | 1,841 |
| Unopened ETH daily beside 20 / 130 empty Hyperliquid perps | 19.1 / 129.1 min | first pass |
| First catch-up in the same, 20 / 130 | 60 / 194 min | 60 / 60 min |
| 10 good perps beside 5, 15, 30 always-failing ones | 10/10 each | 10/10 each |
| Probes A to D, A2, A4 | 10/10; 247, 244, 258, 271, 248 sim min | the same |
| Probe A3 (catch-up sampled at 300 passes; all 10 by) | 9/10; pass 302 | the same |
| Probe A5 (empty 15m and 1h: the other four stored) | yes | yes |
| Probe E (HL weight after two new charts) | 847 of 900 | 847 of 900 |
| Frozen SHA-256 and `market-desk.html` | | unchanged |
