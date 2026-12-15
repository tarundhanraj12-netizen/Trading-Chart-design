#!/usr/bin/env bash
# run_all.sh <app.html> <label>: render into /home/claude/work/out/<label>, compare with out/base, lint CSS against base.html.
set -u
H="$(cd "$(dirname "$0")" && pwd)"; W="${MD_WORK:-/home/claude/work}"
APP="$(realpath "$1")"; L="$2"; OUT="$W/out/$L"
[ -d "$W/out/base" ] || { echo "no baseline: run: node $H/render.js $W/base.html $W/out/base"; exit 2; }
rm -rf "$OUT"; cd "$H"
echo "== render $APP -> $OUT"; node render.js "$APP" "$OUT" || { echo "RESULT: FAIL (render crashed)"; exit 1; }
echo "== compare vs base"; node compare.js "$W/out/base" "$OUT" > "$OUT.compare.txt"; C=$?
grep -E "FAIL|WARN|REVIEW|info|compare:" "$OUT.compare.txt" | head -80
echo "== csslint vs base.html"; node csslint.js "$W/base.html" "$APP" > "$OUT.csslint.txt"; S=$?
grep -E "FAIL|WARN|csslint:|CSS rules" "$OUT.csslint.txt" | head -60
echo "(full logs: $OUT.compare.txt  $OUT.csslint.txt)"
if [ $C -eq 0 ] && [ $S -eq 0 ]; then echo "RESULT: PASS"; else echo "RESULT: FAIL (compare=$C csslint=$S)"; exit 1; fi
