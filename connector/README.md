# Market Desk connector for Claude

Lets Claude reach Market Desk the way it reaches Gmail: you add it once in Claude Duet (**Settings > Plugins > Add custom connector**), and from then on you can ask things like "where's gold against my zone?", "what did the monitor alert today?" or "watch my EURUSD box, bearish, 15M confirmation" from your phone.

It is one Python file, `market_desk_mcp.py`, standard library only; perps also need `marketdata/`, which the Mac app's install puts next to it. It reads the files Market Desk, the live feed and the zone monitor already write. It never trades, never talks to cTrader and never sees your cTrader keys.

## What Claude can do with it
| tool | what it does |
|---|---|
| `market_status` | Is the live feed running, is the zone monitor running, New York time now |
| `get_price` | Live bid and ask for one market (with its running 1m, 5m, 15m candles) or all of them |
| `get_candles` | 1m, 5m, 15m, 1H, 4H, daily or weekly candles, from the price files, the price history Market Desk keeps (while it runs) and the live feed, built as the chart builds them |
| `list_perps` | Every perp the chart can draw (stocks, indices, commodities, FX, crypto), with its id, name, group, venue, price, 24h change and 24h volume. Filters: group, minimum volume, search words, Tradeify only; 200 at a time, with an offset for the next page |
| `list_zones` | Your rectangles, where price is now against each, and each Watch with the monitor's status |
| `get_alerts` | The monitor's latest confirmed-setup alerts |
| `get_week_plan` | Your own plan for the week (bias, levels, notes). Claude never infers a bias |
| `get_journal` | Your trades for the last N days, with a count and total R |
| `get_news` | The calendar's events for today, tomorrow, the week or a date, for a market or currencies |
| `watch_zone` | Starts or changes a Watch on one of your rectangles, like the Watch button (only when you ask) |
| `change_watch` | Pause, resume, reset, invalidate or stop a Watch (only when you ask) |
| `get_chart_picture` | A picture of your Chart tab for one market and timeframe, with your zones and drawings on it. **Optional, off until you switch it on** (see Chart pictures below) |
| `get_chart_state` | The same chart as data: drawings, positions, alerts, ICT and rule levels, session rules, Market Context, your weekly bias, Today's Focus and the last price. **Optional, on with chart pictures** |

A Watch change goes into your journal the way the app saves it (through Market Desk while it runs, or into `~/Market Desk/data/journal-data.json` when it's closed, after the day's backup copy) and into `~/TradingCharts/monitor/zones.json`, in the same format the app writes, so the monitor picks it up within seconds. If Market Desk is open on the Mac, reload it (Cmd-R) to see the change there.

## Markets
Every tool takes your cTrader markets and any listed perp (AMD, Nvidia, BTC, or an id like `HL:xyz:AMD`). A perp's prices are the ones your chart shows: from Market Desk's server while it's open, else read the same way here. The perps your chart draws from the cTrader files (Nasdaq 100, S&P 500, Dow, gold, WTI, FX) use those files here too. `list_perps` lists every perp with its id, so Claude can go through all of them.

## Who can use it
Only you. When you add the connector, Claude opens a Market Desk sign-in page and you type a passcode that you chose at setup. It works like other connectors' sign-in (OAuth 2.1 with PKCE and dynamic client registration):
- only Claude's own sign-in addresses can register;
- the passcode is stored only as a salted hash; five wrong tries lock the sign-in for 15 minutes;
- Claude gets a token that expires within an hour and a refresh token that works once and lasts 30 days;
- `python3 market_desk_mcp.py --sign-out` signs every Claude session out at once.

## Reaching it from the internet
Claude's servers call the connector, so it needs a public `https://` address that forwards to `127.0.0.1:8766`.

- **On your Mac (free):** Tailscale Funnel gives the Mac a fixed address like `https://your-mac.your-tailnet.ts.net`. Needs a free Tailscale account and the Tailscale app for Mac. Works while the Mac is awake.
- **On a small cloud server (always on):** the live feed, the zone monitor and this connector all run there, and Caddy gives the connector a fixed https address. See `server/README.md`; `mdesk keys connector` sets the passcode and address there. Needs a server you pay for and your cTrader keys on it.

## Set up on the Mac
1. Install the Tailscale app for Mac from tailscale.com/download, open it and sign in (a free account).
2. In Terminal, get the files:
   ```
   mkdir -p ~/Market\ Desk/connector && cd ~/Market\ Desk/connector && B=https://raw.githubusercontent.com/tarundhanraj12-netizen/Trading-Chart-design/main/connector && curl -fsSLO "$B/market_desk_mcp.py" && curl -fsSL "$B/Set%20up%20Claude%20Connector.command" -o "Set up Claude Connector.command" && chmod +x "Set up Claude Connector.command" && open .
   ```
3. Double-click **Set up Claude Connector.command**. It turns on Tailscale Funnel (the first time Tailscale shows a link to approve Funnel), fills in the Mac's public address (`https://<mac>.<tailnet>.ts.net`; press Return to accept it), asks you to choose a passcode (10+ characters), and starts the connector now and at every login. It prints the address to use next.
4. In Claude Duet: **Settings > Plugins > Add custom connector**, name `Market Desk`, address `https://<mac>.<tailnet>.ts.net/mcp` as printed. Sign in with the passcode.

Funnel works with the standard Tailscale Mac app for a port like this one. To turn the public address off: `tailscale funnel --https=443 http://127.0.0.1:8766 off`.

## Chart pictures (optional, off until you switch it on)
With chart pictures on, you can ask Claude "send me a picture of my gold chart on 1H" and it gets back a picture of Market Desk's own Chart tab, with your rectangles, lines, watch zones, ICT and sessions drawn on it, exactly as the app draws them.

How it works: `chart_picture.py` opens Market Desk (already running on the same machine, `127.0.0.1:8765`) in a headless Chromium with a fresh, empty profile, sets the Chart tab to the market and timeframe, and takes a picture of the chart. It only reads:
- every save the page tries (`/api/set`, `/api/delete`, file writes) is answered on the spot and never reaches Market Desk, so your journal, backups, `zones.json` and settings don't change;
- no other site is reachable from that browser;
- the view it sets lives in the throw-away profile, so the Market Desk window you have open doesn't move.

It needs Playwright and Chromium (about 300 MB on disk, and a few hundred MB of memory for the few seconds a picture takes), so it lives in its own folder and stays off until you turn it on:
1. On the machine where the connector runs, with Market Desk running, from the connector folder: `bash setup_chart_pictures.sh`. It installs Playwright and headless Chromium into `~/.market-desk-connector/` (on Linux it also installs Chromium's system libraries with `sudo apt`), draws one test picture (`~/.market-desk-connector/pictures-test.png`) and asks whether to switch the tool on. On a Mac it uses the Google Chrome you already have.
2. In Claude, the connector shows `get_chart_picture` after it reconnects.

On the cloud server (`server/README.md`), install it through the kit instead: add `chart-pictures` to `MD_EXTRAS` in `/etc/market-desk/market-desk.env` and run `mdesk deploy`, which runs `server/extras/chart-pictures.sh` (as root for the system libraries, and as the `marketdesk` user for the rest). Then `sudo -u marketdesk python3 -I /opt/market-desk/current/connector/market_desk_mcp.py --pictures test`, and `--pictures on` once the test picture looks right.

Switch: `python3 market_desk_mcp.py --pictures status|on|off|test [market]`. An update script can run `bash setup_chart_pictures.sh --update`: it refreshes an existing install and does nothing where chart pictures were never installed. While pictures are off (or never installed), the connector lists exactly the same tools as before.

The tool takes `symbol`, `timeframe` (1m, 5m, 15m, 1h, 4h, 1d, 1w, 1mo; default 15m) and optionally `drawing_id` from `list_zones`, which centres the picture on that rectangle the way the app's jump does (it may switch timeframe so the whole zone fits). One picture is drawn at a time; each takes a few seconds and gives up after 75.

The same switch gives `get_chart_state` (`symbol`, `timeframe`, default 15m): the chart as data instead of an image, read in that same read-only browser by Market Desk's own code, so the numbers are the ones the app shows. It lists every drawing on the market (with each rectangle's Watch), positions with R, lots and outcome, alert lines, every ICT level with its on/off flag, Zones from your rules, session rules, Market Context, your weekly bias as you set it, Today's Focus and the last price. Times are New York. Because the browser is a fresh one, the ICT ticks, Layers switches and Hide drawings are the app's defaults, not necessarily what your own window has ticked. Very long answers leave out the oldest entries and say so under `truncated`. It runs one at a time with pictures and gives up after 75 seconds. If the news calendar isn't loaded, couldn't be read or ends before today, the news rules (NFP, FOMC, holiday, releases) say "not checked" with a warning. A manually closed position has no exit time.

## Tests
- `python3 -m unittest discover -s tests/connector -v` runs on made-up prices and a made-up journal in a scratch folder: the sign-in, the MCP messages, every tool, and Watch changes both through Market Desk's own server and into the file.
- `tests/connector/test_chart_state.py` covers `get_chart_state` with a stand-in for the browser; `--pictures test` also reads the chart once, and `tests/connector/real_chart_state.py` compares that answer with the rendered page on a machine with Playwright.
- `tests/connector/test_chart_pictures.py` covers chart pictures with a stand-in for the browser: off by default, the switch, the image answer, failures, and the browser's read-only rule. The real picture is checked by `--pictures test` on the machine itself.
- `tests/connector/test_sdk_interop.py` has the official MCP Python SDK (pip package `mcp`) sign in and call tools the way Claude does. It is skipped when `mcp` isn't installed.
