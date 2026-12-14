#!/bin/bash
# full regression for one candidate: $1 = candidate file, $2 = label
W=/home/claude/w2; L=/tmp/t/reg_$2.log; : > $L
clean(){ pkill -f "python3 server.py"; sleep 1; python3 - <<'PY'
import json
p="/tmp/fh/SFP Journal/local-journal/journal-data.json";d=json.load(open(p));d.pop("settings/chart",None)
for k,v in d.items():
    if k.startswith("drawings/"):v.pop("lo",None);v.pop("fo",None)
json.dump(d,open(p,"w"),indent=1)
PY
(cd "/tmp/fh/SFP Journal/Local App" && HOME=/tmp/fh setsid nohup python3 server.py > /tmp/t/server3.log 2>&1 &); sleep 2; }
run(){ echo "### $1" >> $L; (cd /tmp/t && timeout 500 python3 $2 2>&1 | grep -v "agent-proxy\|^- \|^If a\|^Allowed\|^Use the") >> $L; }
cd $W && bash mkfh.sh $W/$1 >/dev/null
clean; echo "### defaults with no settings/chart" >> $L
run "clean US500" clean.py
run "drawing tools (test_draw)" $W/test_draw.py
run "3A drawing opacity matrix" s3a.py
clean; run "3A slider/undo/defaults/desk (s3b)" s3b.py
clean; run "3A checks: defaults, text floor (v3)" v3.py
clean; run "3B ICT/Zones/Positions" s3c.py
clean; run "Stage 2 price scale (s2)" s2.py
run "Stage 2 fits + Focus restore (s2b)" s2b.py
run "Fit day / London / New York (s3)" s3.py
run "all tabs (smoke)" smoke1.py
run "speed (bench2)" bench2.py
clean; echo "### END" >> $L
