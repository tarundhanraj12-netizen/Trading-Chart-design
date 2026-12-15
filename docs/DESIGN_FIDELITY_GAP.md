# Design fidelity: vision vs current build (15 Dec 2026)

**Objective (Tarun, 15 Dec):** build the product in the vision, not a polished version of the old interface. Design fidelity, not incremental UI improvement.

**Sources compared**
- Vision: `docs/vision/market-desk-vision-2026-12-14.png` (Tarun's image, 1672×941, 16:9). Measurements below are scaled to a 1440-wide window (×0.861).
- Claude's design-canvas mockup of it (artifact `3751a0f8…`), which kept the vision's structure but swapped in Tarun's real tabs, assets and rules.
- Current build: `app/journal.html` `e371b8db…`, Chart tab at 1440×900 in the cloud test harness (synthetic data, so the candles look odd; the structure is what matters).
- Side by side, regions outlined: `docs/design-fidelity/vision-vs-current.png`.

**Verdict:** the current build is a structural reinterpretation, not an implementation of the vision. Every major region differs in placement, proportion or theme. The UX pass (13–14 Dec) improved the old layout, so it moved sideways rather than toward the vision. Closing the gap needs a new shell and layout, not more polish.

## 1. Section-by-section gaps

| # | Section | Vision | Current build | Gap |
|---|---|---|---|---|
| 1 | **Theme** | Dark terminal: near-black page, dark cards, light text, colour used only for data (green/red, blue accent). | Light theme: grey page `#F4F5F9`, white cards. | **Total.** The whole app's colour system must change, on every tab, or tabs flip between light and dark. |
| 2 | **Navigation** | **Top bar** ~53 px: logo + "Market Desk / Trading Operating Environment", 9 tabs with icons centred, search, alerts, avatar on the right. | **Left sidebar** 268 px (64 px collapsed), grouped Plan/Trade/Learn, plus a folded calendar and backup note at the bottom. | **Structural.** Navigation moves from a side column to a top bar; the left column is freed for market content. |
| 3 | **Left column** | 215 px: **Markets** watchlist (flag, symbol, price, % change, +), **Workflow** checklist (5 steps with ticks/circles), **Quick links** (4 with icons). | No watchlist. Assets are a native `<select>` plus starred "pills" in the toolbar (truncated: "US10…"). No workflow, no quick links. | **Missing region.** |
| 4 | **Chart toolbar** | One row ~47 px inside the chart area: asset button with flag + "cTrader CFD", **segmented** timeframes (5m–D), chart-type, indicators, layout icons, Replay with play icon, "ICT Everything ▾", "Zones ▾", Layers icon, undo/redo, full screen at far right. | 40 px row above the chart: native select, asset pills, 8 **separately boxed** timeframe buttons, "Auto ▾", "Layers ▾", ⏪ emoji, ↻, "Offline" pill, ⋯, ⤢, Panels toggle. | **Different composition and controls.** Native select, emoji, boxed buttons, status in the toolbar instead of the header. |
| 5 | **Drawing rail** | 44 px column **attached to the chart card**, full height, icons grouped, "⋯" at the bottom. | **Floating** 38 px pill, 404 px tall, sitting in a 46 px gutter outside the chart. | **Placement and style.** |
| 6 | **Chart** | Dark canvas ~800×430 px plot inside a card. Subtle grid, green last-price pill, PDH/PDL dashed with right-side labels, zones as soft labelled boxes (FVG). OHLC legend on one line. | Light canvas **1068×806**, no bottom panel, so the chart is ~2.5× the vision's area. Legend similar; suggestion pill under it. | **Proportion is a deliberate decision in the vision:** less chart height in exchange for the bottom panel. Fidelity means accepting that and using Focus / full screen for a large chart. See decision D3. |
| 7 | **Right panel** | **Always visible**, ~286 px, tabs **Context / Drawings / Layers / Memory**, then collapsible cards: **Market Context** (flag, price, change, W.H/W.L/D.H/D.L), **ICT Everything** (6 ticked items in 2 columns), **Sessions** (Asia/London/NY bar + active session), **Today's Focus** checklist (2/4). | Hidden by default behind "Panels". When opened: a 310 px drawer with long text rows ("Session rules", "Be active this week"), ▼ disclosures, no tabs, no market card. | **Hidden vs persistent, text list vs cards.** Content partly exists (session rules, Be active) but in a different form. |
| 8 | **Bottom panel** | ~188 px: tabs **Positions / Trades / Journal / Notes / Plan / News**, P&L and R on the right, table with Symbol/Side/Size/Entry/Current/P&L/R/Created, empty state with icon. | **None.** Positions exist only as drawings on the chart; trades and journal live on other tabs. | **Missing region.** |
| 9 | **Typography** | Inter-style sans, compact: ~13 px UI, 11–12 px muted labels, 15–16 px semibold card titles, tabular numbers, 20 px price in Market Context. | Geist 15 px body, 13 px semibold toolbar. | Scale and weights differ; the current type is larger and less dense. |
| 10 | **Spacing and surfaces** | Tight 8 px gutters between columns, 1 px borders, ~10–12 px card radius, dense rows (~33 px watchlist rows). | Generous: 28 px top padding before the toolbar, wide side gutters, airy nav. | Density and rhythm differ throughout. |
| 11 | **Icons and symbols** | Consistent line icon set everywhere; flag/coin symbols per asset. | Mixed: some SVG icons, emoji (⏪), text arrows (▾ ▸), no asset symbols. | Needs one icon set and asset symbols (the mockup now has both). |
| 12 | **Status** | Header: search, alerts, avatar. Connection state not prominent. | "Offline" pill in the toolbar. | Move the feed status into the header (the mockup's "Live · cTrader" pill). |
| 13 | **Interactions** | Watchlist click switches asset; right-panel tabs; collapsible cards (chevrons); bottom tabs; workflow ticks; Focus checklist ticks. | Panels toggle, Focus mode, nav collapse, Layers menu. | New interactions are needed for the new regions. |

**What already matches or carries over:** the chart engine, all drawing tools, timeframes, price scale, opacity settings, ICT/Zones layers, Replay, session rules logic, Be active, live data plumbing and the database. These are kept: the redesign changes the shell and presentation around them.

## 2. Content in the vision that doesn't exist yet
These are new features, not layout. Each needs Tarun's yes (scope freeze) or a placeholder decision.

| Item | Status |
|---|---|
| Market Context: W.H / W.L / D.H / D.L | Computable from existing data. |
| ICT Everything checklist (PDH/PDL, RMH/RML, FVG count, Sessions, Liquidity, Dealing Range) | Partly exists as ICT layer toggles; the FVG count and RMH/RML need confirming. |
| Today's Focus checklist (2/4) | **New**: needs storage per day. |
| Workflow checklist (Market Context, Key Levels, Scenarios, Execution, Review) | **New**: needs a mapping to Tarun's real process (bias → profile → news trigger → execution). |
| Bottom panel Positions/Trades | From existing positions and trades. Size, Current and $ P&L need defining (journal is in R). |
| Journal / Notes / Plan / News tabs in the bottom panel | Journal, Plan and News from existing data; **Notes is new**. |
| Search, alerts, avatar | **New**: search and alerts are features, not decoration. |
| Chart-type, indicators and layout buttons | **New**: there is one chart type and no indicators today. |
| Redo | **New** (undo exists). |

## 3. Decisions needed from Tarun before implementation
- **D1 Vision vs Claude's mockup where they differ.** Vision: 5 timeframes (5m–D), tabs Week/Calendar/Plan/Chart/Chart Desk/Studies/Journal/Review/Insights, generic Workflow. Mockup: your 8 timeframes, your current 9 tabs, your weekly-bias tags and real process. Recommendation: the vision's **layout and visual system exactly**, with **your real content** (8 timeframes, your tabs, your process, bias tags).
- **D2 Dark theme for the whole app** (all 9 tabs), not only the Chart tab. Recommended: yes, otherwise the product isn't coherent.
- **D3 Chart size.** The vision's fixed layout gives the plot ~800×430 at 1440×900. Options: (a) exact vision proportions, with Focus/full screen for a big chart; (b) the bottom panel collapses to its tab bar by default. Recommended: (a), which is what the vision shows.
- **D4 New features** in section 2: build now, placeholder, or leave out. Recommended: build what comes from existing data; ship Today's Focus and Workflow because they encode your process; leave search, alerts, indicators and chart type out until asked for (no dead buttons).
- **D5 Name:** "Market Desk" (vision) or "SFP Journal".

## 4. Plan to close the gaps
Engine, data and storage are untouched throughout. The verification candidate `e371b8db…` stays frozen; the redesign is built as a **new candidate file** (`app/journal-design.html`), so verification and design proceed without touching each other.

| Phase | Work | Fidelity check before moving on |
|---|---|---|
| **F0 Spec** (no code) | A design spec measured from the vision: colour tokens, type scale, spacing, radii, region sizes at 1440×900 and 1920×1080, and each component (watchlist row, segmented control, card, tab bar, table, rail button). Update Claude's mockup to match D1–D5 exactly. | Tarun approves the spec and mockup. **This becomes the contract.** |
| **F1 Tokens + dark theme** | Replace the colour system with the spec's tokens across all 9 tabs. | Screenshots of every tab; no light surfaces left. |
| **F2 App shell** | Top bar nav (logo, tabs with icons, status pill, right-side items per D4); remove the side nav. | Overlay on the vision at 1440: nav height and tab positions within ±4 px. |
| **F3 Chart tab grid** | Fixed regions: left column, chart card, right panel, bottom panel, 8 px gutters, at the spec's sizes. | Region boxes within ±4 px of the spec. |
| **F4 Left column** | Watchlist (symbols, price, %, bias, click to switch), Workflow, Quick links. | Visual diff with the mockup. |
| **F5 Toolbar + rail** | Custom asset button with symbol, segmented timeframes, icon buttons, no emoji or native select; rail attached to the chart card. | Visual diff; every control still works (regression suite). |
| **F6 Right panel** | Tabs (Context/Drawings/Layers/Memory); Market Context, ICT, Sessions, Today's Focus cards; the existing session rules and Be active move into cards. | Visual diff; session-rule results identical to today. |
| **F7 Bottom panel** | Positions/Trades/Journal/Notes/Plan/News from existing data; P&L/R summary. | Data matches the journal; visual diff. |
| **F8 Chart styling** | Dark chart theme, last-price pill, PDH/PDL labels, zone labels. | All drawing-placement tests still at 0.00 px. |
| **F9 Fidelity QA** | Side-by-side and overlay screenshots against the vision at 1440 and 1920; full regression; then the Mac verification checklist again for the new candidate. | Tarun signs off on fidelity. |

Each phase ends with screenshots next to the vision, and stops for review. No phase "reinterprets" a region to fit the old structure; if something in the vision can't be built as drawn, it's raised as a decision, not quietly changed.
