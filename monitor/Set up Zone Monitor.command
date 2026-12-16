#!/bin/bash
# Market Desk zone monitor: set up alerts and start the background monitor (16 Dec 2026).
# 1) asks for your Telegram bot token and, optionally, your private alerts repository on GitHub
#    (typed here, saved only on this Mac in ~/.sfp-monitor, readable by you only) and sends a test alert
# 2) installs a background job that starts when you log in and restarts itself if it stops
# Needs the live feed running (Set up cTrader Live Feed.command). Reads prices only: no orders, no broker access.
cd "$(dirname "$0")"
DIR="$(pwd)"
PY="$(command -v python3)"
SCRIPT="$DIR/zone_monitor.py"
OUTD="$HOME/TradingCharts/monitor"
LOGF="$OUTD/monitor.log"
PL="$HOME/Library/LaunchAgents/com.sfpjournal.zonemonitor.plist"
mkdir -p "$OUTD" "$HOME/Library/LaunchAgents"

if [ -z "$PY" ]; then echo "python3 not found."; read -r -p "Press Return to close"; exit 1; fi
launchctl unload "$PL" 2>/dev/null   # stop a running monitor while setting up

"$PY" "$SCRIPT" --setup

cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.sfpjournal.zonemonitor</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>$SCRIPT</string></array>
  <key>WorkingDirectory</key><string>$DIR</string>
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
if [ -f "$OUTD/state.json" ] && [ $(( $(date +%s) - $(stat -f %m "$OUTD/state.json") )) -lt 30 ]; then
  echo "The zone monitor is running. It starts by itself when you log in."
else
  echo "Installed, but the monitor has not written its status yet. Check the log below."
fi
echo "Log: $LOGF"
tail -n 5 "$LOGF" 2>/dev/null
echo
echo "To stop it:   launchctl unload \"$PL\""
echo "To start it:  launchctl load \"$PL\""
read -r -p "Press Return to close"
