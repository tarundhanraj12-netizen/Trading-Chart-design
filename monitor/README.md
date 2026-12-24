# Market Desk zone monitor

Watches the zones you mark **Watch this zone** in Market Desk and alerts you only when your confirmation rule is met. It runs in the background on your Mac, next to the live feed, so the chart does not need to be open. It only reads prices: no orders, no broker access.

## Your rule, as the monitor applies it (DECISIONS T-26)
- **Entry:** a candle reaches the zone. Its range counts from the previous close, so a gap across the zone counts too, and the alert says it gapped.
- **Confirmation:** the zone's own timeframe, chosen before monitoring starts and never changed by the monitor. Use 1H in normal conditions, or 5M or 15M for high-impact news. Every completed candle that touches the zone is checked, starting with the one that holds the entry. A bullish zone confirms on a close above the open, a bearish zone on a close below it. A doji does neither. Candles away from the zone are skipped. Nothing else is checked.
- **Complete candles only:** a candle counts once a later candle exists, or the feed wrote its file 30 s after the candle ended. A 1H candle is built from the four 15m candles of the New York hour, as the chart builds it. An hour with a missing 15m candle is never used.
- **One alert per cycle.** A new cycle starts when you reset the zone, move its edges, or change its direction or timeframe. Pausing and resuming also starts a new cycle.
- **Invalidation** happens only when you click it. **Expiry** is at Friday 17:00 ET of the week the zone was drawn, unless you set "never".
- **News:** high-impact events in the asset's currencies today come from the calendar file. If that file is missing or doesn't cover today, the classification shows as unavailable. You can override it per zone. It never changes the timeframe.
- **Late alerts** (more than 5 minutes after the candle closed, for example after the Mac slept) are still sent, marked late with the candle's time.

## States
WATCHING_ZONE → PRICE_ENTERED_ZONE → WAITING_FOR_CONFIRMATION → CONFIRMATION_RECEIVED → ALERT_SENT, plus INVALIDATED, EXPIRED, PAUSED and MONITORING_UNAVAILABLE. The last one shows when the live feed file (or, for a perp, its price source) is missing or more than 3 minutes old. The zone keeps its place in the cycle and carries on when data returns. Missing data never confirms.

## Files (each has one writer)
| file | written by |
|---|---|
| `~/TradingCharts/monitor/zones.json`, `weekplan.json` | Market Desk |
| `~/TradingCharts/live/live_bars.json` | the live feed |
| `~/TradingCharts/monitor/state.json`, `alerts.jsonl`, `monitor.log` | this monitor |
| `~/.sfp-monitor/config.json` (Telegram and GitHub keys, readable by you only) | the setup |

## Notices
Besides the confirmed-setup alert, two short notices go to the same places (Mac, Telegram, Claude), once each:
- **Price entered a watched zone**, once per cycle, with when the running candle closes. It is not a confirmation.
- **High-impact news in 30 minutes** for a market with a zone still being watched. Events at the same time share one notice.

A notice more than 10 minutes old is dropped, not sent late.

## Perps
A watched perp (stocks, crypto and the other `HL:` markets) isn't in the live feed file. `perp_bars.py` reads its candles from the same sources as the chart (`marketdata/`: crypto from Binance, the rest from Hyperliquid), every 30 seconds, only while its zone is being watched. It doesn't need the cTrader feed. No account or key. The perps your chart draws from the cTrader files (Nasdaq 100, S&P 500, Dow, gold, WTI, FX) are watched on those same cTrader candles, and a perp follows the news of its cTrader market.

## Alerts
- **Mac notification** and **Telegram** (instant).
- **Claude in Claude Duet:** a comment on one open pull request in your **private** alerts repository. It carries the alert, the last 12 candles, your week plan for the asset and the week's news, and it wakes Claude to brief you. The setup refuses a public repository.
- **Claude at once (optional):** run **Set up Claude Wake-up.command** once with the Fire URL and token of your Claude scheduled task "Market Desk zone alert". Each alert then starts that task with the alert, the candles, your week plan and the news in it. It replaces the GitHub comment.
- A channel that fails is retried every minute, up to 20 times, without repeating channels that already worked.

## Set up
1. Run **Set up cTrader Live Feed.command** if the live feed isn't running yet.
2. Run **Set up Zone Monitor.command**, paste your Telegram bot token (from @BotFather), and optionally your alerts repository, pull request number and a fine-grained token for that repository only. It sends a test alert and starts the monitor.

## Tests
`python3 -m unittest discover -s tests/monitor -v` runs on simulated feeds and covers the 11 cases in the spec, plus incomplete candles, missing 15m candles, pause, invalidate, reset, news unavailable and channel retries.
