#!/bin/bash
# Market Desk: tidy leftovers on this Mac.
# Lists files that earlier Market Desk installs and setup steps left behind and no longer use, then moves them to
# the Trash only if you type yes. Nothing is deleted for good: the Trash keeps them until you empty it.
#   bash "Tidy Market Desk leftovers.command"        (lists, then asks)
#   bash "Tidy Market Desk leftovers.command" --list (lists only)
# It never touches your journal (~/Market Desk/data), prices and live files (~/TradingCharts data_live, live,
# monitor), the news calendar, saved keys (~/.sfp-openapi, ~/.sfp-monitor, ~/.market-desk-connector), ~/SFP Journal,
# any .csv or .json file, or a program that a background job still runs.
H="$HOME"; D="$H/Market Desk"; TC="$H/TradingCharts"; LA="$H/Library/LaunchAgents"; A="$H/Applications/Market Desk.app"
TRASH="${MD_TRASH:-$H/.Trash}"
HERE="$(cd "$(dirname "$0")" && pwd)"
LIST="$(mktemp)"; USED="$(mktemp)"; trap 'rm -f "$LIST" "$USED"' EXIT
MARK='Market Desk|SFP Journal|sfpjournal'

# Programs the background jobs run right now: never offered
for p in "$LA"/com.sfpjournal.*.plist; do
  [ -f "$p" ] && grep -o '<string>/[^<]*</string>' "$p" | sed 's#</*string>##g' >> "$USED"
done

never() {  # 0 = must never be touched
  case "$1" in
    "$D/data"|"$D/data/"*|"$TC/data_live"*|"$TC/live"*|"$TC/monitor"*|"$TC"/*.csv|"$H/.sfp-"*|"$H/.market-desk-connector"*|"$H/SFP Journal"*) return 0 ;;
    *.csv|*.json|*.jsonl) return 0 ;;
    "$HERE"|"$HERE/"*) return 0 ;;
    "$D"|"$TC"|"$H"|"$A") return 0 ;;
  esac
  while IFS= read -r u; do
    [ -n "$u" ] || continue
    case "$u" in "$1"|"$1/"*) return 0 ;; esac
  done < "$USED"
  return 1
}
add() {  # add PATH WHY
  [ -e "$1" ] || return 0
  never "$1" && return 0
  cut -d'|' -f1 "$LIST" | grep -qxF "$1" && return 0
  printf '%s|%s\n' "$1" "$2" >> "$LIST"
}
ours() { grep -qE "$MARK" "$1" 2>/dev/null; }

# 1) Temporary build files from the old one-line install (the app is now built before it reaches your Mac)
if [ -d "$D/build" ]; then
  extra="$(find "$D/build" -mindepth 1 -maxdepth 1 ! -name market-desk.html ! -name shim.js ! -name build_local.py ! -name index.html ! -name .DS_Store | head -1)"
  [ -z "$extra" ] && add "$D/build" "temporary build files from an earlier install"
fi
# 2) Half-finished downloads and Python caches inside the Market Desk folders
if [ -d "$D" ]; then
  find "$D" -path "$D/data" -prune -o \( -name '*.new' -type f \) -print 2>/dev/null | while IFS= read -r f; do add "$f" "half-finished download"; done
  find "$D" -path "$D/data" -prune -o \( -name __pycache__ -type d \) -print 2>/dev/null | while IFS= read -r f; do add "$f" "Python cache (made again when needed)"; done
fi
[ -d "$TC/openapi/__pycache__" ] && add "$TC/openapi/__pycache__" "Python cache (made again when needed)"

# 3) Loose copies of Market Desk files in Downloads, Desktop, Documents and your home folder
for dir in "$H/Downloads" "$H/Desktop" "$H/Documents" "$H"; do
  [ -d "$dir" ] || continue
  depth=2; [ "$dir" = "$H" ] && depth=1
  find "$dir" -maxdepth "$depth" -type f \( -name install.sh -o -name fix.sh -o -name market_desk_mcp.py -o -name zone_monitor.py \
      -o -name zone_engine.py -o -name live_feed.py -o -name 'Set up Claude Connector*.command' -o -name 'Set up Zone Monitor*.command' \
      -o -name 'Set up cTrader Live Feed*.command' -o -name 'Open Market Desk*.command' -o -name 'market-desk*.html' -o -name shim.js \
      -o -name build_local.py -o -name server.py -o -name 'Install Market Desk*.command' \) 2>/dev/null |
    while IFS= read -r f; do ours "$f" && add "$f" "loose copy of a Market Desk file"; done
  find "$dir" -maxdepth "$depth" -type f -name 'Market-Desk-*.zip' 2>/dev/null | while IFS= read -r f; do add "$f" "Market Desk download (the app is installed)"; done
  find "$dir" -maxdepth "$depth" -type d -name 'Market Desk*' 2>/dev/null | while IFS= read -r f; do
    [ -f "$f/install.sh" ] && [ -f "$f/payload/VERSION" ] && add "$f" "unzipped Market Desk download (the app is installed)"; done
done

# 4) Older copies of the background parts that no background job runs any more
if [ -d "$TC/openapi" ]; then
  inuse=0; grep -q "^$TC/openapi/" "$USED" && inuse=1
  [ $inuse = 0 ] && [ -f "$TC/openapi/live_feed.py" ] && ours "$TC/openapi/live_feed.py" && add "$TC/openapi" "older live feed copy; the live feed now runs from elsewhere"
fi
for f in "$TC"/*.command; do [ -f "$f" ] && ours "$f" && ! grep -q "$TC/openapi" "$USED" && add "$f" "older setup file"; done
for f in "$H/Applications"/Market\ Desk\ *.app; do [ -x "$f/Contents/MacOS/MarketDesk" ] && add "$f" "duplicate Market Desk app"; done

# 5) Background jobs whose program no longer exists
for p in "$LA"/com.sfpjournal.*.plist; do
  [ -f "$p" ] || continue
  prog="$(grep -o '<string>/[^<]*\.py</string>' "$p" | head -1 | sed 's#</*string>##g')"
  [ -n "$prog" ] && [ ! -f "$prog" ] && printf '%s|%s\n' "$p" "background job whose program is gone (it is stopped first)" >> "$LIST"
done

N=$(grep -c . "$LIST")
echo "Market Desk tidy-up"
echo
if [ "$N" = 0 ]; then echo "Nothing to tidy: no Market Desk leftovers found."; exit 0; fi
i=0
while IFS='|' read -r f why; do
  i=$((i+1)); sz="$(du -sh "$f" 2>/dev/null | cut -f1)"
  printf '%2d. %s  (%s, %s)\n' "$i" "${f/#"$H"/\~}" "$why" "${sz:-?}"
done < "$LIST"
echo
[ -d "$H/SFP Journal" ] && echo "Left alone: ~/SFP Journal (your older journal folder; it may hold your trades)." && echo
[ "${1:-}" = "--list" ] && exit 0
[ -t 0 ] || { echo "(Listing only. Run this in Terminal to choose.)"; exit 0; }
printf 'Type yes to move these %s items to the Trash. Anything else leaves them: ' "$N"
read -r ans
[ "$ans" = "yes" ] || { echo "Nothing moved."; exit 0; }
mkdir -p "$TRASH"; moved=0
while IFS='|' read -r f why; do
  case "$f" in "$LA"/*.plist) launchctl bootout "gui/$(id -u)" "$f" >/dev/null 2>&1 || launchctl unload "$f" >/dev/null 2>&1 ;; esac
  b="$(basename "$f")"; t="$TRASH/$b"; [ -e "$t" ] && t="$TRASH/$b $(date +%H.%M.%S)-$moved"
  mv "$f" "$t" && moved=$((moved+1)) || echo "Couldn't move ${f/#"$H"/\~}"
done < "$LIST"
echo "Moved $moved items to the Trash. To bring one back, open the Trash and drag it out."
