// ks1_s_key.js <candidate.html>: KS1, plain L and S on the Chart tab open symbol search with that letter (no position tool); f unchanged.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node ks1_s_key.js <candidate.html>");process.exit(2)}
const {ok,end}=suite("ks1_s_key");
(async()=>{
  const P=await open(fs.readFileSync(APP,"utf8"),{view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"}});await sleep(1500);await P.settle();
  const key=async(k,code)=>{const e=new P.w.KeyboardEvent("keydown",{key:k,code,bubbles:true,cancelable:true});P.d.body.dispatchEvent(e);await P.settle();return e};
  P.ev=c=>P.w.eval(c);P.ev("(function(){const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k];return 1})()");
  const tool=()=>P.ev("DRW.hosts.ex&&DRW.hosts.ex.tool||''"),dlg=()=>P.ev("mdDlg.isOpen()");
  ok(P.ev("!!DRW.hosts.ex")&&!tool(),"the chart is there, no tool armed");
  const q=()=>{const i=P.$("#mdLayer input, .mddlg input");return i?i.value:null};
  for(const [k,c] of [["l","KeyL"],["s","KeyS"]]){await key(k,c);ok(dlg()&&q()===k,"plain "+k+" opens symbol search with the letter typed",[dlg(),q()]);ok(!tool(),"plain "+k+" arms no position tool",tool());P.ev("mdDlg.close()");await P.settle()}
  await key("f","KeyF");ok(!dlg()&&!tool(),"plain f opens no search and arms no tool, as before");if(P.ev("!!S.exFocus"))await key("f","KeyF");
  for(const [id,g] of [["md.buy","B"],["md.sell","S"]])ok(P.ev("mdKeys.glyph('"+id+"')")==="\u2325 \u21e7 "+g,"Alt+Shift+"+g+" is still registered",P.ev("mdKeys.glyph('"+id+"')"));
  const b=P.$('[data-dr="long"],[data-dr="short"]');ok(!!b,"the position tool button is still on the rail");if(b){await P.click(b);ok(tool()===b.dataset.dr,"the toolbar button still arms the tool",tool())}
  ok(P.errs.length===0,"no page errors",P.errs.slice(0,3));P.close();end()})();
