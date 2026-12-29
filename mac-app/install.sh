#!/bin/bash
# Installs Market Desk on this Mac in ~/Market Desk, then opens it. Safe to run again: it updates the app and keeps your journal.
#   curl -fsSL https://raw.githubusercontent.com/tarundhanraj12-netizen/Trading-Chart-design/main/mac-app/install.sh | bash
set -e
REF="${MD_REF:-main}"
B="https://raw.githubusercontent.com/tarundhanraj12-netizen/Trading-Chart-design/$REF"
D="$HOME/Market Desk"
command -v python3 >/dev/null || { echo "python3 is missing: install the Xcode command line tools (xcode-select --install), then run this again."; exit 1; }
mkdir -p "$D/app" "$D/data" "$D/build"
echo "Downloading Market Desk..."
curl -fsSL "$B/app/market-desk.html" -o "$D/build/market-desk.html"
curl -fsSL "$B/local-app/shim.js" -o "$D/build/shim.js"
curl -fsSL "$B/local-app/build_local.py" -o "$D/build/build_local.py"
curl -fsSL "$B/mac-app/server.py" -o "$D/server.py.new" && mv "$D/server.py.new" "$D/server.py"
mkdir -p "$D/marketdata"   # perps for the Chart tab (T-49, T-53), price history for Replay (T-54)
for F in __init__.py hyperliquid.py binance.py perps.py markets.py candle_store.py; do curl -fsSL "$B/marketdata/$F" -o "$D/marketdata/$F.new" && mv "$D/marketdata/$F.new" "$D/marketdata/$F"; done
curl -fsSL "$B/mac-app/Open%20Market%20Desk.command" -o "$D/Open Market Desk.command"
# "use the server app only" (README): the switch and the backup copy; the choice itself (server-url) is kept
for F in use-server.sh pull-backup.sh; do curl -fsSL "$B/mac-app/$F" -o "$D/$F.new" && mv "$D/$F.new" "$D/$F" || echo "($F not downloaded; the app works without it)"; done
[ -s "$D/app/lwc.js" ] || curl -fsSL "https://unpkg.com/lightweight-charts@4.1.3/dist/lightweight-charts.standalone.production.js" -o "$D/app/lwc.js"
python3 -I "$D/build/build_local.py" "$D/build/market-desk.html" "$D/build/shim.js" "$D/app/index.html" >/dev/null
chmod +x "$D/Open Market Desk.command"
# restart the server so it serves the new version
pkill -f "$D/server.py" 2>/dev/null || true
# wait for the old server to stop (a server left from an older copy that holds the port is stopped too, if it is Market Desk's)
for i in $(seq 1 20); do curl -fs -o /dev/null http://127.0.0.1:8765/ || break; sleep 0.3; done
for P in $(lsof -ti tcp:8765 -sTCP:LISTEN 2>/dev/null); do ps -o command= -p "$P" | grep -q "server.py" && kill "$P" 2>/dev/null; done
# Market Desk.app in ~/Applications: starts the server if needed and opens the app in its own window
# (Chrome, Edge or Brave in app mode, with its own profile; otherwise the default browser)
A="$HOME/Applications/Market Desk.app"
rm -rf "$A"; mkdir -p "$A/Contents/MacOS" "$A/Contents/Resources"
curl -fsSL "$B/mac-app/icon/MarketDesk.icns" -o "$A/Contents/Resources/AppIcon.icns" || echo "(icon not downloaded; the app works without it)"
cat > "$A/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>Market Desk</string>
  <key>CFBundleDisplayName</key><string>Market Desk</string>
  <key>CFBundleIdentifier</key><string>com.sfpjournal.marketdesk</string>
  <key>CFBundleExecutable</key><string>MarketDesk</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>1.0</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
</dict></plist>
PLIST
cat > "$A/Contents/MacOS/MarketDesk" <<'APP'
#!/bin/bash
D="$HOME/Market Desk"; URL="http://127.0.0.1:8765/"
# server-choice: with an address in server-url (use-server.sh), open the server's app instead of this Mac's
S="$(head -n 1 "$D/server-url" 2>/dev/null)"
case "$S" in https://*)
  case "$0" in *.command) ;; *)
    for B in "Google Chrome" "Microsoft Edge" "Brave Browser"; do
      if open -Ra "$B" 2>/dev/null; then open -na "$B" --args --app="$S" --user-data-dir="$D/data/window" --no-first-run; exit 0; fi
    done ;;
  esac
  open "$S"; exit 0 ;;
esac
# server-choice end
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
touch "$A"   # so Finder and the Dock pick up the icon
[ -s "$D/server-url" ] && echo "This Mac opens the server app: $(head -n 1 "$D/server-url")  (to go back: bash \"$D/use-server.sh\" --off)"
echo "Installed: Market Desk is in your Applications folder (Finder > Go > Home > Applications), and the app files are in $D"
open "$A"
