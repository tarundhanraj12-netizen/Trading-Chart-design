#!/bin/bash
# M9 R+G regression run (browser test, test data). $1 candidate html, $2 label (base | cand). Same pattern as run_m3m4.sh / run_m2.sh.
set -uo pipefail
source "$(dirname "$0")/env.sh"
CAND=${1:?html}; TAG=${2:?label}; R=$OUT/runs/m9_$TAG; L=$R/run.log
[ -e "$R" ] && { echo "$R exists"; exit 1; }
rm -rf "$OUT/s1" "$OUT/m3" "$OUT/ux" "$OUT/m5"; mkdir -p "$R" "$OUT/s1" "$OUT/m3" "$OUT/ux" "$OUT/m5" "$OUT/old/s1" "$OUT/old/draw"; : > "$L"
to(){ perl -e 'alarm shift; exec @ARGV' "$@"; }
fresh(){ bash "$H/stop.sh" >> "$L" || { echo stop refused | tee -a "$L"; exit 1; }
         bash "$H/reset.sh" >> "$L" || { echo reset refused | tee -a "$L"; exit 1; }
         bash "$H/srv.sh" >> "$L" || { echo server refused | tee -a "$L"; exit 1; }; }
run(){ fresh; echo "### $1" >> "$L"; local log=$R/$2.txt
       (cd "$OUT" && to 590 "$PY" -I "$H/t9/t7/$3" ${4:-} > "$log" 2>&1; echo "exit $?" >> "$log"); cat "$log" >> "$L"; }
echo "candidate $(shasum -a 256 "$CAND" | cut -c1-64) label $TAG $(date '+%F %T %Z')" >> "$L"
bash "$H/mkfh.sh" "$CAND" >> "$L" || exit 1
run "V + Focus (layout)"                  layout  m5/layout.py "$TAG"
run "G geometry / S stored (geomfix)"     geom    m5/geomfix.py "$TAG cand"
run "mdtabs 9 tabs"                       mdtabs  m3/mdtabs.py
run "e2e placement"                       e2e     e2e.py "US500,EURUSD m15,h1,d1"
run "tf"                                  tf      tf.py "$TAG"
run "err"                                 err     err.py
run "empty"                               empty   empty.py
run "matrix 8 states (T1-T8 + T6 drwBar)" matrix m6/matrix.py "m9"
run "ctrl" ctrl ../t8/ctrl.py cand
run "rail every tool" rail ../t8/rail.py cand
run "M9 D (watch)" watch ../watch.py cand
run "M9 V (vwl)" vwl ../vwl.py cand
run "shots 9 tabs"                        shots   m3/shots.py
run "test_draw"                           test_draw old/test_draw.py
run "s2"   s2   old/s2.py
run "s2b_m5" s2b_m5 m5/s2b_m5.py
run "s3"   s3   old/s3.py
run "s3a"  s3a  old/s3a.py
run "s3b"  s3b  old/s3b.py
run "s3c"  s3c  old/s3c.py
run "v3_m5" v3_m5 m5/v3_m5.py
run "smoke1" smoke1 old/smoke1.py
bash "$H/stop.sh" >> "$L"; bash "$H/reset.sh" >> "$L"
mkdir -p "$R/shots"; cp "$OUT"/old/s1/*.png "$R/shots/" 2>/dev/null; mv "$OUT/m3" "$R/m3"; mv "$OUT/m5" "$R/m5"; mv "$OUT/s1" "$R/s1" 2>/dev/null; mv "$OUT/ux" "$R/ux" 2>/dev/null; mv "$OUT"/old/s1 "$R/old_s1" 2>/dev/null; mv "$OUT"/old/draw* "$R/" 2>/dev/null
cp "$OUT/m2/"*_"$TAG"* "$R/" 2>/dev/null
echo "### END" >> "$L"; echo "done: $R"
