# F0 final review: mockups, usability, concerns, implementation plan

15 Dec 2026. **No code changes.**
- The candidate `app/journal.html` `e371b8db…` and both baselines are untouched.
- Production is untouched.
- F1 waits for Tarun's explicit F0 approval.

## 1. The actual mockups
Design canvas: https://claude.ai/artifact/7qCWpkWxJQ8NSvRjYF4uia (version `1797302925-360b`). Five boards:

| Board | Size | Checked in the real artifact viewer |
|---|---|---|
| Your vision (reference) | 1920×1080 | Opened full size: renders (uploaded image). |
| Revised mockup (Main) | 1920×1080 | Opened full size: renders; no page errors. |
| 1440×900 | 1440×900 | Renders on the canvas overview. The viewer check's 1200×800 window couldn't open it full size (off-screen there); same generator as Main. |
| 1440×900, bottom panel collapsed | 1440×900 | Same as above. |
| Superseded 14 Dec draft | 1440×900 | Kept for history. |

The generator is in the repo (`design/mockup/gen2.py`) so the boards can be rebuilt exactly.

## 2. Chart usability at 1440×900 (measured on the generated boards)
| Layout | Chart plot (w×h, excl. price/time axes) | Area vs current build |
|---|---|---|
| Current build (sidebar 268 px, no bottom panel) | 1007×780 | 100% |
| Mockup, bottom panel open | **796×554** | 56% |
| Mockup, bottom panel collapsed | **796×708** | 72% (+154 px height, +28%) |
| Mockup, Focus mode (left/right/bottom hidden) | ≈1312×750 | ≈125% |
| 1920×1080, bottom panel open | 1070×630 | (other screen) |

**Is 796×554 enough for practical trading and drawing?**
- **Candles:** 796 px holds about 95–130 candles at normal spacing:
  - 15m: 24–33 hours, which covers Asia from 20:00 through London and New York.
  - 5m: 8–11 hours.
  - 1m: 1.5–2 hours.
  
  That's enough for session work. It's tight for multi-day context on 15m, where 1H/4H, collapsing, or Focus is the answer.
- **Height:** 554 px gives about 9 px per US500 point on a 60-point day, and about 3 px per pip on a 180-pip EURUSD week. Precise placement on the lower timeframes is fine. On wide-range days it's cramped with the panel open.
- **Overlays:** the legend and suggestion pill cover the top ~64 px of the plot, as today.
- **Verdict:** workable for day-to-day session trading with the panel open. For drawing-heavy analysis, collapse the panel or use Focus. The vision's proportions cost about 44% of today's chart area, which is the main compromise of this design. See U1/U2.

**Right Context panel (1440):**
- It is 584 px tall; the three cards end **17 px** from its bottom.
- One more warning row in Sessions (~19 px), more ICT items, or longer profile text will overflow.
- At 1920 there are 130 px spare.

**Left column (1440):** 113 px spare. Your 12 assets (11 + DXY) fit; more would scroll the watchlist.

**Bottom panel (1440):** 190 px shows the header plus about 3 positions; more scroll.

**Contrast:** every text token passes 4.5:1 on every surface. The lowest is the down-red on raised cards, at 4.62:1.

## 3. Design concerns and compromises (none silently accepted)
| # | Concern | Proposal | Needs your decision? |
|---|---|---|---|
| U1 | The chart is 56% of today's area at 1440 with the bottom panel open. | Accept: it's the vision's proportion. Collapse and Focus recover space. | Accepted under D3 unless you say otherwise. |
| U2 | The right column permanently takes 290 px of width at 1440. | Let the right column collapse too, to a 40 px strip, the same mechanism as the bottom panel. The plot becomes ~1092 wide; with both collapsed, ~1092×708 ≈ today's area. | **Yes.** It's a behaviour the vision doesn't show. |
| U3 | The Context panel is nearly full at 1440. | The panel scrolls inside itself. ICT Everything shows only the items that are on (max 8), and "Edit" opens the existing ICT menu. Sessions lists only rules that aren't clear (full list on expand). Cards collapse and remember their state. | Included in the plan. |
| U4 | **Drawing colour.** The palette's near-black `#131722` is almost invisible on the dark chart, so existing drawings in that colour would "vanish". | At render time only, in the dark theme, show `#131722` as the light ink colour. Stored drawings are unchanged. The palette swatch shows white. | **Yes.** It touches how drawings are painted (colour only, no geometry). |
| U5 | ICT/zone colours were tuned on a white background; some may be weak on dark. | Contrast audit. Colour-only adjustments, with geometry and logic unchanged, each listed for approval. | Yes, item by item in F8. |
| U6 | **The sidebar's other content.** It holds the month calendar with day results, the chart-folder line and "Back up now" on every tab. The top bar replaces the sidebar. | On the non-Chart tabs, the left column holds the calendar and month stats. "Back up now" and the folder move to a Settings item in the top bar. Both are existing functions, not new ones. | **Yes.** |
| U7 | About 200 hard-coded colours (70 distinct) besides the 22 theme variables. | Converted to tokens in F1b, screen by screen. | No (implementation detail). |
| U8 | Inter font: the Mac app may be offline and can't rely on Google Fonts. | Bundle Inter with the app (OFL licence). | No. |
| U9 | Narrow windows (<1280) aren't in the mockup. | Spec §7 behaviour; I'll mock it if you want to see it first. | Optional. |
| U10 | Your actual window size is unknown. | Tell me which size you trade at, so it becomes the primary acceptance board. | **Yes** (information). |

## 4. What is protected
**Unchanged in every phase:**
- Chart engine (Lightweight Charts and its mapping: `exX`, `lgX`, `monL`, `sesL`)
- Drawing geometry and behaviour (`drw*`), stored drawing data, ICT logic (`ictSvg`), Zones, session rules (`exRulesFor`), Replay (`exRp*`), price scale (`exPs*`), opacity settings, live feed (`lv*`), data pipeline (`dk*`), database and writes, positions (`exPos*`), and all nine tabs' functions.
- No new indicators, strategy rules or decorative controls.

**Where changes are allowed:**
- Markup, CSS and layout containers.
- Colour values passed to existing renderers (only where listed and approved: U4, U5).
- New presentational views built only from existing data (watchlist, workflow, cards, bottom panel).

**Files:**
- The redesign lives in a **new file**, `app/market-desk.html`, started as a byte copy of `e371b8db…`.
- `app/journal.html` and `baselines/*` are never edited.
- Production is never published to during F1–F9. A separate private test artifact is used only with your approval.

## 5. Implementation plan: small, independently verifiable phases
Each phase:
- ends with screenshots next to the mockup, the regression results and the new file's SHA-256;
- is committed separately;
- stops for review.

All regression results are **L0 (cloud browser simulation)**; Mac verification of the new candidate is a separate step at the end.

**Regression suite (existing, from the Stage 1–UX work)**, referred to below as R:
- drawing tools
- placement oracle (`e2e.py`: 0.00 px on all timeframes and states)
- timeframes
- monthly mapping
- price scale (Stage 2)
- opacity matrix 3A (75/75) and 3B shapes
- Replay
- live updates on all timeframes
- failure and empty states
- all tabs with no page errors
- US500 and EURUSD

**New checks added during the redesign:**
- **V:** region boxes within ±4 px of the spec
- **C:** contrast of every text token
- **D:** each new panel's values equal the existing data source

| Phase | F | Work | Reused as-is | Modified | Verification |
|---|---|---|---|---|---|
| M0 | — | Create `app/market-desk.html` (byte copy); harness builds it | everything | none | SHA equals `e371b8db…`; R all green (baseline run) |
| M1 | F1a | Dark tokens: new values for the 22 CSS variables + new tokens; bundle Inter | all logic | `:root` variables, font | Screenshots of all 9 tabs; C; R |
| M2 | F1b | Hard-coded colours → tokens, tab by tab; chart background/grid/text for the Chart, Chart desk and Charts tabs | renderers | colour literals in CSS/markup; Lightweight Charts `layout/grid` options | 9-tab screenshots (no light surfaces); C; R incl. placement 0.00 px |
| M3 | F2 | Top bar replaces the sidebar nav (9 tabs, status pill, NY time, Settings item per U6) | `render()` view switching, tab ids | `nb()` → top-bar builder; sidebar removed | Every tab reachable and identical in function; V (top bar); R |
| M4 | F2 | Sidebar content rehomed (U6): calendar + stats in the left column on non-Chart tabs; backup/folder in Settings | calendar/stats builders, `backup()` | placement only | Backup writes the same file (hash check in the test home); calendar values identical; R |
| M5 | F3 | Chart tab grid: four regions at spec sizes; the existing chart mounted in the chart card; empty left/right/bottom regions | chart mount (`exMount`), resize | `execHtml` layout containers | V; chart resizes; Focus restores the exact layout; placement 0.00 px before/after; R |
| M6 | F3 | Bottom panel (and right column, if U2 approved) collapse with remembered state | — | new toggle (layout only) | Plot gains +154 px (and width per U2); placement 0.00 px after each toggle and reload; R |
| M7 | F5 | Toolbar row: asset button + list, segmented timeframes, scale, Replay, ICT, Zones, Layers, undo, Focus as separate cards | handlers: `exSet`, `exPs*`, `exRp*`, ICT/Zones menus, `exLayHtml`, `dkUndo`, `exFocus` | toolbar markup/CSS; `<select>` replaced by a button + list calling `exSet` | Every control exercised (8 TFs, scale modes, Replay, ICT toggles, Zones, Layers, undo, Focus); V; R |
| M8 | F5 | Rail as an attached card | `drwRail`, `drwRailClick`, tools, `drwBar`, `exBarPlace` | rail container/CSS | Every tool draws; drawing bar never over the legend or price axis; placement 0.00 px; R |
| M9 | F4 | Watchlist | prices from `DK`/`LV`, bias from `plans()`, `exSet` | new view (read-only) | D: price, % change (vs previous daily close) and bias equal their sources for every asset; click = same as the asset list; R |
| M10 | F4 | Workflow + Quick links | `CHK` ticks, trades, view switching | new view | D: tick states equal the Week tab's; links open the right tab; R |
| M11 | F6 | Right panel shell + tabs (Context, Drawings, Layers); Panels toggle retired | `exLayHtml`, `drwList` data | panel container; Layers moved | Layers behaves identically; Drawings list = stored drawings (show/hide/delete/jump work through existing functions); R |
| M12 | F6 | Market Context + ICT Everything cards | `exData` (W/D high/low), `ICTO` + its toggles | new cards | D: values equal `exData`; toggling in the card = toggling in the menu (same `ICTO`, same SVG output); R incl. ICT shapes identical |
| M13 | F6 | Sessions card + Today's Focus | `exRulesFor`, `slActiveHtml` data | new cards (the old Panels drawer content moves) | D: rule results identical to the current panel for the same day/asset (diff); Be active windows identical; R |
| M14 | F7 | Bottom panel tabs: Positions, Trades, Journal, Plan, News, plus week R / $ P&L | positions (`exPos*`/`DK`), `S.trades`, plan, calendar, `dkAcct` | new views | D: rows equal their sources; R from the journal; $ from balance × risk %; R |
| M15 | F8 | Chart styling: legend, last-price pill, level labels, zone labels; U4/U5 colour items as approved | `exLegend`, renderers | styles/colours only | Placement 0.00 px; ICT/Zones geometry identical (SVG geometry diff ignoring colour); opacity matrix unchanged; R |
| M16 | F9 | Fidelity QA: overlays against the vision at 1920 and the mockup at 1440; all 9 tabs; full R; Mac checklist for the new candidate (separate approval to publish a test artifact) | — | fixes only | V, C, D, R all green; side-by-side images; release-readiness table |

## 6. Separate tracks
- **Mac runtime verification** of `e371b8db…` and the **cTrader feed** investigation continue in `docs/MAC_VERIFICATION_2026-12-15.md`, unchanged by this plan.
- They test the engine and data that the redesign reuses, so their results carry over. No redesign file is mixed into that work.
