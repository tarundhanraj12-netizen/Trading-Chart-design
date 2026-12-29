#!/bin/bash
# Copies Market Desk's files from this Mac to the cloud server, and checks that every file arrived whole
# (server kit, 24 Dec 2026). Run it on the Mac, in Terminal:
#
#   bash copy-from-mac.sh root@SERVER_IP              copy and put in place (the server's services pause for a moment)
#   bash copy-from-mac.sh root@SERVER_IP --dry-run    only gather the files and show the counts; nothing is sent
#   bash copy-from-mac.sh root@SERVER_IP --no-history a fast switch-over copy: without the price history databases
#                                                     (TradingCharts/history) and the price files (data_live); the
#                                                     server keeps the ones it has
#   bash copy-from-mac.sh root@SERVER_IP --with-keys  also copy your cTrader keys and Telegram/Claude alert settings,
#                                                     straight from file to file over SSH (you don't retype them)
#
# What it copies (whatever exists): your journal and its cTrader import list, the price files (data_live), the news and
# earnings calendars, the zone monitor's zones, week plan, state and alert history, the price history databases (copied
# safely with sqlite3 even while the live feed writes), and your Studies board folder.
# Nothing on the Mac is changed or deleted. Safe to run again: the last run wins. That includes the server's journal,
# zones and Studies: the Mac's replace them (the server keeps its earlier copies in /home/marketdesk/.before-copy). Run it once more just before the
# switch-over, after closing the Market Desk window on the Mac, so the server has your newest journal.
# The Mac's own files: ~/Market Desk/data, ~/TradingCharts, your journal folder (settings: folder, default ~/SFP Journal).
set -eu
T="${1:-}"; shift || true
DRY=0; KEYS=0; HIST=1
for a in ${1+"$@"}; do case "$a" in --dry-run) DRY=1 ;; --with-keys) KEYS=1 ;; --no-history) HIST=0 ;; *) echo "Unknown option $a"; exit 1 ;; esac; done
case "$T" in *@*) ;; *) echo "Usage: bash copy-from-mac.sh root@SERVER_IP [--dry-run] [--with-keys] [--no-history]"; exit 1 ;; esac
command -v python3 >/dev/null || { echo "python3 is missing (xcode-select --install)."; exit 1; }

W=$(mktemp -d /tmp/md-copy.XXXXXX)
S="$W/home"
trap 'rm -rf "$W"' EXIT
mkdir -p "$S"

echo "Checking the server..."
ssh -o ConnectTimeout=15 "$T" 'test -x /usr/local/bin/mdesk && cat /opt/market-desk/current/server/lib/verify_copy.py' > "$W/verify_copy.py" \
  || { echo "Couldn't reach Market Desk on $T over SSH (has setup.sh run there?)."; exit 1; }

put() {   # put RELATIVE_PATH: copy one file or folder from the Mac's home into the staging folder, if it exists
  local rel="$1"
  [ -e "$HOME/$rel" ] || return 0
  mkdir -p "$S/$(dirname "$rel")"
  if [ -d "$HOME/$rel" ]; then rsync -a --exclude '.DS_Store' "$HOME/$rel/" "$S/$rel/"; else cp -p "$HOME/$rel" "$S/$rel"; fi
  echo "  $rel"
}

echo "Gathering files on this Mac:"
put "Market Desk/data/journal-data.json"
put "Market Desk/data/ctrader-imported.json"
[ $HIST = 1 ] && put "TradingCharts/data_live"
put "TradingCharts/forexfactory_calendar_ET.csv"
put "TradingCharts/earnings_calendar_ET.csv"
for f in zones.json weekplan.json state.json alerts.jsonl; do put "TradingCharts/monitor/$f"; done
[ $HIST = 1 ] || echo "  (price history and price files skipped: --no-history)"
if [ $HIST = 1 ] && [ -d "$HOME/TradingCharts/history" ]; then
  mkdir -p "$S/TradingCharts/history"
  for db in "$HOME"/TradingCharts/history/*.db; do
    [ -f "$db" ] || continue
    sqlite3 "$db" ".backup '$S/TradingCharts/history/$(basename "$db")'"   # a consistent copy even while it's being written
    echo "  TradingCharts/history/$(basename "$db")"
  done
fi
# the journal folder (Studies board, notes and pictures) as the journal's settings name it
JF=$(python3 -I - "$HOME/Market Desk/data/journal-data.json" "$HOME" <<'PY'
import json, os, sys
try:
    s = json.load(open(sys.argv[1], encoding="utf-8")).get("settings/app") or {}
except Exception:
    s = {}
f = str(s.get("folder") or "~/SFP Journal").rstrip("/")
home = sys.argv[2]
f = home + f[1:] if f.startswith("~") else f
print(os.path.relpath(f, home) if (f + "/").startswith(home + "/") else "OUTSIDE:" + f)
PY
)
case "$JF" in
  OUTSIDE:*) echo "  (your journal folder ${JF#OUTSIDE:} is outside your home folder, so it wasn't copied: move it under your home first)" ;;
  *) put "$JF/studies" ;;
esac
if [ $KEYS = 1 ]; then
  put ".sfp-openapi/credentials.json"
  put ".sfp-monitor/config.json"
fi

python3 -I "$W/verify_copy.py" manifest "$S" > "$W/manifest.json"
python3 -I - "$W/manifest.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
print("\n%d files, %.1f MB. What's in them:" % (len(m["files"]), sum(f["size"] for f in m["files"].values()) / 1e6))
for k, v in sorted(m["counts"].items()):
    print("  %-70s %s" % (k, v))
PY
[ $DRY = 1 ] && { echo; echo "Dry run: nothing was sent."; exit 0; }

echo; echo "Sending to $T..."
R=$(ssh "$T" 'd=$(mktemp -d /var/tmp/md-incoming.XXXXXX) && chmod 700 "$d" && echo "$d"')
rsync -a "$S/" "$T:$R/home/"
scp -q "$W/manifest.json" "$T:$R/manifest.json"
echo "Checking every file on the server and putting them in place..."
ssh -t "$T" "mdesk install-copy '$R/home' '$R/manifest.json' '$HOME' && rm -rf '$R'"
echo; echo "Done. On the server, run  mdesk status  to see Market Desk running with your files."
