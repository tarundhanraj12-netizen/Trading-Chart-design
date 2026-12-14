# Project context: read this first (for ChatGPT and Claude)

This is a summary of everything decided so far, so either assistant can pick up the work without the chat history. Tarun is the owner and the only one who approves changes.

## Ground rules from Tarun
- All times are **New York (ET)**. Trade direction is always **Tarun's own weekly bias**: never infer or suggest direction from price.
- **Rules change only when Tarun states them.** Don't add extras, don't lose data, back up before every change.
- Test any "pattern" against a random-order baseline before calling it an edge.
- Keep it minimal and explain in plain words.
- He wants a **normal chart**: no range-break strategy and no "timeframe intelligence" strip (both were explicitly rejected).

## Tarun's process
1. **Weekly bias at the Friday close** (weekly and daily).
2. **Weekly profile:** has the week's high or low formed?
3. **Trigger:** medium/high news for that asset in the bias direction.
4. **Execution.**

Method: wait for the week's extreme, enter in discount (long) or premium (short), put the stop beyond the week's extreme, target the other extreme, RR ≥ 2. Day trading happens only in the London and New York sessions.

### Asset selection
- 1–2 assets a week (3 only if they are different bets).
- One trade a day at most.
- Two losses on one asset: drop it for the week.
- A close beyond the week's extreme against the bias: stop trading that asset for the week. No flipping.
- Tie-breaker: indices > commodities > forex. Two indices count as one bet.
- **FX own-currency rule:** a pair qualifies only when its own (non-USD) currency has medium/high news that day or the day before.
- **"Be active" windows** open 30 minutes before each medium/high release.

## Session rules: "very very crucial", keep completely intact
London 02:00–05:00 ET is the default. Any ✗ suggests New York 07:00–10:00 ET.
1. **Big range day:** yesterday's range > 2 × the average of the 5 days before (daily candles, 17:00 ET close).
2. **3 up daily closes in a row:** day 4 usually consolidates, so avoid longs in London. Give a heads-up after 2 closes with today running.
3. **3 down daily closes in a row:** the mirror of rule 2 (avoid shorts in London).
4. **FOMC whipsaw** (working definition): after 14:00 price takes both the pre-release high and low by the close, so London is off the next morning.
5. **NFP:** Friday, London only.
6. **Holiday / long weekend:** US bank holidays plus the asset's own-country holidays (today or the next trading day).
7. **No news in London:** a warning only ("wildcard").
8. **Two or more high/medium news drivers that day:** New York.

"Slide 2" (rough thresholds, placeholders):
- **CBDR:** > 50 pips (FX) or 1.5× its 20-day average (non-FX) → ✗.
- **Asian range:** > 40 pips (or 1.5× the average) → warning.
- **Trend from 20:00:** the 20:00→02:00 move is ≥ 75 % of its range → ✗.

**Open:** the priority order of rules; whether EUR holidays mean any national holiday or only German / euro-wide ones.

## "Where to look" zones (rough build; mirrored for shorts)
- **Candidate levels:**
  - previous-day 62–79 % retracement, and previous-day New York session 62–79 %
  - PDL / PDH raid
  - under Asia −5 pips (FX)
  - CBDR and Asia 1–2 SD
  - unfilled 15m FVGs since the previous New York session
- **Time bands:** 00:00–02:00 protraction; 02:00–04:00 buy/sell window.
- **Corner suggestion:** the zone with the most overlapping levels on his side of price.
- These, **ICT Everything** (from the coldbrewrosh Pine script, with its defaults) and the session rules are overlays in the Chart tab. Their calculations must not change.

## App architecture (see docs/CHART_ENGINE_AUDIT.md)
- **One HTML file.** Plain JS, string-built HTML, `render()` by `S.view`.
- **Views:** plan (Week), charts, cal, study, exec (**Chart** tab, the Market Desk), desk (Chart desk), week (Journal), review, insights.
- **Charts:** Lightweight Charts **4.1.3**, plus SVG overlays (ICT `ictSvg`, zones `wlSvg`) and a shared drawing engine (`DRW`, `drw*`) used by the Chart tab and Chart desk.
- **Two runtimes:**
  - The installed Claude artifact app: database + `desk.fs` file access on the Mac.
  - The local Mac app: `server.py` on localhost:8765 + `shim.js`, built with `local-app/build_local.py`.
- **Database collections:** `weeks`, `trades`, `positions` (long/short positions = journal trades), `drawings`, `calweeks`, `settings/app`, `settings/chart` (opacity defaults and layer strengths, new in Stage 3).
  - Drawing fields: `type, sym, t1, p1, t2, p2, color, text, lock, off, f705, fext`, plus optional `lo` / `fo` (line / fill opacity).
- **Prices:**
  - **History files:** `~/TradingCharts/data_live/<CODE>_{5m,15m,4H,D1}_ET.csv`, in New York wall-clock time stored as UTC seconds. FX days start at 17:00 ET, CME at 18:00.
  - **Asset codes:** US100→NQ, US500→ES, US30→YM, XAUUSD→GC, USOIL→CL.
  - **Live files:** `~/TradingCharts/live/live.json` (about every second) and `live_bars.json` (last 24 h), written by `live-feed/live_feed.py` (cTrader Open API) or the JournalExporter cBot.

## Collaboration protocol
- Claude builds and ChatGPT reviews (or the reverse when Tarun says so).
- Work in stages. Each stage ends with screenshots, test results and the new SHA-256 in `docs/MARKET_DESK_LOG.md`, then stops for Tarun's approval.
- Tested changes go straight to `main`, so both assistants read the same code (Tarun's decision, 14 Dec). Each commit message lists the change, the tests and the new SHA-256. Reviews refer to the commit, or go in `docs/reviews/<date>-<topic>.md`. A rejected change is reverted in a new commit.
- Never commit credentials or personal journal data (see `.gitignore`). Never publish over the live app without Tarun's go-ahead.

## Open decisions (14 Dec 2026)
1. Timeframes: keep the approved 5m–D, or add 1m / W / M (now in `app/journal.html`)? 1m needs the Open API live feed running on the Mac.
2. Go-ahead to publish the integrated candidate. After a publish, the installed runtime must be checked there.
3. Next stage order (spec v3): drawing management → comparison → visual memory snapshots → deep history.

## Current phase (Tarun, 14 Dec 2026, evening)
- **Scope freeze.** No new features, redesigns or chart-engine changes until the candidate (`e371b8db…`) passes Mac verification. That rules out an ES scalping workspace, new indicators and new integrations.
- **Priorities:**
  1. Data integrity: the journal, drawings, chart settings, positions and history survive reloads, restarts and updates.
  2. Production is never touched during testing.
  3. Every result carries an evidence level: L0 browser / L1 local Mac / L2 artifact runtime / L3 real cTrader.
  4. Failure recovery is tested.
  5. Chart-first: no clutter.
  6. A known-good build with a rollback path is kept (`docs/RELEASES.md`).
  7. The technical debt register is kept (`docs/TECH_DEBT.md`).
- **The verification authority** is `docs/MAC_RUNTIME_CHECKLIST.md`. Afterwards comes a release-readiness report: Passed / Failed / Not tested / Blocked, with evidence.
- **Next milestone after verification: Product Finish.**
  - First a visual gap assessment with screenshots and specific proposals across all nine tabs: hierarchy, typography, spacing, component sizing, one visual system, responsive layouts.
  - No new functionality and no trading-logic changes.
  - Implementation only after Tarun's approval.

## Target vision (Tarun, 14 Dec 2026, 23:05)
`docs/vision/market-desk-vision-2026-12-14.png`, with a gap table in `docs/vision/README.md`. It is a rough direction for the Product Finish milestone and later stages, **not** an approval to build: the scope freeze holds until Mac verification passes. Visual parts go into the Product Finish gap assessment. New features (watchlist, workflow checklist, bottom positions panel, sessions bar, redo, chart types) each need separate approval.
