// ci3_symbol_search.js <candidate.html>: CI3 (T-58) the symbol search dialog on the Chart tab (test data, jsdom).
//  C  chips = the categories that have rows, in the fixed order, with and without the perps; a fake extra category (and a Stocks row) shows the list is data-driven
//  T  the symbol table: id / sym / name / cat / badge / src for the 12 cTrader markets and the perps (<coin>-PERP, "<coin> perpetual", Crypto, kind Perp)
//  R  ranking (exact, symbol prefix, name word, substring; cTrader before perps; perps in the list's order), case-insensitive; the 60-row cap
//  H  highlight markup in the symbol and the name; no-results line
//  K  arrows move the highlight, Enter opens the highlighted symbol with the same state as a click on its MARKETS row; a perp opens through the perps path
//  E  Esc closes, backdrop closes, Clear clears and refocuses (hidden when empty), chips: Tab-able buttons, left / right
//  M  Recent: stored in mdSymRecent, 8 at most, newest first, unknown ids dropped; shown when the box is empty
//  O  opens: any plain letter (h t j v e ... open it; f l s, Option+letter, typing in an input, other tabs do not); the symbol name in the legend (a button) opens it
//  P  closed = no listener left behind; typing is one redraw per frame; the perps list joining late adds the Crypto chip
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node ci3_symbol_search.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("ci3_symbol_search");
const EXPOSE="(function(){const p=mdProbe();for(const k of Object.keys(p))window[k]=p[k];return 1})()";
const MK=[["BTC",95123,96000,9e8,1],["ETH",3400.5,3300,5e8,1],["SOL",210.25,200,3e8,2],["DOGE",0.31234,0.3,2e8,5],["HYPE",28.5,29,1e8,3]];
function stub(st){return w=>{w.fetch=u=>{u=String(u);st.calls.push(u);const ans=(code,j)=>Promise.resolve({ok:code===200,status:code,json:async()=>j,text:async()=>JSON.stringify(j)});
  if(u==="/api/perps/markets"&&st.none)return ans(503,{error:"test: no perps"});if(u==="/api/perps/markets"){const j={source:"Hyperliquid",markets:MK.map(([c,px,prev,vol,dec])=>({id:"HL:"+c,coin:c,px,prev,chg:0,vol,dec,lev:20}))};if(st.delay)return new Promise(r=>{st.release=()=>r({ok:true,status:200,json:async()=>j,text:async()=>""})});return ans(200,j)}
  return ans(404,{error:"not found"})}}}
const page=async(o)=>{o=o||{};const st=o.st||{calls:[]};const P=await open(HTML,Object.assign({view:"exec",ls:Object.assign({sfpExSym:"EURUSD",sfpExTf:"m15"},o.ls||{}),before:stub(st)},o.open||{}));P.st=st;P.ev=c=>P.w.eval(c);P.ev(EXPOSE);return P};
const kd=(P,o,tgt)=>{const e=new P.w.KeyboardEvent("keydown",Object.assign({bubbles:true,cancelable:true},o));(tgt||P.d.body).dispatchEvent(e);return e};
const key=(P,k,tgt,x)=>kd(P,Object.assign({key:k,code:/^[a-z]$/i.test(k)?"Key"+k.toUpperCase():k},x||{}),tgt);
const dlg=P=>P.$(".mddlg.mdss"),inp=P=>P.$(".mddlg .ssq"),rows=P=>P.$$(".mddlg .ssr"),ids=P=>rows(P).map(r=>P.ev("MDX.ss.st.list")[+r.dataset.i].id);
const chips=P=>P.$$(".mddlg .ssch").map(b=>b.textContent);
const type=async(P,v)=>{const i=inp(P);i.value=v;i.dispatchEvent(new P.w.Event("input",{bubbles:true}));await sleep(60)};
const state=P=>JSON.stringify({sym:P.ev("EX.sym"),tf:P.ev("EX.tf"),view:P.ev("S.view"),ls:Object.fromEntries(Object.keys(P.w.localStorage).filter(k=>k!=="mdSymRecent").sort().map(k=>[k,P.w.localStorage.getItem(k)]))});
(async()=>{
  /* ---------- C chips, T table ---------- */
  {const P=await page({st:{calls:[],none:true}});const T0=P.ev("MDX.symTable()"),cat=T=>JSON.stringify(P.ev("(T=>{const h=new Set(T.map(r=>r.cat));return[...MDX.ss.cats(T)]})(MDX.symTable())"));
    ok(T0.length===12&&T0.every(r=>r.src==="CFD"&&r.id===r.sym&&r.name&&r.badge),"T1 the table has the 12 cTrader markets, each with id / sym / name / badge / kind (CFD; T-51: no company name on screen)",T0.length);
    const by=Object.fromEntries(T0.map(r=>[r.id,r]));
    ok(by.EURUSD.cat==="Forex"&&by.EURUSD.badge==="FOREX"&&by.EURUSD.name==="Euro / U.S. Dollar"&&by.US500.cat==="Indices"&&by.US500.badge==="INDEX"&&by.DXY.cat==="Indices"&&by.XAUUSD.cat==="Commodities"&&by.USOIL.badge==="COMMODITY","T2 categories: FX pairs Forex, US500 / US100 / US30 / DXY Indices, XAUUSD / USOIL Commodities",Object.values(by).map(r=>r.id+":"+r.cat));
    ok(cat()==='["Indices","Commodities","Forex"]',"C1 without perps loaded the chips are the Markets card's groups that have rows, in its order: Indices, Commodities, Forex (T-52)",cat());
    P.ev("PV.list=[{id:'HL:BTC',coin:'BTC'},{id:'HL:ETH',coin:'ETH'},{id:'HL:kPEPE',coin:'kPEPE'}]");
    const T1=P.ev("MDX.symTable()"),p=T1.find(r=>r.id==="HL:BTC");
    ok(T1.length===15&&p.sym==="BTC-PERP"&&p.name==="BTC perpetual"&&p.cat==="Crypto"&&p.badge==="CRYPTO"&&p.src==="Perp","T3 a perp row: BTC-PERP, \"BTC perpetual\", Crypto, CRYPTO, kind Perp (T-51: was the exchange name)",p);
    ok(cat()==='["Indices","Commodities","Crypto","Forex"]',"C2 with perps loaded: Indices, Commodities, Crypto, Forex (the Markets card's order)",cat());
    P.ev("MDX.symSources.push(()=>[{id:'ZZ:BOND1',cat:'Bonds',name:'Ten year note',src:'Test'},{id:'ZZ:AAPL',cat:'Stocks',name:'Apple Inc.',src:'Test'},{id:'ZZ:ES',cat:'Futures',name:'E-mini S&P',src:'Test'}])");
    ok(cat()==='["Indices","Commodities","Crypto","Stocks","Forex","Bonds","Futures"]',"C3 a new source adds its categories: Stocks in the card's order, the ones the card has no group for (Bonds, Futures) after them",cat());
    P.ev("MDX.openSearch('')");await sleep(40);
    ok(JSON.stringify(chips(P))==='["All","Indices","Commodities","Crypto","Stocks","Forex","Bonds","Futures"]',"C4 the dialog shows the same chips",chips(P));
    ok(P.$$(".mddlg .ssch")[0].getAttribute("aria-pressed")==="true","C5 All is on at first");
    P.ev("mdDlg.close()");P.close()}
  /* ---------- R ranking ---------- */
  {const P=await page({st:{calls:[],none:true}});P.ev("PV.list=[{id:'HL:BTC',coin:'BTC'},{id:'HL:ETH',coin:'ETH'},{id:'HL:SOL',coin:'SOL'},{id:'HL:kPEPE',coin:'kPEPE'},{id:'HL:XAUT',coin:'XAUT'}]");
    const F=(q,c)=>P.ev("MDX.symFind(MDX.symTable(),"+JSON.stringify(q)+","+JSON.stringify(c||"")+").map(r=>r.id)");
    ok(JSON.stringify(F("eu"))==='["EURUSD"]',"R1 \"eu\" finds EURUSD (the only EU symbol here)",F("eu"));
    P.ev("MDX.symSources.push(()=>[{id:'ZZ:EURJPY',sym:'EURJPY',cat:'Forex',name:'Euro / Japanese Yen',src:'Test'},{id:'ZZ:EU',sym:'EU',cat:'Futures',name:'Euro-Ruble Futures',src:'Test'}])");
    ok(JSON.stringify(F("eu"))==='["ZZ:EU","EURUSD","ZZ:EURJPY"]',"R2 exact symbol first, then prefixes: cTrader before other sources, then source order",F("eu"));
    ok(F("BTC")[0]==="HL:BTC"&&F("btc")[0]==="HL:BTC"&&F("btc").length===1,"R3 \"btc\" and \"BTC\" find BTC-PERP",F("btc"));
    ok(F("eth")[0]==="HL:ETH"&&F("sol")[0]==="HL:SOL","R4 an exact coin is first");
    ok(F("gold")[0]==="XAUUSD"&&F("oil")[0]==="USOIL"&&F("dollar").indexOf("EURUSD")>=0,"R5 name words: gold -> XAUUSD, oil -> USOIL, dollar -> EURUSD",[F("gold"),F("oil")]);
    ok(F("pepe")[0]==="HL:kPEPE"&&F("pep")[0]==="HL:kPEPE"&&F("kpepe-perp")[0]==="HL:kPEPE"&&F("btc-perp")[0]==="HL:BTC","R6 substring in a symbol, and the full perp name, match");
    ok(F("eur/usd")[0]==="EURUSD","R7 punctuation in the query is ignored for the symbol (eur/usd -> EURUSD)",F("eur/usd"));
    ok(F("xau")[0]==="XAUUSD"&&F("xau")[1]==="HL:XAUT","R8 ties: the cTrader market before a perp",F("xau"));
    ok(F("e","Crypto").length>=2&&F("e","Crypto").every(i=>i.indexOf("HL:")===0)&&F("e","Forex").every(i=>i.indexOf("HL:")<0),"R9 a chip filters the list",F("e","Crypto"));
    ok(F("zzzzqq").length===0,"R10 nothing matches nonsense");
    /* the order inside the perps list is kept for equal ranks */
    const o=F("t","Crypto");ok(o.indexOf("HL:BTC")<o.indexOf("HL:XAUT")||o.indexOf("HL:BTC")<0,"R11 perps keep the perps list's own order for equal ranks",o);
    P.ev("MDX.symSources.push(()=>Array.from({length:300},(_,i)=>({id:'ZZ:A'+i,cat:'Stocks',name:'Alpha '+i,src:'Test'})))");
    P.ev("MDX.openSearch('a')");await sleep(60);
    ok(rows(P).length===60,"R12 at most 60 rows are drawn for 300+ matches",rows(P).length);
    P.ev("mdDlg.close()");P.close()}
  /* ---------- H highlight, no results, perf of typing ---------- */
  {const P=await page();P.ev("MDX.openSearch('')");await sleep(40);await type(P,"eu");
    const r0=rows(P)[0];
    ok(r0.querySelector(".sst").innerHTML==="<mark>EU</mark>RUSD"&&r0.querySelector(".ssnm").innerHTML==="<mark>Eu</mark>ro / U.S. Dollar","H1 the typed letters are marked in the symbol and in the name (original case kept)",[r0.querySelector(".sst").innerHTML,r0.querySelector(".ssnm").innerHTML]);
    ok(r0.querySelector(".ssbd").textContent==="FOREX"&&r0.querySelector(".sss").textContent==="CFD"&&r0.querySelector(".ssi").children.length>0,"H2 a row has the icon, the badge and the kind (CFD) on the right");
    await type(P,"gold");const g=rows(P)[0];ok(g.querySelector(".ssnm").innerHTML==="<mark>Gold</mark> / U.S. Dollar"&&g.querySelector(".sst").innerHTML==="XAUUSD","H3 a name match marks the name only");
    await type(P,"zzzq");ok(P.$(".mddlg .ssn").textContent==='No symbols match "zzzq"'&&rows(P).length===0,"H4 no results: one muted line",P.$(".mddlg .ssn").textContent);
    await type(P,'<b>zz');ok(P.$(".mddlg .ssn").innerHTML.indexOf("<b>")<0,"H5 the query is escaped in the line");
    /* typing: five input events inside one frame redraw once */
    const l=P.$(".mddlg .ssl");let n=0;const mo=new P.w.MutationObserver(m=>{n+=m.length});mo.observe(l,{childList:true});
    for(const v of ["e","eu","eur","euru","eurus"]){inp(P).value=v;inp(P).dispatchEvent(new P.w.Event("input",{bubbles:true}))}await sleep(80);mo.disconnect();
    ok(n<=2&&rows(P).length===1,"P1 five keystrokes in one frame redraw the list once (debounced to a frame)",n);
    P.ev("mdDlg.close()");P.close()}
  /* ---------- K keyboard, same state as a MARKETS click ---------- */
  {const A=await page(),B=await page();
    const L=A.$$("#side .mkc .mkr").map(b=>b.dataset.mk);ok(L.length>=12,"K0 the MARKETS rows exist",L.length);
    A.ev("MDX.openSearch('')");await sleep(40);await type(A,"gbp");
    ok(ids(A)[0]==="GBPUSD","K1 \"gbp\" -> GBPUSD first");
    key(A,"ArrowDown",inp(A));const n=A.ev("MDX.ss.st.list.length");
    ok(A.ev("MDX.ss.st.act")===Math.min(1,n-1)&&A.$(".mddlg .ssr.sso")!==null,"K2 ArrowDown moves the highlight (one row .on)",A.ev("MDX.ss.st.act"));
    key(A,"ArrowUp",inp(A));ok(A.ev("MDX.ss.st.act")===0&&A.$$(".mddlg .ssr.sso").length===1,"K3 ArrowUp moves it back");
    await type(A,"jp");ok(A.ev("MDX.ss.st.list.map(r=>r.id)").join()==="USDJPY","K4 \"jp\" -> USDJPY");
    key(A,"Enter",inp(A));await A.settle(true);
    await B.click(B.$('#side .mkc .mkr[data-mk="USDJPY"]'));
    ok(!A.$(".mddlg")&&A.ev("EX.sym")==="USDJPY","K5 Enter opens the highlighted symbol and closes the dialog");
    ok(state(A)===state(B),"K6 the state after Enter equals the state after clicking its MARKETS row (EX.sym, EX.tf, view, stored keys)",[state(A),state(B)]);
    ok(A.ev("EX.tf")==="m15","K7 the timeframe is kept");
    /* mouse: hover highlights, click opens */
    A.ev("MDX.openSearch('us')");await sleep(60);const rs=rows(A);rs[2].dispatchEvent(new A.w.MouseEvent("mouseover",{bubbles:true}));
    ok(A.ev("MDX.ss.st.act")===2&&rs[2].classList.contains("sso")&&!rs[0].classList.contains("sso"),"K8 hover highlights the row");
    const want=A.ev("MDX.ss.st.list[2].id");await A.click(rs[2],true);ok(A.ev("EX.sym")===want&&!A.$(".mddlg"),"K9 a click opens the row's symbol",[want,A.ev("EX.sym")]);
    A.close();B.close()}
  /* perps open through the perps path */
  {const P=await page();await sleep(300);/* the PERPS section asks for the list itself at render */
    ok(P.st.calls.some(u=>u==="/api/perps/markets")&&P.ev("PV.list.length")===5,"K10 the perps list is the one the perps code fetched");
    P.ev("MDX.openSearch('')");await sleep(40);await type(P,"btc");
    ok(ids(P).join()==="HL:BTC"&&rows(P)[0].querySelector(".sst").innerHTML==="<mark>BTC</mark>-PERP"&&rows(P)[0].querySelector(".sss").textContent==="Perp","K11 \"btc\" finds BTC-PERP, kind Perp");
    const before=P.st.calls.length;key(P,"Enter",inp(P));await sleep(300);
    ok(P.ev("EX.sym")==="HL:BTC"&&P.w.localStorage.getItem("sfpExSym")==="HL:BTC","K12 Enter on a perp opens HL:BTC like its row");
    ok(P.st.calls.slice(before).some(u=>/\/api\/perps\/chart\?coin=BTC/.test(u)),"K13 its candles are asked for through the perps path (/api/perps/chart)",P.st.calls.slice(before));
    ok(P.ev("pvShown()").indexOf("HL:BTC")>=0,"K14 it shows in the PERPS list as the chart's perp");
    P.close()}
  /* ---------- E close, Clear, chips ---------- */
  {const P=await page();const prev=P.d.activeElement;
    P.ev("MDX.openSearch('abc')");await sleep(40);
    ok(inp(P).value==="abc"&&P.d.activeElement===inp(P)&&inp(P).selectionStart===3,"E1 the box is focused with the caret at the end");
    ok(!P.$(".mddlg .ssx").hidden,"E2 Clear shows while there is text");
    P.$(".mddlg .ssx").click();await sleep(40);
    ok(inp(P).value===""&&P.d.activeElement===inp(P)&&P.$(".mddlg .ssx").hidden,"E3 Clear empties the box, refocuses it, and hides itself");
    ok(P.$(".mddlg .ssk")&&P.$(".mddlg .ssk").textContent==="Recent"||P.$(".mddlg .ssn"),"E4 the empty box shows Recent (or its empty line)");
    key(P,"Escape",inp(P));ok(!P.$(".mddlg"),"E5 Esc closes");
    P.ev("MDX.openSearch('')");await sleep(20);P.$(".mddbk").dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));ok(!P.$(".mddlg"),"E6 a click outside (the backdrop) closes");
    ok(P.d.activeElement!==inp(P),"E7 focus leaves the closed dialog");
    P.ev("MDX.openSearch('')");await sleep(20);
    const cs=P.$$(".mddlg .ssch");ok(cs.length>=4&&cs.every(b=>b.tagName==="BUTTON"&&b.type==="button"),"E8 chips are buttons (Tab reaches them)");
    const fxi=cs.findIndex(b=>b.textContent==="Forex");cs[fxi].click();await sleep(20);
    ok(P.$$(".mddlg .ssch")[fxi].getAttribute("aria-pressed")==="true"&&P.$$(".mddlg .ssch")[0].getAttribute("aria-pressed")==="false","E9 a chip turns on (aria-pressed), All off");
    ok(ids(P).length===6&&ids(P)[0]==="EURUSD"&&P.$$(".mddlg .ssk").map(x=>x.textContent).join()==="Forex","E9b an empty box with a chip on lists that chip's symbols (not an empty list), under the chip's name",[ids(P),P.$$(".mddlg .ssk").map(x=>x.textContent)]);
    await type(P,"u");ok(ids(P).length>0&&ids(P).every(i=>P.ev("MDX.symTable().find(r=>r.id==="+JSON.stringify(i)+").cat")==="Forex"),"E10 the Forex chip keeps only Forex rows");
    const c1=P.$$(".mddlg .ssch")[1];key(P,"ArrowRight",c1);await sleep(20);
    ok(P.$$(".mddlg .ssch")[2].getAttribute("aria-pressed")==="true"&&P.d.activeElement===P.$$(".mddlg .ssch")[2],"E11 right arrow on a chip moves to the next chip and turns it on");
    key(P,"ArrowLeft",P.$$(".mddlg .ssch")[2]);await sleep(20);ok(P.$$(".mddlg .ssch")[1].getAttribute("aria-pressed")==="true","E12 left arrow goes back");
    key(P,"ArrowLeft",P.$$(".mddlg .ssch")[1]);key(P,"ArrowLeft",P.$$(".mddlg .ssch")[0]);await sleep(20);ok(P.$$(".mddlg .ssch")[0].getAttribute("aria-pressed")==="true","E13 left arrow stops at All");
    P.$$(".mddlg .ssch")[0].focus();key(P,"p",P.$$(".mddlg .ssch")[0]);ok(P.d.activeElement===inp(P),"E14 a letter typed while a chip has focus moves focus to the box");
    P.ev("mdDlg.close()");P.close()}
  /* ---------- M recent ---------- */
  {const P=await page();const all=["EURUSD","GBPUSD","USDJPY","AUDUSD","USDCHF","NZDUSD","XAUUSD","USOIL","US100","US500"];
    for(const a of all){await P.click(P.$('#side .mkc .mkr[data-mk="'+a+'"]'),true)}
    let rec=JSON.parse(P.w.localStorage.getItem("mdSymRecent"));
    ok(rec.length===8&&rec[0]==="US500"&&rec[7]==="USDJPY"&&new Set(rec).size===8,"M1 opening symbols from the MARKETS rows fills mdSymRecent: 8 at most, newest first",rec);
    P.w.localStorage.setItem("mdSymRecent",JSON.stringify(["GONE","GBPUSD","EURUSD"]));
    P.ev("MDX.openSearch('')");await sleep(40);
    ok(P.$(".mddlg .ssk").textContent==="Recent"&&ids(P).join()==="GBPUSD,EURUSD","M2 an empty box lists Recent, and ids no longer available are left out",ids(P));
    P.$$(".mddlg .ssr")[1].dispatchEvent(new P.w.MouseEvent("click",{bubbles:true}));await P.settle(true);
    rec=JSON.parse(P.w.localStorage.getItem("mdSymRecent"));ok(rec[0]==="EURUSD"&&rec.indexOf("GONE")>=0&&rec.length===3,"M3 picking from the list moves it to the front",rec);
    P.w.localStorage.setItem("mdSymRecent","{bad");P.ev("MDX.openSearch('')");await sleep(30);ok(!!P.$(".mddlg")&&rows(P).length===0,"M4 a damaged mdSymRecent is ignored");
    P.ev("mdDlg.close()");
    /* a fresh page reading the stored list: persistence */
    const Q=await page({open:{before:w=>{stub({calls:[]})(w);w.localStorage.setItem("mdSymRecent",'["GBPUSD"]')}}});Q.w.localStorage.setItem("mdSymRecent",'["GBPUSD"]');Q.ev("MDX.openSearch('')");await sleep(40);ok(ids(Q).join()==="GBPUSD","M5 the stored Recent list comes back after a reload");Q.ev("mdDlg.close()");Q.close();P.close()}
  /* ---------- O how it opens ---------- */
  {const P=await page();
    for(const ch of ["h","t","j","v","e","g","x"]){const e=key(P,ch);await sleep(10);const ok1=!!dlg(P)&&inp(P).value===ch&&e.defaultPrevented&&P.d.activeElement===inp(P);ok(ok1,"O1 plain \""+ch+"\" opens search with the letter in the box",[!!dlg(P),dlg(P)&&inp(P).value]);P.ev("mdDlg.close()")}
    for(const ch of ["f"]){key(P,ch);await sleep(10);ok(!dlg(P),"O2 \""+ch+"\" keeps the page's own tool (no search)");P.ev("mdDlg.close()")}
    /* KS1 replaces the old O2 for l and s (they armed the position tools): they are ordinary search letters now */
    for(const ch of ["l","s"]){key(P,ch);await sleep(10);ok(dlg(P),"O2 \""+ch+"\" opens the search like any letter (KS1)");P.ev("mdDlg.close()")}
    key(P,"h",null,{altKey:true});key(P,"e",null,{metaKey:true});key(P,"e",null,{ctrlKey:true});key(P,"1");key(P,"Escape");await sleep(10);ok(!dlg(P),"O3 Option / Cmd / Ctrl + letter, digits and Esc do not open it");
    const i=P.d.createElement("input");P.d.body.appendChild(i);i.focus();key(P,"h",i);key(P,"e",P.d.createElement("textarea"));await sleep(10);ok(!dlg(P),"O4 typing in any other input never opens it");i.remove();
    P.ev("DRW.hosts.ex.tool='line'");key(P,"h");await sleep(10);ok(!dlg(P),"O5 while a drawing tool is on, letters do not open it");P.ev("DRW.hosts.ex.tool=''");
    P.ev("S.view='plan'");key(P,"h");await sleep(10);ok(!dlg(P),"O6 not on the other tabs");P.ev("S.view='exec'");
    const b=P.$("[data-mdss]");ok(!!b&&b.tagName==="BUTTON"&&/^EURUSD/.test(b.textContent)&&b.closest(".exlg"),"O7 the symbol name in the legend is a button",b&&b.outerHTML.slice(0,120));
    await P.click(b,true);ok(!!dlg(P)&&inp(P).value==="","O8 clicking the symbol name opens search with an empty box");
    P.ev("mdDlg.close()");
    ok(P.ev("mdMenu.open({x:10,y:10,items:[{label:'a'}]})")&&(key(P,"h"),true),"O9 (menu open) setup");P.ev("mdMenu.close()");
    P.ev("MDX.openSearch('x')");key(P,"h");await sleep(10);ok(inp(P).value==="x","O10 a letter while the dialog is open types into it, never reopens");P.ev("mdDlg.close()");
    P.close()}
  /* ---------- P listeners, late perps ---------- */
  {const P=await page();const cnt={};for(const t of [P.w,P.d]){const a=t.addEventListener.bind(t),r=t.removeEventListener.bind(t),n=t===P.w?"w":"d";cnt[n]=0;t.addEventListener=(...x)=>{cnt[n]++;return a(...x)};t.removeEventListener=(...x)=>{cnt[n]--;return r(...x)}}
    P.ev("MDX.openSearch('e')");await sleep(40);P.ev("mdDlg.close()");await sleep(20);
    ok(cnt.w===0&&cnt.d===0,"P2 opening and closing leaves no listener on window / document",cnt);
    P.close()}
  /* ---------- N T-51 (M37 on main): the perps list's own groups, names and search words; the right column says CFD / Perp, never a company; one icon function ---------- */
  {const P=await page({st:{calls:[],none:true}});
    P.ev(`(function(){const M=(coin,o)=>Object.assign({id:"HL:"+coin,coin,px:100,prev:99,vol:1,dec:2,dex:coin.indexOf(":")>0?coin.split(":")[0]:"",group:"Crypto",name:coin.split(":").pop(),short:coin.split(":").pop(),find:coin.toLowerCase()},o);
      PV.list=[M("xyz:XYZ100",{name:"Nasdaq 100",short:"NQ",group:"Indices",tgroup:"Indices",tradeify:1,vol:5,find:"xyz100 xyz:xyz100 xyz nasdaq 100 nq us100 ndx tradeify"}),
        M("xyz:GOLD",{name:"Gold",short:"GC",group:"Commodities",tgroup:"Commodities",tradeify:2,vol:4,find:"gold xyz:gold xyz gc xau xauusd tradeify"}),
        M("flx:GOLD",{name:"Gold",short:"GC",group:"Commodities",vol:9,find:"gold flx:gold flx gc xau xauusd"}),
        M("xyz:BRENTOIL",{name:"Brent",short:"BR",group:"Commodities",tgroup:"Commodities",tradeify:3,vol:3,find:"brentoil xyz brent br ukoil"}),
        M("xyz:JP225",{name:"Japan 225",short:"NK",group:"Indices",vol:3,find:"jp225 xyz japan 225 nk nikkei"}),
        M("xyz:EUR",{name:"Euro",short:"EUR",group:"FX",tgroup:"FX",vol:2,find:"eur xyz:eur eurusd"}),
        M("xyz:TSLA",{name:"Tesla",group:"Stocks and more",tgroup:"Stocks and more",tradeify:26,vol:2,find:"tsla xyz:tsla tesla tradeify"}),
        M("xyz:ZZZ",{name:"Zeta",group:"Stocks and more",vol:1,find:"zzz xyz:zzz zeta"}),M("BTC",{tradeify:9,vol:8,find:"btc tradeify"})];
      PV.by={};for(const m of PV.list)PV.by[m.id]=m;return 1})()`);
    const T=P.ev("MDX.symTable()"),by=Object.fromEntries(T.map(r=>[r.id,r]));
    ok(JSON.stringify(P.ev("[...MDX.ss.cats(MDX.symTable())]"))==='["Indices","Commodities","Crypto","Stocks","Forex","More"]',"N1 the chips are the Markets card's groups (wlGroup / pvType: a stock the prop firm lists = Stocks, other stocks = More), in the card's order: Indices, Commodities, Crypto, Stocks, Forex, More",P.ev("[...MDX.ss.cats(MDX.symTable())]"));
    const n=by["HL:xyz:BRENTOIL"];ok(n&&n.sym==="Brent"&&n.cat==="Commodities"&&n.badge==="COMMODITY"&&n.src==="Perp"&&n.name==="Brent perpetual","N2 a builder-market perp with no twin among his markets (Brent): shown by mkName (the plain name, never HL:...), its group Commodities, kind Perp",n);
    ok(!by["HL:xyz:XYZ100"]&&!by["HL:xyz:GOLD"]&&!by["HL:flx:GOLD"]&&!by["HL:xyz:EUR"]&&by.US100&&by.XAUUSD&&by.EURUSD,"N2b T-55: a perp that is the same contract as one of his markets (Nasdaq 100 = US100, gold = XAUUSD, euro = EURUSD) is not listed again: his market is the row",Object.keys(by));
    P.ev("EX.sym='HL:xyz:XYZ100'");const by2=Object.fromEntries(P.ev("MDX.symTable()").map(r=>[r.id,r]));ok(by2["HL:xyz:XYZ100"]&&by2["HL:xyz:XYZ100"].sym==="Nasdaq 100","N2c the one on the chart stays in the list (as main's Markets card keeps it), shown as \"Nasdaq 100\"");P.ev("EX.sym='EURUSD'");
    ok(by["HL:xyz:JP225"].cat==="Indices"&&by["HL:xyz:TSLA"].cat==="Stocks"&&by["HL:xyz:ZZZ"].cat==="More"&&by["HL:BTC"].cat==="Crypto"&&by["HL:BTC"].sym==="BTC-PERP","N3 an index perp in Indices, a prop-firm stock in Stocks, another stock in More, crypto keeps BTC-PERP",["HL:xyz:JP225","HL:xyz:TSLA","HL:xyz:ZZZ"].map(k=>by[k].cat));
    const F=(q,c)=>P.ev("MDX.symFind(MDX.symTable(),"+JSON.stringify(q)+","+JSON.stringify(c||"")+").map(r=>r.id)");
    ok(F("nk")[0]==="HL:xyz:JP225"&&F("nikkei")[0]==="HL:xyz:JP225"&&F("br")[0]==="HL:xyz:BRENTOIL","N4 the list's search words find a perp (NK, Nikkei -> Japan 225; BR -> Brent)",[F("nk"),F("nikkei"),F("br")]);
    ok(JSON.stringify(F("us100"))==='["US100"]'&&JSON.stringify(F("nq"))==='[]',"N5 US100: once, as his market (T-55); the Nasdaq 100 perp is not a second row",[F("us100"),F("nq")]);
    ok(JSON.stringify(F("xauusd"))==='["XAUUSD"]',"N6 XAUUSD: once, as his market (both gold perps are the same contract)",F("xauusd"));
    ok(JSON.stringify(F("","Indices"))==='["US100","US500","US30","DXY","HL:xyz:JP225"]',"N7 the Indices chip: his indices, then the perps of that group",F("","Indices"));
    P.ev("MDX.openSearch('')");await sleep(40);const txt=[];
    for(const q of ["","a","gold","nq","eu"]){await type(P,q);txt.push(P.$(".mddlg").textContent+" "+[...P.$$(".mddlg [title],.mddlg [aria-label]")].map(e=>(e.getAttribute("title")||"")+" "+(e.getAttribute("aria-label")||"")).join(" "))}
    await type(P,"");for(const c of chips(P)){const b=[...P.$$(".mddlg .ssch")].find(x=>x.textContent===c);b.click();await sleep(40);txt.push(P.$(".mddlg").textContent)}P.$$(".mddlg .ssch")[0].click();await sleep(40);
    ok(!/ctrader|hyperliquid|tradeify|trade\.xyz|felix|\bxyz\b|flx/i.test(txt.join(" ")),"N8 no exchange, firm or builder name anywhere in the dialog (rows, chips, titles) for 5 queries and every chip (T-51)");
    const norm=e=>P.ev("(function(){const d=document.createElement('div');d.innerHTML="+e+";return d.innerHTML})()");/* the markup as the DOM writes it back */
    await type(P,"nk");const ico=rows(P)[0].querySelector(".ssi").innerHTML;ok(ico===norm("mkIcon('HL:xyz:JP225',28)")&&/svg/.test(ico),"N9 the row icon is the page's one icon function (mkIcon), the markup the MARKETS rows use");
    await type(P,"us100");const ic2=rows(P)[0].querySelector(".ssi").innerHTML;ok(ic2===norm("mkIcon('US100',28)"),"N10 a cTrader row uses mkIcon too");
    ok(P.errs.length===0,"N11 0 page errors",P.errs);P.ev("mdDlg.close()");P.close()}
  {const st={calls:[],delay:true},P=await page({st});P.ev("MDX.openSearch('')");await sleep(60);
    ok(JSON.stringify(chips(P))==='["All","Indices","Commodities","Forex"]',"P3 before the perps list arrives: cTrader rows and chips only",chips(P));
    await type(P,"btc");ok(rows(P).length===0,"P4 BTC is not there yet");
    P.st.release&&P.st.release();await sleep(200);
    ok(chips(P).indexOf("Crypto")>=0&&ids(P).join()==="HL:BTC","P5 the perps join when the perps code has them: Crypto chip, BTC-PERP row",[chips(P),ids(P)]);
    ok(P.st.calls.filter(u=>u==="/api/perps/markets").length===1,"P6 the list was asked for once, not per keystroke",P.st.calls.length);
    ok(P.errs.length===0,"P7 0 page errors",P.errs);P.ev("mdDlg.close()");P.close()}
  end()})().catch(e=>{console.log("CRASH "+(e&&e.stack||e));process.exit(1)});
