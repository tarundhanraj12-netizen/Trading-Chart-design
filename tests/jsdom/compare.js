// compare.js <outA> <outB>   (A = baseline, B = candidate). Exit code 1 on FAIL.
// Out-of-scope views (exec, desk, week, review, insights) and every sidebar: byte-identical or show the first difference.
// In-scope snapshots (plan, charts, cal, study + extra clicks): data-*/aria-* hook multiset, control counts, control order,
// visible text tokens (lost text = REVIEW, since copy edits are allowed), and new page errors.
// The Week tab (plan.*.main.html) was redesigned on purpose, so origin/main is no longer its reference: when plan_hooks.json exists,
// the plan snapshots are checked against it (hooks, control counts and order, text) instead of against outA.
// Write it from a reviewed render with: node compare.js --write-plan <outdir>   (MD_PLAN_BASE=main compares plan against outA again).
// The Calendar tab (cal.*.main.html) was redesigned in M10c. It is still compared with the base render (outA), not with a render of itself:
// every hook, control (tag + data-* attributes) and text token of the base that is gone from the candidate must be listed, with the reason, in
// cal_hooks.json ("lost", reviewed); anything else gone is a FAIL (hooks, controls) or a REVIEW (text). New hooks, controls and text are info only.
// Record the reviewed differences with: node compare.js --write-cal <outA> <outB>   (then add the reasons in "why"). MD_CAL_BASE=strict ignores the list.
// M10d (T-23): the Chart desk (desk) and Charts (charts) tabs are retired. Their base snapshots have no candidate counterpart; each is listed as
// "retired" (not a FAIL) only when the candidate rendered no such view at all (no errors.json key either). Out-of-scope snapshots stay
// byte-identical, except for the reviewed M10d text substitutions in M10D_SUBST, applied to the base side only: after them, A must equal B
// byte for byte (MD_M10D=strict turns them off).
// M11: exec.*.main.html may differ only inside the right panel element, whose base content must reappear as the Context tab, and in the
// toolbar Layers icon's pop-up attributes (F0 §5 "Layers moved"; M11_TB, base side only; see m11() below).
// M12: with an M11 base, exec.*.main.html may differ only by the two M12 cards at the top of the Context tab and the strip's bias (m12() below).
"use strict";
const fs=require("fs"),path=require("path");const {JSDOM}=require("jsdom");
// M24 (T-33): the Studies tab now renders in main (it was an empty frame), so study.*.main.html and study.*.studyEl.html are checked against
// plan_hooks.json too. MD_WRITE_ONLY=study with --write-plan rewrites only the study entries and keeps the plan entries as they were.
const PH_FILE=path.join(__dirname,"plan_hooks.json"),isPlan=f=>/^(plan\..*main|study\..*(main|studyEl))\.html$/.test(f);
if(process.argv[2]==="--write-plan"){const D=process.argv[3];if(!D){console.error("usage: node compare.js --write-plan <outdir>");process.exit(2)}const only=process.env.MD_WRITE_ONLY||"",o={};if(only&&fs.existsSync(PH_FILE)){const old=JSON.parse(fs.readFileSync(PH_FILE,"utf8"));for(const k of Object.keys(old))if(!k.startsWith(only+"."))o[k]=old[k]}
  for(const f of fs.readdirSync(D).filter(isPlan).filter(f=>!only||f.startsWith(only+".")).sort()){const p=parse(fs.readFileSync(path.join(D,f),"utf8"));o[f]={hooks:[...p.hooks].sort(),counts:p.counts,ctrls:p.ctrls,text:[...p.text].sort()}}
  fs.writeFileSync(PH_FILE,"{\n"+Object.keys(o).map(f=>JSON.stringify(f)+":"+JSON.stringify(o[f])).join(",\n")+"\n}\n");console.log("wrote "+PH_FILE+" ("+Object.keys(o).join(", ")+")");process.exit(0)}
const CH_FILE=path.join(__dirname,"cal_hooks.json"),isCal=f=>/^cal\..*main\.html$/.test(f);
const calLost=(a,b)=>{const pa=parse(a),pb=parse(b),ms=(x,y)=>msDiff(x,y).lost;const cnt=L=>{const m=new Map();for(const k of L)m.set(k,(m.get(k)||0)+1);return m};
  return {hooks:ms(pa.hooks,pb.hooks),ctrls:ms(cnt(pa.ctrls),cnt(pb.ctrls)),text:ms(pa.text,pb.text),gained:{hooks:msDiff(pa.hooks,pb.hooks).gained,ctrls:msDiff(cnt(pa.ctrls),cnt(pb.ctrls)).gained}}};
if(process.argv[2]==="--write-cal"){const [,, ,A0,B0]=process.argv;if(!A0||!B0){console.error("usage: node compare.js --write-cal <outA> <outB>");process.exit(2)}
  const old=fs.existsSync(CH_FILE)?JSON.parse(fs.readFileSync(CH_FILE,"utf8")):{};const o={why:old.why||{},lost:{}};
  for(const f of fs.readdirSync(A0).filter(isCal).sort()){const l=calLost(fs.readFileSync(path.join(A0,f),"utf8"),fs.readFileSync(path.join(B0,f),"utf8"));o.lost[f]={hooks:l.hooks,ctrls:l.ctrls,text:l.text}}
  fs.writeFileSync(CH_FILE,JSON.stringify(o,null,1)+"\n");console.log("wrote "+CH_FILE+" ("+Object.keys(o.lost).join(", ")+")");process.exit(0)}
const [A,B]=process.argv.slice(2);if(!A||!B){console.error("usage: node compare.js <outA> <outB>");process.exit(2)}
let fail=0,warn=0,review=0;const F=m=>{fail++;console.log("  FAIL  "+m)},W=m=>{warn++;console.log("  WARN  "+m)},R=m=>{review++;console.log("  REVIEW "+m)};
const rd=(d,f)=>{const p=path.join(d,f);return fs.existsSync(p)?fs.readFileSync(p,"utf8"):null};
const OUT_SCOPE=["exec","desk","week","review","insights"];
const RETIRED={desk:"Chart desk tab removed in M10d (T-23)",charts:"Charts tab removed in M10d (T-23)"};
const M10D_SUBST=[[/^review\./,"on the Chart desk or the Execution chart, then review them here.","on the Chart tab, then review them here.","Review's empty line no longer names the Chart desk"],
  [/^insights\./,"or draw them on the Chart desk: a position counts here","or draw them on the Chart tab: a position counts here","Insights' empty line no longer names the Chart desk"],
  [/^(week|review|insights|exec)\./,"data-godesk=","data-goex=","the Journal's 4H / 1H / 15m buttons open the Chart tab (data-goex) instead of the Chart desk"]];
const m10d=(f,a)=>{if(process.env.MD_M10D==="strict")return{a,n:[]};const n=[];for(const [re,x,y,why] of M10D_SUBST)if(re.test(f)&&a.includes(x)){a=a.split(x).join(y);n.push(why)}return{a,n}};
// M11 (F0 §5 M11): the Chart tab's right panel (<aside class="exside ...">) became a tabbed shell. For exec.*.main.html both sides are compared
// with that one element cut out (the rest of the Chart tab must stay byte-identical), and the base panel's content (without its M6 collapse
// button) must equal the candidate's Context tab byte for byte when that tab is shown; m11_right_panel.js checks the rest. MD_M11=strict turns it off.
const ASIDE=/<aside class="exside[^"]*"[^>]*>[\s\S]*?<\/aside>/;
const M11_TB=['<div class="exlayw tblay"><button type="button" class="tbi" data-act="exlay" aria-haspopup="dialog" aria-expanded="false" aria-label="Layers" title="Layers">',
  '<div class="exlayw tblay"><button type="button" class="tbi" data-act="exlay" aria-label="Layers" title="Layers (right panel)">'];
function m11(f,a,b){if(process.env.MD_M11==="strict"||!/^exec\./.test(f))return{ok:false,a,b};const ma=ASIDE.exec(a),mb=ASIDE.exec(b);if(!ma||!mb)return{ok:false,a,b,why:"no right panel found"};
  // F0 §5 "Layers moved": the toolbar Layers icon is no longer a pop-up button (no aria-haspopup / aria-expanded; title names the right panel);
  // that one reviewed change is applied to the base side (the icon, its wrapper and its place stay; m11_right_panel.js checks where it leads)
  const tb=x=>x.split(M11_TB[0]).join(M11_TB[1]),ta=a.includes(M11_TB[0]);
  const ca=tb(a).replace(ASIDE,"<aside/>"),cb=b.replace(ASIDE,"<aside/>");if(ca!==cb)return{ok:false,a:ca,b:cb,why:"differs outside the right panel"+(ta?" (after the toolbar Layers icon substitution)":"")};
  const pa=/^<aside class="exside"[^>]*><button type="button" class="exsx"[^>]*>[\s\S]*?<\/button>([\s\S]*)<\/aside>$/.exec(ma[0]),pb=/<div class="exrpb" id="exrpb" role="tabpanel" aria-labelledby="exrt-ctx">([\s\S]*)<\/div><\/aside>$/.exec(mb[0]);
  if(!pa)return{ok:true,why:"right panel collapsed in the base (strip; checked by m11_right_panel.js)"};
  if(!pb)return{ok:false,a:ma[0],b:mb[0],why:"no Context tab shown in the candidate"};
  return pa[1]===pb[1]?{ok:true,why:"the base panel's content = the Context tab, byte for byte (M11)"+(ta?"; toolbar Layers icon: the reviewed pop-up attributes substitution":"")}:{ok:false,a:pa[1],b:pb[1],why:"Context tab differs from the base panel's content"}}
// M12 (F0 §5 M12): with a base from M11 on (its right panel is the tabbed shell, aside.exside.exrpn or the strip), exec.*.main.html may
// differ only inside the right panel, and only by the Market Context and ICT Everything cards (details.mxc, two, at the top of the Context
// tab) and the strip's weekly bias (span.mxsb, at its foot): with those cut out of the candidate's panel, it must equal the base's byte for
// byte (outside the panel too). m12_context.js checks the cards themselves. MD_M12=strict turns it off.
const M12_CARDS=/<details class="mxc"[^>]*>[\s\S]*?<\/details>/g,M12_BIAS=/<span class="mxsb[^"]*"[^>]*>[^<]*<\/span>/g;
function m12(f,a,b){if(process.env.MD_M12==="strict"||!/^exec\./.test(f)||!/<aside class="exside (exrpn|exstrip)"/.test(a))return null;
  const ma=ASIDE.exec(a),mb=ASIDE.exec(b);if(!ma||!mb)return{ok:false,a,b,why:"no right panel found (M12)"};
  const ca=a.replace(ASIDE,"<aside/>"),cb=b.replace(ASIDE,"<aside/>");if(ca!==cb)return{ok:false,a:ca,b:cb,why:"differs outside the right panel (M12)"};
  const nc=(mb[0].match(M12_CARDS)||[]).length,nb=(mb[0].match(M12_BIAS)||[]).length,ctx=/aria-labelledby="exrt-ctx"/.test(mb[0]),strip=/^<aside class="exside exstrip"/.test(mb[0]);
  // M13 (F0 §5 M13): with the Sessions card in the candidate, the Context tab holds five cards (Market Context, ICT Everything, Sessions,
  // Today's Focus, Be active this week) and the base's Session rules / Be active this week blocks are gone; m13_sessions_focus.js checks
  // the three cards against those blocks (rule rows, today's cells, the grid byte for byte)
  const m13=ctx&&/<details class="mxc" data-exsec="ses"/.test(mb[0]),NC=m13?5:2;
  if(ctx&&(nc!==NC||!/<div class="exrpb" id="exrpb" role="tabpanel" aria-labelledby="exrt-ctx"><details class="mxc" data-exsec="mc"/.test(mb[0])||(m13&&!/<details class="mxc" data-exsec="ict"[^>]*>[\s\S]*?<\/details><details class="mxc" data-exsec="ses"[^>]*>[\s\S]*?<\/details><details class="mxc" data-exsec="tf"[^>]*>[\s\S]*?<\/details><details class="mxc" data-exsec="ba"/.test(mb[0]))))return{ok:false,a:ma[0],b:mb[0],why:"Context tab without the "+NC+" M12"+(m13?"/M13":"")+" cards at its top, in order ("+nc+")"};
  if(!ctx&&nc)return{ok:false,a:ma[0],b:mb[0],why:"M12 cards outside the Context tab"};
  if(!strip&&nb)return{ok:false,a:ma[0],b:mb[0],why:"strip bias outside the strip"};
  const cut=mb[0].replace(M12_CARDS,"").replace(M12_BIAS,""),base=m13?ma[0].replace(/<details data-exsec="(ses|ba)"[^>]*>[\s\S]*?<\/details>/g,""):ma[0];
  if(m13)ma[0]=base;
  return cut===base?{ok:true,why:"the right panel = the base's"+(ctx?(m13?" with Session rules / Be active this week replaced by the Sessions, Today's Focus and Be active this week cards (M13), + the Market Context and ICT Everything cards":" + the Market Context and ICT Everything cards")+" at the top of the Context tab":"")+(nb?" + the strip's weekly bias":"")+", byte for byte otherwise (M12)"}:{ok:false,a:ma[0],b:cut,why:"right panel differs from the base's beyond the M12 cards / strip bias"}}
const files=fs.readdirSync(A).filter(f=>f.endsWith(".html")).sort();
const PH=process.env.MD_PLAN_BASE!=="main"&&fs.existsSync(PH_FILE)?JSON.parse(fs.readFileSync(PH_FILE,"utf8")):null;
const CH=process.env.MD_CAL_BASE!=="strict"&&fs.existsSync(CH_FILE)?JSON.parse(fs.readFileSync(CH_FILE,"utf8")):null;
const fromRef=r=>({hooks:new Map(r.hooks),counts:r.counts,ctrls:r.ctrls,text:new Map(r.text)});
const inScope=f=>!f.endsWith(".side.html")&&!OUT_SCOPE.includes(f.split(".")[0]);
function firstDiff(a,b){let i=0;while(i<a.length&&i<b.length&&a[i]===b[i])i++;const s=Math.max(0,i-80);return "at char "+i+"\n      A: "+JSON.stringify(a.slice(s,i+120))+"\n      B: "+JSON.stringify(b.slice(s,i+120))}
function parse(html){const d=new JSDOM("<!doctype html><body>"+html+"</body>").window.document;const hooks=new Map(),ctrls=[],counts={button:0,input:0,textarea:0,select:0},text=new Map();
  const bump=(m,k)=>m.set(k,(m.get(k)||0)+1);
  for(const el of d.body.querySelectorAll("*")){const tag=el.tagName.toLowerCase();
    for(const a of el.attributes){if(a.name.startsWith("data-")||a.name.startsWith("aria-")||a.name==="role")bump(hooks,a.name+"="+a.value)}
    if(tag in counts){counts[tag]++;ctrls.push(tag+[...el.attributes].filter(a=>a.name.startsWith("data-")).map(a=>"["+a.name+"="+a.value+"]").join(""))}
    for(const k of ["title","placeholder","alt"])if(el.hasAttribute(k))for(const t of el.getAttribute(k).split(/\s+/).filter(Boolean))bump(text,t)}
  d.body.querySelectorAll("style,script").forEach(e=>e.remove());
  const tw=d.createTreeWalker(d.body,4);let nd;while((nd=tw.nextNode()))for(const t of nd.nodeValue.split(/\s+/).filter(Boolean))bump(text,t);
  return {hooks,ctrls,counts,text}}
function msDiff(a,b){const lost=[],gained=[];for(const [k,n] of a){const m=b.get(k)||0;if(m<n)lost.push(k+(n-m>1?" ×"+(n-m):""))}for(const [k,n] of b){const m=a.get(k)||0;if(n>m)gained.push(k+(n-m>1?" ×"+(n-m):""))}return{lost,gained}}
const eB0=JSON.parse(rd(B,"errors.json")||"{}");let retired=0;
// M14 (F0 §5 M14): the Chart tab's bottom panel (section.exbp) gained its tab bar, summary and body before the unchanged chevron button;
// that content is cut from B's exec.*.main.html before comparing (m14_bottom_panel.js checks it). MD_M14=strict turns it off.
const M14CUT=/(<section class="exbp" aria-label="Bottom panel">)[\s\S]*?(<button type="button" class="exbx")/;
// M16 (F0 §5 M16): with both panels open, the Today's Focus card moves from the Context tab into section.exftf beside the bottom panel;
// the move is undone in B's exec.*.main.html (the card goes back before the Be active card) before comparing, so the card itself must be
// byte-identical. m16_focus_slot.js checks the slot. MD_M16=strict turns it off.
const M16SLOT=/<section class="exftf exrpn" aria-label="Today’s Focus">(<details class="mxc" data-exsec="tf"[\s\S]*?<\/details>)<\/section>/;
function m16(b){const m=M16SLOT.exec(b);if(!m)return b;const c=b.replace(M16SLOT,""),k=c.indexOf('<details class="mxc" data-exsec="ba"');return k<0?b:c.slice(0,k)+m[1]+c.slice(k)}
// M17 (DECISIONS T-26): the right panel's tab bar gained a Watch tab after Layers; that button is cut from B before comparing
// (m17_watch.js checks the tab, the Watch panel and the rectangle's Watch popover). MD_M17=strict turns it off.
const M17TAB=/<button type="button" role="tab" id="exrt-wz" class="exrtb[^"]*" aria-selected="(true|false)" aria-controls="exrpb" data-exrt="wz">Watch<\/button>/;
// M20 (DECISIONS T-29): outside the Chart tab the side column's calendar moved into the "Calendar · month stats" fold at its bottom; B's side
// is put back as the old calendar + footer before comparing (the calendar itself must be byte-identical). m20_calendar_fold.js checks the fold.
// MD_M20=strict turns it off.
const M20SIDE=/^<div class="mdlc mdlc0"><details class="sidecal mdfold"( open(?:="")?)?><summary class="mdsum">[\s\S]*?<\/summary>([\s\S]*)<p class="mdnote">Green and red days show that day's result\.<\/p><\/details><\/div><div class="sfoot mdft">/;
function m20(f,b){if(process.env.MD_M20==="strict"||/^exec\./.test(f)||!/\.side\.html$/.test(f))return b;return b.replace(M20SIDE,(m,o,cal)=>cal+'<div class="sfoot"><span>Green and red days show that day\'s result.</span>')}
for(const f of files){const a=rd(A,f);let b=rd(B,f);if(b!==null)b=m20(f,b);if(b!==null&&process.env.MD_M17!=="strict")b=b.replace(M17TAB,"");if(b!==null&&process.env.MD_M14!=="strict"&&/^exec\..*main\.html$/.test(f)){b=b.replace(M14CUT,"$1$2");if(process.env.MD_M16!=="strict")b=m16(b)}
  if(b===null){const v=f.split(".")[0];if(RETIRED[v]&&!(v in eB0)){retired++;console.log("  retired "+f+": "+RETIRED[v]);continue}F(f+": missing in B");continue}
  if(!inScope(f)){if(a===b)console.log("  ok    "+f+" byte-identical");else{const x=m10d(f,a),z=m12(f,x.a,b);if(z){if(z.ok)console.log("  ok    "+f+" byte-identical outside the M12 cards; "+z.why);else F(f+" differs ("+z.why+") "+firstDiff(z.a,z.b));continue}const y=m11(f,x.a,b);if(x.n.length&&x.a===b)console.log("  ok    "+f+" byte-identical after the reviewed M10d substitutions: "+x.n.join("; "));
    else if(y.ok)console.log("  ok    "+f+" byte-identical outside the right panel"+(x.n.length?" (after the reviewed M10d substitutions)":"")+"; "+y.why);else F(f+" differs (must be byte-identical"+(y.why?"; "+y.why:"")+") "+firstDiff(y.a,y.b))}continue}
  if(isCal(f)&&a!==b&&process.env.MD_CAL_BASE!=="main"){/* the Calendar against the base render, with the reviewed list of what it no longer shows */
    const l=calLost(a,b),ok=(CH&&CH.lost&&CH.lost[f])||{hooks:[],ctrls:[],text:[]},n0=fail+review;
    const un=(L,K)=>L.filter(x=>!(ok[K]||[]).includes(x)),gone=(L,K)=>(ok[K]||[]).filter(x=>!L.includes(x));
    console.log("  ..    "+f+" against the base render (reviewed differences in cal_hooks.json)");
    const uh=un(l.hooks,"hooks"),uc=un(l.ctrls,"ctrls"),ut=un(l.text,"text");
    if(uh.length)F(f+": base hooks gone (not in cal_hooks.json): "+uh.slice(0,12).join(" | "));
    if(uc.length)F(f+": base controls gone (not in cal_hooks.json): "+uc.slice(0,12).join(" | "));
    if(ut.length)R(f+": base text gone (not in cal_hooks.json): "+ut.slice(0,40).join(" "));
    const back=["hooks","ctrls","text"].map(K=>gone(l[K],K).length).reduce((x,y)=>x+y,0);if(back)console.log("  info  "+f+": "+back+" listed differences no longer occur");
    console.log("  info  "+f+": "+l.hooks.length+" hooks, "+l.ctrls.length+" controls, "+l.text.length+" text tokens of the base gone, all listed; added: "+l.gained.hooks.length+" hooks, "+l.gained.ctrls.length+" controls");
    if(fail+review===n0)console.log("  ok    "+f+" keeps every base hook / control / text except the reviewed list");continue}
  const ref=PH&&isPlan(f)&&PH[f];
  if(!ref&&a===b){console.log("  ok    "+f+" byte-identical");continue}
  console.log("  ..    "+f+(ref?" against plan_hooks.json":" changed")+": checking hooks");
  const pa=ref?fromRef(ref):parse(a),pb=parse(b),n0=fail+warn+review;const h=msDiff(pa.hooks,pb.hooks);
  // group by attribute name to show changed values
  const byName=(L)=>{const m={};for(const x of L){const k=x.slice(0,x.indexOf("="));(m[k]=m[k]||[]).push(x.slice(x.indexOf("=")+1))}return m};
  const lostN=byName(h.lost),gainN=byName(h.gained);
  for(const k of Object.keys(lostN))F(f+": hook "+k+" lost "+JSON.stringify(lostN[k].slice(0,8))+(gainN[k]?" / gained "+JSON.stringify(gainN[k].slice(0,8)):"")+(lostN[k].length>8?" …("+lostN[k].length+")":""));
  for(const k of Object.keys(gainN))if(!lostN[k])W(f+": hook "+k+" added "+JSON.stringify(gainN[k].slice(0,8)));
  for(const t of Object.keys(pa.counts))if(pa.counts[t]!==pb.counts[t])F(f+": "+t+" count "+pa.counts[t]+" -> "+pb.counts[t]);
  if(pa.ctrls.join("\n")!==pb.ctrls.join("\n")){let i=0;while(pa.ctrls[i]===pb.ctrls[i])i++;F(f+": control order/signature differs at #"+i+": A "+pa.ctrls[i]+" | B "+pb.ctrls[i])}
  const t=msDiff(pa.text,pb.text);if(t.lost.length)R(f+": text tokens gone: "+t.lost.slice(0,40).join(" ")+(t.lost.length>40?" …(+"+(t.lost.length-40)+")":""));
  if(t.gained.length)console.log("  info  "+f+": text tokens added: "+t.gained.slice(0,30).join(" ")+(t.gained.length>30?" …":""));
  if(ref&&fail+warn+review===n0)console.log("  ok    "+f+" matches plan_hooks.json");}
for(const f of fs.readdirSync(B).filter(f=>f.endsWith(".html")))if(!files.includes(f))W("extra file in B: "+f);
// errors
const ea=JSON.parse(rd(A,"errors.json")||"{}"),eb=JSON.parse(rd(B,"errors.json")||"{}");
for(const v of Object.keys(eb)){const sa=new Set((ea[v]||[]).map(e=>e.kind+":"+e.msg));const seen=new Set();for(const e of eb[v]||[]){const k=e.kind+":"+e.msg;if(sa.has(k)||seen.has(k))continue;seen.add(k);F("new page error in "+v+": ["+e.kind+"] "+e.msg+(e.count>1?" (x"+e.count+")":"")+" "+(e.at||""))}}
console.log("compare: "+(fail?"FAIL":"PASS")+" ("+fail+" fail, "+warn+" warn, "+review+" review"+(retired?", "+retired+" retired snapshots":"")+")");
process.exit(fail?1:0);
