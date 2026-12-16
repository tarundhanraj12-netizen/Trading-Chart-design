#!/bin/bash
# M2 extra run: new M2 checks (scan, geom/S/U4, U5 audit) + the older R scripts (drawing tools, opacity 3A/3B, price scale, smoke).
# $1 candidate html, $2 label. Same fresh-server/reset pattern as run_m3m4.sh. Test home only.
set -uo pipefail
source "$(dirname "$0")/env.sh"
CAND=${1:?html}; TAG=${2:?label}; R=$OUT/runs/${TAG}_x; L=$R/run.log
[ -e "$R" ] && { echo "$R exists"; exit 1; }
mkdir -p "$R" "$OUT/m2" "$OUT/old/s1" "$OUT/old/draw"; : > "$L"
to(){ perl -e 'alarm shift; exec @ARGV' "$@"; }
fresh(){ bash "$H/stop.sh" >> "$L" || { echo stop refused | tee -a "$L"; exit 1; }
         bash "$H/reset.sh" >> "$L" || { echo reset refused | tee -a "$L"; exit 1; }
         bash "$H/srv.sh" >> "$L" || { echo server refused | tee -a "$L"; exit 1; }; }
run(){ fresh; echo "### $1" >> "$L"; local log=$R/$2.txt
       (cd "$OUT" && to 590 "$PY" -I "$H/t/$3" ${4:-} > "$log" 2>&1; echo "exit $?" >> "$log"); cat "$log" >> "$L"; }
echo "candidate $(shasum -a 256 "$CAND" | cut -c1-64) label $TAG $(date '+%F %T %Z')" >> "$L"
bash "$H/mkfh.sh" "$CAND" >> "$L" || exit 1
"$PY" -I "$H/t/m2/u5_audit.py" "$CAND" > $R/u5_audit.txt 2>&1; echo "u5 exit $?" >> $R/u5_audit.txt
run "scan: contrast + light surfaces, 9 tabs"        scan    m2/scan.py "$TAG"
run "G/S/U4 geometry, stored data, paint ink"        geom    m2/geom.py "$TAG"
run "test_draw (drawing tools)"                      test_draw old/test_draw.py
run "3A opacity s3a"                                 s3a     old/s3a.py
run "3A opacity s3b"                                 s3b     old/s3b.py
run "3A text/controls v3"                            v3      old/v3.py
run "3B layer sliders s3c"                           s3c     old/s3c.py
run "price scale s2"                                 s2      old/s2.py
run "price scale s2b"                                s2b     old/s2b.py
run "price scale s3"                                 s3      old/s3.py
run "smoke1"                                         smoke1  old/smoke1.py
bash "$H/stop.sh" >> "$L"; bash "$H/reset.sh" >> "$L"
mkdir -p "$R/shots"; cp "$OUT"/old/s1/*.png "$R/shots/" 2>/dev/null; mv "$OUT"/old/s1 "$R/old_s1" 2>/dev/null; mv "$OUT"/old/draw* "$R/" 2>/dev/null
cp "$OUT"/m2/*_${TAG}* "$R/" 2>/dev/null
echo "### END" >> "$L"; echo "done: $R"
