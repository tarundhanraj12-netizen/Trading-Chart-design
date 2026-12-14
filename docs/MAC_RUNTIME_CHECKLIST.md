# Mac runtime verification: not yet done

Everything so far was tested in Claude's cloud workspace. That workspace runs the **local-app build** (`server.py` + `shim.js`) in headless Chrome, with a copy of Tarun's CSV files, a synthetic journal and a **fake** cTrader server.

The **installed SFP Journal app on the Mac** is a different runtime: the Claude artifact database plus `desk.fs` file access. The **real cTrader Open API** has never been called. Nothing below has been verified yet.

Status on 14 Dec 2026: the Mac has been offline since about 16:48 IST, and this session currently has no bridge to it.

## A. Installed app (artifact runtime), without touching production
Production = the live artifact `1860610f…` and its database, which holds Tarun's real journal. To test the candidate there without risk:
1. **With Tarun's approval,** publish the primary candidate as a **separate, private test artifact** (new slug, empty database). Install it on the Mac as a second app.
   - Same `desk` capability: read `~/TradingCharts`, read/write `~/SFP Journal`.
   - The live artifact is not touched.
2. In the test app, check:
   - **Storage:**
     - Drawings: create, reload, quit and relaunch → still there. This tests `drawings/*` in the artifact database.
     - Line/fill opacity and "Use as default" survive a relaunch (`settings/chart`). Layer strengths too.
     - Positions: draw a long, edit SL/TP, relaunch. Insights reads it.
   - **File access (`desk.fs`):**
     - The Chart tab loads every asset's `data_live` CSVs.
     - "No cTrader prices" appears for a missing file.
     - Reading `~/TradingCharts/live/live.json` and `live_bars.json` works.
   - **Live prices:** the legend shows "● Live" while the feed writes, and "Feed offline · last HH:MM:SS ET" about 15 s after it stops.
   - **Usability:**
     - Every timeframe, Replay, price scale, Focus, Layers, Panels.
     - The window resized to half screen and to full screen.
   - **Existing tabs:** Week, Charts, Calendar, Studies, Chart desk, Journal, Review, Insights all open with Tarun's real settings and no errors.
3. Delete the test artifact afterwards, if Tarun wants.

## B. Local app on the Mac
1. Build `preview.html` from the primary candidate (`local-app/build_local.py`) next to the current `index.html`. Write it against its current modified time, so the current `index.html` is not overwritten.
2. Open `http://127.0.0.1:8765/preview.html`. Run the same checks as in A against the local journal data (`~/SFP Journal/local-journal/journal-data.json`, backed up first).

## C. cTrader Open API feed (1-minute candles)
The program is ready (`live-feed/live_feed.py`, M1 + M5 + M15) but has only run against the fake server. Before calling 1m "working":
1. Tarun runs `Set up cTrader Live Feed.command` and types his Client ID, Client Secret, access token and account number into that window. They stay in `~/.sfp-openapi/` on the Mac and are never shown to Claude.
2. Check `~/TradingCharts/live/live_feed.log`:
   - App and account auth succeed.
   - All 13 symbols are found. The cTrader names `SpotCrude`, `NAS100`, `USDX`, `US500` and `US30` are assumptions; the log lists similar names if one is missing.
   - Digits per symbol are read.
   - The M1 history request returns about 1440 candles; check for rate-limit errors.
3. Compare `live_bars.json` → `m1` with cTrader's own 1-minute chart for EURUSD and US500:
   - the same opens/highs/lows/closes for 10 sampled minutes
   - New York times correct across the session
4. In the app, 1m fills, updates every second, and survives a feed restart (LaunchAgent KeepAlive) and Mac sleep/wake.
5. Only then mark 1m as operational in `docs/MARKET_DESK_LOG.md`.

## D. Production
- Publishing over the live artifact and replacing the local `index.html` happen only with Tarun's explicit approval, after A–C pass.
- Back up first (artifact version, `calendar.json`, local `index.html`, `journal-data.json`).
