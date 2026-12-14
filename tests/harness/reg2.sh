#!/bin/bash
# regression on one candidate for US500 (reg.sh) + EURUSD variants; $1 candidate, $2 label
W=/home/claude/w2; L=/tmp/t/reg_$2.log
/tmp/t/reg.sh $1 $2
clean(){ pkill -f "python3 server.py"; sleep 1; python3 - <<'PY'
import json
p="/tmp/fh/SFP Journal/local-journal/journal-data.json";d=json.load(open(p));d.pop("settings/chart",None)
for k,v in d.items():
    if k.startswith("drawings/"):v.pop("lo",None);v.pop("fo",None)
json.dump(d,open(p,"w"),indent=1)
PY
(cd "/tmp/fh/SFP Journal/Local App" && HOME=/tmp/fh setsid nohup python3 server.py > /tmp/t/server3.log 2>&1 &); sleep 2; }
run(){ echo "### EURUSD: $1" >> $L; (cd /tmp/t && timeout 590 python3 $2 2>&1 | grep -v "agent-proxy\|^- \|^If a\|^Allowed\|^Use the") >> $L; }
cd $W && bash mkfh.sh $W/$1 >/dev/null; clean
run "clean" eur_clean.py
run "drawing tools" eur_test_draw.py
run "3A opacity matrix" eur_s3a.py
clean; run "3B ICT/Zones/Positions" eur_s3c.py
clean; run "Stage 2 price scale" eur_s2.py
run "timeframes 1m..M" "tf.py $2"
run "monthly mapping" "mon.py $2 EURUSD US500"
run "e2e placement EURUSD" "e2e.py EURUSD"
run "e2e placement US500" "e2e.py US500"
run "monthly drawings zoom/pan/reload/replay EURUSD" "mon2.py EURUSD"
run "monthly drawings zoom/pan/reload/replay US500" "mon2.py US500"
run "error handling" err.py
clean; echo "### END2" >> $L
