#!/bin/bash
# Market Desk: start Claude the moment a watched zone confirms (24 Dec 2026).
# Asks for the Fire URL and token of your Claude scheduled task, sends a test, saves them on this Mac only, restarts the monitor.
cd "$(dirname "$0")"
if /usr/bin/python3 zone_monitor.py --setup-claude; then
  launchctl kickstart -k "gui/$(id -u)/com.sfpjournal.zonemonitor" && echo "The zone monitor restarted and will use it from now on."
fi
read -r -p "Press Return to close"
