#!/bin/bash
# Market Desk: chart pictures for the Claude connector (24 Dec 2026, CP1). Optional, and off until you switch it on.
#
# Installs Playwright and a headless Chromium in their own folder (~/.market-desk-connector/pictures-venv and
# pictures-browsers), nothing system-wide except, on Linux, the libraries Chromium needs (apt, with sudo). Then it draws
# one test picture of your chart and asks whether to switch the tool on.
#
#   bash setup_chart_pictures.sh              install, test, ask before switching on
#   bash setup_chart_pictures.sh --update     for an update script: refresh an existing install; does nothing if
#                                             chart pictures were never installed, and never switches them on or off
#   bash setup_chart_pictures.sh --install    install or refresh only: no apt step, no test, no question (the cloud
#                                             server's server/extras/chart-pictures.sh runs it this way, after its own apt step)
#
# Run it as the same user the connector runs as, from the folder that holds market_desk_mcp.py, with Market Desk running.
# It never switches chart pictures on by itself: only your "y" here, or  python3 market_desk_mcp.py --pictures on.
set -euo pipefail
PW_VERSION="1.66.1"                     # pinned: change it here, then run --update
HERE="$(cd "$(dirname "$0")" && pwd)"
CD="${MDC_CONF:-$HOME/.market-desk-connector}"
V="$CD/pictures-venv"
BR="$CD/pictures-browsers"
MDC="$HERE/market_desk_mcp.py"
stop() { echo "$*" >&2; exit 1; }
[ -f "$MDC" ] && [ -f "$HERE/chart_pictures.py" ] && [ -f "$HERE/chart_picture.py" ] || stop "Run this from the connector folder (market_desk_mcp.py, chart_pictures.py and chart_picture.py must be next to it)."

UPDATE=0; ONLY=0
case "${1:-}" in --update) UPDATE=1 ;; --install) ONLY=1 ;; "") ;; *) stop "Unknown option ${1}: use --update or --install, or nothing." ;; esac
if [ "$UPDATE" = 1 ] && [ ! -x "$V/bin/python" ]; then
  echo "Chart pictures aren't installed here: nothing to update."; exit 0
fi

mkdir -p "$CD"; chmod 700 "$CD"
if [ ! -x "$V/bin/python" ]; then
  echo "Making a separate Python for chart pictures in $V ..."
  if ! python3 -m venv "$V" 2>/dev/null; then
    rm -rf "$V"
    [ "$(uname)" = "Linux" ] && [ "$ONLY" = 0 ] || stop "python3 couldn't make a separate environment (python3 -m venv)."
    echo "Installing python3-venv (needs your password for sudo) ..."
    sudo apt-get install -y python3-venv >/dev/null
    python3 -m venv "$V"
  fi
fi
echo "Installing Playwright $PW_VERSION ..."
"$V/bin/python" -m pip install -q --disable-pip-version-check "playwright==$PW_VERSION"

CHANNEL=""
if [ "$(uname)" = "Darwin" ] && [ -d "/Applications/Google Chrome.app" ]; then
  CHANNEL="chrome"                      # a Mac uses the Google Chrome it already has: no browser download
  echo "Using the installed Google Chrome."
else
  if [ "$(uname)" = "Linux" ] && [ "$ONLY" = 0 ]; then
    echo "Installing the libraries Chromium needs (apt; needs your password for sudo) ..."
    sudo "$V/bin/python" -m playwright install-deps chromium >/dev/null
  fi
  echo "Installing headless Chromium into $BR ..."
  PLAYWRIGHT_BROWSERS_PATH="$BR" "$V/bin/python" -m playwright install --only-shell chromium
fi

# remember where it is, keeping the on/off switch as it was (off for a new install)
"$V/bin/python" -I - "$CD/pictures.json" "$V/bin/python" "$BR" "$CHANNEL" <<'PY'
import json, os, sys
p, py, br, ch = sys.argv[1:5]
try:
    s = json.load(open(p))
except (OSError, ValueError):
    s = {}
s.update(python=py, browsers=br, channel=ch)
s.setdefault("on", False)
fd = os.open(p + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w") as f:
    json.dump(s, f, indent=1)
os.replace(p + ".tmp", p)
PY

[ "$ONLY" = 1 ] && { echo "Chart pictures installed (the switch is unchanged)."; exit 0; }
echo "Drawing a test picture of your chart ..."
if ! python3 -I "$MDC" --pictures test; then
  if [ "$UPDATE" = 1 ]; then echo "(The test picture didn't work just now; the switch is unchanged.)"; exit 0; fi
  echo "The test picture didn't work, so chart pictures stay off. Is Market Desk running on this machine?"
  exit 1
fi
[ "$UPDATE" = 1 ] && { python3 -I "$MDC" --pictures status; exit 0; }
A=""; read -r -p "Switch chart pictures on for Claude now? [y/N] " A || true
if [ "$A" = "y" ] || [ "$A" = "Y" ]; then
  python3 -I "$MDC" --pictures on
  echo "In Claude, the Market Desk connector shows get_chart_picture after it reconnects (Settings > Plugins, or start a new chat)."
else
  echo "Left off. Switch on later with:  python3 \"$MDC\" --pictures on"
fi
