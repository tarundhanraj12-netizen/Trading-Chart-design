/* ---------- MARKET DESK WD1: remove a market from the Markets column on every tab (Chart, Week, Calendar) ----------
   Tarun (25 Dec): "At week tab there is no option to delete markets, once you add, this way the list keeps on getting longer ... there is also
   a delete button i want to add this accross all tabs in marketwatchlist" (with a picture of a row whose change column turns into a bin on hover).
   A bin shows at the right end of a row on hover (or when the row has keyboard focus; the Delete key does the same). It takes the market off his
   list the same way the Journal's Remove does: one of his own markets leaves settings/app "assets", a perp leaves sfpPerps. Plans, trades, zones,
   drawings and watches stay, so adding the market back brings them back. An Undo shows for 8 seconds. His last own market can't be removed
   (an empty list would bring back the default twelve). */
var WDL={undo:null,t:0};
const WD_BIN='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.6 8.5h5.8l.6-8.5M7 7v4M9 7v4"/></svg>';
function wdIn(a){return pvIs(a)?pvPins().indexOf(a)>=0:assets().indexOf(a)>=0}
/* the bin: a real button on the Week tab (its rows are not buttons), a span on the Chart and Calendar rows (they are buttons already) */
function wdDel(a,real){if(!wdIn(a))return"";const n=mkName(a),t="Remove "+n+" from your markets";
  return real?'<button type="button" class="wt-bt wddel" data-wddel="'+esc(a)+'" title="'+esc(t)+'" aria-label="'+esc(t)+'">'+WD_BIN+'</button>'
    :'<span class="wddel" role="button" tabindex="-1" data-wddel="'+esc(a)+'" title="'+esc(t)+'" aria-label="'+esc(t)+'">'+WD_BIN+'</span>'}
function wdRemove(a){let k,i;
  if(pvIs(a)){const L=pvPins();i=L.indexOf(a);if(i<0)return false;k="pv";pvSetPins(L.filter(x=>x!==a))}
  else{const A=assets();i=A.indexOf(a);if(i<0)return false;if(A.length<2){toast("Keep at least one of your own markets on the list");return false}k="as";saveSettings({assets:A.filter(x=>x!==a)})}
  if(S.sel===a){S.sel="";S.delAsk=""}if(S.wsel===a)S.wsel="";if(typeof EC!=="undefined"&&EC.asset===a){EC.asset="All";ecSave()}
  if(EX.sym===a){const n=wlMarkets().filter(x=>x!==a)[0];if(n)exSetSym(n)}
  WDL.undo={a,k,i};wdToast(mkName(a));render();return true}
function wdUndo(){const u=WDL.undo;WDL.undo=null;wdToastOff();if(!u)return;
  if(u.k==="pv"){const L=pvPins();if(L.indexOf(u.a)<0){L.splice(Math.min(u.i,L.length),0,u.a);pvSetPins(L)}}
  else{const A=assets().slice();if(A.indexOf(u.a)<0){A.splice(Math.min(u.i,A.length),0,u.a);saveSettings({assets:A})}}
  toast(mkName(u.a)+" is back on your markets");render()}
function wdToastOff(){clearTimeout(WDL.t);const d=layer.querySelector(".wdt");if(d)d.remove()}
function wdToast(n){layer.querySelector(".toast")?.remove();wdToastOff();const d=document.createElement("div");d.className="toast wdt";d.setAttribute("role","status");
  const s=document.createElement("span");s.textContent="Removed "+n+" from your markets";const b=document.createElement("button");b.type="button";b.className="wdu";b.setAttribute("data-wdundo","1");b.textContent="Undo";
  d.appendChild(s);d.appendChild(b);layer.appendChild(d);WDL.t=setTimeout(()=>{d.remove();WDL.undo=null},8000)}
/* before the rows' own clicks (open on the chart, pick on Week, filter on Calendar) */
document.addEventListener("click",e=>{const t=e.target&&e.target.closest&&e.target.closest("[data-wddel],[data-wdundo]");if(!t)return;e.stopImmediatePropagation();e.preventDefault();
  if(t.hasAttribute("data-wdundo"))wdUndo();else wdRemove(t.getAttribute("data-wddel"))},true);
/* the Delete key on a focused row: Chart and Calendar rows, the Week row's own button */
document.addEventListener("keydown",e=>{if(e.key!=="Delete"||e.metaKey||e.ctrlKey||e.altKey)return;const t=e.target,r=t&&t.closest&&t.closest("#side .wlc .mkr,.ec .el-wl,.wk2 .wt-wl");if(!r)return;
  const b=r.querySelector("[data-wddel]");if(!b)return;e.preventDefault();wdRemove(b.getAttribute("data-wddel"))});
/* END MARKET DESK WD1 */
