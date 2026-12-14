# Market Desk build log

## Stage 0 (14 Dec 2026) — backups and baseline
Live artifact is untouched: version 1796990986-d0e5, not published since 11 Dec.

| File | Where (Claude's workspace) | sha256 (first 16) |
|---|---|---|
| Live journal page | /home/claude/w2/stage0/live-1796990986-d0e5-index.html | e4f8bdb15141049f |
| Live calendar.json | /home/claude/w2/stage0/live-1796990986-d0e5-calendar.json | c3bbc7ed022403da |
| 14 Dec candidate (baseline) | /home/claude/w2/stage0/candidate-2026-12-14d-index.html | d2809124a52f8d05 |
| Candidate just before Stage 1 | /home/claude/w2/stage0/candidate-before-stage1.html | d2809124a52f8d05 |

The baseline is the 14 Dec "d" candidate: same fingerprint as the copy saved on the Mac in ~/SFP Journal/dev/2026-12-14/, and its script passes a syntax check.
Mac copies: pending, see "Mac backup synchronization".

## Stage 1 (14 Dec 2026) — layout shell only (not published)
Candidate: /home/claude/w2/stage0/candidate-stage1.html

Changed (Chart tab only):
- Menu name "Execution" → "Chart".
- One-row toolbar: asset picker (all assets, starred first), starred quick chips, 5m/15m/1H/4H/D, Layers, Replay, Refresh, Focus, Panels.
- Right sidebar "Panels", closed by default, remembered: Session (the session rules exactly as before), Be active this week, Zones (the All zones list).
- Layers menu: ICT Everything (+ the same ICT settings), Zones from your rules, All zones, Drawings, Positions, Remove this asset's fibs.
- Focus Mode (F or ⤢; Esc or F to leave): hides toolbar, sidebar, drawing rail, legend, corner suggestion, range table.
- Keys: ] opens/closes Panels.

Not changed: every calculation (session rules, Be active, ICT Everything, zones, corner suggestion), drawings, replay, live feed, other tabs.
Turning a layer off only stops drawing it; the numbers behind it are still worked out the same way.

Tests: rules in the sidebar identical to exRules() output; 10 Be-active cells; 15 ICT settings; ICT/zones layers on/off/on; drawing-tool test (all 15 tools, keys, undo, lock, magnet, replay, desk) passes; live feed via fake Open API server updates the chart; all tabs open with no errors.

Speed (old baseline → Stage 1): render 26–28 ms → 22 ms; overlay per pan frame 0.23 → 0.11 ms; live tick 0.03 → 0.05 ms (both well under one frame).

## Stage 1 review fixes (14 Dec 2026, after ChatGPT's review)
1. Screenshots: normal chart, Panels, Layers, Focus Mode (files "1 Chart" … "4 Focus").
2. "Remove this asset's fibs" is out of the Layers menu (Layers now only shows or hides things). It now sits in the ⋯ More menu. It asks first ("Remove N fibs on ASSET?" with Remove / Cancel), and ⌘Z brings the fibs back. Tested: Cancel keeps the fibs; Remove deletes them; undo restores them.
3. Space for Compare, Memory and live status: an empty slot group (`.exslots`) sits before ⋯ / Focus / Panels. The toolbar no longer wraps: the starred chips shrink and scroll. At narrow widths, Replay and Panels show only their icons. Tested by putting three dummy buttons in the slot: the toolbar stays one row (40 px) at 1500 px and at 1280 px wide.
4. Focus Mode restores the exact layout it left. Tested with the sidebar open, one section closed, a Manual price range and a scrolled chart. Before and after Focus, these are identical: asset, timeframe, sidebar, sections, the bars in view (logical range 782.93–856), the price range (7373.26–6989.92), the chart size (854×856) and the drawings. Menus that were open close when you enter Focus.
5. Mac sync: see "Mac backup synchronization" below.

## Stage 2 (14 Dec 2026): price scale (not published)
Candidate: /home/claude/w2/stage0/candidate-stage2.html (sha256 first 16: f3ba646e97f9559b). Backup before Stage 2: /home/claude/w2/backup/index.before-stage2.html.

A price-scale menu in the toolbar shows Auto or Manual. A small badge at the bottom right of the chart shows the same; while Manual, clicking it goes back to Auto.
- **Auto:** the library's own autoscale. This is the default.
- **Manual:** set by dragging the price axis, or by any Fit. It is saved for each asset and timeframe and holds through live prices, redraws, Focus Mode, switching asset or timeframe and coming back, and reloading. It ends only with Auto, Reset, the badge, or a double-click on the price axis.
- **Fit visible range:** fits the price to the candles in view, then holds it as Manual.
- **Fit week:** shows the trading week in the middle of the chart and fits its high and low.
- **Fit trading day** (from the 17:00 ET open; 18:00 for futures), **Fit London session** (02:00–05:00 ET) and **Fit New York session** (07:00–10:00 ET) are separate options. They use the trading day in the middle of the chart; if that day has no such window yet, they use the latest earlier one. The London and New York fits show some candles either side for context, and are offered on 5m, 15m and 1H only.
- **Reset (Alt+R):** Auto, plus the default zoom.

Tests (US500 15m, live prices from the fake Open API server):
| Check | Result |
|---|---|
| Fit visible: every candle in view inside the chart | yes (high at y 166, low at y 744 of 828) |
| Fit week (right edge set to Thu 10 Dec): candles fitted | 6 Dec 18:00 → 11 Dec 07:15, 422 bars, all in view and inside |
| Fit session: candles fitted | 9 Dec 18:00 → 10 Dec 16:45, 92 bars, all in view and inside |
| Manual by dragging the axis, then 6 s of live prices | range unchanged (7141.269–7021.338) |
| 1H shows its own scale; back on 15m | range unchanged |
| Other asset and back · Focus on/off · reload | range unchanged |
| Badge → Auto · double-click the axis → Auto · Alt+R | all go to Auto; Alt+R also restores the default zoom |
| Alignment in every mode: horizontal-line drawings vs their price | 0.00 px off |
| Alignment in every mode: ICT and zone overlay | already up to date (a forced redraw gives identical shapes) |
| Drawing-tool test, all tabs, live feed | pass, no errors |
| Speed: render / overlay per pan frame / live tick | 22.4 ms / 0.20 ms / 0.03 ms |

## Mac backup synchronization (to do when the Mac is online)
The Mac has been offline since about 16:48 IST on 14 Dec, so nothing below is on it yet. When it reconnects:
1. Create ~/SFP Journal/dev/2026-12-14/market-desk/.
2. Copy into it:
   - live-1796990986-d0e5-index.html
   - live-1796990986-d0e5-calendar.json
   - candidate-2026-12-14d-index.html
   - candidate-stage1.html
   - candidate-stage2.html
   - CHART_ENGINE_AUDIT.md
   - MARKET_DESK_SPEC.md
   - MARKET_DESK_LOG.md
3. Check each file's sha256 on the Mac against this log.
4. Rebuild ~/SFP Journal/Local App/preview.html from the latest approved candidate, writing it against its current modified time. The local index.html and the live artifact are not touched.
5. Add a line to HANDOVER_SFP_Journal.md, after backing it up as .before-2026-12-14e.md.
6. Record the date and time of the sync here.

### Fit session split (14 Dec 2026, after the second review)
| Fit | US500 | EURUSD |
|---|---|---|
| Trading day | 9 Dec 18:00 → 10 Dec 16:45, 92 bars | 9 Dec 17:00 → 10 Dec 16:45, 96 bars |
| London | 10 Dec 02:00 → 04:45, 12 bars | 10 Dec 02:00 → 04:45, 12 bars |
| New York | 10 Dec 07:00 → 09:45, 12 bars | 10 Dec 07:00 → 09:45, 12 bars |

All candles in view and inside the chart. On 4H the menu offers Auto, Fit visible, Fit week, Fit trading day and Reset. Stage 2 stability tests re-run: unchanged.

## Opacity audit (14 Dec 2026)
See OPACITY_AUDIT.md. Nothing implemented.

## Stage 3A (14 Dec 2026): drawing opacity (not published, stopped for review)
- Candidate: /home/claude/w2/stage0/candidate-stage3a.html (sha256 first 16: 846e67c410e6b21f).
- Backup before 3A: stage0/candidate-before-stage3a.html (same as the Stage 2 candidate).

### What was built
- **Per drawing:** optional `lo` (line, 10–100 %) and `fo` (fill, 0–100 %), set from "◐" in the selected drawing's floating bar. Fill appears only for rectangle, channel, Fibonacci, price range, date range and text (text: a background box). A drawing without these fields produces exactly the same SVG as before.
- **Rendering:**
  - One wrapping group carries the line opacity; labels and price/time tags use the larger of the line opacity and 60 %.
  - Each fill keeps its own `fill-opacity`.
  - Selection handles stay at 100 %, and the invisible hit and drag areas are not touched.
- **Fibonacci:** level colours stay fixed. The line setting fades the levels, the fill setting the bands, and the swatch still colours only the diagonal.
- **Text tool:** the text has a 30 % floor rather than 10 %, because at 10 % it can't be read (seen in testing). The box can go to 0 %.
- **Tool defaults:** "Use as default for new …" saves the tool's look in `settings/chart` (`drw.<tool> = {lo, fo}`), and "Standard look for new …" clears it.
  - New drawings get the default written onto them when they are made. A default therefore never changes drawings that already exist; this departs from the audit's precedence chain on purpose, so old drawings can't change.
  - "Back to the default" sets one drawing back to the current tool default.
- **Undo:** one ⌘Z per slider gesture. The app has **no redo**, so there was nothing to verify; redo is not part of this stage.
- **Database rules:** the installed app's rules give the owner read/write on every path, so `settings/chart` is allowed. Checked read-only.

### Tests
| Test | Result |
|---|---|
| 13 tools × line 10/50/100 % × fill 0/50/100 % (75 renders) | 75/75: strokes = line, fills = fill, labels ≥ 60 %, geometry and hit areas identical to the default render |
| Existing drawings (old data, no new fields) | SVG of all US500 drawings byte-identical between Stage 2 and 3A |
| ICT and zone overlays | byte-identical between Stage 2 and 3A |
| Slider → saved, reload → same values (line 40 %, fill 30 %) | pass; written to the local store |
| Drag a rectangle with fill 0 % | moves (the hit area is still there) |
| Undo: drag → fill → line → original | pass, one step each |
| "Use as default" → new rectangle gets 40 % / 30 %; "Standard look" + "Back to the default" → fields removed | pass |
| Focus Mode | opacity unchanged (group still .4 / .6) |
| Chart desk, same drawing | drawn with the same opacity (.4 / .6 group, .3 fill) |
| 11 Dec app opening data with the new fields | Chart desk, Execution, Week, Insights, Review, Plan open with no errors; the drawing loads with its fields and is drawn in its old fixed look |
| Drawing-tool test (all 15 tools, keys, undo, lock, magnet, replay, desk) · all tabs · Stage 2 scale tests | pass, no errors |
| Speed: drawing SVG build for 15 drawings | 0.04 ms today, 0.058 ms all at 50 % (copy control 0.053) |
| Speed: chart | render 23.8 ms, overlay per pan frame 0.10 ms, live tick 0.04 ms (Stage 2: 22.4 / 0.20 / 0.03) |

### Not verifiable before publishing
**Installed runtime with the same data:** the two runtimes keep separate data (the artifact database vs the local store), and the Chart tab needs the installed app's file access, so it can't run here. Both use the same `db.doc/collection` calls; the local runtime was fully tested. To be checked in the installed app straight after a publish is approved.

### Test data
The fake home's drawings were cleaned back (test rectangle removed, `lo`/`fo` removed, `settings/chart` removed).

## Stage 3A checks before 3B (14 Dec 2026)
1. **Text floor:** the 30 % floor is applied only when drawing a text drawing's text. A text doc stored with `lo: 0.1, fo: 0.4` stays exactly that in the store after loading, drawing and opening its controls (0 undo entries, nothing written). It is drawn at 30 % text, with the box independent at 40 %; the slider shows 30. No other tool or element is affected.
2. **A default affects only new drawings:**
   - A (explicit 50/50) is unchanged after the rectangle default changed to 20/90.
   - C (no fields) still has no fields and draws byte-identically (fill .18).
   - D, drawn afterwards, gets 20/90.
3. **Clearing a default removes nothing from drawings:** after "Standard look", `settings/chart` is `{"drw":{}}`, and A (50/50), B (20/90) and D (20/90) keep their values, also after a reload.
4. **Screenshots:** "V Rectangle and Fibonacci opacity" (rectangle line 100/50/10; fill 0/50/100; Fibonacci today vs line 30 % + fill 3 %) and "V Text minimum + controls".
5. **settings/chart is its own document** with its own subscription, separate from the drawings collection. Tested:
   - Missing: the app loads, drawings load, new rectangles get today's look.
   - `{"drw":null}`: same as missing.
   - Malformed (`lo:"abc"`, `fo:7`, `fib:"junk"`, `ict:"x"`): junk is ignored and `fo` is clamped to 100 %; no errors.
   - If loading settings fails, defaults are used.
   - Hardened: "Use as default" and "Standard look" now cope with a malformed document.

## Stage 3B (14 Dec 2026): ICT, Zones and Positions strength (not published, stopped for review)
- Candidate: /home/claude/w2/stage0/candidate-stage3b.html (sha256 first 16: 304eec7d1fe1f821).
- Backup before 3B: stage0/candidate-before-stage3b.html.

### What was built
- **Layers menu:** a slider under ICT Everything (10–100 %), Zones from your rules (10–100 %) and Positions (fill 0–100 %, default 20 % as today). A slider shows only while its layer is on; turning the layer off and on keeps the value.
- **Storage:** `settings/chart` keys `ict`, `zones` and `posFill`, saved when you let go of the slider.
- **ICT:** the whole ICT output is wrapped in one `<g opacity>`. Nothing inside it changes.
- **Zones:** the zone layer and the best-zone highlight are wrapped together.
- **Positions:** the two fixed 20 % fills on long / short positions use `posFill`. It is global, so it applies to the Chart tab and Chart desk. Lines and R / pips tags are unchanged.
- **At 100 % (and positions at 20 %)** nothing is wrapped, so the output is byte-identical to Stage 3A.
- **Not changed:**
  - The ICT range table, which is a text panel rather than chart graphics.
  - Every calculation, the layer switches and Focus Mode.

### Technical review: grouped opacity vs the original
- **Geometry:** with the wrappers removed, the overlay SVG is identical to the 100 % SVG at ICT 60/30/10 % and Zones 50/10 %, and at both at 30 %.
- **Unchanged at every setting:**
  - the corner suggestion
  - the zone list
  - the range table
  - the session rules (exRules output)
- **Pixels:** the ICT/zone layer was rendered on its own, at 100 % and grouped at 50 % and 20 %:
  - 398,967 painted pixels.
  - Alpha ratio 0.484 ± 0.016 at 50 % and 0.178 ± 0.018 at 20 %; the small shortfall is 8-bit rounding of faint pixels.
  - 0 new pixels outside the original.
  - Colour shift where painted: 4.5/255 at 50 %, 13.9/255 at 20 % (rounding at low alpha).
- **Meaning:** the layer fades as one picture. Overlapping translucent shapes keep their relative strength, and overlaps don't turn darker or lighter than their surroundings. Fading each element separately would have made overlaps look different.

### Tests
| Test | Result |
|---|---|
| Six ICT/Zones settings: shapes, corner, zone list, range table, rules | all identical to 100 % |
| ICT off → group gone and slider hidden; on → value kept (50 %) | pass |
| Positions fill 50 % and 0 % | all position fills .5 / 0 |
| Focus Mode | ICT .5, Zones .4, positions .35 kept |
| Saved to the local store | `{'ict': 0.5, 'zones': 0.4, 'posFill': 0.35}`; after reload, the same |
| Chart desk | positions at .35 |
| At defaults: drawings, overlay, Chart desk vs 3A | byte-identical |
| Drawing-tool test · all tabs · Stage 2 scale tests | pass, no errors |
| Speed, alternating runs on the same data | overlay per pan frame: 3A 0.61 / 0.64 ms, 3B 0.17 / 0.24 ms; render 20–38 ms for both (this machine is noisy); live tick 0.04–0.09 ms |

**Not verifiable before publishing:** the installed runtime (same reason as 3A).

## Timeframes (14 Dec 2026, Tarun's request: all standard timeframes; not published)
- Candidate: stage0/candidate-timeframes.html (sha256 first 16: 47578618f65d5a5e). Built on Stage 3B. Backup: stage0/candidate-before-timeframes.html.
- Live feed program: stage0/live_feed-1m.py (sha256 first 16: 067d74590a67a8ca). Backup: backup/live_feed.before-1m.py. Not on the Mac yet.

### Chart tab timeframe buttons
1m · 5m · 15m · 1H · 4H · D · W · M. The toolbar is still one row at 1280 px.

| TF | Source | Test (EURUSD) |
|---|---|---|
| 1m | `<CODE>_1m_ET.csv` if one exists (none today), plus the live feed's 1-minute candles: the last 24 h in live_bars.json and the running candle in live.json | 1441 candles, 60 s apart, moving live every second |
| 5m, 15m, 1H, 4H, D | as before | unchanged |
| W | built from the daily candles, labelled with the week's Monday | 166 weeks since Oct 2023; a sample week's open/high/low/close match its 5 days exactly |
| M | built from the daily candles | 39 months; the next 6 month starts on the axis |

- **No 1-minute prices yet:** the 1m chart is empty and says "No 1-minute prices yet: they come from the cTrader live feed on your Mac". The legend shows "· 1", and no stale levels are left on screen.
- **Everything else is unchanged:** ICT Everything and zones (30 min and below, as before; so they show on 1m), the session rules, drawings, Replay, the price-scale menu (London/New York fits on 1m–1H), and the default zoom per timeframe. Chart desk keeps its own timeframes.

### Live feed program (cTrader Open API)
- It now also requests 1-minute candles (M1) and builds them from ticks.
- It writes `bar1` in live.json and `m1` (last 24 h) in live_bars.json.
- Requests per refresh: 13 symbols × 3 timeframes = 39 every minute, within the 5 per second history limit.
- **Tested against the fake server:** 1440 one-minute candles plus the running candle.

**The JournalExporter cBot is unchanged:** it doesn't write 1m. So 1m fills in once the Open API feed is set up on the Mac.

## Integrated candidates and full regression (14 Dec 2026, 19:20–19:50 IST)

### Candidates (all in /home/claude/w2/stage0/; the live artifact is unchanged)
| Candidate | Contains | sha256 |
|---|---|---|
| live 11 Dec (published) | – | e4f8bdb15141049f9b02c8aeea994a645b23650b510f883775e26cf816d6e955 |
| candidate-stage2.html | Stages 1–2 (+ Fit day / London / New York) | f3ba646e97f9559bb8bc8e38a3dec3f4dcc77be94cc53e9082fc8d21f2c7e81d |
| candidate-stage3a.html | + 3A, with the pre-3B hardening | 75c45f6e461d1912570a507657363a9fdb170824403e86e60b366e7bd9f7ac02 |
| **candidate-stage3b.html** | **Stages 1, 2, 3A and 3B integrated; timeframes 5m, 15m, 1H, 4H, D as approved** | **304eec7d1fe1f8210dbd1e7f939056c269e73c98bbeb5b3eecf794180611d870** |
| candidate-timeframes.html | the same, plus 1m, W and M (Tarun's request at 19:13, not yet reviewed) | 47578618f65d5a5e19c2a396708208eefd99b172a55a6ac15e6b45ea2b4ff933 |

The two last candidates differ only in the timeframe change; nothing else was touched.

### Regression: the same suite on both, from clean test data with no settings/chart
| Suite | candidate-stage3b | candidate-timeframes |
|---|---|---|
| Drawing-tool test (15 tools, keys, select, drag, undo, colour, lock, Delete, fib options, magnet, hide, 1H, Replay, clear all + undo, Chart desk) | pass | pass |
| 3A opacity matrix, 75 renders | 0 failures | 0 failures |
| 3A slider → save → undo ×3 → default → reload → Chart desk | pass | pass |
| 3A: default affects only new drawings; clearing it keeps explicit values; text floor doesn't change the stored value | pass | pass |
| 3B: six ICT/Zones settings (shapes, corner, zone list, range table, rules identical); visibility independent; positions fill; Focus Mode; reload; Chart desk | pass | pass* |
| Stage 2: Auto / Fit visible / week / day; Manual by axis drag through 6 s of live prices, a TF change, an asset change, Focus and a reload; badge / double-click / Alt+R | pass (horizontal lines 0 px off) | pass |
| Fit week / day; Focus restores the exact layout; fib removal confirm; toolbar one row at 1500 and 1280 px | pass | pass |
| Fit trading day / London / New York (US500, EURUSD) | pass | pass |
| All tabs, no errors | pass | pass |
| Speed (render / overlay per pan frame / live tick) | 30.9 / 0.44 / 0.03 ms | 22.6 / 0.42 / 0.03 ms |

\* In the first timeframes run, two of the six rows compared different shapes: a new live 15-minute candle arrived mid-test and moved the zones. Re-run twice with the test feed paused: all six rows identical. The stage3b run had no candle change and passed.

### Defaults
With no settings/chart: ICT 100 %, Zones 100 %, Positions fill 20 %. The output is byte-identical to Stage 3A at these values.

Opacity is independent of the layer switches (turning a layer off and on keeps its value) and of Focus Mode (the same values in Focus).

### Not published, not synced
Not published, and nothing synced to the Mac. Stopped for review.

## Monthly coordinate-mapping investigation (14 Dec 2026, 20:00–21:00 IST; ChatGPT's request)
- **New candidate:** stage0/candidate-timeframes-monthfix.html, sha256 `1b791df9d9fdaf00b652b85e471f5bc34938dcab1f1bba6bd973ca2866547ce2`. Made from candidate-timeframes (`47578618…`); backup before the fix: backup/index.before-monthly-fix.html.
- **Stage 3B baseline untouched:** candidate-stage3b.html `304eec7d1fe1f8210dbd1e7f939056c269e73c98bbeb5b3eecf794180611d870`.

### What was wrong (two separate faults)
1. **Fractional positions went to the left edge (all timeframes).**
   - Lightweight Charts 4.1.3's `timeScale().logicalToCoordinate()` only places whole indexes. `logicalToCoordinate(27.25)` returns **0**, the left edge of the chart.
   - So any time between two candle opens was drawn at x = 0. That happens with any day inside a month bar, a 15-minute drawing seen on 1H/4H/D/W/M, and the replay-pick line.
   - Measured on US500 1H with the existing test drawings: **107 drawing elements started at x = 0** in Stage 3B, against 4 after the fix. Those 4 genuinely start off-screen to the left.
   - This fault is already present in Stage 3B and the earlier candidates. Only Chart desk's own candle code interpolated; its drawings used the same faulty path.
2. **Monthly bars used a fixed 30-day step.**
   - In the drawing engine (`drwL` / `drwTL`) and `exX`, any in-month fraction was (t − month start) / 30 days, capped at 1.
   - So February ran short (28th 23:59 → 0.933 of the bar instead of 1.0) and 31-day months reached 1.0 a day early.
   - The drawing engine's time→logical→time round trip was off by up to **0.067 bars**.

### The fix (render and mapping only)
- **`lgX(ts, l)`:** interpolates linearly between the two neighbouring whole indexes. It is used by `exX` and by the drawing engine's `G.X`. Whole indexes give exactly the same value as before.
- **Monthly (step ≥ 2,000,000 s):**
  - `monL` / `monT` map using each month's real calendar length (28/29/30/31 days), including before the first bar and in the future area.
  - Other timeframes keep their existing logic.
- **Not changed:**
  - the monthly OHLC aggregation (`chRes`), and every candle (identical below)
  - snapping when you place or drag a point, which still lands on a candle open, as before

### Results
**`exX` and the drawing engine against real calendar timestamps** (EURUSD and US500, 39 monthly bars, about 22.6 px a bar):

| Timestamp | Expected logical | Before: drawing-engine error (bars) / x error (px) | After |
|---|---|---|---|
| Feb 2024 (leap) 29th 12:00 | 4.9828 | −0.033 / −213 px | 0 / 0 |
| Feb 2025 14th 12:00 | 16.4821 | −0.032 / −473 px | 0 / 0 |
| Feb 2025 28th 12:00 | 16.9821 | −0.066 / −484 px | 0 / 0 |
| Feb 2025 28th 23:59 | 17.0000 | −0.067 / −484 px | 0 / 0 |
| Mar 2025 1st 00:00 | 17 | 0 / 0 | 0 / 0 |
| Jan 2026 16th | 27.4839 | +0.016 / −721 px | 0 / 0 |
| Jan 2026 31st 12:00 | 27.9839 | +0.016 / +0.4 px | 0 / 0 |
| Dec 2025 31st 23:00 → Jan 2026 1st 00:00 (year boundary) | 26.9987 → 27 | +0.001 / 0 | 0 / 0 |
| Dec 2026 31st 12:00 (last bar) | 38.9839 | +0.016 / +0.4 px | 0 / 0 |
| Feb 2027 27th (future area) | 40.9286 | −0.062 / −1024 px | 0 / 0 |
| Aug 2023 15th (before the first bar) | −1.5484 | −0.018 / −66 px | 0 / 0 |

- **Round trip `drwTL` → `drwL`, every 0.05 bars from −3 to +5 past the last bar:** before, worst 0.0667 bars; after, **0**.
- US500 gives the same figures within 0.3 px.

**Saved drawings on the monthly chart.**
- Drawings: trend Feb 14 2025 → Jan 16 2026; rectangle Feb 29 2024 → Mar 1 2025; trend Dec 31 2025 23:00 → Feb 27 2027 (future); vertical line Jan 31 12:00.
- Error measured on the rendered SVG endpoints against the calendar-exact x:

| State | Before (timeframes candidate) | After, EURUSD | After, US500 |
|---|---|---|---|
| Initial | up to 1002 px | 0 px | 0 px |
| Zoomed in (bars 12–32) | n/a | 0 | 0 |
| Panned | n/a | 0 | 0 |
| Mouse-wheel zoom + drag pan | n/a | 0 | 0 |
| After reload | up to 1002 px | 0 | 0 |
| Replay from Jun 2025 (21 bars; later points fall in the future area) | up to 1002 px | 0 | 0 |
| Endpoint dragged +61 px with the mouse → stored 2026-04-01; after reload | n/a | 0 | 0 |

**Candles unchanged by the fix:** M, W, D and 15m on EURUSD and US500 are identical, element by element (39 / 166 / 818 or 816 / 1056 or 1001 candles).

**15m output vs the Stage 3B baseline:** drawings, overlay and Chart desk are byte-identical on both EURUSD and US500, because every 15m drawing time sits on a candle open.

### Regression: full suite on the new candidate, US500 and EURUSD
| Suite | US500 | EURUSD |
|---|---|---|
| Drawing tools (15 tools, keys, undo, lock, magnet, fib, hide, 1H, Replay, clear all, Chart desk) | pass | pass |
| 3A opacity matrix, 75 renders | 0 failures | 0 failures |
| 3A slider / undo / defaults / Chart desk; 3A checks (default scope, text floor) | pass | (US500 only) |
| 3B six ICT/Zones settings: shapes, corner, zone list, range table, rules identical; positions; Focus; reload; Chart desk | pass | pass |
| Stage 2 price scale (16 steps; horizontal lines 0 px off) | pass | pass |
| Fit week / day / London / New York; Focus restores the exact layout; fib removal confirm; toolbar | pass | pass (fits) |
| Timeframes 1m…M (with the fake live feed: 1441 1-minute candles; a sample W candle matches its 5 days) | – | pass |
| Monthly mapping table | 0 error | 0 error |
| All tabs, no errors | pass | – |
| Speed | render 27.2 ms, overlay per pan frame 0.14 ms, live tick 0.07 ms | – |

### 1m limitation (unchanged)
- 1-minute candles have **no history file**. They come only from the cTrader **Open API** live feed program (`live-feed/live_feed.py`): about the **last 24 hours** (1440 candles) plus the running candle.
- Until that program is set up and running on the Mac, the 1m chart is empty and says so. The JournalExporter cBot doesn't write 1m.

### Open point for review
Fault 1 also affects the approved Stage 3B baseline: 15m drawings and long/short positions viewed on 1H/4H/D start at the left edge. On instruction, Stage 3B was left untouched. The same two-line `lgX` fix can be applied to it as a separate, reviewed change.

## Reliability pass (14 Dec 2026, 20:35–22:30 IST; ChatGPT's priorities)

### 1. One authoritative candidate
| Role | File in the repo | SHA-256 |
|---|---|---|
| **Primary development candidate** (all work continues here) | `app/journal.html` | `890332de8a6134ac542cc7e7262b4df15d8f00e557683cfb0a3cbc0c1a366e4e` |
| Frozen approved baseline (Stages 1–3B, 5m–D), for comparison only, never edited | `baselines/journal-stage3b-approved.html` | `304eec7d1fe1f8210dbd1e7f939056c269e73c98bbeb5b3eecf794180611d870` |
| Published live app (11 Dec), untouched | not in the repo | `e4f8bdb15141049f9b02c8aeea994a645b23650b510f883775e26cf816d6e955` |

The primary = Stage 3B + timeframes 1m–M + the monthly/fractional mapping fix + the fixes below. The old `app/journal-candidate-*.html` files were removed from `app/`; they remain in git history.

### 2. Drawing placement: one more fault found and fixed
**D, W and M were placing evening times on the previous candle.**
- D/W/M candles are labelled with the trading day at 00:00 ET, but the trading day runs from 17:00 ET the evening before. So a 15m drawing or trade at, say, Mon 20:15 ET sat on Monday's daily candle instead of Tuesday's.
- Measured on the merged candidate: up to **17 px off on D and 37 px off on W** (US500).
- **Fix:** D/W/M map time in "session time" (+7 h). 17:00 ET opens the next candle, midnight sits 7/24 into it, and W spreads over its 5 trading days (Sun 17:00 → Fri 17:00).
- The same functions handle the future area, before the first candle, and the reverse (screen → time) when you place or drag a point. Intraday timeframes are untouched.
- **Behaviour change to note:** a point placed on D/W/M now snaps to the candle's real open (17:00 ET the evening before) instead of 00:00. A drawing made on D in an older version sits at 00:00, so on D it now shows about a third of a candle to the right; on intraday charts it shows exactly as before. Drawings made with the 14 Dec drawing engine are not published yet, but the 11 Dec Chart desk may hold such drawings in Tarun's real data.

**Independent end-to-end check (`tests/harness/e2e.py`).**
- Every rendered endpoint of every drawing and every long/short position on screen is compared with a Python oracle written separately from the app code. The oracle uses session time for D/W/M and calendar months for M.
- Data: all drawings in the test data (15m-made, all tools, plus four extra on awkward times: Mon 20:15, Fri 16:45, Sun 18:00 → Mon 02:00, Mon 00:00) and all positions.
- Run on EURUSD and US500 × 1m, 5m, 15m, 1H, 4H, D, W, M, after: first load, mouse-wheel zoom + drag pan, window resize (1500×950 → 1180×760), Panels opened, Focus Mode, Replay from a candle, and a reload.

| Candidate | Worst endpoint error |
|---|---|
| Stage 3B baseline | **987 px** on 1H, 983 on 4H, 870 on D (15m points pushed to the left edge) |
| Merged mapping fix | 0 px on 1H/4H; **17 px on D, 37 px on W, 1 px on M** |
| **Primary** | **0.00 px on every symbol, timeframe and state** (about 20–32 endpoints checked per view) |

- **Monthly drawings test:** 0 px initially, zoomed, panned, wheel-zoomed and dragged, reloaded, in replay from Jun 2025, and after an endpoint drag + reload. The dragged point now stores the trading month's open (31 Mar 17:00 ET for April).
- **15m output vs the Stage 3B baseline on the same data:** drawings, overlay and Chart desk are byte-identical on EURUSD and US500.

### 3. Trading experience (browser runtime, test data, fake live feed)
| Check | EURUSD | US500 |
|---|---|---|
| Timeframe switch, click → candles drawn | 41–113 ms | 49–107 ms |
| Live last candle moving (1m, 5m, 15m, 1H, 4H, D, W, M, each 6 s) | 5–6 updates every time | 5–6 updates every time |
| Manual price scale held through 4 s of live prices, every timeframe | held | held |
| Replay started on every timeframe | yes | yes |
| Speed: render / overlay per pan frame / live tick | – | 26.9 ms / 0.27 ms / 0.07 ms |

### 4. Errors and empty states: found and fixed
1. **A missing price file left the previous asset on screen.** Switching to an asset with no CSV left the previous asset's legend and corner suggestion showing. Now the legend shows the new asset, the corner clears, and a message appears in the middle of the chart.
2. **A malformed CSV row silently dropped 93 candles.**
   - Two junk rows at the end of the GBPUSD 15m file meant 93 live candles were not merged. A row with a later time but no numbers blocked every live candle before it.
   - Now rows without valid open/high/low/close are skipped: 1055 candles, the same as a clean file. Valid files give identical candles.
3. **Status messages were invisible.** "Loading", "No cTrader prices…" and "No 1-minute prices yet" only appeared as a toolbar note, which the full toolbar squeezes to zero width at 1500 px.
   - They now appear as a message in the middle of the chart: what's missing and what to do. Loading shows "Loading prices…".
   - Screenshots: "EMPTY no prices", "EMPTY 1m".
- **Also checked, with no errors:**
  - Feed stopped → "Feed offline · last HH:MM:SS ET" after 15 s.
  - Corrupt live.json → no errors; the chart keeps working.
  - File restored + ↻ → recovers.

### 5. Regression: full suite on the primary (US500 + EURUSD)
All pass:
- drawing tools
- 3A matrix (75/75 on each symbol)
- 3A slider / undo / defaults / Chart desk
- 3A default-scope and text-floor checks
- 3B six ICT/Zones settings (shapes, corner, zone list, range table, session rules identical); positions; Focus; reload
- Stage 2 price scale (16 steps; horizontal lines 0 px off)
- Fits, including London / New York
- Focus exact restore
- fib removal confirm
- toolbar one row
- timeframes 1m–M (1441 1-minute candles from the fake feed; a W candle equals its 5 days)
- monthly mapping table (0 error)
- all tabs, no page errors

The only non-pass line in the logs is an old final check in `tf.py`: it compares a monthly candle against a 7-day window, so it is a test bug, not an app one. The real weekly check (in the same script) passes.

### 6. Not done: needs the Mac, and Tarun
- **Installed Mac app:** not verified at all since 11 Dec (artifact database, `desk.fs` file access, settings/chart writes). Steps in `docs/MAC_RUNTIME_CHECKLIST.md`. The safe route is a separate private test artifact, which needs Tarun's approval to publish.
- **cTrader Open API:** the program (`live-feed/live_feed.py`, now M1 + M5 + M15) has **never talked to the real cTrader**. 1m is **not operational** until real Mac data is received, persisted and displayed (checklist C).
- **Local Mac app:** `preview.html` not rebuilt; the Mac has been offline since about 16:48 IST.

### 7. Honest assessment
**Genuinely complete.** These are done, but only proven in the browser runtime with test data:
- layout shell, Layers, Panels, Focus
- price scale (Auto / Manual / fits / Reset)
- drawing and layer opacity
- timeframes 5m–M from files
- time→screen placement on all timeframes
- input validation, plus empty and error states for missing files, bad rows and feed loss

**Technically risky:**
1. **Runtime gap.** Nothing since 11 Dec has run in the installed app: database rules, `desk.fs` permissions, the persistence of the new `settings/chart` document, performance with real data volumes.
2. **Live data.** The Open API path is untested against real cTrader: auth and token refresh, the symbol names (SpotCrude, NAS100, USDX are assumptions), digits, M1 history limits, rate limits, reconnects, Mac sleep. Its candles have not been compared with cTrader's own.
3. **D/W/M placement change** for drawings that older versions placed on D (about a third of a candle shift on D only). Unknown how many exist in Tarun's real data.
4. **Time handling.**
   - ET is stored as wall-clock in UTC seconds. DST changeover weeks (Mar/Nov) and holiday sessions are not tested.
   - The futures (CME) daily open is treated as 17:00 like FX, matching the existing daily candles. The 17:00–18:00 gap has no candles.
5. **Codebase.**
   - One ~315 KB HTML file with string-built UI and global state. A change in one area can break another; only the scripted tests catch it.
   - The tests live in this repo but are tied to Claude's workspace paths. Nothing runs them automatically.
6. **Chart library quirk.** Lightweight Charts 4.1.3 quirks (fractional coordinates return 0; whole-number logicals from `coordinateToLogical`) are worked around, not removed. Any new code calling them directly can bring the bug back.

**Missing before Market Desk is a dependable daily terminal:**
- **Verification:** the Mac runtime verification (A/B) and a real Open API session compared against cTrader (C).
- **Visible health:**
  - the feed source and age (cBot vs Open API, last update) in the toolbar, not only in the legend
  - a warning when data has gaps or is stale (for example, the cBot export not updated)
- **Reliability:**
  - a DST/holiday test set
  - backup and restore for drawings and chart settings
  - a one-command test run anyone can repeat, ideally automatic
- **UX issues seen, not fixed:**
  - the toolbar is crowded at ≤1400 px: the starred chips shrink to a scroll strip
  - the drawing rail covers the first ~40 px of candles
  - the selected-drawing bar can cover top-right price labels
  - the legend line gets long ("Feed offline…" + "ICT hidden above 30 min")
  - there is no keyboard-shortcut help

## UX refinement pass (14 Dec 2026, 21:30–22:15 IST)
**New primary:** `app/journal.html`, SHA-256 `e371b8dbf8d6c6bcdac853db3d32e54665112f826c1bc5f04d79da3620b7cb04`.

**Previous primary kept:** `baselines/journal-primary-before-ux-890332de.html`. The frozen Stage 3B baseline (`304eec7d…`) is unchanged.

**Layout and presentation only.** No candle, coordinate, session-rule, ICT/Zones or journal logic changed.

1. **Collapsible left navigation** on every tab:
   - « / » button next to the logo.
   - Icon-only state is 64 px, with the name on hover. The calendar and footer are hidden.
   - Remembered after a reload.
2. **Toolbar in four groups:**
   - Market (asset + starred chips) | Timeframe | Chart (Scale, Layers, Replay, Refresh) | Workspace (feed status, reserved Compare/Memory slots, ⋯, Focus, Panels).
   - One row down to about 1000 px of chart area. Below that it wraps to two rows: Market + Workspace, then Timeframe + Chart.
3. **The drawing rail sits in its own 46 px margin** to the left of the chart, so it never covers candles. It returns to zero in Focus Mode.
4. **The selected-drawing bar** stays left of the price scale. If it would cover the legend, the corner suggestion or the ICT range table, it moves below them.
5. **Legend:** one line (symbol · timeframe, OHLC, change) plus a muted note ("ICT Everything shows on 30 min and below"). Feed health moved to a pill in the toolbar: ● Live / Offline · last time / Replay.
6. **Calendar + month stats** are folded under "Calendar · month stats" on the Chart tab only, remembered. Other tabs are unchanged.

### Measured (US500 15m; "before" = previous primary)
| Width | Chart width before → after | First candle under rail | Toolbar | Drawing bar over legend |
|---|---|---|---|---|
| 1920 | 1594 → 1548 px | yes → **no** | 1 row → 1 row | no → no |
| 1400 | 1074 → 1028 px | yes → **no** | 1 row → 1 row | **yes → no** |
| 1180 | 891 → 845 px (1021 with nav collapsed) | yes → **no** | 1 row → 2 rows (1 with nav collapsed) | **yes → no** |
| 960 (half screen) | 680 → 634 px (810 with nav collapsed) | yes → **no** | **overflowing, controls cut off** → 2 rows | **yes → no** |

The 46 px "loss" in chart width is the rail's own margin: those candles were hidden under the rail before. With the navigation collapsed, the chart gains 204 px.

### Regression (full suite, US500 + EURUSD)
All pass:
- drawing tools
- 3A opacity matrix (75/75 on each symbol)
- 3A slider / undo / defaults / Chart desk; 3A checks
- 3B ICT/Zones settings (shapes, corner, zone list, range table, session rules identical); positions; Focus
- Stage 2 price scale (16 steps)
- fits, including London / New York; Focus exact restore; fib removal confirm
- timeframes 1m–M
- monthly mapping (0 error) and monthly drawings through zoom, pan, reload and replay (0 px)
- **end-to-end placement: 0 px** on every symbol × timeframe × state (load, zoom/pan, resize, Panels, Focus, replay, reload)
- error and empty states (the feed status now shows "Offline" in the toolbar)
- all tabs, no page errors

Navigation collapsed on all 9 tabs, remembered after a reload; the calendar is folded only on the Chart tab.

Speed: render 35 ms, overlay per pan frame 0.22 ms, live tick 0.04 ms.
