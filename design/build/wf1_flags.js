/* ---------- MARKET DESK WF1: a flag on every Markets row (Chart, Week, Calendar), the same on every tab ----------
   Tarun (25 Dec): "Can you also add a flag button like in screenshot, i want same changes to be then reflected accross all the tabs"
   (his picture: a red flag at the left edge of a watchlist row). A grey outline flag shows on hover; a click flags the market (red) or
   unflags it. Flags are kept in this browser (localStorage sfpFlags, a list of market ids), like the perps list, so every tab reads the
   same list. A flag only marks a row: it changes no plan, bias, star, order or anything saved in the journal. */
function wfList(){try{const v=JSON.parse(localStorage.getItem("sfpFlags")||"[]");return Array.isArray(v)?v.filter(x=>typeof x==="string").slice(0,200):[]}catch(e){return[]}}
function wfIs(a){return wfList().indexOf(a)>=0}
function wfSet(a,on){const L=wfList().filter(x=>x!==a);if(on)L.push(a);try{localStorage.setItem("sfpFlags",JSON.stringify(L))}catch(e){}}
const WF_ICO='<svg viewBox="0 0 10 12" aria-hidden="true"><path d="M1.5 11.5V1.2M1.5 1.5h6.8L6.6 4.1l1.7 2.6H1.5"/></svg>';
/* a real button on the Week tab (its rows are not buttons), a span on the Chart and Calendar rows (they are buttons already) */
function wfFlag(a,real){const on=wfIs(a),t=(on?"Remove the flag from ":"Flag ")+mkName(a);
  return real?'<button type="button" class="wt-bt wfflag'+(on?" on":"")+'" data-wfflag="'+esc(a)+'" aria-pressed="'+on+'" title="'+esc(t)+'" aria-label="'+esc(t)+'">'+WF_ICO+'</button>'
    :'<span class="wfflag'+(on?" on":"")+'" role="button" tabindex="-1" data-wfflag="'+esc(a)+'" aria-pressed="'+on+'" title="'+esc(t)+'" aria-label="'+esc(t)+'">'+WF_ICO+'</span>'}
/* before the rows' own clicks (open on the chart, pick on Week, filter on Calendar) */
document.addEventListener("click",e=>{const t=e.target&&e.target.closest&&e.target.closest("[data-wfflag]");if(!t)return;e.stopImmediatePropagation();e.preventDefault();
  const a=t.getAttribute("data-wfflag");wfSet(a,!wfIs(a));render()},true);
/* END MARKET DESK WF1 */
