# Market Desk

Tarun's trading desk for the Mac: week plan, chart, calendar, journal and studies in one window, with an optional
live price feed from cTrader, zone alerts, and a connector that lets Claude read the desk. Everything runs on the Mac;
the journal never leaves it.

## Install
Market Desk ships as one zip, `Market-Desk-<version>.zip`. Unzip it, open Terminal, type `bash `, drag `install.sh`
from the unzipped folder into the window and press Return. It installs `~/Market Desk` and `~/Applications/Market Desk.app`,
needs no internet, and running a newer zip updates the program and keeps the journal. `READ ME FIRST.txt` in the zip
covers the optional parts and the tidy-up script. The zip holds no journal, prices, keys or settings, so it can be
handed to someone else.

Build the zip: `package/build.sh` (needs python3, zip and npm). Test it: `tests/package/test_package.sh`.

## What's here
| Folder | What it is |
|---|---|
| `app/market-desk.html` | The app: one self-contained HTML file (plain JS, Lightweight Charts 4.1.3), fonts in `app/fonts/`. |
| `local-app/` | `shim.js` + `build_local.py`: turn the page into the Mac version, served by `mac-app/server.py` on 127.0.0.1:8765. |
| `mac-app/` | The app's small local server, its opener and its icon. |
| `live-feed/` | cTrader Open API live feed (`live_feed.py`), its setup, and a fake server for tests. |
| `monitor/` | Zone monitor: alerts when price reaches a watched zone. |
| `connector/` | Market Desk connector for Claude (MCP server with its own sign-in). |
| `cbot/` | cTrader cBot that exports candle files. |
| `package/` | The zip's build script, installer and tidy-up script. |
| `design/build/` | One patch script per app milestone, applied to the previous build. |
| `tests/` | jsdom app tests (`tests/jsdom/run_all.sh`), monitor, connector and package tests. |
| `docs/` | Project context, design spec, review plan, decisions, build log, design boards. |

## Rules for working here
1. **Tarun decides.** Build only what he approved, then stop for review. Never change his trading rules (sessions,
   zone logic, ICT calculations); direction is always his own weekly bias.
2. **Never commit secrets or personal data:** cTrader keys, Telegram or GitHub tokens, journal data, price CSVs, live
   files. See `.gitignore`; the package build refuses data and key files too.
3. **Every change goes through a pull request** that Tarun merges. Decisions are recorded in `DECISIONS.md`.
4. **Keep every feature and data compatibility.** New stored fields are optional, so older copies ignore them.
