// wf1_flags.js <candidate.html>: WF1, a flag on every Markets row (Chart, Week, Calendar), the same on every tab (localStorage sfpFlags).
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const [APP]=process.argv.slice(2);if(!APP){console.error("usage: node wf1_flags.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("wf1_flags");
const wide=w=>{Object.defineProperty(w,"innerWidth",{value:1440,configurable:true,writable:true})};
const page=async(view,ls)=>{const P=await open(HTML,{view,ls:Object.assign({sfpExSym:"EURUSD",sfpExTf:"m15"},ls||{}),before:wide});await sleep(1200);await P.settle();return P};
const db=P=>JSON.stringify(P.claude.store);const F=P=>JSON.parse(P.w.localStorage.getItem("sfpFlags")||"null");
const on=(P,sel)=>P.$$(sel+" .wfflag.on").map(x=>x.dataset.wfflag);
(async()=>{
  // ---- Chart ----
  let P=await page("exec");
  const rows=P.$$("#side .wlc .wlb .mkr");ok(rows.length>=12&&rows.every(r=>r.querySelectorAll(".wfflag").length===1),"Chart: every Markets row has one flag",rows.length);
  ok(on(P,"#side .wlc").length===0,"Chart: nothing flagged by default");
  const d0=db(P);await P.click(P.$('#side .wlc [data-wfflag="GBPUSD"]'));
  ok(JSON.stringify(F(P))==='["GBPUSD"]',"Chart: flagging GBPUSD is saved in sfpFlags",F(P));
  ok(JSON.stringify(on(P,"#side .wlc"))==='["GBPUSD"]',"Chart: GBPUSD shows the red flag");
  ok(P.$('#side .wlc [data-wfflag="GBPUSD"]').getAttribute("aria-pressed")==="true","Chart: aria-pressed follows");
  ok(P.w.localStorage.getItem("sfpExSym")==="EURUSD"&&!!P.$('#side .wlc .mkr.on[data-exsym="EURUSD"]'),"Chart: the flag doesn't open the market");
  ok(db(P)===d0,"Chart: nothing in the journal database changes");
  await P.click(P.$('#side .wlc [data-wfflag="GBPUSD"]'));ok(JSON.stringify(F(P))==="[]"&&on(P,"#side .wlc").length===0,"Chart: a second click removes the flag");
  ok(P.errs.length===0,"Chart: no page errors",P.errs.slice(0,3));P.close();
  // ---- Week: flags set on another tab show here, and set here ----
  P=await page("plan",{sfpFlags:JSON.stringify(["GBPUSD","XAUUSD"])});
  const wr=P.$$(".wk2 .wt-wl");ok(wr.length>=12&&wr.every(r=>r.querySelector("button.wfflag")),"Week: every row has a flag button");
  ok(JSON.stringify(on(P,".wk2").sort())==='["GBPUSD","XAUUSD"]',"Week: the flags from the Chart tab show",on(P,".wk2"));
  const d1=db(P),sel=P.$$(".wk2 .wt-wl.sel").map(r=>r.querySelector("[data-wsel]").dataset.wsel).join();
  await P.click(P.$('.wk2 [data-wfflag="USDJPY"]'));await P.click(P.$('.wk2 [data-wfflag="XAUUSD"]'));
  ok(JSON.stringify(F(P))==='["GBPUSD","USDJPY"]',"Week: flag USDJPY, unflag XAUUSD",F(P));
  ok(db(P)===d1,"Week: plans, bias and stars unchanged");
  ok(P.$$(".wk2 .wt-wl.sel").map(r=>r.querySelector("[data-wsel]").dataset.wsel).join()===sel,"Week: the selected market is unchanged");
  ok(P.errs.length===0,"Week: no page errors",P.errs.slice(0,3));P.close();
  // ---- Calendar ----
  P=await page("cal",{sfpFlags:JSON.stringify(["GBPUSD","USDJPY"]),sfpCal:JSON.stringify({asset:"NZDUSD",imp:{}})});
  ok(!P.$(".ec .el-wl.all .wfflag")&&P.$$(".ec .el-wl:not(.all)").every(r=>r.querySelector(".wfflag")),"Calendar: every market has a flag, All markets has none");
  ok(JSON.stringify(on(P,".ec").sort())==='["GBPUSD","USDJPY"]',"Calendar: the same flags show",on(P,".ec"));
  const cs=P.w.localStorage.getItem("sfpCal");await P.click(P.$('.ec [data-wfflag="AUDUSD"]'));
  ok(F(P).indexOf("AUDUSD")>=0&&on(P,".ec").indexOf("AUDUSD")>=0,"Calendar: flagging works here too");
  ok(P.w.localStorage.getItem("sfpCal")===cs,"Calendar: the market filter is unchanged");
  ok(P.errs.length===0,"Calendar: no page errors",P.errs.slice(0,3));P.close();
  // ---- back on the Chart, with a perp ----
  P=await page("exec",{sfpFlags:JSON.stringify(["GBPUSD","USDJPY","AUDUSD"]),sfpPerps:JSON.stringify(["HL:BTC"])});
  ok(JSON.stringify(on(P,"#side .wlc").sort())==='["AUDUSD","GBPUSD","USDJPY"]',"Chart: flags set on Week and Calendar show here",on(P,"#side .wlc"));
  await P.click(P.$('#side .wlc [data-wfflag="HL:BTC"]'));ok(F(P).indexOf("HL:BTC")>=0,"Chart: a perp can be flagged");
  ok(P.errs.length===0,"Chart perps: no page errors",P.errs.slice(0,3));P.close();
  P=await page("exec",{sfpFlags:"not json"});ok(on(P,"#side .wlc").length===0&&P.errs.length===0,"a broken stored value is ignored");P.close();
  end()})();
