#!/bin/bash
set -uo pipefail
source "$(dirname "$0")/env.sh"
CAND=$1; TAG=$2; R=$OUT/runs/$3; mkdir -p $R
bash $H/mkfh.sh "$CAND" >/dev/null; bash $H/stop.sh >/dev/null; bash $H/reset.sh >/dev/null; bash $H/srv.sh >/dev/null || exit 1
(cd $OUT && perl -e 'alarm shift; exec @ARGV' 590 $PY -I $H/t/m2/geom.py $TAG > $R/geom.txt 2>&1; echo "exit $?" >> $R/geom.txt)
bash $H/stop.sh >/dev/null; bash $H/reset.sh >/dev/null; cp $OUT/m2/*_${TAG}* $R/ 2>/dev/null; tail -4 $R/geom.txt
