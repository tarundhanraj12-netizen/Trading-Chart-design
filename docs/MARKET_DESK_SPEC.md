# MARKET_DESK_SPEC.md — final design for approval (v3)

**Status:** v3, for Tarun's approval. No code written. Follows `CHART_ENGINE_AUDIT.md`, ChatGPT's architecture review, Tarun's requirements and ChatGPT's spec review (all 14 Dec 2026).
**Owner:** Tarun. **Lead engineer:** Claude. **Review:** ChatGPT.
**Visible menu name:** Chart. **Internal project name:** Market Desk.

## Changes in v3 (Tarun, 14 Dec)
- **Timeframe strip removed completely.** Tarun wants a normal chart: no range-break or any other direction reading. Timeframes stay as the normal buttons (5m, 15m, 1H, 4H, D). Stage "Timeframe intelligence" dropped.

## Changes from v1
| # | Decision (ChatGPT review) | Effect on this spec |
|---|---|---|
| 1 | Keep Lightweight Charts 4.1.3 | Unchanged from v1 |
| 2 | Remove Volume from the initial implementation | Volume layer removed (§4.1) |
| 3 | No permanent indicator panels | Unchanged |
| 4 | Right sidebar collapsed by default | Confirmed; v1 question O1 closed |
| 5 | Session rules, Be active, ICT Everything, zones and corner suggestion keep their logic and calculations | Confirmed (§0) |
| 6 | Timeframe strip: completed candles, range-break status | Superseded in v3: strip removed |
| 7 | Comparison chart: candles only at first | §4.3; O3 closed |
| 8 | Per-timeframe drawing visibility approved | §4.4; O4 closed |
| 9 | Separate `snapshots` collection approved, subject to storage and compatibility tests | §4.6; O5 closed, tests added |
| 10 | Focus Mode hides all contextual panels, the strip and the corner suggestion | §4.8; O6 closed — **see note A** |
| 11 | Menu name "Chart", project name Market Desk | O8 closed |
| — | Order: Backup → Layout → Adaptive scaling → Timeframe intelligence → Drawing management → Comparison → Visual memory → Deep historical data | §6 |

> **Note A, for Tarun:** in Focus Mode the corner suggestion (your recommended session) is hidden. It is back the moment you leave Focus Mode (`F` or `Esc`). If you want it to stay, say so and it becomes the one exception.

---

## 0. Owner requirements (Tarun) — override everything below
1. **ICT Everything**: all levels, its ⚙ settings with the script's defaults, the "hidden above 30 min" rule; shown as a chart overlay you switch on/off. **Logic and calculations unchanged.**
2. **Rule-based zones** ("Where to look", best-zone highlight, "All zones"): chart overlay. **Logic and calculations unchanged.**
3. **Recommended session rules completely intact**: the 8 rules and the slide-2 rules, the London/New York recommendation per asset per day, the **corner suggestion** with rationale (follows Replay), the **Rules** panel, the **Be active this week** grid. No change to any rule, threshold, wording or calculation. Only their place on screen changes, as described here.

## 1. Scope
- The existing **Execution** tab becomes **Chart** in the menu (Trade section). Code keeps its `ex*` names.
- Not touched: Week, Charts (chart-pack tab), Calendar, Studies, Chart desk, Journal, Review, Insights; watchlist, news and calendar data; the daily job; the cBot; existing database fields. No trade execution.
- Read-only use of shared data: candles, live prices, calendar, week plans (bias, stars), positions, drawings.

## 2. Principles
Candlesticks first; no volume; no permanent indicator panels; the chart takes **85–90 %** of the workspace; everything else on demand; keep the 14 Dec speed (60 fps, overlays computed once per data change, live ticks via `series.update`).

## 3. Layout
```
┌──────────────────────────────────────────────────────────────────────────┐
│ US500 ▾ ★US100 ★USOIL │ 5m 15m 1H 4H D │ Layers ▾ │ Scale ▾ │              │
│ Replay │ Compare ▾ │ Memory ▾ │ ● Live │ ⤢ Focus │ ⟩ Panels                    │ ← top bar ≈ 40 px
├──┬─────────────────────────────────────────────────────────────────────────┤
│✎ │ US500 · 15m  O H L C  +0.4%                      [corner: London ✓]     │
│▭ │                                                                          │
│⎯ │                 PRIMARY CHART (≈ 88 %)                                   │
│% │    ICT Everything overlay · zones overlay · drawings · positions        │
│T │                                                                          │
├──┴─────────────────────────────────────────────────────────────────────────┤
│ (replay bar, only while replaying)                                        │
└──────────────────────────────────────────────────────────────────────────┘
          right sidebar ≈ 300 px, collapsed by default, opens with ⟩ or ]
```
- **Top bar**: asset picker (all assets + starred quick chips), timeframes 5m/15m/1H/4H/D (as now), Layers, Scale, Replay, Compare, Memory, live status, Focus, Panels.
- **Left rail**: existing drawing tools, unchanged.
- **On the chart**: legend, **corner suggestion** (as now), overlays.
- **Right sidebar** (collapsed by default; remembers if you open it; opening it narrows the chart, never covers it). Sections, each collapsible: **Session** (the Rules panel as today) · **Be active this week** (grid as today) · **Zones** (the All zones list as today) · **Drawings** (manager, §4.4) · **Memory** (snapshots, §4.6).

## 4. Features

### 4.1 Overlays — Layers menu
On/off, remembered: **ICT Everything** (on by default; ⚙ settings from here) · **Zones** (best zone; "All zones" option) · **Drawings** · **Positions**. No volume in this version.

### 4.2 Timeframes
The normal timeframe buttons (5m, 15m, 1H, 4H, D), as today. No strip and no direction labels of any kind.

### 4.3 Comparison
- **Compare ▾** opens one secondary chart **below** the primary (≈ 30 % height; primary ≥ 70 %); closing returns to one chart. Never on by default.
- **Candles only** at first (no ICT, zones or drawings).
- Synced time range and crosshair with the primary.
- Presets: ES ↔ NQ ↔ YM, a pair ↔ DXY, gold ↔ DXY, oil ↔ DXY, or any asset.
- Second Lightweight Charts 4.1.3 instance.

### 4.4 Drawing management
Built around the existing DRW engine (no rewrite):
- Sidebar list of the asset's drawings and positions: type, label, colour.
- Per item: show/hide, lock, rename, delete, **go to**.
- **Per-timeframe visibility** (approved): choose the timeframes a drawing shows on (default: all).
- Filter by type; style templates per tool (e.g. fib with 0.705 + extensions).
- Optional new fields on drawings: `hidden`, `tfs`, `name`. Old drawings and the Chart desk keep working unchanged.

### 4.5 Historical replay
Unchanged (start, step, play, speed, exit; corner suggestion follows the replay date; no live updates while replaying). Data depth stays as today until stage 6; no claim of multi-year intraday replay before then.

### 4.6 Visual memory — snapshots
- **Save**: asset, timeframe, saved date/time (ET), visible time and price range, overlay settings, a copy of the drawings on screen, optional note, small picture.
- **Reopen**: switches to that asset/timeframe/range, saved drawings shown as a faint "ghost" layer; **Compare with now**: snapshot picture beside the live chart.
- Stored in a new **`snapshots`** collection (approved), nothing existing changes.
- **Before release**: storage test (picture size cap ~150 KB, 200 snapshots), and the same save/reopen tested in both runtimes (installed Mac app database and the local app's `journal-data.json`).

### 4.7 Adaptive price scaling — Scale menu
**Auto** (default) · **Manual** (drag the price axis; a "Manual scale" badge while active) · **Fit visible range** · **Fit week** · **Fit session** (current London or NY session) · **Reset**. Only the price range changes, never candle proportions. If the week's high or low is off-screen, an edge tag says so (e.g. "Week high 7268.1 ↑").

### 4.8 Focus Mode
`F` or ⤢: hides the top bar, left rail, right sidebar, legend and **corner suggestion** (see note A); the chart fills the window. `F` again or `Esc` returns everything as it was.

### 4.9 Keyboard
Kept: Alt+F/H/T/J/V, L/S, Esc, Delete, ⌘Z, Shift+←/→ (replay). New: `F` focus, `]` sidebar, `1`–`5` timeframes (switch only), `A` auto scale, `W` fit week.

## 5. Stays exactly as it is
ICT Everything logic and settings; zone logic; session rules and their results; corner suggestion and rationale; Rules panel; Be active grid; replay logic; drawing engine and shortcuts; positions and their link to the journal and Insights; live feed handling and "Feed offline" note; 60-s file reload; future time on the axis; data files and formats.

## 6. Implementation plan
Each stage: backup → build in the local preview → tests → speed measurement → screenshots to Tarun → next. Publishing only with Tarun's OK.

| # | Stage | Content | Tests |
|---|---|---|---|
| 0 | **Backup** | Back up the 14 Dec candidate and the live version; Tarun decides whether to publish the candidate first | — |
| 1 | **Layout** | Menu "Chart", top bar, full-height chart, collapsed right sidebar with Session / Be active / Zones moved in, Layers menu, Focus Mode, keys | Automated compare: session rules, Be active and corner suggestion identical to before for all assets over two weeks; ICT/zone shapes identical; replay; drawing suite; 60 fps |
| 2 | **Adaptive scaling** | Scale menu, manual badge, edge tags | Fits correct; overlays stay aligned |
| 3 | **Drawing management** | Sidebar list, per-timeframe visibility, templates | Existing drawings unchanged; undo; Chart desk unaffected |
| 4 | **Comparison** | Secondary candles-only chart, sync | Range and crosshair sync; speed with two charts |
| 5 | **Visual memory** | `snapshots` collection, save/reopen/compare | Storage and both-runtime tests (§4.6) |
| 6 | **Deep historical data** | Open API history in `live_feed.py`, saved on the Mac in the same ET CSV format; replay uses it | Data checked against cTrader; needs the live feed running |

Speed benchmarks after each stage: page redraw, overlay work per pan frame, live tick redraw (14 Dec baseline: 28 ms, 0.23 ms, 0.03 ms).

## 7. Open items
- **Note A**: corner suggestion hidden in Focus Mode — Tarun to confirm.
- **Stage 0**: publish the 14 Dec candidate before Market Desk work, or together with stage 1?
- Live prices need the Open API setup on the Mac (outside this spec).

## 8. Risks and constraints
Lightweight Charts 4.1.3 has no native panes (comparison = second chart, our own sync). The library's screenshot covers candles only; our overlay is added when the snapshot picture is made. Single-file app shared by all tabs: Market Desk code stays in marked sections. Both runtimes must work through the database and file access only.
