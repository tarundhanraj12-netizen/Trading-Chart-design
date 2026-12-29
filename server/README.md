# Market Desk on a cloud server

This folder runs Market Desk on a small Ubuntu 24.04 server (planned: DigitalOcean, Bangalore), so the app, the live
feed, the zone monitor and Claude's connector keep running with the Mac off. Nothing here changes how Market Desk runs
on the Mac: `mac-app/install.sh` and the Mac's background jobs stay as they are, and the Mac can stay as the backup.

## What runs where on the server

The server copies the Mac's layout, under the `marketdesk` account, so every program finds its files where it does on
the Mac and none of them needed changing:

| Mac | Server |
|---|---|
| `~/Market Desk/server.py`, `app/`, `marketdata/` | the same paths in `/home/marketdesk`, linked to the version in `/opt/market-desk/current` |
| `~/Market Desk/data/journal-data.json` (+ daily copies) | the same |
| `~/TradingCharts/` (live feed, price files, calendars, monitor, history) | the same |
| `~/SFP Journal/studies/` (Studies board) | the same |
| `~/.sfp-openapi/credentials.json` (cTrader keys) | the same, typed in with `mdesk keys feed` |
| `~/.sfp-monitor/config.json` (Telegram, Claude alert task) | the same, typed in with `mdesk keys alerts` / `mdesk keys claude` |
| `~/.market-desk-connector/` (connector passcode, Claude's sign-in) | the same, set with `mdesk keys connector` |
| LaunchAgents | systemd services `market-desk-app`, `-login`, `-feed`, `-monitor`, `-connector`: each restarts 5 to 20 s after a crash and starts at boot |
| Tailscale / ngrok public link | Caddy: two https names with free certificates that renew themselves |

The app's web address has a login in front of it (`login/md_login.py`): a password page, a signed cookie that lasts 60
days per browser, five wrong tries lock it for 15 minutes. The connector's address has its own passcode sign-in, as today.
The firewall lets in only SSH, http (for certificates) and https.

## The two web addresses

`MD_APP_HOST` (the app) and `MD_CONNECTOR_HOST` (Claude's connector) in `/etc/market-desk/market-desk.env`. Caddy reads
them on every deploy. The connector's address is what Claude's connector is set to, so pick it once and keep it.

- **Free, nothing to buy (setup's default):** `desk.<ip>.sslip.io` and `mcp.<ip>.sslip.io`, with the server's IP written
  with dashes (`desk.139-59-10-20.sslip.io`). sslip.io answers those names with the IP inside them, so they need no account.
  They stay the same through restarts, reboots and updates. They change only if the server's IP changes, which on
  DigitalOcean happens only if the server is destroyed and made again. If Let's Encrypt ever refuses an sslip.io name
  (it limits certificates per domain), Caddy can fall back to a second provider; setting `MD_ACME_EMAIL` helps that.
- **Your own domain (sturdier, a small yearly cost):** two A records, `desk.yourdomain` and `mcp.yourdomain`, pointing
  at the server's IP, then set both names in the env file and run `mdesk deploy`. The names then survive even a rebuilt
  server: point the records at the new IP.

To move from the free names to your own domain later: set the new names, `mdesk deploy`, run `mdesk keys connector` so
the connector knows its new address, and reconnect Claude's connector to `https://<new name>/mcp`.

## Commands (`mdesk help`)

| | |
|---|---|
| `mdesk status` | services, the version running, and the health check |
| `mdesk deploy [REF]` | update to the latest `main` (or a branch, tag or commit) |
| `mdesk rollback` | back to the version before |
| `mdesk logs feed -f` | follow one log (app, login, feed, monitor, connector, health, caddy) |
| `mdesk password` / `mdesk sign-out` | the app's login |
| `mdesk keys feed\|alerts\|claude\|connector` | type keys in, on the server only |
| `mdesk doctor` | can the server reach cTrader, Hyperliquid, Binance, Telegram and the rest; do the names point here |
| `mdesk crash-test` | kills each service and checks it comes back by itself |
| `mdesk backup` | a dated backup now (one runs daily at 22:00 UTC, 14 kept in `/home/marketdesk/backups`) |

## Updates after Claude Code changes

Work as now: Claude Code makes a change in the repository, you check it on the Mac, it's merged into `main`. Then:

```
ssh root@SERVER_IP mdesk deploy
```

That fetches `main`, makes a new version folder, builds the app page the way the Mac install does, runs the quick tests
(monitor, connector, market data, Mac app, this kit: about 20 seconds), switches to the new version, restarts the
services and waits for them to settle. If anything isn't healthy within 90 seconds it switches back to the version
before by itself and tells you on Telegram. Your data is never touched by a deploy; the last 4 versions are kept.
`mdesk deploy some-branch` tries a branch before it's merged, and `mdesk rollback` goes back.

A deploy restarts the live feed and the monitor, which takes a few seconds. Prefer deploying outside the London
(02:00 to 05:00 ET) and New York (07:00 to 10:00 ET) sessions.

If a future feature needs something installed beyond standard Python (for example a headless browser), it goes in
`server/extras/<name>.sh` and is switched on with `MD_EXTRAS=<name>`; see `extras/README.md`. Off by default.

## Health and alerts

Every minute `lib/health.py` checks the services, the local and public addresses (the app must ask for the login),
certificate days, fresh prices while the forex market is open (New York hours), the monitor's status file, the cTrader
token's days left and the disk. A problem seen twice in a row sends one Telegram message (the monitor's bot unless
`MD_TELEGRAM_*` is set), and another when it's fixed. Each run also pings Healthchecks.io (`HC_PING_URL`), or sends it
a failure with the problems; if the whole server stops, the pings stop and Healthchecks.io tells you.

Healthchecks.io: make a free account, add a check with **Period 1 minute** and **Grace 5 minutes**, and paste its ping
URL into setup (or into `HC_PING_URL`, then `mdesk deploy`).

## Using only the server app

The Mac app and the server app don't sync. To use only the server, with the Mac as the backup, follow
"Use the server app only" in [`mac-app/README.md`](../mac-app/README.md). The last copy up is:

```
bash server/copy-from-mac.sh root@SERVER_IP --no-history
```

`--no-history` sends the journal, drawings, the monitor's zones, week plan, state and alerts, the calendars and Studies,
and leaves the server's price history and price files as they are. It replaces the server's journal, zones and Studies
with the Mac's (the earlier ones are kept in `/home/marketdesk/.before-copy/`).

## Keys and secrets

Nothing secret is in this repository. `market-desk.env` (root only) holds the addresses, the Healthchecks.io URL and
optional Telegram override. The cTrader keys stay in the feed's own `credentials.json` because the feed rewrites that
file when it renews the access token; an env file couldn't take the new token. Telegram and the Claude alert task stay
in the monitor's own config for the same reason they do on the Mac. All of them are readable only by `marketdesk`.

One caution while the Mac and the server both run the live feed with the same cTrader keys: when the access token is
renewed (3 days before it runs out), the refresh token can be used only once, so the other copy can lose access at its
next renewal. `mdesk health` shows the days left. If the Mac's feed must keep running for longer than that, give the
server its own token from the cTrader Open API page.

## Files here

| | |
|---|---|
| `setup.sh` | first-time server setup |
| `mdesk` | the command above |
| `copy-from-mac.sh` | run on the Mac: copies your files up and checks each one; `--no-history` skips the price history and price files (a fast switch-over copy) |
| `Caddyfile.template` | https, login in front of the app, the connector's address |
| `systemd/` | the services and timers |
| `login/md_login.py` | the app's login page |
| `lib/health.py`, `lib/doctor.py`, `lib/render.py`, `lib/verify_copy.py` | health check, network check, settings, copy check |
| `market-desk.env.example` | the settings file, with every value explained |
| `extras/` | optional install steps, none by default |

Tests: `python3 -m unittest discover -s tests/server -v`.
