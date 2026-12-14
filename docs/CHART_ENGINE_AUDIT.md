# CHART_ENGINE_AUDIT.md — Market Desk (Execution tab)

**Project:** SFP Journal, the Execution tab → becomes "Market Desk", a live charting workspace for navigating assets, weekly analysis and everything in between.
**Audit date:** 14 Dec 2026 (ET). **Author:** Claude (lead implementation engineer). **Reviewer:** ChatGPT (architecture and code review) and Tarun (owner).
**Status:** audit only. Nothing has been changed for Market Desk. No architectural change until Tarun approves.

> Naming: the brief says "Chart tab". In this app the live chart workspace is the **Execution** tab (Trade section). There is also a separate **Charts** tab (Plan section) that shows the chart pack as live charts; it is parked and out of scope. The **Chart desk** (journaling of positions) is also out of scope except where it shares code (drawing engine, data loader).

---

## 1. What the "repository" is

There is no git repository. The app is a **single-file web app** plus a set of scripts on Tarun's Mac.

| Piece | Where | What it is |
|---|---|---|
| Journal app (live) | Claude artifact `1860610f-838f-4c0e-a4b6-bf7bb5c18ffb`, version `1796990986-d0e5` (11 Dec) | `index.html` (~245 KB) + `calendar.json`. Installed as a Mac app. |
| **Journal app (candidate, not published)** | `~/SFP Journal/dev/2026-12-14/journal-candidate-2026-12-14d.html` (~305 KB, 2,037 lines) | Live version + 14 Dec work: Open API live feed support, shared drawing engine, lag fixes, new Week tab, Journal tab, Charts tab, menu reorder. **This audit is of the candidate**, since Market Desk should build on it. |
| Local (no-subscription) copy | `~/SFP Journal/Local App/` (`index.html`, `server.py`, `lwc.js`, `calendar.json`, `source/build_local.py`, `source/shim.js`) | Same page rebuilt with a shim: `server.py` (Python, localhost:8765) stands in for the database and file access. Preview of the candidate: `preview.html`. |
| Data pipeline | `~/TradingCharts/` | `daily_update.py` (launchd, every 10 min), `build_all.py`, calendar/earnings scripts, `data_live/` CSVs. |
| cTrader cBot | `~/TradingCharts/JournalExporter.cs` | Exports history after each NY close; optional 1-s live file. |
| Open API live feed (built 14 Dec, **not yet running**) | `~/TradingCharts/openapi/live_feed.py`, `Set up cTrader Live Feed.command` | Standard-library Python; LaunchAgent `com.sfpjournal.livefeed`. Waiting for Tarun's credentials. |
| Notes | `~/TradingCharts/notes/` | `HANDOVER_SFP_Journal.md`, `session_rules.md`, `ict_everything_coldbrewrosh.pine`. |

## 2. Architecture

### Frontend
- One HTML file, plain JavaScript (no framework, no build step), one `<script>` block. UI is string-built HTML: `render()` (line ~1160) rebuilds `<main>` from `S.view` (`plan`, `charts`, `cal`, `study`, `exec`, `desk`, `week` (= Journal), `review`, `insights`).
- Long-lived widgets survive re-renders by keeping their own DOM node and re-attaching it: the Execution chart (`EX.box` → `#exSlot`), the Chart desk (`dkEl`), the Charts tab (`CH.box`).
- Global state objects: `S` (app), `EX` (Execution chart), `DK` (data cache + Chart desk), `LV` (live feed), `DRW` (drawing engine), `EC` (economic calendar), `CH` (Charts tab).

### "Backend"
There is no server of our own. The page talks to three host services:

| Service | Installed Mac app (artifact) | Local app |
|---|---|---|
| Database (`db.collection(...)`: `weeks`, `trades`, `settings/app`, `positions`, `drawings`, `calweeks`) | Claude artifact database | `server.py` → `~/SFP Journal/local-journal/journal-data.json` |
| File access (`desk.fs.readFile`) to `~/TradingCharts` and `~/SFP Journal` | Desktop capability of the installed app | `server.py` `/api/fs/readFile` |
| Market data | CSV/JSON files written by the cBot, `daily_update.py` and `live_feed.py` | same |

The Mac side does the heavy lifting: the cBot exports UTC bars; `daily_update.py` converts them to New York time and draws the chart-pack PNGs; `live_feed.py` streams prices.

### Execution tab runtime (lines ~920–1010 of the candidate)
- `exMount()` creates the chart once, one rAF loop: `exOverlay()` (SVG overlay), legend (once per frame, only on change), `drwRender(DRW.hosts.ex)` (drawings).
- 60-s timer reloads files (`dkLoadData(EX.sym, true)`), 1-s `lvTick()` applies live prices.

## 3. Charting library

- **TradingView Lightweight Charts 4.1.3** (standalone build). Loaded by `dkLib()` (line ~1777) from unpkg in the artifact; the local app uses its own copy `lwc.js`.
- One chart per view, one candlestick series. Execution adds a **second invisible line series of whitespace** (`EX.wsS`) holding the future time slots, so the time axis shows future time while the candle series can still use `series.update()`.
- Everything beyond candles (ICT levels, zones, session boxes, drawings, positions) is our own **SVG overlay** positioned with `timeScale().logicalToCoordinate` / `series.priceToCoordinate`.

**Library limits that shape Market Desk**
- 4.1.3 has **no multi-pane support** (panes arrived in v5). Comparison panes = several chart instances, or an upgrade to v5.
- No built-in drawing tools (ours are custom).
- `series.update()` only accepts the last bar or a newer one; whitespace on the same series blocks it (solved with the separate series).
- Lightweight Charts is not the full TradingView "Advanced Charts" library; that library needs a separate licence from TradingView and is not used.

## 4. Market data interfaces

| Interface | Producer | Format / times | Depth | Read by |
|---|---|---|---|---|
| `~/TradingCharts/data_live/<CODE>_5m_ET.csv`, `_15m_ET.csv`, `_4H_ET.csv`, `_D1_ET.csv` | cBot export (after NY close or on cBot start) → `daily_update.py` | `time_et,open,high,low,close,volume`; D1 uses `day` | 5m and 15m: ~14 days. 4H: ~14 days. D1: since Oct 2023. | `dkLoadData()` (line ~1684) via `dkCsv()` |
| 1H | resampled in the page from 15m (`dkResample`) | — | ~14 days | — |
| `~/TradingCharts/live/live.json` | `live_feed.py` (Open API) or the cBot | `_utc`, `_t` (ET), `_src`; per code `{bid, ask, t, bar5:{t,o,h,l,c}, bar15:{...}}`; ~0.5 s | current bar only | `lvTick()` every 1 s |
| `~/TradingCharts/live/live_bars.json` | same | 5m + 15m bars, last 24 h, ET | 24 h | `dkLoadData()` (gap fill since the last export) |
| `forexfactory_calendar_ET.csv` (4.8 MB, has `actual`), `earnings_calendar_ET.csv` | `daily_update.py` | ET | years | `ecLoad()` → `EC.news` (parsed once, indexed by date) |
| Journal data | database collections above | — | all | everywhere |

- **Symbols**: 13 assets. Journal names → file codes in `DK_CODE` (US100→NQ, US500→ES, US30→YM, XAUUSD→GC, USOIL→CL); cTrader names in the cBot / feed (`NAS100`, `US500`, `US30`, `XAUUSD`, `SpotCrude`, `USDX`, FX as is). Pepperstone CFDs, not exchange futures.
- **Time**: New York wall-clock stored as if it were UTC seconds (`Date.UTC(...)`), so the chart's axis reads ET without time-zone handling. Sessions: FX day 17:00 ET, CME-style day 18:00 ET (4H offsets 1h/2h accordingly).
- **Live merge**: `lvMerge()` puts a 15m candle into 15m, 1H, 4H and daily; 5m separately.

## 5. What already works in the Execution tab

Live = in the published app today. **Candidate** = built and tested 14 Dec, not published.

| Feature | State |
|---|---|
| Asset chips (starred assets first), timeframes 5m / 15m / 1H / 4H / D | Live |
| TradingView-like look, crosshair, legend (OHLC, change) | Live; legend now updated once per frame (candidate) |
| Future time on the axis | Live; moved to its own series (candidate) |
| **ICT Everything** levels (Asia, CBDR, sessions, opens, SD lines, day-of-week, table) with ⚙ settings, hidden above 30 min | Live |
| "Where to look" zones, "All zones" toggle, corner suggestion with rationale (follows Replay) | Live; computed once per data change (candidate) |
| Session rules (London vs New York), Rules panel, "Be active this week" grid | Live; rules check 270× faster (candidate) |
| **Bar replay** (start, step, play, exit) | Live |
| Live candle | Live via cBot; **Open API feed + "Feed offline" note (candidate)** |
| Fib tool | Live (browser-only storage); replaced by the shared engine (candidate) |
| Long / short positions with R:R, saved to the journal, counted in Insights | Live |
| **Drawing engine** shared with the Chart desk: fib (0.705, extensions), trend, ray, extended, horizontal line/ray, vertical, rectangle, parallel channel, long/short, text, price/date range, arrow; magnet, select, drag, handles, delete, ⌘Z, colour, lock, hide all, remove all; Alt+F/H/T/J/V; per asset, across timeframes and Replay | **Candidate** |
| Smoothness: 60 fps panning/zooming/crosshair; redraw 423 → 28 ms; live tick 2.16 → 0.03 ms | **Candidate** |

## 6. Gap analysis: Market Desk features

| Market Desk feature | Today | What is needed |
|---|---|---|
| **Large primary chart** | Chart sits inside the normal page with header, chips, panels above it (`execHtml`, line ~566) | Full-height chart layout; the page header and asset chips become a compact toolbar. Layout work only. |
| **Contextual collapsible sidebars** | Rules, Be active, ICT settings and zones are panels/overlays that open above or over the chart | Left: drawing rail (exists). Right: a collapsible sidebar with sections (watchlist, week plan for the asset, rules/session, news today, zones, positions). Needs a decision on what goes in each. |
| **Timeframe intelligence** | Plain buttons 5m–D | To define. Options: remember the view per timeframe; auto-pick the timeframe for the time of day (e.g. 15m in sessions, 4H at the weekend); a multi-timeframe strip (D/4H/1H trend arrows); keyboard switching. |
| **Cross-market comparison** | None | Second (and third) chart instances, or a compare series on the same chart scaled in %, e.g. ES vs NQ vs YM, or a pair vs DXY. Library 4.1.3 = separate chart instances with synced time (crosshair sync must be coded). v5 would give native panes. |
| **Historical replay** | Bar replay on the loaded data | Works, but data depth is the limit: 5m/15m only ~14 days. Deep history (years of intraday) needs the Open API's trendbar history wired into `live_feed.py` (requests are rate-limited) and a local store. |
| **Smart drawing management** | Engine in the candidate (per asset, colour, lock, hide, remove all, undo) | Object list (show/hide/lock each, rename), per-timeframe visibility, templates (e.g. "fib with 0.705"), alerts on drawings (e.g. 5m close back from a zone, discussed by voice), favourites. |
| **Adaptive chart scaling** | Library autoscale; fixed initial windows | To define: e.g. auto-fit to the week, keep the week's high/low in view, log scale toggle, scale lock, a "reset to the week" key. |
| **Visual market memory** | Week tab, Journal chart packs and trades exist elsewhere | To define. Options: past trades and positions plotted on the chart; last week's levels and profile; notes pinned to bars; "how did this asset behave the last N times at this time/news". |
| **Focus Mode** | None | One key hides everything except the chart (and optionally the price/time and the active drawing). Simple. |
| Pepperstone cTrader integration | cBot export + Open API feed (prices only) | Already sufficient for prices. **Trading (orders) through the API is not planned**; the safety rules for this project keep order placement out of scope unless Tarun decides otherwise explicitly. |

## 7. Files that would need modification

| File | Why | Parts |
|---|---|---|
| Journal `index.html` (candidate `journal-candidate-2026-12-14d.html`) | All Market Desk UI | `execHtml()` (~566: layout, toolbar, sidebars), `exMount()` (~992: chart creation, extra charts for comparison, focus mode), `exSet/exX/exFut` (~935–945: scaling, compare series), `exOverlay()` (~946: memory layers), `exRp()` (~966: replay with deep history), `exLegend()` (~990), `lvTick/lvMerge` (~1704–1712: live for several symbols at once), `dkLoadData()` (~1684: deeper history), drawing engine (`drw*`, ~760–915: object list, templates, alerts), CSS block for `.ex*` / `.drw*`. |
| `~/TradingCharts/openapi/live_feed.py` | Deep history and more symbols/timeframes | trendbar history requests, a local history store, possibly 1m bars. |
| `~/SFP Journal/Local App/` | Rebuild only | `build_local.py` run; `server.py` unchanged unless new file types are read. |
| Possibly the library (`dkLib()` + `lwc.js`) | Only if we choose Lightweight Charts v5 for panes | Upgrade touches every chart (Execution, Chart desk, Charts tab). |

**Not to be touched:** Week (plan), Journal, Review, Insights, Calendar, Studies, `daily_update.py`, `build_all.py`, the cBot, the database collections' existing fields.

## 8. Technical constraints

- **Single file, no build step**, shared with every other tab: Market Desk code should stay in clearly marked sections (`/* Market Desk */`) and keep existing names.
- **Two runtimes** (installed artifact app and the local app): everything must work through `db` and `desk.fs` only.
- **Performance budget**: keep the 14 Dec gains (60 fps, overlay work only on data change, no full re-render on ticks). Several chart instances multiply cost; each needs its own "compute once, reposition on pan" layer.
- **Data depth**: intraday history is ~14 days until the Open API history is wired.
- **Live feed**: only after Tarun runs the Open API setup on his Mac; until then prices come from the cBot (or stay at the last export).
- **Safety**: credentials stay in `~/.sfp-openapi/` on the Mac; nothing secret in the page or the artifact.
- **Library licence**: Lightweight Charts (Apache 2.0, attribution) only.
- Times are ET wall-clock; any new data must follow the same convention.

## 9. Outstanding issues (before Market Desk)

1. **Candidate not published.** It holds the 14 Dec work. Market Desk should start from it. Publish it first, or keep developing on it and publish together (Tarun's call).
2. **Open API feed not running** (waiting for setup; then set the cBot's "Live feed on" to No).
3. Open grading questions on the Week tab (DXY point for non-FX, daily agrees manual or automatic, same-class ties).
4. Chart desk: earlier handover items still open (FOMC whipsaw definition, EUR holidays, rule priority, OB/STL definitions, `low_memory=False` warning, backfill of Oct 26 – Nov 23 packs).

## 10. Decisions needed (Tarun, with ChatGPT's review)

1. Layout: what goes in the right sidebar, and in what order? What collapses by default?
2. Timeframe intelligence: which behaviours (remember per timeframe, auto by session, multi-timeframe strip)?
3. Comparison: which pairings (ES/NQ/YM, pair vs DXY, gold vs DXY)? Separate synced charts or % overlay?
4. Library: stay on 4.1.3 (several chart instances) or move to v5 (native panes; touches all charts)?
5. Replay depth: how far back (months/years) and at which timeframes? This decides the Open API history work.
6. Visual market memory: which memories matter (trades, last week's profile, news reactions, notes)?
7. Adaptive scaling: what should "fit" mean for you (the week, the session, the last N bars)?
8. Focus Mode: what stays visible?

## 11. Proposed working method

- ChatGPT reviews this audit and proposes the target design; Tarun decides on section 10.
- Claude writes a short design note per feature + a mockup (Design canvas), Tarun approves, then Claude builds in small stages, each tested in the local preview (fake ticks, then real feed) and measured for speed.
- Every stage: backup first, a changelog entry in this file, publish only after Tarun's OK.
