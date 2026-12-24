# Market Desk connector for Claude

Lets Claude reach Market Desk the way it reaches Gmail: you add it once in Claude Duet (**Settings > Plugins > Add custom connector**), and from then on you can ask things like "where's gold against my zone?", "what did the monitor alert today?" or "watch my EURUSD box, bearish, 15M confirmation" from your phone.

It is one Python file, `market_desk_mcp.py`, standard library only; perps also need `marketdata/`, which the Mac app's install puts next to it. It reads the files Market Desk, the live feed and the zone monitor already write. It never trades, never talks to cTrader and never sees your cTrader keys.

## What Claude can do with it
| tool | what it does |
|---|---|
| `market_status` | Is the live feed running, is the zone monitor running, New York time now |
| `get_price` | Live bid and ask for one market (with its running 1m, 5m, 15m candles) or all of them |
| `get_candles` | 1m, 5m, 15m, 1H, 4H or daily candles, from the price files plus the live feed, built as the chart builds them |
| `list_zones` | Your rectangles, where price is now against each, and each Watch with the monitor's status |
| `get_alerts` | The monitor's latest confirmed-setup alerts |
| `get_week_plan` | Your own plan for the week (bias, levels, notes). Claude never infers a bias |
| `get_journal` | Your trades for the last N days, with a count and total R |
| `get_news` | The calendar's events for today, tomorrow, the week or a date, for a market or currencies |
| `watch_zone` | Starts or changes a Watch on one of your rectangles, like the Watch button (only when you ask) |
| `change_watch` | Pause, resume, reset, invalidate or stop a Watch (only when you ask) |

A Watch change goes into your journal the way the app saves it (through Market Desk while it runs, or into `~/Market Desk/data/journal-data.json` when it's closed, after the day's backup copy) and into `~/TradingCharts/monitor/zones.json`, in the same format the app writes, so the monitor picks it up within seconds. If Market Desk is open on the Mac, reload it (Cmd-R) to see the change there.

## Markets
Every tool takes your cTrader markets and any listed perp (AMD, Nvidia, BTC, or an id like `HL:xyz:AMD`). A perp's prices are the ones your chart shows: from Market Desk's server while it's open, else read the same way here. The perps your chart draws from the cTrader files (Nasdaq 100, S&P 500, Dow, gold, WTI, FX) use those files here too.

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

## Tests
- `python3 -m unittest discover -s tests/connector -v` runs on made-up prices and a made-up journal in a scratch folder: the sign-in, the MCP messages, every tool, and Watch changes both through Market Desk's own server and into the file.
- `tests/connector/test_sdk_interop.py` has the official MCP Python SDK (pip package `mcp`) sign in and call tools the way Claude does. It is skipped when `mcp` isn't installed.
