# Trading Chart design: SFP Journal "Market Desk"

This is the shared workspace for Tarun's SFP Journal trading app. Claude and ChatGPT both work here: one builds and the other reviews. Tarun is the owner, and nothing ships without his approval.

The current project is **Market Desk**: a live charting workspace in the journal's **Chart** tab (formerly "Execution"). It's for moving between assets, weekly analysis, and executing in the session.

## What's here

| Folder | What it is |
|---|---|
| `app/journal.html` | The journal app: one self-contained HTML file (plain JS, Lightweight Charts 4.1.3). |
| `baselines/` | Frozen approved versions, for comparison only. |
| `local-app/` | `build_local.py` + `shim.js`: they turn an app file into the local Mac version, served by `server.py` on localhost:8765. |
| `live-feed/` | `live_feed.py`: cTrader Open API → `~/TradingCharts/live/live.json` and `live_bars.json` (1m for 3 days; 5m and 15m back to where the `data_live` files end, at most 21 and 60 days, so the charts have no hole when the cBot hasn't exported for a while). Also its macOS setup script and `fake_server.py` for tests (`tests/live_feed`). |
| `cbot/` | `JournalExporter.cs`: the cTrader cBot that exports the CSV price files. |
| `docs/PROJECT_CONTEXT.md` | **Start here:** rules, process, session rules, architecture, open decisions. |
| `docs/` | Engine audit, Market Desk spec (v3, approved), opacity audit, build log (every stage, test result and SHA-256), screenshots. |
| `tests/` | Playwright test scripts used for each stage, with `tests/harness/reg.sh` (the full regression). |

### Which file is authoritative
| File | Role | SHA-256 |
|---|---|---|
| **`app/journal.html`** | **The primary development candidate. All work happens here.** Stages 1–3B, timeframes 1m–M, time-placement fixes, input validation, empty states, UX pass. | `e371b8dbf8d6c6bcdac853db3d32e54665112f826c1bc5f04d79da3620b7cb04` |
| `baselines/journal-primary-before-ux-890332de.html` | The primary just before the UX pass, kept for comparison. | `890332de8a6134ac542cc7e7262b4df15d8f00e557683cfb0a3cbc0c1a366e4e` |
| `baselines/journal-stage3b-approved.html` | Frozen approved baseline (Stages 1–3B, 5m–D). For comparison only; never edited. | `304eec7d1fe1f8210dbd1e7f939056c269e73c98bbeb5b3eecf794180611d870` |

**Live (published) app:** 11 Dec, artifact version `1796990986-d0e5`, SHA-256 `e4f8bdb15141049f9b02c8aeea994a645b23650b510f883775e26cf816d6e955`. It is not in this repository and is not changed from here.

## Status (14 Dec 2026)
- **Stage 0:** backups. Done.
- **Stage 1:** layout shell, compact toolbar, Panels sidebar, Layers menu, Focus Mode. Done.
- **Stage 2:** price scale (Auto, Manual, Fit visible / week / trading day / London / New York, Reset). Done.
- **Stage 3A:** per-drawing line and fill opacity, tool defaults. Provisionally approved.
- **Stage 3B:** ICT Everything, Zones and Positions strength. Provisionally approved.
- **Timeframes 1m / W / M:** built and in the primary. 1m depends on the Open API feed, which is **not yet verified with real cTrader**.
- **Reliability pass:** time placement on all timeframes, input validation, empty states. See the log.
- **Not verified:** the installed Mac app and the real Open API feed (`docs/MAC_RUNTIME_CHECKLIST.md`).
- **Next stages (need approval):** drawing management, comparison, visual memory snapshots, deep history.

Details: `docs/MARKET_DESK_LOG.md`.

## Rules for working here
1. **Tarun decides.** Build only what he has approved, in stages. Show screenshots and test results, then stop for review. Never change his trading rules: session rules, zone logic, ICT calculations and recommendations change only when he states them.
2. **Never commit secrets or personal data.** That covers cTrader / Open API credentials (they live only on the Mac in `~/.sfp-openapi/`), journal data (trades, notes, plans, screenshots), price CSVs, and live files. See `.gitignore`.
3. **Publish straight to `main`** (Tarun's decision, 14 Dec): after each tested change, push it to `main` so both assistants always read the same code. Each commit message lists what changed, the tests run and the new SHA-256; reviews refer to the commit. Tarun reviews there, and a change he rejects is reverted in a new commit.
4. **Keep every existing feature** and data compatibility. New stored fields must be optional, so that older copies of the app ignore them.
5. **Back up before changing an app file.** Record the before/after SHA-256 in `docs/MARKET_DESK_LOG.md`.
6. **Don't publish or overwrite the live app** without Tarun's explicit go-ahead.

## Running the tests (summary)
- **Build a test copy:** `tests/mkfh.sh <app file>` builds a test copy of the local app with a test hook (`window.__T`). It needs a fake home folder (default `/tmp/fh`) holding the CSVs, the calendar and `local-journal/journal-data.json`, with `server.py` running on port 8765.
- **Live-feed tests:** use `live-feed/fake_server.py`. It needs a self-signed `cert.pem` / `key.pem` next to it, which are not committed. Make them with:
  `openssl req -x509 -newkey rsa:2048 -nodes -keyout key.pem -out cert.pem -days 30 -subj /CN=localhost`
- **Full regression:** `tests/harness/reg.sh <app file> <label>`.

The paths in the scripts match Claude's workspace; adjust them for yours.
