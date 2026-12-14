#!/bin/bash
# SFP Journal: set up the cTrader Open API live feed (14 Dec 2026).
# 1) asks for your Open API keys (typed here, saved only on this Mac in ~/.sfp-openapi, readable by you only)
# 2) tests the connection
# 3) installs a background job that starts when you log in and restarts itself if it stops
cd "$(dirname "$0")"
DIR="$(pwd)"
PY="$(command -v python3)"
SCRIPT="$DIR/openapi/live_feed.py"
LOGF="$HOME/TradingCharts/live/live_feed.log"
PL="$HOME/Library/LaunchAgents/com.sfpjournal.livefeed.plist"
mkdir -p "$HOME/TradingCharts/live" "$HOME/Library/LaunchAgents"

if [ -z "$PY" ]; then echo "python3 not found."; read -r -p "Press Return to close"; exit 1; fi
launchctl unload "$PL" 2>/dev/null   # stop a running feed while setting up

if ! "$PY" "$SCRIPT" --setup; then
  echo; echo "Setup did not finish. Nothing was installed."
  read -r -p "Press Return to close"; exit 1
fi

cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.sfpjournal.livefeed</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>$SCRIPT</string></array>
  <key>WorkingDirectory</key><string>$DIR/openapi</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>20</integer>
  <key>StandardOutPath</key><string>$LOGF</string>
  <key>StandardErrorPath</key><string>$LOGF</string>
</dict></plist>
PLIST
launchctl load "$PL"
sleep 8
echo
if [ -f "$HOME/TradingCharts/live/live.json" ] && [ $(( $(date +%s) - $(stat -f %m "$HOME/TradingCharts/live/live.json") )) -lt 15 ]; then
  echo "The live feed is running. It starts by itself when you log in."
else
  echo "Installed, but no prices yet (market closed, or check the log below)."
fi
echo "Log: $LOGF"
tail -n 5 "$LOGF" 2>/dev/null
echo
echo "To stop it:   launchctl unload \"$PL\""
echo "To start it:  launchctl load \"$PL\""
read -r -p "Press Return to close"
