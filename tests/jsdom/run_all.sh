#!/usr/bin/env bash
# run_all.sh <app.html> <label>: render into /home/claude/work/out/<label>, compare with out/base, lint CSS against base.html,
# and run calendar_list.js against the old Calendar (MD_CAL_OLD, default $MD_WORK/cal-old.html taken from commit 6f162a4).
set -u
H="$(cd "$(dirname "$0")" && pwd)"; W="${MD_WORK:-/home/claude/work}"
APP="$(realpath "$1")"; L="$2"; OUT="$W/out/$L"
[ -d "$W/out/base" ] || { echo "no baseline: run: node $H/render.js $W/base.html $W/out/base"; exit 2; }
rm -rf "$OUT"; cd "$H"
echo "== render $APP -> $OUT"; node render.js "$APP" "$OUT" || { echo "RESULT: FAIL (render crashed)"; exit 1; }
echo "== compare vs base"; node compare.js "$W/out/base" "$OUT" > "$OUT.compare.txt"; C=$?
grep -E "FAIL|WARN|REVIEW|info|compare:" "$OUT.compare.txt" | head -80
echo "== csslint vs base.html"; node csslint.js "$W/base.html" "$APP" > "$OUT.csslint.txt"; S=$?
grep -E "FAIL|WARN|csslint:|CSS rules|CALENDAR LIST|M11 block|M11W block|M11 removed|M12 block|M13 block|M14 block|M15 block|M16 block|M17 block|M18 block|M20 block|M22 block" "$OUT.csslint.txt" | head -60
# the Calendar tab's own checks (M10c): rows and Be active windows against the Calendar before the reading list (the M10b app, 6f162a4)
OLD="${MD_CAL_OLD:-$W/cal-old.html}"
[ -f "$OLD" ] || git -C "$H" show 6f162a4:app/market-desk.html > "$OLD" 2>/dev/null || { rm -f "$OLD"; echo "no old Calendar: set MD_CAL_OLD"; }
echo "== calendar_list vs $(basename "$OLD")"; K=1
if [ -f "$OLD" ]; then node calendar_list.js "$APP" "$OLD" > "$OUT.calendar.txt"; K=$?; grep -E "FAIL|CRASH|passed" "$OUT.calendar.txt" | head -30; fi
echo "(full logs: $OUT.compare.txt  $OUT.csslint.txt  $OUT.calendar.txt)"
if [ $C -eq 0 ] && [ $S -eq 0 ] && [ $K -eq 0 ]; then echo "RESULT: PASS"; else echo "RESULT: FAIL (compare=$C csslint=$S calendar=$K)"; exit 1; fi
