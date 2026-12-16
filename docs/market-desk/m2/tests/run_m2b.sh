#!/bin/bash
# base re-run of the two M2 scripts after their final edits: scan + geom. $1 html $2 tag
set -uo pipefail
source "$(dirname "$0")/env.sh"
CAND=$1; TAG=$2; R=$OUT/runs/${TAG}_y; mkdir -p "$R"
bash $H/mkfh.sh "$CAND" >/dev/null
for s in scan geom; do bash $H/stop.sh >/dev/null; bash $H/reset.sh >/dev/null; bash $H/srv.sh >/dev/null || exit 1; (cd $OUT && perl -e 'alarm shift; exec @ARGV' 590 $PY -I $H/t/m2/$s.py $TAG > $R/$s.txt 2>&1; echo "exit $?" >> $R/$s.txt); done
bash $H/stop.sh >/dev/null; bash $H/reset.sh >/dev/null; cp $OUT/m2/*_${TAG}* $R/ 2>/dev/null; echo done $R
