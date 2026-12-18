# Market Desk on a Mac (no Claude app needed)

One command installs Market Desk in `~/Market Desk` and opens it at http://127.0.0.1:8765:

```
curl -fsSL https://raw.githubusercontent.com/tarundhanraj12-netizen/Trading-Chart-design/main/mac-app/install.sh | bash
```

After that, open **Market Desk** from `~/Applications` (Spotlight finds it; drag it to the Dock to keep it there). It opens in its own window when Chrome, Edge or Brave is installed, and in your browser otherwise. **Open Market Desk** in `~/Market Desk` does the same. Run the command again to update; your journal stays.

- `server.py` (standard library) serves the app built from `app/market-desk.html` with `local-app/shim.js`, and stands in for
  Claude's storage and file access. It listens on 127.0.0.1 only, accepts writes only with the app's `X-SFP` header, and reads
  and writes files only inside your home folder.
- Your journal is `~/Market Desk/data/journal-data.json`, with one copy a day in `data/backups/` before the day's first change.
- Trades you close in cTrader come into the Journal by themselves (T-40). The live feed reads the account's deal history every
  5 minutes and writes the closed trades of the last 21 days to `~/TradingCharts/live/trades.json`; `server.py` adds each new
  one as a journal trade within 30 seconds, and an open app shows it within another 30. Positions of one market and side that
  were open at the same time (a scale-in) are one trade. Entry, exit, time and the net result in the account currency are
  filled in; stop and R are left for you. A trade is added once: edits stay, a deleted one stays deleted
  (`data/ctrader-imported.json` lists what was added), and a trade you already logged by hand on the same day, market and side
  isn't added twice.
- Prices come from `~/TradingCharts` (the live feed and the price files), as in the other runtimes. The zone monitor's alert
  links open `http://127.0.0.1:8765/#watch=<zone>`, which is this app.
