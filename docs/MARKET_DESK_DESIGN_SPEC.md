# Market Desk: design specification (F0)

**Status:** draft for Tarun's approval, 15 Dec 2026. Nothing is implemented until approved. Once approved, this document and the mockup are the contract for F1–F9.

**Source of truth:** Tarun's vision image `docs/vision/market-desk-vision-2026-12-14.png` (1672×941). Every size and colour below was **measured from that image** (pixel sampling, edge detection, text-height measurement), not estimated.

**Decisions applied (Tarun, 15 Dec):**
- **D1:** the vision's layout and visual system, with the real tabs, timeframes, assets, rules and workflow.
- **D2:** dark theme on all nine tabs.
- **D3:** the vision's proportions; the bottom panel collapses; Focus and full screen stay.
- **D4:** watchlist, workflow, Market Context, ICT Everything, Sessions, Today's Focus and the positions/trades panel first, from existing data. No decorative or dead controls; new functionality is listed in §8.
- **D5:** the product is called **Market Desk**.

## 1. Scale
The vision is 16:9 and maps exactly onto **1920×1080** at ×1.148. **1440×900** uses ×0.861 for widths; its extra height (16:10) goes to the chart row.

| Window | Layout scale | Base type size |
|---|---|---|
| 1920×1080 | vision ×1.148 | 15 px |
| 1440×900 | vision ×0.861 (widths) | 13 px |

Type follows the vision's proportions at 1440 (vision text ×0.861). At 1920 we use 15 px rather than the literal ×1.148 (17 px), which reads oversized on a desktop monitor. This is the **one deliberate deviation** in this section.

## 2. Colour tokens (sampled)
| Token | Value | Where sampled / used |
|---|---|---|
| `bg.page` | `#05090E` | Gutters between panels, under everything |
| `bg.bar` | `#090E14` | Top bar |
| `surface.1` | `#0D121A` | Panels: watchlist column, chart card, bottom panel, right panel |
| `surface.2` | `#11171F` | Raised: asset button, toolbar groups, inner cards, hover rows |
| `surface.plot` | `#090E14` | Chart canvas |
| `border` | `#1A212C` | 1 px card edges, dividers (vision edges sit ~6–10 levels above the surface) |
| `border.strong` | `#232C39` | Button outlines, input edges |
| `text.1` | `#F2F5F9` | Symbols, titles, active tab |
| `text.2` | `#BBC4CE` | Values, labels in cards, axis labels |
| `text.3` | `#8B95A5` | Section labels (MARKETS), muted captions |
| `accent` | `#229AFA` | Active underline, session bar, focus ring |
| `accent.fill` | `#0A5EAF` | Active timeframe pill (white text) |
| `accent.soft` | `#0A2F52` | Active nav tab background |
| `select.row` | `#11263C` | Selected watchlist row |
| `up` | `#12C99B` | Candles up, last-price pill, +% |
| `up.text` | `#27C490` | Positive numbers in text |
| `check` | `#10D877` | Ticks (ICT, Focus) |
| `down` | `#F23645` | Candles down, −%, short side |
| `zone.sell` | `#3E1922` | Sell/premium zone fill on the plot |
| `zone.neutral` | `#19212A` | FVG/neutral zone fill, border `#2A3340` |
| `level` | `#E8EAEE` @ 60% | PDH/PDL dashed lines |
| `warn` | `#F0A93B` | Warnings (! rules), CBDR box |
| `grid` | `#121821` | Chart grid lines |

Colour carries data only: green/red for direction, blue for selection and state. No other hues in the chrome.

## 3. Typography
Font: **Inter** (UI) with tabular figures for every number (`font-variant-numeric: tabular-nums`). No monospace font: the vision uses tabular sans.

| Role | Vision text height | 1440 size / weight | 1920 size |
|---|---|---|---|
| Brand "Market Desk" | 24 | 18 / 700 | 21 |
| Brand subtitle | 12 | 10.5 / 400, `text.3` | 12 |
| Nav tab | 12 | 13 / 500 (active 600) | 15 |
| Section label (MARKETS, WORKFLOW, QUICK LINKS) | 11 caps | 11 / 600, +0.06em, uppercase, `text.3` | 12.5 |
| Watchlist symbol / price / % | 11–13 | 13 / 600 · 13 / 500 · 12.5 / 500 | 15 · 15 · 14 |
| Toolbar button | 11–15 | 13 / 500 | 15 |
| Asset button symbol / subtitle | 13 / 11 | 14 / 700 · 11 / 400 | 16 · 12.5 |
| Chart legend | 13 | 12.5 / 500 | 14 |
| Axis labels | 11–13 | 11.5 / 400, `text.2` | 13 |
| Right panel tab | 10 caps-h | 13 / 500 | 15 |
| Card title | 13 | 14 / 600 | 16 |
| Market Context price | 20 | 20 / 700 | 23 |
| Card label / value | 13 | 12.5 / 400 `text.2` · 12.5 / 500 `text.1` | 14 |
| Bottom tab | 11 | 13 / 500 | 15 |
| Table header / cell | 14 | 12 / 500 `text.3` · 12.5 / 400 | 14 |

## 4. Layout regions
Measured edges in the vision (1672 px): top bar 0–62; left column 0–248; gutter 8; main 257–1324; gutter 7; right 1332–1669; toolbar row 75–129; chart row 138–688; bottom panel / Focus card 700–918.

| Region | 1920×1080 | 1440×900 |
|---|---|---|
| Outer margin and gutters | 8 | 6 |
| Top bar (full width) | h 72 | h 54 |
| Left column (Markets, Workflow, Quick links), full height under the top bar | w 286 | w 212 |
| Main column | w 1214 | w 914 |
| └ Toolbar row | h 62 | h 48 |
| └ Rail (attached left of chart, own card) | w 58 | w 44 |
| └ Chart card (legend, plot, price axis, time axis) | fills | fills (h ≈ 582) |
| └ Bottom panel, **expanded** | h 250 | h 190 |
| └ Bottom panel, **collapsed** (tab bar only; chart takes the rest) | h 44 | h 36 |
| Right column | w 388 | w 290 |
| └ Context panel (tabs + cards), top aligned with the chart row | to chart row bottom | same |
| └ Today's Focus card, aligned with the bottom panel | same top/bottom as bottom panel | same |

The toolbar row spans the main and right columns, as in the vision (full screen at the far right).

**Chart plot at 1440×900:** about 810×520 with the bottom panel open, 810×674 when collapsed. Focus mode hides the left, right and bottom regions (as today), and full screen hides the top bar too.

**Corner radius:** 12 (1920) / 10 (1440) for panels; 8 for buttons, inputs and inner cards; 6 for pills and tags; 50% for symbols.

**Spacing:** 4-px grid. Panel padding 16 (1920) / 12 (1440). Row heights: watchlist 38 / 30; workflow 36 / 30; table row 40 / 32; tab bar 46 / 38.

## 5. Components
- **Top bar.**
  - Left: logo mark, then "Market Desk" over the "Trading Operating Environment" subtitle.
  - Centre: the nine real tabs with line icons: Week, Charts, Calendar, Studies, **Chart**, Chart desk, Journal, Review, Insights. The active tab gets an `accent.soft` pill and a 2 px `accent` underline.
  - Right: feed status pill ("● Live · cTrader" in green, or "Offline · last 12:58" in amber) and New York time.
  - No search, alerts or avatar (§8).
- **Watchlist row.**
  - Contents: 18 px round symbol, symbol, price and % change, with the % in green or red.
  - Weekly bias as a small chevron after the symbol: ▲ long (green), ▼ short (red), nothing if none.
  - The selected row uses `select.row` with a 2 px accent bar on its left edge.
  - Starred assets (this week's) come first, then the rest; the list scrolls.
  - Clicking a row switches the chart. "+" opens the existing asset settings.
- **Asset symbols.** Flags for FX legs (base in front, quote behind), US flag for the indices with a 500/100/30 badge, a gold coin for XAUUSD, an amber drop for USOIL, a dollar mark for DXY. These are drawn by us; no third-party logos.
- **Workflow (left column).** Five rows with a state circle on the right (filled check = done, ring = open, accent ring = current):
  1. Weekly bias
  2. Weekly profile
  3. News trigger
  4. Execution
  5. Review
  
  Steps 1–3 are the app's existing per-asset ticks (`CHK`: bias, profile, news) for the selected asset this week. Execution is done when a trade is logged; Review when that trade is reviewed. Clicking a row opens the place where that step is done.
- **Quick links.** Real destinations only: New journal entry, Weekly plan (Week tab), News calendar, Study library.
- **Left column footer (U6).** "Calendar · month stats" fold, folded by default on the Chart tab, as today; then "Charts: ~/SFP Journal" and "Back up now · last <date>", always visible.
  - On the other 8 tabs the left column shows the calendar, month stats, the green/red note, the folder and Back up now, as on the Week board.
  - The watchlist rows are 28 px at 1440, so all 11 assets fit.
- **Chart colours on dark:** see `docs/F0_REVIEW.md` §3, U4 (paint-time light ink for stored colours below 3:1, data unchanged) and U5 (corrected rev 3 audit: lines ≥3:1, text ≥4.5:1, fills ≥ today's strength on white; the CBDR/ASIA box outline and watermark are proposed as decorative and are listed as below threshold).
- **Toolbar row.** As in the vision, each control or group is its **own small card** on the page background (not one long bar). Left to right:
  - Asset button: symbol, name, "cTrader CFD", chevron; opens the asset list.
  - Segmented timeframes: 1m 5m 15m 1H 4H D W M, one container with the active pill in `accent.fill`.
  - Price scale ("Auto ▾", the existing menu).
  - Replay (play icon + label).
  - "ICT ▾" (the existing ICT menu), "Zones ▾", Layers (icon).
  - Undo.
  - Far right: Focus / full screen.
  
  All are existing functions. No chart-type, indicator or layout buttons (§8).
- **Rail.** A vertical card, full chart height, holding the existing tools in groups:
  - pointer
  - trend, ray, horizontal line
  - rectangle, Fibonacci, long/short
  - measure, text
  - magnet, hide drawings, remove all
  - "⋯" for anything that doesn't fit
- **Chart card.**
  - Legend at top left: symbol · timeframe, then O H L C and change, colour-coded.
  - The existing suggestion pill sits under the legend.
  - Price axis on the right with a last-price pill in `up` or `down`.
  - PDH/PDL dashed with right-aligned labels. Zones are soft fills with labels at their right edge.
  - Grid lines in `grid`.
- **Right panel tabs: Context · Drawings · Layers.**
  - Context holds the cards below.
  - Drawings lists this asset's drawings, with show/hide, delete and jump-to.
  - Layers is the existing layers menu, moved here.
  - Vision's "Memory": see §8.
- **Cards** (collapsible with a chevron, state remembered):
  - **Market Context:** symbol, "cTrader CFD", the weekly bias tag, price large with change, then Weekly high/low, Daily high/low, PDH/PDL and the weekly profile.
  - **ICT Everything:** a two-column tick list of the ICT items that are on (CBDR box, ASIA box, FLOUT box, SD lines, Weekly open, Monthly open, opening prices, Day of week), plus today's range profile (CBDR / ASIA / FLOUT). Clicking an item toggles it, like the ICT menu.
  - **Sessions:** an Asia · London · New York bar with the active session highlighted, its window time, then the existing session-rule results (✓ / ! / ×) in compact rows.
- **Today's Focus card**, bottom of the right column: today's "Be active" windows from the existing calendar logic (London 02:00–05:00 and 30 minutes before each medium/high release), plus the one-trade-a-day status. A count at the top right shows windows done out of total. No manual checkboxes (§8).
- **Bottom panel.**
  - Tabs: **Positions · Trades · Journal · Plan · News**.
  - On the right: this week's R and $ P&L (from the account balance and risk % already in settings), plus a collapse chevron.
  - Positions columns: Symbol, Side, Size, Entry, Stop, Target, Open R, Status. Trades are this week's journal trades.
  - Empty state: an icon plus "No open positions".
- **Buttons.** 32 px (1440) / 36 px (1920) high, `surface.2`, 1 px `border.strong`, radius 8. Icon buttons are square. Hover is `surface.2` + 4% white; active `accent.soft` with `accent` text. Focus ring 2 px `accent`.
- **Icons.** One 16 px line set (1.5 px stroke, round caps), the same as in the mockup. No emoji, no text glyphs (▾ becomes a chevron icon).

## 6. Other tabs (D2)
All nine tabs use the same top bar, tokens, type and components. Their content layouts are unchanged in F1 (dark theme only) and get their own fidelity pass after the Chart tab, since the vision only shows the Chart tab.

## 7. Behaviour
- **Right panel (U2):** a collapse chevron on its tab bar reduces the whole right column (Context panel + Today's Focus) to a **40 px strip** (48 at 1920). The strip holds expand, then Context, Drawings (count), Layers and Today's Focus (2/4) icons, and the weekly bias written vertically. An icon reopens the panel at that tab. It is independent of the bottom panel; state is remembered.
- **Left column (U11, if approved):** collapses to a **56 px strip** with:
  - expand;
  - MARKETS (11 symbols with short codes and bias marks, click switches the asset);
  - FLOW (5 numbered step circles with state);
  - LINKS (4 icons);
  - the month calendar;
  - Back up now.
  
  Asset rows are 32 px; codes are 9.5 px; the short-bias ▼ is `#FF5C66`; open workflow rings are `#646E7F`. Every item has a native tooltip; » reopens the column. It is independent of the right and bottom panels. At 1440×900 it holds 11 assets with 7 px spare; more assets scroll and are never clipped.
- **Plot sizes at 1440×900 (measured on the boards):**
  - all open 796×554
  - bottom collapsed 796×708
  - right collapsed 1046×554
  - both collapsed 1046×708
  - left collapsed 952×554
  - left + right collapsed 1202×554
  - left + right + bottom collapsed 1202×708
  - left + bottom collapsed 952×708
  - all 8 combinations are tested in M6 (`docs/F0_REVIEW.md` §5a)
- **Bottom panel:** the chevron collapses it to its tab bar. Clicking a tab expands it. State is remembered per device, and the chart resizes without losing position.
- **Focus:** as today, restores the exact layout on exit.
- **Narrow windows:**
  - Under 1280: the right column becomes an overlay opened from a toolbar button.
  - Under 1100: the left column collapses to a 56 px icon strip (symbols only).
  - The vision's proportions are the target at 1440 and above.

## 7a. Mockup and measured fidelity
- **Mockup:** artifact `3751a0f8…` (Design canvas). Boards:
  - **Main** (1920×1080)
  - **Your vision** (reference)
  - **1440×900**
  - **1440×900 with the bottom panel collapsed**
  - the superseded 14 Dec draft
- **Comparisons in this repo:**
  - `docs/design-fidelity/vision-vs-mockup.png`: side by side
  - `vision-mockup-overlay.png`: 50/50 blend at 1920×1080
  - `mockup-with-vision-regions.png`: the vision's region edges drawn over the mockup

**Region comparison at 1920×1080** (vision ×1.148 vs mockup; Δ = mockup − vision):

| Region | Vision | Mockup | Δ size (w / h) | Δ position (x / y) |
|---|---|---|---|---|
| Top bar | 1920×71 | 1920×72 | 0 / +1 | 0 / 0 |
| Left column | 285×982 | 286×992 | +1 / +10 | +8 / +2 |
| Toolbar row | 1622×62 | 1610×62 | −12 / 0 | +7 / −6 |
| Rail | 57×632 | 58×664 | +1 / +32 | +1 / −8 |
| Chart card | 1155×632 | 1148×664 | −7 / +32 | +3 / −8 |
| Bottom panel | 1225×250 | 1214×250 | −11 / 0 | +7 / +18 |
| Context panel | 387×632 | 388×664 | +1 / +32 | −6 / −8 |
| Today's Focus | 387×250 | 388×250 | +1 / 0 | −6 / +18 |

All regions are within ±12 px except the chart row (+32 px tall). The vision image has uneven outer edges: 0 px on the left, 26 px at the bottom, 9–14 px between rows. The mockup uses a consistent 8 px everywhere, and the space this frees goes to the chart. That is the only proportional difference, and it is in the chart's favour.

**Deliberate deviations from the vision (all from D1/D4):**
- Real tabs (Charts, Studies and Chart desk instead of Plan).
- 8 timeframes instead of 5.
- Real assets, with DXY.
- Watchlist bias chevrons.
- Workflow rows are two lines, with the step's real state under its name, instead of icon + label.
- Search, alerts, avatar, chart-type, indicator and layout buttons, redo, Memory and Notes are left out (§8).
- Today's Focus shows real items (bias, London window, news, one trade a day) instead of generic checklist text.
- Status pill and New York time sit where search and alerts were.

## 8. Not built: genuinely new functionality (needs a separate yes)
| Item in vision | Why it's new | Proposal |
|---|---|---|
| Search, alerts, avatar | No search index or alert system exists | Leave out |
| Chart-type, indicator, layout buttons | One chart type; no indicators | Leave out |
| Redo | Undo exists, redo doesn't | Small; build in F5 if you want it |
| "Memory" tab | No memory feature exists | Leave out; slot reserved |
| Notes tab (bottom) | No notes storage | Leave out |
| Today's Focus manual checkboxes (2/4) | Needs per-day storage | Use existing Be active windows instead (§5) |
| Drawings tab list | Data exists, the list view is new UI | Build in F6 (no new data) |

## 9. Fidelity acceptance (each phase)
- Screenshot at 1920×1080 overlaid on the vision. Region edges within ±4 px, colours within ±4 per channel of the tokens.
- Screenshot at 1440×900 against the approved mockup.
- Functional regression suite unchanged:
  - drawings at 0.00 px placement error
  - timeframes
  - price scale
  - opacity
  - Replay
  - live updates
  - persistence
  - no console errors
