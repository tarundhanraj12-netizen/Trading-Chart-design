#!/bin/bash
# Market Desk installer. It comes inside the Market Desk zip; run it from there:
#   bash ~/Downloads/Market\ Desk/install.sh          (or double-click "Install Market Desk.command")
# Installs or updates Market Desk in ~/Market Desk and ~/Applications/Market Desk.app, from the files next to it.
# Needs no internet. Safe to run again: it replaces program files only. It never reads, changes or removes your
# journal (~/Market Desk/data), your price files (~/TradingCharts), or saved keys (~/.sfp-openapi, ~/.sfp-monitor,
# ~/.market-desk-connector). It changes no settings; the live feed, zone monitor and connector each have their own
# setup, which you run when you want them.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)/payload"
D="${MD_HOME:-$HOME/Market Desk}"
A="${MD_APP:-$HOME/Applications/Market Desk.app}"
LA="$HOME/Library/LaunchAgents"
[ -f "$SRC/VERSION" ] || { echo "The payload folder is missing. Unzip the whole Market Desk zip and run install.sh from inside it."; exit 1; }
V="$(cat "$SRC/VERSION")"
command -v python3 >/dev/null || { echo "python3 is missing: run  xcode-select --install  then run this again."; exit 1; }

echo "Installing Market Desk $V in $D"
mkdir -p "$D/app" "$D/data"
pkill -f "$D/server.py" 2>/dev/null || true          # the app's own small server; it restarts when you open the app

put() {  # put SOURCE DEST: copy one program file, through a temporary name so a half copy never replaces a good one
  mkdir -p "$(dirname "$2")"; cp "$1" "$2.new"; mv -f "$2.new" "$2"
}
put "$SRC/app/index.html" "$D/app/index.html"
put "$SRC/app/lwc.js" "$D/app/lwc.js"
put "$SRC/app/LICENSE-lightweight-charts.txt" "$D/app/LICENSE-lightweight-charts.txt"
put "$SRC/server.py" "$D/server.py"
put "$SRC/Open Market Desk.command" "$D/Open Market Desk.command"

# The parts that run in the background. Their code goes next to the app; their settings stay where they are.
CHANGED=""
for f in live-feed/openapi/live_feed.py "live-feed/Set up cTrader Live Feed.command" \
         monitor/zone_engine.py monitor/zone_monitor.py "monitor/Set up Zone Monitor.command" monitor/README.md \
         connector/market_desk_mcp.py "connector/Set up Claude Connector.command" connector/README.md \
         cbot/JournalExporter.cs; do
  if [ -f "$D/$f" ] && cmp -s "$SRC/$f" "$D/$f"; then continue; fi
  [ -f "$D/$f" ] && CHANGED="$CHANGED ${f%%/*}"
  put "$SRC/$f" "$D/$f"
done
chmod +x "$D"/*.command "$D"/*/*.command

# A background part already running from ~/Market Desk picks up its new code after a restart.
# One running from somewhere else (an older copy) is left alone and listed below.
OLDER=""
for pair in "com.sfpjournal.livefeed:live-feed:live_feed.py" "com.sfpjournal.zonemonitor:monitor:zone_monitor.py" \
            "com.sfpjournal.mdconnector:connector:market_desk_mcp.py"; do
  label="${pair%%:*}"; rest="${pair#*:}"; part="${rest%%:*}"; script="${rest#*:}"
  [ -f "$LA/$label.plist" ] || continue
  runs="$(grep -o "<string>[^<]*$script</string>" "$LA/$label.plist" | head -1 | sed 's#</*string>##g')"
  [ -n "$runs" ] || continue
  case "$runs" in
    "$D/"*) if echo "$CHANGED" | grep -qw "$part"; then
              launchctl kickstart -k "gui/$(id -u)/$label" >/dev/null 2>&1 && echo "Restarted the $part with its new code." || true
            fi ;;
    *) cmp -s "$runs" "$SRC/$( [ "$part" = live-feed ] && echo live-feed/openapi || echo "$part")/$script" || OLDER="$OLDER
  - the $part runs an older copy from $runs" ;;
  esac
done

# Market Desk.app in ~/Applications: starts the server if needed and opens the app in its own window
# (Chrome, Edge or Brave in app mode, with its own profile; otherwise the default browser)
rm -rf "$A"; mkdir -p "$A/Contents/MacOS" "$A/Contents/Resources"
cp "$SRC/icon/MarketDesk.icns" "$A/Contents/Resources/AppIcon.icns"
cat > "$A/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>Market Desk</string>
  <key>CFBundleDisplayName</key><string>Market Desk</string>
  <key>CFBundleIdentifier</key><string>com.sfpjournal.marketdesk</string>
  <key>CFBundleExecutable</key><string>MarketDesk</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$V</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
</dict></plist>
PLIST
cat > "$A/Contents/MacOS/MarketDesk" <<APP
#!/bin/bash
D="$D"; URL="http://127.0.0.1:8765/"
APP
cat >> "$A/Contents/MacOS/MarketDesk" <<'APP'
if ! curl -fs -o /dev/null "$URL"; then
  nohup /usr/bin/env python3 -I "$D/server.py" >> "$D/data/server.log" 2>&1 &
  for i in $(seq 1 20); do sleep 0.3; curl -fs -o /dev/null "$URL" && break; done
fi
for B in "Google Chrome" "Microsoft Edge" "Brave Browser"; do
  if open -Ra "$B" 2>/dev/null; then open -na "$B" --args --app="$URL" --user-data-dir="$D/data/window" --no-first-run; exit 0; fi
done
open "$URL"
APP
chmod +x "$A/Contents/MacOS/MarketDesk"
# Files copied out of a downloaded zip carry the download mark, which makes macOS refuse to open the setup files
# with a double-click. Take it off the files this installer just put in place, and nothing else.
xattr -dr com.apple.quarantine "$D/app" "$D/server.py" "$D"/*.command "$D/live-feed" "$D/monitor" "$D/connector" "$D/cbot" "$A" 2>/dev/null || true
touch "$A"   # so Finder and the Dock pick up the icon
echo "$V" > "$D/VERSION"

echo
echo "Done. Market Desk $V is in your Applications folder, and its files are in $D."
[ -n "$OLDER" ] && { echo "Left alone (still working):$OLDER"
  echo "  To switch one to the new copy, double-click its Set up file in $D; your saved keys are kept (press Return on each line)."; }
[ -f "$LA/com.sfpjournal.livefeed.plist" ] || echo "Next, for live prices: double-click 'Set up cTrader Live Feed' in $D/live-feed (needs your own cTrader Open API keys)."
echo "Optional: zone alerts ($D/monitor) and the Claude connector ($D/connector) each have a Set up file and a README."
[ -n "$MD_NO_OPEN" ] || open "$A"
