"""M10b: Charts tab axis labels in the dimmer grey (Tarun, 16 Dec: "Dimmer grey"), plus the M10 review's timer fix.
PR #2 (M2W) drew the Charts tab's price/time axis text in #BBC4CE; the merge kept M2's --ink-chart (#D1D4DC), the Chart tab's colour.
That grey is the dark value of the existing token --ink2, so chMount() now reads MC("--ink2"). Charts tab only (view "charts");
the Chart tab, Chart desk and every other chart keep --ink-chart. No new tokens, no colour literals.
Timer fix (M10 review): mdFlowLive() also returns while the window is hidden, and skips a rebuild while keyboard focus is inside a
workflow group, so a focused row is never replaced under the user (it retries on the next 1.5 s tick).
Base: M10 (69d4c748...). Asserts the base SHA, refuses to run twice, exact-count replacement.
"""
import sys,hashlib
P='app/market-desk.html'
BASE='69d4c74806068dcc8b4a16d010cdf0dcba3d184277caa3c9e5f08dd003e890e8'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M10b' in s: sys.exit('M10b already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: expected '+BASE+', found '+hashlib.sha256(raw).hexdigest())
a='if(!CH.panes.length){const fg=MC("--ink-chart"),bg=MC("--plot");'
b='if(!CH.panes.length){/* MARKET DESK M10b: Charts axis text = --ink2 (Tarun: dimmer grey) */const fg=MC("--ink2"),bg=MC("--plot");'
if s.count(a)!=1: sys.exit('anchor count %d, expected 1'%s.count(a))
s=s.replace(a,b)
a='function mdFlowLive(){if(S.view!=="exec")return;const box=document.querySelectorAll("#side [data-mdflow]");if(!box.length)return;'
b='function mdFlowLive(){if(S.view!=="exec"||document.hidden)return;const box=document.querySelectorAll("#side [data-mdflow]");if(!box.length)return;if([...box].some(x=>x.contains(document.activeElement)))return;'
if s.count(a)!=1: sys.exit('timer anchor count %d, expected 1'%s.count(a))
s=s.replace(a,b)
out=s.encode('utf-8'); open(P,'wb').write(out)
print('M10b applied:',hashlib.sha256(out).hexdigest())
