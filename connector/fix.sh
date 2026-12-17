#!/bin/bash
# Market Desk connector: check and fix everything in one go, then print the address to paste into Claude.
#   curl -fsSL https://raw.githubusercontent.com/tarundhanraj12-netizen/Trading-Chart-design/main/connector/fix.sh | bash
# 1) downloads the latest connector into ~/Market Desk/connector
# 2) keeps your passcode if you set one; asks for one only the first time
# 3) runs the connector as a background job that starts at login and restarts itself
# 4) points Tailscale Funnel (public https, port 443) at the connector on 127.0.0.1:8766
# 5) checks the connector on this Mac and at its public address
# Never reads or changes Market Desk's journal, your price files or cTrader.
REF="${MDC_REF:-main}"
B="https://raw.githubusercontent.com/tarundhanraj12-netizen/Trading-Chart-design/$REF/connector"
D="$HOME/Market Desk/connector"
CD="$HOME/.market-desk-connector"; CONF="$CD/config.json"; LOG="$CD/fix.log"
PL="$HOME/Library/LaunchAgents/com.sfpjournal.mdconnector.plist"
PORT=8766
mkdir -p "$D" "$CD" "$HOME/Library/LaunchAgents"; chmod 700 "$CD"
: > "$LOG"
say() { echo "$*"; }
fail() { echo; echo "NOT DONE: $*"; echo "(details: $LOG)"; exit 1; }
step() { printf '%s ... ' "$*"; }
ok() { echo "ok"; }

PY="$(command -v python3)"; [ -n "$PY" ] || fail "python3 is missing. Run  xcode-select --install , then run this again."

step "Downloading the connector"
curl -fsSL "$B/market_desk_mcp.py" -o "$D/market_desk_mcp.py.new" >>"$LOG" 2>&1 && mv "$D/market_desk_mcp.py.new" "$D/market_desk_mcp.py" \
  || fail "couldn't download the connector. Check the internet connection and run this again."
curl -fsSL "$B/Set%20up%20Claude%20Connector.command" -o "$D/Set up Claude Connector.command" >>"$LOG" 2>&1 && chmod +x "$D/Set up Claude Connector.command"
ok

step "Finding Tailscale"
TS="$(command -v tailscale)"
[ -z "$TS" ] && [ -x /Applications/Tailscale.app/Contents/MacOS/Tailscale ] && TS=/Applications/Tailscale.app/Contents/MacOS/Tailscale
[ -n "$TS" ] || fail "Tailscale isn't installed. Install the Tailscale app for Mac, sign in, then run this again."
ST="$("$TS" status --json 2>>"$LOG")"
NAME="$(printf '%s' "$ST" | "$PY" -I -c 'import json,sys; j=json.load(sys.stdin); print(j["Self"]["DNSName"].rstrip(".") if j.get("BackendState")=="Running" else "")' 2>>"$LOG")"
[ -n "$NAME" ] || fail "Tailscale is installed but not connected. Open Tailscale from the menu bar, sign in or switch it on, then run this again."
URL="https://$NAME"
ok

# passcode: keep it if set; otherwise ask once (reads from the keyboard even when run through curl | bash)
HAS_PASS="$("$PY" -I -c 'import json,sys; print("yes" if json.load(open(sys.argv[1])).get("pass") else "")' "$CONF" 2>/dev/null)"
if [ -z "$HAS_PASS" ]; then
  echo "First time: choose a passcode for Claude's sign-in (at least 10 characters). Press Return at the address question."
  MDC_PUBLIC_URL="$URL" "$PY" -I "$D/market_desk_mcp.py" --setup < /dev/tty || fail "the passcode wasn't saved. Run this again."
else
  step "Keeping your passcode, setting the address to $URL"
  "$PY" -I - "$CONF" "$URL" "$PORT" >>"$LOG" 2>&1 <<'PYX' || fail "couldn't update the connector's settings."
import json, os, sys
p, u, port = sys.argv[1], sys.argv[2], int(sys.argv[3])
c = json.load(open(p)); c["public_url"] = u; c["port"] = port
t = p + ".tmp"
with open(os.open(t, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump(c, f, indent=1)
os.replace(t, p)
PYX
  ok
fi

step "Starting the connector in the background"
launchctl unload "$PL" >>"$LOG" 2>&1
pkill -f "market_desk_mcp.py" >>"$LOG" 2>&1
cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.sfpjournal.mdconnector</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>-I</string><string>$D/market_desk_mcp.py</string></array>
  <key>WorkingDirectory</key><string>$D</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>20</integer>
  <key>StandardOutPath</key><string>$CD/connector.log</string>
  <key>StandardErrorPath</key><string>$CD/connector.log</string>
</dict></plist>
PLIST
launchctl load "$PL" >>"$LOG" 2>&1
UP=""
for i in $(seq 1 20); do sleep 0.5; curl -fs "http://127.0.0.1:$PORT/" >/dev/null 2>&1 && { UP=1; break; }; done
if [ -z "$UP" ]; then
  tail -n 5 "$CD/connector.log" >>"$LOG" 2>/dev/null
  if lsof -nP -iTCP:$PORT -sTCP:LISTEN >>"$LOG" 2>&1; then fail "another program is using port $PORT, so the connector can't start."; fi
  fail "the connector didn't start. Its last lines are in $CD/connector.log"
fi
ok

step "Pointing Tailscale Funnel at the connector"
echo
"$TS" funnel --bg --https=443 "http://127.0.0.1:$PORT" 2>&1 | tee -a "$LOG"
"$TS" funnel status 2>>"$LOG" | tee -a "$LOG" | grep -q "127.0.0.1:$PORT" \
  || fail "Funnel didn't turn on. If Tailscale printed a link above, open it to allow Funnel, then run this again."
ok

step "Checking the connector on this Mac"
CODE="$(curl -s -o /dev/null -w '%{http_code}' -X POST -H 'Content-Type: application/json' -d '{}' "http://127.0.0.1:$PORT/mcp")"
[ "$CODE" = "401" ] || fail "the connector answered $CODE on this Mac instead of asking for sign-in."
ok

step "Checking the public address (can take a minute the first time)"
PUB=""
for i in $(seq 1 12); do
  CODE="$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 -X POST -H 'Content-Type: application/json' -d '{}' "$URL/mcp")"
  [ "$CODE" = "401" ] && { PUB=1; break; }
  echo "public try $i: $CODE" >>"$LOG"; sleep 5
done
[ -n "$PUB" ] || fail "the public address $URL doesn't reach the connector yet. Wait a minute and run this again."
RES="$(curl -s --max-time 10 "$URL/.well-known/oauth-protected-resource/mcp")"
printf '%s' "$RES" | grep -q "\"$URL/mcp\"" || fail "the public address answers, but the connector reports a different address: $RES"
ok

echo
echo "All working. In Claude Duet: Settings > Plugins > Add custom connector"
echo "  Name: Market Desk"
echo "  URL:  $URL/mcp"
echo "Then sign in with your passcode."
