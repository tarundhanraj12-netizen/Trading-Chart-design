#!/bin/bash
# Builds the Market Desk zip that someone installs on a Mac with one command. Runs on macOS or Linux.
#   package/build.sh [OUT_DIR]        (default: dist/)  ->  OUT_DIR/Market-Desk-<version>.zip
# Needs python3, zip, and the chart library: LWC_JS=/path/to/lightweight-charts.standalone.production.js and
# LWC_LICENSE=/path/to/LICENSE, or npm (it fetches lightweight-charts 4.1.3 from the npm registry and checks its hash).
# The zip holds program files only: no journal, prices, keys, settings or anything from this Mac.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$ROOT/dist}"; mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
LWC_SHA=0c146b9bfbc6e5f19da1a0de876dae43023c332d5157d82f7575f9b7653ee519   # lightweight-charts 4.1.3 standalone production
V="${MD_VERSION:-$(date -u +%Y.%m.%d)-$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo local)}"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
S="$T/Market Desk"; P="$S/payload"
mkdir -p "$P/app" "$P/icon" "$P/live-feed/openapi" "$P/monitor" "$P/connector" "$P/cbot"

if [ -z "${LWC_JS:-}" ]; then
  (cd "$T" && npm pack --silent lightweight-charts@4.1.3 >/dev/null && mkdir lwc && tar -xzf lightweight-charts-4.1.3.tgz -C lwc)
  LWC_JS="$T/lwc/package/dist/lightweight-charts.standalone.production.js"; LWC_LICENSE="$T/lwc/package/LICENSE"
fi
echo "$LWC_SHA  $LWC_JS" | sha256sum -c --quiet - 2>/dev/null || echo "$LWC_SHA  $LWC_JS" | shasum -a 256 -c --quiet -
cp "$LWC_JS" "$P/app/lwc.js"; cp "$LWC_LICENSE" "$P/app/LICENSE-lightweight-charts.txt"

# The app page, built for the Mac's local server (storage and file access through server.py), titled Market Desk
python3 -I "$ROOT/local-app/build_local.py" "$ROOT/app/market-desk.html" "$ROOT/local-app/shim.js" "$T/index.html" >/dev/null
python3 -I - "$T/index.html" "$P/app/index.html" <<'PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
a = "<title>SFP Journal (local)</title>"
assert s.count(a) == 1, "title not found"
open(sys.argv[2], "w", encoding="utf-8").write(s.replace(a, "<title>Market Desk</title>"))
PY

cp "$ROOT/mac-app/server.py" "$ROOT/mac-app/Open Market Desk.command" "$P/"
cp "$ROOT/mac-app/icon/MarketDesk.icns" "$P/icon/"
cp "$ROOT/live-feed/live_feed.py" "$P/live-feed/openapi/"
cp "$ROOT/live-feed/Set up cTrader Live Feed.command" "$P/live-feed/"
cp "$ROOT/monitor/zone_engine.py" "$ROOT/monitor/zone_monitor.py" "$ROOT/monitor/Set up Zone Monitor.command" "$ROOT/monitor/README.md" "$P/monitor/"
cp "$ROOT/connector/market_desk_mcp.py" "$ROOT/connector/Set up Claude Connector.command" "$ROOT/connector/README.md" "$P/connector/"
cp "$ROOT/cbot/JournalExporter.cs" "$P/cbot/"
echo "$V" > "$P/VERSION"

cp "$ROOT/package/install.sh" "$S/install.sh"
cp "$ROOT/package/tidy-mac.sh" "$S/Tidy Market Desk leftovers.command"
cp "$ROOT/package/READ ME FIRST.txt" "$S/READ ME FIRST.txt"
printf '#!/bin/bash\ncd "$(dirname "$0")" && bash ./install.sh\nread -r -p "Press Return to close"\n' > "$S/Install Market Desk.command"
chmod 755 "$S/install.sh" "$S"/*.command "$P"/*.command "$P"/*/*.command
chmod 644 "$S/READ ME FIRST.txt"

# Nothing personal or secret goes out: no data files, no keys, no tokens
if find "$S" \( -name '*.json' -o -name '*.csv' -o -name '*.jsonl' -o -name '*.log' -o -name '*.pem' -o -name '*.key' -o -name '.env*' -o -name '.DS_Store' \) | grep -q .; then
  echo "Refusing to build: a data or key file is in the package"; exit 1; fi
if grep -rIl -E '(ghp_|github_pat_|sk-ant-|xox[bp]-|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|[0-9]{8,10}:AA[A-Za-z0-9_-]{30,})' "$S" | grep -q .; then
  echo "Refusing to build: something that looks like a key or token is in the package"; exit 1; fi

(cd "$P" && find . -type f ! -name MANIFEST.sha256 -print0 | sort -z | xargs -0 sha256sum > MANIFEST.sha256 2>/dev/null \
  || find . -type f ! -name MANIFEST.sha256 -print0 | sort -z | xargs -0 shasum -a 256 > MANIFEST.sha256)
Z="$OUT/Market-Desk-$V.zip"; rm -f "$Z"
(cd "$T" && TZ=UTC find "Market Desk" -exec touch -t 202601010000 {} + && zip -qrX "$Z" "Market Desk")
echo "$Z"
