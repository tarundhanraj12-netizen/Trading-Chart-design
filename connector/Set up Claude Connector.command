#!/bin/bash
# Market Desk connector for Claude: set it up and keep it running (17 Dec 2026).
# 1) asks for the connector's public address (https://..., from Tailscale Funnel or your server) and a passcode
#    that you choose for Claude's sign-in (saved only as a hash, in ~/.market-desk-connector, readable by you only)
# 2) installs a background job that starts when you log in and restarts itself if it stops
# The connector reads Market Desk's files on this Mac. It never trades and never sees your cTrader keys.
cd "$(dirname "$0")"
DIR="$(pwd)"
PY="$(command -v python3)"
SCRIPT="$DIR/market_desk_mcp.py"
LOGD="$HOME/.market-desk-connector"
LOGF="$LOGD/connector.log"
PL="$HOME/Library/LaunchAgents/com.sfpjournal.mdconnector.plist"
mkdir -p "$LOGD" "$HOME/Library/LaunchAgents"; chmod 700 "$LOGD"

if [ -z "$PY" ]; then echo "python3 not found."; read -r -p "Press Return to close"; exit 1; fi
launchctl unload "$PL" 2>/dev/null   # stop a running connector while setting up

# Tailscale Funnel: if Tailscale is installed and signed in, give this Mac its public https address
# (https://<mac>.<tailnet>.ts.net, port 443) forwarding to the connector. The first time, Tailscale shows a
# link to approve Funnel for your tailnet. It keeps running after restarts (--bg).
TS="$(command -v tailscale)"
[ -z "$TS" ] && [ -x /Applications/Tailscale.app/Contents/MacOS/Tailscale ] && TS=/Applications/Tailscale.app/Contents/MacOS/Tailscale
if [ -n "$TS" ]; then
  NAME="$("$TS" status --json 2>/dev/null | "$PY" -I -c 'import json,sys; print(json.load(sys.stdin)["Self"]["DNSName"].rstrip("."))' 2>/dev/null)"
  if [ -n "$NAME" ]; then
    echo "Turning on Tailscale Funnel for $NAME ..."
    if "$TS" funnel --bg --https=443 http://127.0.0.1:8766; then
      export MDC_PUBLIC_URL="https://$NAME"
    else
      echo "Funnel didn't turn on. Approve Funnel at the link above if Tailscale showed one, then run this again."
    fi
  else
    echo "Tailscale is installed but not signed in. Open Tailscale, sign in, then run this again."
  fi
else
  echo "Tailscale isn't installed, so type your public address yourself (or install Tailscale and run this again)."
fi

"$PY" -I "$SCRIPT" --setup || { read -r -p "Setup stopped. Press Return to close"; exit 1; }

cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.sfpjournal.mdconnector</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>-I</string><string>$SCRIPT</string></array>
  <key>WorkingDirectory</key><string>$DIR</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>20</integer>
  <key>StandardOutPath</key><string>$LOGF</string>
  <key>StandardErrorPath</key><string>$LOGF</string>
</dict></plist>
PLIST
launchctl load "$PL"
sleep 3
echo
if curl -fs -o /dev/null http://127.0.0.1:8766/; then
  echo "The connector is running on this Mac. It starts by itself when you log in."
else
  echo "Installed, but the connector isn't answering yet. Check the log below."
fi
echo "Log: $LOGF"
tail -n 5 "$LOGF" 2>/dev/null
echo
echo "To stop it:   launchctl unload \"$PL\""
echo "To start it:  launchctl load \"$PL\""
read -r -p "Press Return to close"
