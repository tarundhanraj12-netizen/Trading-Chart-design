// wd1_remove.js <candidate.html>: WD1, a bin on every Markets row (Chart, Week, Calendar) takes the market off the list, with Undo.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const [APP]=process.argv.slice(2);if(!APP){console.error("usage: node wd1_remove.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("wd1_remove");
const wide=w=>{Object.defineProperty(w,"innerWidth",{value:1440,configurable:true,writable:true})};
const page=async(view,ls,o)=>{const P=await open(HTML,Object.assign({view,ls:Object.assign({sfpExSym:"EURUSD",sfpExTf:"m15"},ls||{}),before:wide},o||{}));await sleep(1200);await P.settle();return P};
const A=P=>(P.claude.store["settings/app"]||{}).assets;
// everything in the database except the market list: plans, trades, drawings, watches, studies ...
const rest=P=>{const s=P.claude.store,o={};for(const k of Object.keys(s).sort())if(k!=="settings/app")o[k]=s[k];return JSON.stringify(o)};
const pins=P=>JSON.parse(P.w.localStorage.getItem("sfpPerps")||"null");
const bin=(P,sel,a)=>P.$(sel+' [data-wddel="'+a+'"]');
(async()=>{
  // ---- Chart tab ----
  let P=await page("exec");
  const rows=P.$$("#side .wlc .wlb .mkr");ok(rows.length>=12,"Chart: Markets rows drawn",rows.length);
  const own=rows.filter(r=>!/^HL:/.test(r.dataset.exsym));ok(own.length&&own.every(r=>r.querySelector(".wddel")),"Chart: every row of his markets has a bin");
  ok(rows.every(r=>r.querySelectorAll(".wddel").length<=1),"Chart: at most one bin per row");
  const r0=rest(P),before=A(P).slice();
  await P.click(bin(P,"#side .wlc","GBPUSD"));
  ok(JSON.stringify(A(P))===JSON.stringify(before.filter(x=>x!=="GBPUSD")),"Chart: GBPUSD leaves the saved list, the rest in order",A(P));
  ok(!P.$('#side .wlc .mkr[data-exsym="GBPUSD"]'),"Chart: its row is gone");
  ok(P.w.localStorage.getItem("sfpExSym")==="EURUSD","Chart: the chart stays on EURUSD (the bin doesn't open the market)",P.w.localStorage.getItem("sfpExSym"));
  ok(!!P.$('#side .wlc .mkr.on[data-exsym="EURUSD"]'),"Chart: EURUSD row still the selected one");
  ok(rest(P)===r0,"Chart: plans, trades, drawings and the rest of the database untouched");
  const t=P.$(".toast.wdt");ok(!!t&&/Removed GBPUSD/.test(t.textContent)&&!!t.querySelector("[data-wdundo]"),"Chart: a note with Undo shows",t&&t.textContent);
  await P.click(t.querySelector("[data-wdundo]"));
  ok(JSON.stringify(A(P))===JSON.stringify(before),"Chart: Undo puts GBPUSD back in its place",A(P));
  ok(!!P.$('#side .wlc .mkr[data-exsym="GBPUSD"]')&&!P.$(".toast.wdt"),"Chart: row back, note gone");
  // the market on the chart
  await P.click(bin(P,"#side .wlc","EURUSD"));
  ok(A(P).indexOf("EURUSD")<0&&P.w.localStorage.getItem("sfpExSym")!=="EURUSD"&&A(P).indexOf(P.w.localStorage.getItem("sfpExSym"))>=0,"Chart: removing the market on the chart moves the chart to another of his markets",P.w.localStorage.getItem("sfpExSym"));
  ok(P.errs.length===0,"Chart: no page errors",P.errs.slice(0,3));P.close();
  // Delete key on a focused row
  P=await page("exec");const row=P.$('#side .wlc .mkr[data-exsym="USDJPY"]');row.focus();row.dispatchEvent(new P.w.KeyboardEvent("keydown",{key:"Delete",bubbles:true}));await P.settle();
  ok(A(P).indexOf("USDJPY")<0,"Chart: the Delete key on a focused row removes it");P.close();
  // perps
  P=await page("exec",{sfpPerps:JSON.stringify(["HL:BTC","HL:ETH"])});
  ok(!!bin(P,"#side .wlc","HL:BTC"),"Chart: a perp row has a bin");const pr=rest(P),pa=JSON.stringify(A(P));
  await P.click(bin(P,"#side .wlc","HL:BTC"));
  ok(JSON.stringify(pins(P))==='["HL:ETH"]',"Chart: a perp leaves sfpPerps",pins(P));
  ok(JSON.stringify(A(P))===pa&&rest(P)===pr,"Chart: removing a perp leaves his own markets and the database alone");
  await P.click(P.$(".toast.wdt [data-wdundo]"));ok(JSON.stringify(pins(P))==='["HL:BTC","HL:ETH"]',"Chart: Undo puts the perp back",pins(P));
  ok(P.errs.length===0,"Chart perps: no page errors",P.errs.slice(0,3));P.close();
  // ---- Week tab ----
  P=await page("plan");
  const wr=P.$$(".wk2 .wt-wl");ok(wr.length>=12&&wr.every(r=>r.querySelector("button.wddel")),"Week: every Markets row has a bin button",wr.length);
  const wr0=rest(P);await P.click(bin(P,".wk2","AUDUSD"));
  ok(A(P).indexOf("AUDUSD")<0,"Week: AUDUSD removed from the saved list");
  ok(!P.$('.wk2 .wt-wl [data-wsel="AUDUSD"]'),"Week: its row is gone");
  ok(rest(P)===wr0,"Week: the week's plans (bias, stars, checks) untouched");
  ok(P.errs.length===0,"Week: no page errors",P.errs.slice(0,3));P.close();
  // ---- Calendar ----
  P=await page("cal",{sfpCal:JSON.stringify({asset:"NZDUSD",imp:{}})});
  const cr=P.$$(".ec .el-wl");ok(cr.length>=13,"Calendar: Markets rows drawn",cr.length);
  ok(!P.$('.ec .el-wl.all .wddel')&&cr.filter(r=>!r.classList.contains("all")).every(r=>r.querySelector(".wddel")),"Calendar: every market has a bin, All markets has none");
  const cs=P.w.localStorage.getItem("sfpCal");await P.click(bin(P,".ec","USDCHF"));
  ok(A(P).indexOf("USDCHF")<0&&!P.$('.ec .el-wl[data-a="USDCHF"]'),"Calendar: USDCHF removed");
  ok(P.w.localStorage.getItem("sfpCal")===cs,"Calendar: the filter is unchanged when another market is removed");
  await P.click(bin(P,".ec","NZDUSD"));
  ok(JSON.parse(P.w.localStorage.getItem("sfpCal")).asset==="All"&&!!P.$('.ec .el-wl.all.sel'),"Calendar: removing the filtered market goes back to All markets");
  ok(P.errs.length===0,"Calendar: no page errors",P.errs.slice(0,3));P.close();
  // ---- the last own market stays ----
  P=await page("plan",{},{mutDb:s=>{s["settings/app"].assets=["EURUSD"]}});
  await P.click(bin(P,".wk2","EURUSD"));ok(JSON.stringify(A(P))==='["EURUSD"]',"the last own market can't be removed",A(P));
  ok(!!P.$(".toast")&&/at least one/.test(P.$(".toast").textContent),"and a note says why");P.close();
  // ---- tabs without a Markets column ----
  P=await page("review");ok(!P.$(".wddel"),"Review: no bins");P.close();
  end()})();
