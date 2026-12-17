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
curl -fsSL "$B/mac-app/Open%20Market%20Desk.command" -o "$D/Open Market Desk.command"
[ -s "$D/app/lwc.js" ] || curl -fsSL "https://unpkg.com/lightweight-charts@4.1.3/dist/lightweight-charts.standalone.production.js" -o "$D/app/lwc.js"
python3 -I "$D/build/build_local.py" "$D/build/market-desk.html" "$D/build/shim.js" "$D/app/index.html" >/dev/null
chmod +x "$D/Open Market Desk.command"
# restart the server so it serves the new version
pkill -f "$D/server.py" 2>/dev/null || true
echo "Installed in $D"
open "$D/Open Market Desk.command"
