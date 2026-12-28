// csslint.js <old.html> <new.html>: diff the CSS of all <style> blocks; FAIL any added/changed/removed rule not scoped under
// .wk2 / .chw / .chg / .ec / #studyEl (and the CI1 shells, see its block below) (also inside @media/@container/@supports), any :root change, any new @font-face/@keyframes.
// Reports hex/rgb/hsl colour literals in added or changed rules. Exit code 1 on FAIL.
// M10d (T-23): a removed rule is also allowed when each of its selectors starts at a class of the retired Charts tab (RETIRED_CLS) that the
// new file no longer uses outside its <style> blocks (checked here, so a class still in use is never let through).
"use strict";
const fs=require("fs");
const [OLD,NEW]=process.argv.slice(2);if(!OLD||!NEW){console.error("usage: node csslint.js <old.html> <new.html>");process.exit(2)}
const ROOT=/^(\.wk2|\.chw|\.chg|\.ec|#studyEl|\.stdy|\.drwbar \.wzp|\.drwbar \.rr|\.jimp|#side \.pv[a-z]+|#side \.wl[a-z]+|#side \.wlc \.mkh|\.mpop|\.mpopen|\.mpgh)(?![\w-])/;/* M27: the Watch popover; M28: the long/short bar; M31: the Journal CSV import; M35: the PERPS section; M38: the Markets card in groups; M42: the Add markets panel */
const ALLOWED_LITERALS=new Set(["#089981","#f23645"]); // Chart-tab candle colours (contract §3)
function styles(html){const out=[];const re=/<style[^>]*>([\s\S]*?)<\/style>/gi;let m;while((m=re.exec(html)))out.push(m[1]);return out.join("\n")}
function strip(css){return css.replace(/\/\*[\s\S]*?\*\//g," ")}
// returns [{ctx, sel, body}] ; ctx = enclosing at-rule preludes joined by " > "
function parse(css,ctx,out){let i=0;const n=css.length;
  while(i<n){while(i<n&&/\s/.test(css[i]))i++;if(i>=n)break;
    // prelude up to { or ; (respect strings and parens)
    let j=i,q=null,par=0;for(;j<n;j++){const c=css[j];if(q){if(c==="\\"){j++;continue}if(c===q)q=null;continue}if(c==='"'||c==="'"){q=c;continue}if(c==="(")par++;else if(c===")")par--;else if(par===0&&(c==="{"||c===";"||c==="}"))break}
    const pre=css.slice(i,j).trim().replace(/\s+/g," ");
    if(j>=n){if(pre)out.push({ctx,sel:pre,body:"",bad:true});break}
    if(css[j]===";"||css[j]==="}"){if(pre)out.push({ctx,sel:pre,body:"",stmt:true});i=j+1;continue}
    // find matching }
    let k=j+1,d=1;q=null;for(;k<n;k++){const c=css[k];if(q){if(c==="\\"){k++;continue}if(c===q)q=null;continue}if(c==='"'||c==="'"){q=c;continue}if(c==="{")d++;else if(c==="}"){d--;if(!d)break}}
    const inner=css.slice(j+1,k);
    if(/^@(media|supports|container|layer|document)\b/i.test(pre))parse(inner,(ctx?ctx+" > ":"")+pre,out);
    else out.push({ctx,sel:pre,body:inner.trim().replace(/\s+/g," ").replace(/\s*([:;,{}])\s*/g,"$1").replace(/;$/,"")});
    i=k+1}
  return out}
const rules=h=>parse(strip(styles(h)),"",[]);
const key=r=>r.ctx+" || "+r.sel;
function group(L){const m=new Map();for(const r of L){const k=key(r);if(!m.has(k))m.set(k,[]);m.get(k).push(r.body)}return m}
const a=rules(fs.readFileSync(OLD,"utf8")),b=rules(fs.readFileSync(NEW,"utf8"));
const ga=group(a),gb=group(b);
const added=[],removed=[],changed=[];
for(const [k,bodies] of gb){const old=(ga.get(k)||[]).slice();const nb=[];for(const x of bodies){const i=old.indexOf(x);if(i>=0)old.splice(i,1);else nb.push(x)}
  if(nb.length&&old.length){const z=Math.min(nb.length,old.length);for(let i=0;i<z;i++)changed.push({k,from:old[i],to:nb[i]});nb.slice(z).forEach(x=>added.push({k,to:x}));old.slice(z).forEach(x=>removed.push({k,from:x}))}
  else{nb.forEach(x=>added.push({k,to:x}));old.forEach(x=>removed.push({k,from:x}))}}
for(const [k,bodies] of ga)if(!gb.has(k))bodies.forEach(x=>removed.push({k,from:x}));
let fail=0;const F=m=>{fail++;console.log("  FAIL  "+m)};
const RETIRED_CLS=["chw","chg","chh","chst","chc","chct","chps","chp","chpc","chpl","chpv","chstar"]; // the Charts tab, removed in M10d (T-23)
const NEWBODY=fs.readFileSync(NEW,"utf8").replace(/<style[^>]*>[\s\S]*?<\/style>/gi,"");
const DEAD=RETIRED_CLS.filter(c=>!new RegExp("(^|[^\\w-])"+c+"(?![\\w-])").test(NEWBODY));
const retired=k=>{const sel=k.slice(k.indexOf(" || ")+4);return!/^@/.test(sel)&&sel.split(/,(?![^(]*\))/).every(x=>{const m=/^\.([\w-]+)/.exec(x.trim());return!!m&&DEAD.includes(m[1])})};
let nRet=0;
function scoped(k){const sel=k.slice(k.indexOf(" || ")+4);if(/^@/.test(sel))return false;
  return sel.split(/,(?![^(]*\))/).map(s=>s.trim()).every(s=>ROOT.test(s))}
const isRoot=k=>/(^|,)\s*:root\b/.test(k.slice(k.indexOf(" || ")+4));
const short=s=>s.length>160?s.slice(0,160)+"…":s;
const lits=s=>(s.match(/#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\([^)]*\)/g)||[]);
console.log("CSS rules: old "+a.length+", new "+b.length+" | added "+added.length+", removed "+removed.length+", changed "+changed.length);
// M11 (right panel shell): an added rule is also allowed when it sits in the "MARKET DESK M11" block and every selector starts at the right
// panel (.exw2 .exrpn, .exw2 .exside.exrpn; the class is not .exrp, the Replay bar's) or its strip (.exw2 .exside.exstrip); the block's every rule must be so rooted
const M11ROOT=/^\.exw2 \.(exrpn|exside\.exrpn|exside\.exstrip)(?![\w-])/,m11Keys=new Set();
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M11"),j=NH.indexOf("/* END MARKET DESK M11 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){if(!r.stmt&&!r.bad&&r.sel.split(/,(?![^(]*\))/).every(x=>M11ROOT.test(x.trim())))m11Keys.add(key(r));else{bad++;F("M11 rule not rooted at the right panel: "+short(r.ctx+" "+r.sel))}}
    console.log("M11 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the right panel / strip")}}
// M11W (T-24, the Week tab as design C): an added rule is also allowed when it sits in the "MARKET DESK M11W" block, inside
// @media(min-width:861px), and every selector starts at .shell.wkw (the shell on the Week tab: its side column hidden, one grid column);
// the block's other rules must be rooted at .wk2 (checked by the normal scope rule as well)
const M11WROOT=/^\.shell\.wkw(?![\w-])/,m11wKeys=new Set();
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M11W"),j=NH.indexOf("/* END MARKET DESK M11W */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0,sh=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&sels.every(x=>M11WROOT.test(x))&&/^@media\s*\(min-width:\s*861px\)$/.test(r.ctx)){m11wKeys.add(key(r));sh++}
      else if(r.stmt||r.bad||!sels.every(x=>ROOT.test(x))){bad++;F("M11W rule neither .shell.wkw inside @media(min-width:861px) nor rooted at .wk2: "+short(r.ctx+" "+r.sel))}}
    console.log("M11W block: "+L.length+" rules, "+sh+" .shell.wkw rules inside @media(min-width:861px), "+(bad?bad+" not rooted":"the rest rooted at .wk2"))}}
// M12 (Market Context / ICT Everything cards): the same rule for the "MARKET DESK M12" block, rooted at the right panel or its strip
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M12"),j=NH.indexOf("/* END MARKET DESK M12 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){if(!r.stmt&&!r.bad&&r.sel.split(/,(?![^(]*\))/).every(x=>M11ROOT.test(x.trim())))m11Keys.add(key(r));else{bad++;F("M12 rule not rooted at the right panel: "+short(r.ctx+" "+r.sel))}}
    console.log("M12 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the right panel / strip")}}
// M13 (Sessions card, Today's Focus, MARKETS rows): the "MARKET DESK M13" block; each rule rooted at the right panel (as M12) or at the
// MARKETS rows of the Chart tab's left column (.mkl .mkr: the M9 card's list, more specific than the M9 rules it overrides)
const M13MK=/^(\.mkl \.mkr(?![\w-])|\.side \.mkl$|\.side \.mdlc:has\(\.mkc\)(::-webkit-scrollbar)?$)/; // plus the list padding and the Chart tab's left-column scrollbar (hidden; it still scrolls)
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M13"),j=NH.indexOf("/* END MARKET DESK M13 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0,mk=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&!r.ctx&&sels.every(x=>M11ROOT.test(x)||M13MK.test(x))){m11Keys.add(key(r));if(sels.every(x=>M13MK.test(x)))mk++}else{bad++;F("M13 rule not rooted at the right panel or the MARKETS rows: "+short(r.ctx+" "+r.sel))}}
    console.log("M13 block: "+L.length+" rules, "+(bad?bad+" not rooted":(L.length-mk)+" rooted at the right panel, "+mk+" at the MARKETS rows (.mkl .mkr)"))}}
// M14 (the Chart tab's bottom panel): the "MARKET DESK M14" block; each rule rooted at .exw2 .exbp (or .exw2.exbc .exbp when collapsed)
const M14R=/^\.exw2(\.exbc)? \.exbp(?![\w-])/;
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M14"),j=NH.indexOf("/* END MARKET DESK M14 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&!r.ctx&&sels.every(x=>M14R.test(x)))m11Keys.add(key(r));else{bad++;F("M14 rule not rooted at the bottom panel: "+short(r.ctx+" "+r.sel))}}
    console.log("M14 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the bottom panel (.exw2 .exbp)")}}
// M15 (chart legend type): the "MARKET DESK M15" block; each rule rooted at .exw2 .exlg
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M15"),j=NH.indexOf("/* END MARKET DESK M15 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&!r.ctx&&sels.every(x=>/^\.exw2 \.exlg(?![\w-])/.test(x)))m11Keys.add(key(r));else{bad++;F("M15 rule not rooted at the chart legend: "+short(r.ctx+" "+r.sel))}}
    console.log("M15 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the chart legend (.exw2 .exlg)")}}
// M16 (Today's Focus slot beside the bottom panel): the "MARKET DESK M16" block; each rule rooted at .exw2 .exftf (one @media rule)
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M16"),j=NH.indexOf("/* END MARKET DESK M16 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&sels.every(x=>/^\.exw2(\.focus)? \.exftf(?![\w-])/.test(x)))m11Keys.add(key(r));else{bad++;F("M16 rule not rooted at the Today's Focus slot: "+short(r.ctx+" "+r.sel))}}
    console.log("M16 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the Today's Focus slot (.exw2 .exftf)")}}
// M17 (DECISIONS T-26, watched zones): the "MARKET DESK M17" block; each rule rooted at the drawing bar's Watch popover / button
// (.drwbar .wzp, .drwbar .btn.wzon) or the right panel's Watch tab (.exw2 .exrpn .wz*)
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M17"),j=NH.indexOf("/* END MARKET DESK M17 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&!r.ctx&&sels.every(x=>/^(\.drwbar \.wzp(?![\w-])|\.drwbar \.btn\.wzon$|\.exw2 \.exrpn \.wz[a-z](?![\w-]))/.test(x)))m11Keys.add(key(r));else{bad++;F("M17 rule not rooted at the Watch popover or tab: "+short(r.ctx+" "+r.sel))}}
    console.log("M17 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the Watch popover (.drwbar .wzp) or the Watch tab (.exw2 .exrpn .wz*)")}}
// M18 (DECISIONS T-27): the "MARKET DESK M18" block; each rule rooted at the Week tab (.wk2) or the Chart tab's drawing bar with an open popover
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M18"),j=NH.indexOf("/* END MARKET DESK M18 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&!r.ctx&&sels.every(x=>/^(\.wk2 \.wt-p(line|glow|halo)$|\.exbox \.drwbar:has\(\.drwop\)$)/.test(x)))m11Keys.add(key(r));else{bad++;F("M18 rule not rooted at the Week line or the drawing bar's popover: "+short(r.ctx+" "+r.sel))}}
    console.log("M18 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the Week line (.wk2 .wt-p*) or the drawing bar's open popover")}}
// M20 (DECISIONS T-29): the "MARKET DESK M20" block; one rule, the open calendar fold in the side column
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M20"),j=NH.indexOf("/* END MARKET DESK M20 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&!r.ctx&&sels.every(x=>/^\.side \.sidecal\[open\] \.(cal|mwrap)$/.test(x)))m11Keys.add(key(r));else{bad++;F("M20 rule not rooted at the open calendar fold: "+short(r.ctx+" "+r.sel))}}
    console.log("M20 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the open calendar fold (.side .sidecal[open])")}}
// M22 (DECISIONS T-31): the "MARKET DESK M22" block; the shell's first column at 68 px while the calendar-only left column is collapsed (.shell.lcol), desktop widths only
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK M22"),j=NH.indexOf("/* END MARKET DESK M22 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&/^@media\(min-width:861px\)( and \(max-width:1280px\))?$/.test(r.ctx)&&sels.every(x=>/^\.shell\.lcol(\.aihide|\.dkwide)?$/.test(x))&&/^grid-template-columns:68px /.test(r.body||""))m11Keys.add(key(r));else{bad++;F("M22 rule not a .shell.lcol column rule in the desktop media: "+short(r.ctx+" "+r.sel))}}
    console.log("M22 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" .shell.lcol column widths (desktop only)")}}
// CI1 (DECISIONS T-58): the "MARKET DESK CI1" block (shared popover shells for the Chart tab's interactions; CI2-CI4 add their rules inside it at the slot comments);
// each rule rooted at #mdLayer (the fixed layer made on first use), .mdpop (menu), .mddbk / .mddlg (dialog) or .mdftb (floating toolbar). No :root, no colour literal (checked below with the others).
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK CI1"),j=NH.indexOf("/* END MARKET DESK CI1 */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&!r.ctx&&sels.every(x=>/^(#mdLayer|\.mdpop|\.mddbk|\.mddlg|\.mdftb)(?![\w-])/.test(x)))m11Keys.add(key(r));else{bad++;F("CI1 rule not rooted at #mdLayer / .mdpop / .mddbk / .mddlg / .mdftb: "+short(r.ctx+" "+r.sel))}}
    console.log("CI1 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the shared popover shells (#mdLayer, .mdpop, .mddbk, .mddlg, .mdftb)")}}
// WL1 (the resizable Markets column): the "MARKET DESK WL1" block; each rule rooted at the divider (#wl1h), the <html> state classes (html.wl1*) or the
// Chart row's added cell (#side .mka). The colour-literal and :root checks below apply to it as to every rule
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK WL1 ("),j=NH.indexOf("/* END MARKET DESK WL1 */",i);
  if(i>=0&&j>i){const L=rules("<style>"+NH.slice(i,j)+"</style>");let bad=0;
    for(const r of L){const sels=r.sel.split(",").map(x=>x.trim());
      if(!r.stmt&&!r.bad&&sels.every(x=>/^(#wl1h(?![\w-])|html\.wl1(drag|s|h|n1|n2)(?![\w-])|#side \.mka(?![\w-]))/.test(x)))m11Keys.add(key(r));else{bad++;F("WL1 rule not rooted at #wl1h / html.wl1* / #side .mka: "+short(r.ctx+" "+r.sel))}}
    console.log("WL1 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the divider, the <html> state classes or the row's added cell")}}
// WD1 (remove a market from the Markets column): the "MARKET DESK WD1" block; its bins are rooted at the three Markets columns (allowed roots
// above), and only its Undo note may sit at the page's toast (.toast.wdt, .toast .wdu), which lives outside every tab root
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK WD1:"),j=NH.indexOf("/* END MARKET DESK WD1 */",i);
  if(i>=0&&j>i){const L=rules("<style>"+NH.slice(i,j)+"</style>");let n=0;
    for(const r of L){const sels=r.sel.split(",").map(x=>x.trim());
      if(!r.stmt&&!r.bad&&sels.every(x=>/^\.toast(\.wdt| \.wdu)(?![\w-])/.test(x))){m11Keys.add(key(r));n++}}
    console.log("WD1 block: "+L.length+" rules, "+n+" at the Undo note (.toast.wdt / .toast .wdu)")}}
// RR2 (the long / short position tool): the "MARKET DESK RR2" block; each rule rooted at the position's floating toolbar (.mdftb.rr2tb)
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK RR2:"),j=NH.indexOf("/* END MARKET DESK RR2 */",i);
  if(i>=0&&j>i){const L=rules("<style>"+NH.slice(i,j)+"</style>");let bad=0;
    for(const r of L){const sels=r.sel.split(",").map(x=>x.trim());
      if(!r.stmt&&!r.bad&&sels.every(x=>/^\.mdftb\.rr2tb(?![\w-])/.test(x)))m11Keys.add(key(r));else{bad++;F("RR2 rule not rooted at .mdftb.rr2tb: "+short(r.ctx+" "+r.sel))}}
    console.log("RR2 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the position toolbar")}}
// PN1 (resizable side and bottom panels): the "MARKET DESK PN1" block; each rule rooted at the dividers (#pn1r, #pn1b) or the <html> state classes (html.pnr* / html.pnb* / html.pn1d*)
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK PN1 ("),j=NH.indexOf("/* END MARKET DESK PN1 */",i);
  if(i>=0&&j>i){const L=rules("<style>"+NH.slice(i,j)+"</style>");let bad=0;
    for(const r of L){const sels=r.sel.split(/,(?![^(]*\))/).map(x=>x.trim());
      if(!r.stmt&&!r.bad&&sels.every(x=>/^(#pn1[rb](?![\w-])|html\.(pnrs|pnrh|pnbs|pnbh|pn1dr|pn1db)(?![\w-]))/.test(x)))m11Keys.add(key(r));else{bad++;F("PN1 rule not rooted at #pn1r / #pn1b / html.pn*: "+short(r.ctx+" "+r.sel))}}
    console.log("PN1 block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at the dividers or the <html> state classes")}}
for(const x of added){console.log("  +     "+short(x.k)+" { "+short(x.to)+" }");if(isRoot(x.k))F(":root block added: "+x.k);else if(!scoped(x.k)&&!m11Keys.has(x.k)&&!m11wKeys.has(x.k))F("added rule not scoped under .wk2/.chw/.chg/.ec/#studyEl: "+short(x.k))}
// M11 (F0 §5 "Layers moved"): the toolbar Layers icon opens the right panel's Layers tab, so the pop-up's own placement rule may go, and
// only while the new file's toolbar Layers wrapper (.tblay) holds no pop-up (no exLayHtml call in it)
const M11GONE=[".tblay .exlayp"],tbLine=(fs.readFileSync(NEW,"utf8").split("\n").find(l=>l.includes('class="exlayw tblay"'))||""),m11Gone=k=>M11GONE.includes(k.slice(k.indexOf(" || ")+4))&&!!tbLine&&!/exLayHtml\(/.test(tbLine);let nGone=0;
for(const x of removed){console.log("  -     "+short(x.k)+" { "+short(x.from)+" }");if(isRoot(x.k))F(":root block removed/changed: "+x.k);else if(retired(x.k))nRet++;else if(m11Gone(x.k))nGone++;else if(!scoped(x.k))F("removed rule not scoped: "+short(x.k))}
if(nGone)console.log("M11 removed "+nGone+" rule(s) of the old toolbar Layers pop-up (the icon opens the right panel's Layers tab; .tblay holds no pop-up)");
if(removed.length&&RETIRED_CLS.some(c=>!DEAD.includes(c)))console.log("Charts-tab classes still used outside <style> (their rules may not go): "+RETIRED_CLS.filter(c=>!DEAD.includes(c)).join(" "));
if(nRet)console.log("removed with the retired Charts tab (M10d, T-23): "+nRet+" rules, every selector starting at an unused Charts class ("+DEAD.join(" ")+")");
for(const x of changed){console.log("  ~     "+short(x.k)+"\n          was { "+short(x.from)+" }\n          now { "+short(x.to)+" }");if(isRoot(x.k))F(":root block changed: "+x.k);else if(!scoped(x.k))F("changed rule not scoped: "+short(x.k))}
// the Calendar list block (M10c): every rule in it is rooted at .ec (the Calendar tab's root), not just at one of the allowed roots
{const NH=fs.readFileSync(NEW,"utf8"),i=NH.indexOf("/* MARKET DESK CALENDAR LIST"),j=NH.indexOf("/* END MARKET DESK CALENDAR LIST */");
  if(i>=0&&j>i){const L=parse(strip(NH.slice(i,j)),"",[]);let bad=0;for(const r of L)if(r.stmt||r.bad||!r.sel.split(/,(?![^(]*\))/).every(x=>/^\.ec(?![\w-])/.test(x.trim()))){bad++;F("CALENDAR LIST rule not rooted at .ec: "+short(r.sel))}
    console.log("CALENDAR LIST block: "+L.length+" rules, "+(bad?bad+" not":"all")+" rooted at .ec")}}
const newLit=[];for(const x of added.concat(changed)){const before=new Set(lits(x.from||""));for(const l of lits(x.to))if(!before.has(l))newLit.push([x.k,l])}
for(const [k,l] of newLit)console.log("  "+(ALLOWED_LITERALS.has(l.toLowerCase())?"info ":"WARN ")+" colour literal "+l+" in "+short(k)+(ALLOWED_LITERALS.has(l.toLowerCase())?" (Chart-tab candle colour, allowed)":" (use a var(--token))"));
console.log("csslint: "+(fail?"FAIL":"PASS")+" ("+fail+" fail, "+newLit.filter(([k,l])=>!ALLOWED_LITERALS.has(l.toLowerCase())).length+" new colour literals)");
process.exitCode=fail?1:0; // not process.exit(): with stdout on a pipe it can cut the last lines
