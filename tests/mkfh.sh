#!/bin/bash
# build the test copy of the local app with a test hook
cd "/mnt/user-data/uploads/SFP Journal/Local App/source" && python3 -I build_local.py "$1" shim.js /tmp/fh.html >/dev/null && python3 - <<'PY'
s=open("/tmp/fh.html").read();a="setInterval(lvTick,1000);";assert s.count(a)==1
s=s.replace(a,a+"window.__T={get EX(){return EX},get DK(){return DK},get LV(){return LV},get S(){return S},get DRW(){return DRW},get CHS(){return CHS},get CH(){return CH},get E(){return {drwGeo,drwL,drwTL,drwOne,drwLo,drwFo,opF}},get F(){return {exPsSpan,exDayOf,weekOf:weekOf,exRules,slActiveHtml,EC,DK,exData,add,nyToday,weekOf,assets,render,exOverlay,exLiveDraw,exSet}}};")
open("/tmp/fh/SFP Journal/Local App/index.html","w").write(s);print("test build ok")
PY
python3 - <<'PY'
p="/tmp/fh/SFP Journal/Local App/index.html";s=open(p).read();a="function render(){";assert s.count(a)==1
s=s.replace(a,a+"window.__rc=(window.__rc||0)+1;try{throw new Error()}catch(e){const k=(e.stack||'').split('\\n')[2]||'';window.__rk=window.__rk||{};__rk[k]=(__rk[k]||0)+1}");open(p,"w").write(s)
PY
