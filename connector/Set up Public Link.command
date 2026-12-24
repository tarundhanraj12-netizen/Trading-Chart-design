#!/bin/bash
# Market Desk: a public link for the Claude connector through ngrok (24 Dec 2026). Replaces Tailscale Funnel.
# Asks for your ngrok token (typed here, saved only on this Mac, readable by you only), starts the link now and at
# every login, checks it from the internet side, and only then moves the connector to the new address.
NG="$HOME/.local/bin/ngrok"
CD="$HOME/.market-desk-connector"
YML="$CD/ngrok.yml"
LOGF="$CD/ngrok.log"
LABEL="com.sfpjournal.publiclink"
PL="$HOME/Library/LaunchAgents/$LABEL.plist"
ME="gui/$(id -u)"
stop() { echo; echo "$1"; read -r -p "Press Return to close"; exit 1; }

[ -x "$NG" ] || stop "ngrok isn't installed at $NG."
[ -f "$CD/config.json" ] || stop "Run Set up Claude Connector.command first."
echo "Your token is in the ngrok dashboard under Your Authtoken. It stays hidden while you paste it."
read -r -s -p "Your ngrok token: " TOK; echo
TOK="$(printf %s "$TOK" | tr -d '[:space:]')"
printf %s "$TOK" | grep -Eq '^[A-Za-z0-9_]{20,}$' || stop "That doesn't look like a token. Nothing was changed."

(umask 077; printf 'version: "3"\nagent:\n  authtoken: %s\n' "$TOK" > "$YML"); chmod 600 "$YML"; unset TOK

# ngrok gives the account its own fixed domain: open the link once without naming one, and read which domain it got
echo; echo "Finding your ngrok domain..."
launchctl bootout "$ME/$LABEL" 2>/dev/null; sleep 1
: > "$LOGF"; chmod 600 "$LOGF"
"$NG" http 127.0.0.1:8766 --config="$YML" --log=stdout --log-level=info > "$LOGF" 2>&1 &
NP=$!
DOM=""
for i in 1 2 3 4 5 6 7 8 9 10; do
  sleep 2
  DOM="$(grep -oE 'url=https://[a-z0-9.-]+' "$LOGF" | head -1 | sed 's#url=https://##')"
  [ -n "$DOM" ] && break
  kill -0 $NP 2>/dev/null || break
done
kill $NP 2>/dev/null; wait $NP 2>/dev/null
if [ -z "$DOM" ]; then
  echo "What ngrok said:"; grep -oE 'ERR_NGROK_[0-9]+|err="[^"]{1,200}' "$LOGF" | sort -u | tail -5
  stop "ngrok didn't open a link, so the connector was left as it was. Tell Claude what is shown above."
fi
echo "Your domain: $DOM"
sleep 3
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$NG</string><string>http</string><string>127.0.0.1:8766</string><string>--url=https://$DOM</string><string>--config=$YML</string><string>--log=stdout</string><string>--log-level=warn</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>20</integer>
  <key>StandardOutPath</key><string>$LOGF</string>
  <key>StandardErrorPath</key><string>$LOGF</string>
</dict></plist>
PLIST
: > "$LOGF"; chmod 600 "$LOGF"
launchctl bootout "$ME/$LABEL" 2>/dev/null; sleep 1
launchctl bootstrap "$ME" "$PL" || stop "The link couldn't be started."
echo; echo "Starting the link..."
OK=""
for i in 1 2 3 4 5 6 7 8 9 10; do
  sleep 3
  curl -s -m 10 "https://$DOM/" | grep -q "Market Desk connector is running" && OK=1 && break
done
if [ -z "$OK" ]; then
  launchctl bootout "$ME/$LABEL" 2>/dev/null; rm -f "$PL"
  echo "What ngrok said:"; grep -oE 'ERR_NGROK_[0-9]+|err="[^"]{1,200}' "$LOGF" | sort -u | tail -5
  stop "The link didn't work, so the connector was left as it was. Tell Claude what is shown above."
fi
/usr/bin/python3 -I - "$CD/config.json" "https://$DOM" <<'PY' || stop "The connector's address couldn't be saved."
import json, os, sys
p, u = sys.argv[1:]
c = json.load(open(p)); c.setdefault("old_public_url", c.get("public_url")); c["public_url"] = u
fd = os.open(p + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w") as f: json.dump(c, f, indent=1)
os.replace(p + ".tmp", p)
PY
launchctl kickstart -k "$ME/com.sfpjournal.mdconnector"; sleep 4
if curl -s -m 10 "https://$DOM/.well-known/oauth-protected-resource/mcp" | grep -q "https://$DOM/mcp"; then
  echo; echo "It works, and it starts by itself when you log in. Add this address in Claude:"
  echo; echo "    https://$DOM/mcp"; echo
else
  echo "The link works but the connector didn't answer with its new address. Tell Claude."
fi
read -r -p "Press Return to close"
