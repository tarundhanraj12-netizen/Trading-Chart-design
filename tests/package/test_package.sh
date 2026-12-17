#!/bin/bash
# Tests the Market Desk zip: build, install into a made-up home (fresh and over an earlier install), and the tidy script.
# Runs on Linux or macOS with stand-ins for launchctl, xattr, open and pkill, so nothing on this machine changes.
#   tests/package/test_package.sh     (needs LWC_JS + LWC_LICENSE, or npm)
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
PASS=0; FAIL=0
ok() { if eval "$2"; then PASS=$((PASS+1)); else FAIL=$((FAIL+1)); echo "FAIL: $1"; fi; }

# stand-ins
mkdir -p "$W/bin"
for c in launchctl xattr open pkill; do printf '#!/bin/bash\necho "%s $*" >> "$STUBLOG"\n' "$c" > "$W/bin/$c"; chmod +x "$W/bin/$c"; done
export PATH="$W/bin:$PATH" STUBLOG="$W/stub.log"; : > "$STUBLOG"

MD_VERSION=t1 "$ROOT/package/build.sh" "$W/out" >/dev/null || { echo "FAIL: build"; exit 1; }
Z="$W/out/Market-Desk-t1.zip"
ok "zip built" '[ -s "$Z" ]'
(cd "$W" && unzip -q "$Z")
K="$W/Market Desk"
ok "no data or key files in zip" '! unzip -l "$Z" | grep -E "\.(json|csv|jsonl|log|pem|key)$"'
ok "manifest matches payload" '(cd "$K/payload" && sha256sum -c --quiet MANIFEST.sha256)'
ok "app titled Market Desk" 'grep -q "<title>Market Desk</title>" "$K/payload/app/index.html"'
ok "app uses local chart library" 'grep -q "s.src=\"lwc.js\"" "$K/payload/app/index.html" && ! grep -q "unpkg.com/lightweight-charts" "$K/payload/app/index.html"'
ok "setup files executable" '[ -x "$K/install.sh" ] && [ -x "$K/payload/live-feed/Set up cTrader Live Feed.command" ] && [ -x "$K/payload/monitor/Set up Zone Monitor.command" ]'
ok "no name of a person in the read-me" '! grep -qi tarun "$K/READ ME FIRST.txt"'

# 1) fresh install
H1="$W/h1"; mkdir -p "$H1"
HOME="$H1" MD_NO_OPEN=1 bash "$K/install.sh" > "$W/i1.log" 2>&1; rc=$?
ok "fresh install exits 0" '[ $rc = 0 ]'
D="$H1/Market Desk"
ok "fresh: app files" '[ -s "$D/app/index.html" ] && [ -s "$D/app/lwc.js" ] && [ -s "$D/server.py" ] && [ -x "$D/Open Market Desk.command" ]'
ok "fresh: parts" '[ -f "$D/live-feed/openapi/live_feed.py" ] && [ -f "$D/monitor/zone_monitor.py" ] && [ -f "$D/connector/market_desk_mcp.py" ] && [ -f "$D/cbot/JournalExporter.cs" ]'
ok "fresh: app bundle" '[ -x "$H1/Applications/Market Desk.app/Contents/MacOS/MarketDesk" ] && grep -q "<string>t1</string>" "$H1/Applications/Market Desk.app/Contents/Info.plist" && [ -s "$H1/Applications/Market Desk.app/Contents/Resources/AppIcon.icns" ]'
ok "fresh: launcher points at this home" 'grep -q "D=\"$D\"" "$H1/Applications/Market Desk.app/Contents/MacOS/MarketDesk"'
ok "fresh: suggests live feed setup" 'grep -q "Set up cTrader Live Feed" "$W/i1.log"'
ok "fresh: no background job touched" '! grep -q "^launchctl" "$STUBLOG"'
ok "fresh: server.py serves the built page" 'python3 -I -c "import ast,sys;ast.parse(open(sys.argv[1]).read())" "$D/server.py"'

# 2) over an earlier install, like Tarun's Mac: journal, old build folder, monitor + connector in ~/Market Desk,
#    live feed from ~/TradingCharts/openapi
H2="$W/h2"; D="$H2/Market Desk"; TC="$H2/TradingCharts"; LA="$H2/Library/LaunchAgents"
mkdir -p "$D/data/backups" "$D/build" "$D/monitor" "$D/connector" "$TC/openapi" "$TC/live" "$TC/data_live" "$TC/monitor" "$LA" "$H2/.sfp-openapi"
echo '{"weeks/2026-12-14":{"start":"2026-12-14"}}' > "$D/data/journal-data.json"; cp "$D/data/journal-data.json" "$D/data/backups/sfp.json"
echo '{"zones":[]}' > "$TC/monitor/zones.json"; echo 'a,b' > "$TC/data_live/EURUSD_15m_ET.csv"; echo '{}' > "$H2/.sfp-openapi/credentials.json"
for f in market-desk.html shim.js build_local.py; do echo old > "$D/build/$f"; done
echo "# old SFP Journal monitor" > "$D/monitor/zone_monitor.py"; cp "$K/payload/connector/market_desk_mcp.py" "$D/connector/"
echo "# old SFP Journal live feed" > "$TC/openapi/live_feed.py"
mk() { printf '<plist><dict><key>Label</key><string>%s</string><key>ProgramArguments</key><array><string>/usr/bin/python3</string><string>%s</string></array></dict></plist>\n' "$1" "$2" > "$LA/$1.plist"; }
mk com.sfpjournal.livefeed "$TC/openapi/live_feed.py"; mk com.sfpjournal.zonemonitor "$D/monitor/zone_monitor.py"; mk com.sfpjournal.mdconnector "$D/connector/market_desk_mcp.py"
before="$( (cd "$H2" && find "Market Desk/data" TradingCharts .sfp-openapi -type f -exec sha256sum {} +) | sort)"
: > "$STUBLOG"
HOME="$H2" MD_NO_OPEN=1 bash "$K/install.sh" > "$W/i2.log" 2>&1; rc=$?
ok "update exits 0" '[ $rc = 0 ]'
after="$( (cd "$H2" && find "Market Desk/data" TradingCharts .sfp-openapi -type f -exec sha256sum {} +) | sort)"
ok "update: journal, prices, zones and keys unchanged" '[ "$before" = "$after" ]'
ok "update: monitor code replaced and restarted" 'cmp -s "$D/monitor/zone_monitor.py" "$K/payload/monitor/zone_monitor.py" && grep -q "kickstart -k gui/.*/com.sfpjournal.zonemonitor" "$STUBLOG"'
ok "update: unchanged connector not restarted" '! grep -q mdconnector "$STUBLOG"'
ok "update: live feed from elsewhere left alone and named" '[ "$(cat "$TC/openapi/live_feed.py")" = "# old SFP Journal live feed" ] && grep -q "live-feed runs an older copy from $TC/openapi/live_feed.py" "$W/i2.log" && ! grep -q livefeed "$STUBLOG"'
ok "update: no live feed setup nag when it runs" '! grep -q "for live prices" "$W/i2.log"'
ok "update: LaunchAgents unchanged" '[ "$(grep -c . "$LA/com.sfpjournal.livefeed.plist")" = 1 ]'
ok "update: second run changes nothing" ': > "$STUBLOG"; HOME="$H2" MD_NO_OPEN=1 bash "$K/install.sh" >/dev/null 2>&1 && ! grep -q kickstart "$STUBLOG"'

# 3) tidy
T="$K/Tidy Market Desk leftovers.command"
mkdir -p "$H2/Downloads/other" "$D/monitor/__pycache__" "$H2/SFP Journal"
echo "partial" > "$D/server.py.new"
printf '#!/bin/bash\n# Installs Market Desk on this Mac\n' > "$H2/Downloads/install.sh"
printf '#!/bin/bash\n# some other program\n' > "$H2/Downloads/other/install.sh"
echo zip > "$H2/Downloads/Market-Desk-old.zip"
echo "# SFP Journal live feed copy" > "$H2/Downloads/live_feed.py"
echo "x" > "$H2/SFP Journal/journal.html"
mk com.sfpjournal.oldjob "$H2/gone/old_job.py"
HOME="$H2" bash "$T" --list > "$W/t1.log" 2>&1
ok "tidy lists build folder" 'grep -q "~/Market Desk/build " "$W/t1.log"'
ok "tidy lists half download" 'grep -q "server.py.new" "$W/t1.log"'
ok "tidy lists cache" 'grep -q "monitor/__pycache__" "$W/t1.log"'
ok "tidy lists our loose files" 'grep -q "Downloads/install.sh " "$W/t1.log" && grep -q "Downloads/live_feed.py" "$W/t1.log" && grep -q "Market-Desk-old.zip" "$W/t1.log"'
ok "tidy lists broken job" 'grep -q "com.sfpjournal.oldjob.plist" "$W/t1.log"'
ok "tidy skips others' files" '! grep -q "other/install.sh" "$W/t1.log"'
ok "tidy skips live feed in use" '! grep -q "TradingCharts/openapi" "$W/t1.log"'
ok "tidy skips journal, prices, keys, old journal folder" '! grep -E "data/|data_live|\.sfp-openapi|zones\.json|SFP Journal/" "$W/t1.log" && grep -q "Left alone: ~/SFP Journal" "$W/t1.log"'
cp -R "$K" "$H2/Downloads/Market Desk"; cp -R "$K" "$H2/Downloads/Market Desk old"
HOME="$H2" bash "$H2/Downloads/Market Desk/Tidy Market Desk leftovers.command" --list > "$W/t0.log" 2>&1
ok "tidy skips the package folder it runs from, lists an older one" '! grep -q "Downloads/Market Desk  (" "$W/t0.log" && grep -q "Downloads/Market Desk old  (unzipped" "$W/t0.log"'
rm -rf "$H2/Downloads/Market Desk" "$H2/Downloads/Market Desk old"
ok "tidy skips live jobs" '! grep -E "com.sfpjournal.(livefeed|zonemonitor|mdconnector)" "$W/t1.log"'
n=$(grep -cE "^ *[0-9]+\. " "$W/t1.log")
ok "tidy lists exactly 7" '[ "$n" = 7 ]'
echo no | HOME="$H2" bash "$T" > /dev/null 2>&1
ok "tidy without a terminal moves nothing" '[ -d "$D/build" ] && [ -f "$H2/Downloads/install.sh" ]'
: > "$STUBLOG"
if command -v script >/dev/null && script -qec true /dev/null >/dev/null 2>&1; then
  printf 'no\n' | HOME="$H2" MD_TRASH="$W/trash" script -qec "bash \"$T\"" /dev/null > "$W/t2.log" 2>&1
  ok "tidy: answer no moves nothing" '[ -d "$D/build" ] && grep -q "Nothing moved" "$W/t2.log"'
  printf 'yes\n' | HOME="$H2" MD_TRASH="$W/trash" script -qec "bash \"$T\"" /dev/null > "$W/t3.log" 2>&1
  ok "tidy: yes moves the 7 to the Trash" '[ ! -e "$D/build" ] && [ ! -e "$H2/Downloads/install.sh" ] && [ ! -e "$LA/com.sfpjournal.oldjob.plist" ] && [ "$(ls -A "$W/trash" | wc -l)" = 7 ]'
  ok "tidy: broken job stopped first" 'grep -q "com.sfpjournal.oldjob" "$STUBLOG"'
  after2="$( (cd "$H2" && find "Market Desk/data" TradingCharts .sfp-openapi -type f -exec sha256sum {} +) | sort)"
  ok "tidy: journal, prices, zones, keys, live jobs untouched" '[ "$before" = "$after2" ] && [ -f "$LA/com.sfpjournal.livefeed.plist" ] && [ -f "$H2/Downloads/other/install.sh" ] && [ -f "$H2/SFP Journal/journal.html" ]'
  ok "tidy: app still installed" '[ -s "$D/app/index.html" ] && [ -f "$D/monitor/zone_monitor.py" ]'
else
  echo "(skipped the yes/no runs: no 'script' command for a terminal)"
fi

echo "package tests: $PASS passed, $FAIL failed"
[ "$FAIL" = 0 ]
