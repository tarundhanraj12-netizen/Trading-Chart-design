#!/bin/bash
set -uo pipefail
source "$(dirname "$0")/env.sh"
bash $H/mkfh.sh "$1" >/dev/null; bash $H/stop.sh >/dev/null; bash $H/reset.sh >/dev/null; bash $H/srv.sh >/dev/null || exit 1
(cd $OUT && $PY -I $H/t/m2/closeup.py $2 2>&1 | tail -3)
bash $H/stop.sh >/dev/null; bash $H/reset.sh >/dev/null
