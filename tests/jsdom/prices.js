// Deterministic synthetic price files for the harness (~/TradingCharts/data_live/<CODE>_{5m,15m,4H,D1}_ET.csv).
// Times are New York wall-clock written as plain "YYYY-MM-DD HH:MM" (like the cTrader export); D1 uses a "day" column.
"use strict";
const SYMS={EURUSD:[1.0850,5],GBPUSD:[1.2700,5],USDJPY:[151.2,3],AUDUSD:[0.6600,5],USDCHF:[0.8800,5],NZDUSD:[0.6000,5],
  XAUUSD:[2650,2],USOIL:[70,2],US100:[21000,2],US500:[6000,2],US30:[43000,2],DXY:[104,3]};
const CODE={US100:"NQ",US500:"ES",US30:"YM",XAUUSD:"GC",USOIL:"CL"};
function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}}
function seedOf(s){let h=2166136261;for(const c of s)h=Math.imul(h^c.charCodeAt(0),16777619);return h>>>0}
const pad=n=>String(n).padStart(2,"0");
const fmtT=ms=>{const d=new Date(ms);return d.getUTCFullYear()+"-"+pad(d.getUTCMonth()+1)+"-"+pad(d.getUTCDate())+" "+pad(d.getUTCHours())+":"+pad(d.getUTCMinutes())};
// market open: Sun 18:00 -> Fri 17:00 ET, closed 17:00-18:00 daily (ms are ET wall-clock as UTC)
function open(ms){const d=new Date(ms),w=d.getUTCDay(),h=d.getUTCHours();if(w===6)return false;if(w===5&&h>=17)return false;if(w===0&&h<18)return false;return h!==17}
const LAST=Date.UTC(2026,11,15,8,0); // last bar start: Tue 15 Dec 2026 08:00 ET ("now" is 08:10 ET)
function walk(sym,tf,n,stepMs,anchor,dec,vol){const r=rng(seedOf(sym+tf));const times=[];let t=LAST-(LAST%stepMs===0?0:LAST%stepMs);
  // align to step in wall-clock minutes from midnight
  const day=Date.UTC(2026,11,15);t=day+Math.floor((LAST-day)/stepMs)*stepMs;
  while(times.length<n){if(open(t))times.push(t);t-=stepMs}times.reverse();
  // walk backward from the anchor so the last close is near the anchor
  let p=anchor;const closes=[];for(let i=0;i<n;i++){closes.push(p);p=p*(1+(r()-0.5)*vol)}closes.reverse();
  const rows=[];let prev=closes[0]*(1+(r()-0.5)*vol);
  for(let i=0;i<n;i++){const o=prev,c=closes[i],hi=Math.max(o,c)*(1+r()*vol*0.6),lo=Math.min(o,c)*(1-r()*vol*0.6);rows.push([times[i],o,hi,lo,c]);prev=c}
  return rows.map(([t,o,h,l,c])=>[fmtT(t),o.toFixed(dec),h.toFixed(dec),l.toFixed(dec),c.toFixed(dec)])}
function daily(sym,n,anchor,dec){const r=rng(seedOf(sym+"D1"));const days=[];let d=Date.UTC(2026,11,15);while(days.length<n){const w=new Date(d).getUTCDay();if(w>=1&&w<=5)days.push(d);d-=864e5}days.reverse();
  let p=anchor;const closes=[];for(let i=0;i<n;i++){closes.push(p);p=p*(1+(r()-0.5)*0.016)}closes.reverse();let prev=closes[0];
  return days.map((d,i)=>{const o=prev,c=closes[i],h=Math.max(o,c)*(1+r()*0.006),l=Math.min(o,c)*(1-r()*0.006);prev=c;return[fmtT(d).slice(0,10),o.toFixed(dec),h.toFixed(dec),l.toFixed(dec),c.toFixed(dec)]})}
function files(dir){const out={};for(const [sym,[px,dec]] of Object.entries(SYMS)){const code=CODE[sym]||sym;
    const csv=(head,rows)=>head+"\n"+rows.map(r=>r.join(",")).join("\n")+"\n";
    out[dir+"/"+code+"_5m_ET.csv"]=csv("time_et,open,high,low,close",walk(sym,"5m",400,5*60e3,px,dec,0.0006));
    out[dir+"/"+code+"_15m_ET.csv"]=csv("time_et,open,high,low,close",walk(sym,"15m",600,15*60e3,px,dec,0.001));
    out[dir+"/"+code+"_4H_ET.csv"]=csv("time_et,open,high,low,close",walk(sym,"4H",300,4*3600e3,px,dec,0.004));
    out[dir+"/"+code+"_D1_ET.csv"]=csv("day,open,high,low,close",daily(sym,300,px,dec))}
  return out}
module.exports={files,SYMS,CODE};
