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
- Prices come from `~/TradingCharts` (the live feed and the price files), as in the other runtimes. The zone monitor's alert
  links open `http://127.0.0.1:8765/#watch=<zone>`, which is this app.
