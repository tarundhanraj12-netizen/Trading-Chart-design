"""M9M2 (merge of GitHub PR #3 into the M2-M9 line; DECISIONS T-18, T-21): the Week tab's week timeline, ported onto the M9M build.
app/market-desk.html only. Base: M9 (ad02d55b) + design/build/m9m_merge_m2w.py. Run from the repo root; refuses to run twice.
Source: PR #3 = commits 07ffc8a + ab83aba on GitHub main, a direct edit of the app with no build script. Steps 1-10 below are that edit,
byte for byte: `git diff 637f311 ab83aba -- app/market-desk.html` has exactly these 10 hunks, and each anchor is the hunk's old text
(plus 1 line of context where the hunk only inserts or only deletes), found exactly once in the M9M build. M2-M9 never touched these lines.
Then step 11 adapts three places where the week timeline assumed the old shell (the 268 px sidebar filling the full window height);
the M3+M4 shell wins there (54 px top bar, 224 px left column = 6 + 212 + 6, T-7). Listed in docs/market-desk/m9m/OVERLAPS.md.
Not changed: chart engine, drawings, storage schemas (the timeline keeps its own localStorage key mdWeekUi, new to this build),
session rules, the Chart tab, the top bar, the left column, other tabs."""
import sys,hashlib
P='app/market-desk.html'; s=open(P,encoding='utf-8',newline='').read()
if 'MARKET DESK WEEK TIMELINE' in s: sys.exit('M9M2 (week timeline) already applied')
if 'MARKET DESK M2W' not in s or 'MARKET DESK M9' not in s: sys.exit('M9 and m9m_merge_m2w.py must be applied first')
print('before', hashlib.sha256(s.encode()).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:70]!r}, found {c}')
    s=s.replace(a,b)

# 1 CSS: remove the old .wk2-only Week rules (PR #3 replaced them with the WEEK TIMELINE block)
R(r'''/* Week (plan) */
.wk2{max-width:none;gap:12px}
.wk2 .card{border-radius:10px}
.wk2 h2{font-size:14px;font-weight:600;letter-spacing:0}
.wk2 .ok{color:var(--chk)}.wk2 .no{color:var(--los)}
/* header + stepper */
.wk2 .wkh{gap:12px 16px;align-items:flex-end}
.wk2 .wkh .m{font-size:12px}
.wk2 .wkh h1{margin:2px 0 0;font-size:22px;font-weight:600;letter-spacing:-.02em;line-height:1.15}
.wk2 .wkh .pill{padding:1px;border-radius:8px;border-color:var(--line2);background:var(--soft);box-shadow:none}
.wk2 .wkh .pill button{height:28px;min-width:28px;padding:0 10px;border-radius:6px;font-size:13px;font-weight:500;color:var(--ink)}
.wk2 .wks{gap:4px;align-items:center}
.wk2 .wks li{height:32px;gap:8px;padding:0 12px 0 6px;border:1px solid var(--line);border-radius:8px;background:var(--card);font-size:12.5px;font-weight:500;color:var(--ink2)}
.wk2 .wks li i{width:20px;height:20px;border-radius:50%;display:grid;place-items:center;font-style:normal;font-size:11px;font-weight:700;color:var(--mut);box-shadow:inset 0 0 0 1.5px var(--line2)}
.wk2 .wks li.on{background:var(--card);color:var(--ink);border-color:var(--line)}
.wk2 .wks li.on i{background:var(--chk);color:var(--bg);box-shadow:none}
/* grading table */
.wk2 .wkg .sec,.wk2 .wktr .sec{padding:12px 12px 8px;gap:10px}
.wk2 .wkg .sec .m,.wk2 .wktr .sec .m{font-size:12px}
.wk2 .wkg .scroll{overflow-x:auto}
.wk2 .wkt{font-size:12.5px}
.wk2 .wkt th,.wk2 .wkt td{height:32px;padding:5px 10px;line-height:1.35;border-top-color:var(--line)}
.wk2 .wkt thead th{height:30px;font-size:12px;font-weight:500;color:var(--mut)}
.wk2 .wkt th:first-child,.wk2 .wkt td:first-child{padding-left:12px}
.wk2 .wkt tbody th .m{font-size:11.5px;margin-left:2px}
.wk2 .wkt tbody tr:hover>*{background:var(--soft)}
.wk2 .wkt tbody tr.sel>*{background:var(--sel)}
.wk2 .wkt tbody tr.sel>th:first-child{box-shadow:inset 2px 0 0 var(--acc)}
.wk2 .wka{font-size:13px;font-weight:600;color:var(--ink)}.wk2 .wka:hover{color:var(--acc)}
.wk2 .wkb{min-width:64px;height:24px;border-radius:6px;font-size:11px;font-weight:700;letter-spacing:.04em;background:transparent;color:var(--mut);box-shadow:inset 0 0 0 1px var(--line2)}
.wk2 .wkb.long{background:var(--pros);color:var(--pro);box-shadow:none}
.wk2 .wkb.short{background:var(--loss);color:var(--los);box-shadow:none}
.wk2 .wkt2{min-width:28px;height:24px;border-radius:6px;border-color:var(--line2);background:var(--soft);font-size:12.5px}
/* result badges */
.wk2 .wkr{font-size:11px;font-weight:700;padding:2px 7px;border-radius:6px;line-height:16px;background:var(--soft);color:var(--mut)}
.wk2 .wkr.pick{background:var(--accf);color:var(--ink)}
.wk2 .wkr.bk{background:var(--accs);color:var(--acc)}
/* plan card + side */
.wk2 .wkcols{gap:12px;flex-wrap:nowrap}
.wk2 .wkp{flex:1 1 0;padding:12px;gap:12px}
.wk2 .wkph{gap:8px}.wk2 .wkph h2{font-size:16px;font-weight:700}.wk2 .wkph .m{font-size:12px}
.wk2 .wk3{grid-template-columns:minmax(0,1fr) minmax(0,1.3fr) minmax(0,1fr);gap:8px}
.wk2 .wk3>div{background:var(--soft);border-color:var(--line);border-radius:8px;padding:10px 12px;gap:4px;font-size:12.5px}
.wk2 .wk3>div>.m:first-child{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.wk2 .wk3>div>b{font-size:13px;font-weight:600;color:var(--ink)}
.wk2 .wk3>div>.m:last-child{font-size:12px}
.wk2 .wk3 .wkseg{display:inline-flex;align-self:flex-start;gap:2px;padding:2px;border:1px solid var(--line2);border-radius:8px;background:var(--bg)}
.wk2 .wk3 .wkseg button{height:26px;padding:0 9px;border:0;border-radius:6px;background:transparent;font-size:12px;font-weight:500;color:var(--ink2)}
.wk2 .wk3 .wkseg button.on{background:var(--accf);color:var(--ink);font-weight:600}
.wk2 .wklv{gap:8px}
.wk2 .wklv span{padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--soft);font-size:13px;font-weight:600;color:var(--ink)}
.wk2 .wklv i{display:block;margin:0 0 1px;font-size:11px;font-weight:500;color:var(--mut)}
.wk2 .wkqc .qc{border-top:1px solid var(--line);padding-top:10px;gap:4px}
.wk2 .wkqc .qc>b,.wk2 .wkpk>.lab,.wk2 .wkp .fld>span{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--mut)}
.wk2 .wkpk>.lab .m{text-transform:none;letter-spacing:0;font-weight:400}
.wk2 .wkqc .qr{font-size:12.5px;color:var(--ink2)}.wk2 .wkqc .qt{font-size:12px;font-weight:600;color:var(--ink)}
.wk2 .wkqc .qm.y{color:var(--chk)}.wk2 .wkqc .qm.n{color:var(--los)}
.wk2 .wkpg{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:6px}
.wk2 .wkpc{font-size:12px;color:var(--ink2)}
.wk2 .wkpc .shot{width:100%;aspect-ratio:16/10;border-radius:8px;border-color:var(--line)}
.wk2 .wkph2{height:auto;aspect-ratio:16/10;border-color:var(--line2);border-radius:8px;background:var(--tint);font-size:12px}
.wk2 .wkp textarea{font-size:13px;line-height:1.45;padding:8px 10px;border-radius:8px;border-color:var(--line2);background:var(--bg);min-height:64px}
.wk2 .wkgo{gap:8px}
.wk2 .wkside{flex:0 0 300px;max-width:none;gap:12px}
.wk2 .wkpi,.wk2 .wkru{padding:12px;gap:8px}
.wk2 .wkpi>.m{font-size:12px}
.wk2 .wkpb{height:40px;padding:0 12px;gap:8px;border-radius:8px;border-color:var(--line);background:var(--soft);font-size:12.5px}
.wk2 .wkpb:hover{border-color:var(--line2)}
.wk2 .wkpb b{font-size:13px;font-weight:700}.wk2 .wkpb>span[title]{color:var(--star)}
.wk2 .wkru ul{gap:8px;font-size:12.5px;line-height:1.45;color:var(--ink2)}
.wk2 .wkru li{gap:10px;align-items:flex-start}
.wk2 .wkru li b{flex:none;min-width:32px;height:22px;display:inline-grid;place-items:center;border-radius:6px;background:var(--soft);font-size:11.5px;font-weight:700}
.wk2 .wkru li b.ok{background:color-mix(in srgb,var(--chk) 14%,transparent)}
.wk2 .wkru li b.no{background:var(--loss)}
/* triggers */
.wk2 .wktr{padding-bottom:12px}
.wk2 .wkdays{grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;padding:0 12px}
.wk2 .wkday{min-height:96px;padding:8px;gap:6px;border-radius:8px;border-color:var(--line);font-size:12px}
.wk2 .wkday>b{font-size:12.5px;font-weight:600;color:var(--ink2)}
.wk2 .wkday.td{border-color:var(--acc)}.wk2 .wkday.td>b{color:var(--acc)}
.wk2 .wkev{gap:1px;padding:6px 8px;border-radius:6px;background:var(--soft);color:var(--ink2);box-shadow:inset 2px 0 0 var(--line2)}
.wk2 .wkev.p1{background:var(--sel);box-shadow:inset 2px 0 0 var(--acc)}
.wk2 .wkev .mono{font-size:12px;font-weight:600;color:var(--ink)}
.wk2 .wkev b{color:var(--ink)}
/* week so far */
.wk2 .wkso{gap:12px}
.wk2 .wkso .card{padding:12px;gap:2px}
.wk2 .wkso .card>.m{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.wk2 .wkso .card b{font-size:20px;font-weight:600}
.wk2 .wkso .card.wide{font-size:12.5px;color:var(--ink2)}
@media (max-width:1100px){.wk2 .wkcols{flex-wrap:wrap}.wk2 .wkside{flex:1 1 300px}.wk2 .wk3{grid-template-columns:minmax(0,1fr)}.wk2 .wkdays{grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}.wk2 .wkpg{grid-template-columns:repeat(2,minmax(0,1fr))}}''',
  r'''/* Week (plan): replaced by the MARKET DESK WEEK TIMELINE block at the end of this sheet */''')

# 2 CSS: remove the old Week rules from the 1800 px block
R(r''' .wk2 h2,.chw .chct b,.ec .bact>span{font-size:16px}
 .wk2 .wkph h2{font-size:18px}
 .wk2 .wkside{flex-basis:388px}
 .wk2 .wkp,.wk2 .wkpi,.wk2 .wkru{padding:16px}
}''',
  r''' .wk2 h2,.chw .chct b,.ec .bact>span{font-size:16px}
}''')

# 3 CSS: the MARKET DESK WEEK TIMELINE block, after the M2W block
R(r'''/* END MARKET DESK M2W */
</style>''',
  r'''/* END MARKET DESK M2W */
/* MARKET DESK WEEK TIMELINE (15 Dec 2026): the Week tab (view plan), design C round 3b. Every rule is rooted at .wk2; colours are the :root tokens (the badge sprite in the markup keeps its own muted flag colours). */
.wk2.wt{--wf:13px;--w11:calc(var(--wf)*.846);--w12:calc(var(--wf)*.923);--w14:calc(var(--wf)*1.077);--w15:calc(var(--wf)*1.154);--w16:calc(var(--wf)*1.231);--w18:calc(var(--wf)*1.385);
  --wgap:6px;--wpad:12px;--wr:10px;--wr2:8px;--wr3:6px;--wlc:236px;--wrc:256px;--wlcs:56px;--wrcs:40px;--wlcw:var(--wlc);--wrcw:var(--wrc);
  display:grid;grid-template-columns:var(--wlcw) minmax(0,1fr) var(--wrcw);gap:var(--wgap);align-items:start;max-width:none;font-size:var(--wf);line-height:1.38;color:var(--ink);font-variant-numeric:tabular-nums}
.wk2.wt.wt-lc-off{--wlcw:var(--wlcs)}
.wk2.wt.wt-rc-off{--wrcw:var(--wrcs)}
.wk2 .wt-sprite{position:absolute;width:0;height:0;overflow:hidden}
.wk2 .wt-bt{font:inherit;color:inherit;background:none;border:0;padding:0;margin:0;cursor:pointer;text-align:left;border-radius:0}
.wk2 .wt-bt:focus-visible,.wk2.wt textarea:focus-visible,.wk2.wt .btn:focus-visible{outline:2px solid var(--acc);outline-offset:1px}
.wk2.wt .m{color:var(--mut)}
.wk2 .wt-up{color:var(--pro)}.wk2 .wt-dn{color:var(--dn)}.wk2 .wt-fl{color:var(--mut)}
.wk2.wt .btn{height:28px;padding:0 12px;border-radius:var(--wr2);background:var(--soft);border:1px solid var(--line2);color:var(--ink);font-size:var(--wf);font-weight:500;display:inline-flex;align-items:center;gap:6px;white-space:nowrap;box-shadow:none}
.wk2.wt .btn.sm{height:24px;padding:0 8px;font-size:var(--w12)}
.wk2.wt .btn.pri{background:var(--accf);border-color:var(--accf);color:var(--ink);font-weight:600}
.wk2.wt .btn svg{width:14px;height:14px;flex:none}
.wk2.wt .btn[aria-pressed="true"]{background:var(--accs);border-color:var(--accf);color:var(--ink)}
.wk2 .wt-lnk{font-weight:600;color:var(--ink);text-decoration:underline;text-decoration-color:var(--line2);text-underline-offset:3px}
.wk2 .wt-lnk:hover{color:var(--acc)}
.wk2 .wt-icb{width:26px;height:26px;display:grid;place-items:center;color:var(--ink2);text-align:center;flex:none}
.wk2 .wt-icb:hover{background:var(--card);color:var(--ink)}
/* columns: the sides stay in view while the centre scrolls */
.wk2 .wt-side{position:sticky;top:0;max-height:calc(100vh - 32px);min-width:0;display:flex;flex-direction:column;gap:var(--wgap)}
.wk2 .wt-full{display:flex;flex-direction:column;gap:var(--wgap);min-height:0;flex:1;overflow:auto}
.wk2 .wt-main{display:flex;flex-direction:column;gap:var(--wgap);min-width:0}
/* sections: a header line with a chevron that collapses the section to that line */
.wk2 .wt-sec{background:var(--card);border:1px solid var(--line);border-radius:var(--wr);min-width:0}
.wk2 .wt-sh{display:flex;align-items:center;gap:8px;min-height:calc(var(--wf)*2.3);padding:0 var(--wpad) 0 4px;min-width:0}
.wk2 .wt-shd{margin:0;font:inherit;display:flex;min-width:0;flex:none;letter-spacing:0}
.wk2 .wt-st{display:flex;align-items:center;gap:6px;min-height:calc(var(--wf)*2.3);padding:0 6px;border-radius:var(--wr3);font-weight:600;white-space:nowrap;min-width:0}
.wk2 .wt-st:hover{background:var(--soft)}
.wk2 .wt-chev{width:12px;height:12px;flex:none;color:var(--mut);transition:transform .15s}
.wk2 .wt-sec.off>.wt-sh .wt-chev{transform:rotate(-90deg)}
.wk2 .wt-sec>.wt-sb{border-top:1px solid var(--line)}
.wk2 .wt-sec.off>.wt-sb{display:none}
.wk2 .wt-sm{color:var(--mut);font-size:var(--w12);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.wk2 .wt-ss{display:none;color:var(--ink2);font-size:var(--w12);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.wk2 .wt-sec.off>.wt-sh .wt-ss{display:block}
.wk2 .wt-sec.off>.wt-sh .wt-sm.wt-hoff{display:none}
.wk2 .wt-sx{margin-left:auto;display:flex;align-items:center;gap:6px;flex:none}
.wk2 .wt-sub{background:none;border:0;border-radius:0}
.wk2 .wt-sub+.wt-sub{border-top:1px solid var(--line)}
.wk2 .wt-sub>.wt-sh{min-height:calc(var(--wf)*2)}
.wk2 .wt-sub>.wt-sh .wt-st{min-height:calc(var(--wf)*2);font-size:var(--w11);letter-spacing:.06em;text-transform:uppercase;color:var(--ink2)}
.wk2 .wt-sub>.wt-sb{border-top:0}
.wk2 .wt-colx{width:24px;height:24px;border-radius:var(--wr3);display:grid;place-items:center;color:var(--mut);flex:none}
.wk2 .wt-colx:hover{background:var(--soft);color:var(--ink)}
/* asset badge */
.wk2 .wt-bdg{display:inline-block;flex:none;vertical-align:-4px}
.wk2 .wt-ring{fill:var(--wbg,var(--card))}
.wk2 .wt-bdg0{fill:var(--line2)}
.wk2 .wt-bdgt{font-size:8px;font-weight:700;fill:var(--ink2)}
/* week header */
.wk2 .wt-wkh{display:flex;align-items:center;flex-wrap:wrap;gap:4px 6px;min-height:36px;padding:0 4px}
.wk2 .wt-wkh h1{margin:0;font-size:var(--w15);font-weight:700;letter-spacing:-.01em;white-space:nowrap;line-height:1.2}
.wk2 .wt-sw{display:inline-flex;align-items:center;height:28px;border:1px solid var(--line2);border-radius:var(--wr2);background:var(--soft);overflow:hidden}
.wk2 .wt-swt{padding:0 6px;font-weight:500;border-left:1px solid var(--line2);border-right:1px solid var(--line2);line-height:26px;white-space:nowrap}
.wk2 .wt-swt:hover{color:var(--acc)}
.wk2 .wt-swt[aria-pressed="true"]{color:var(--ink);cursor:default}
.wk2 .wt-past{font-size:var(--w12);color:var(--warn);font-weight:500}
.wk2 .wt-steps{display:flex;align-items:center;flex-wrap:wrap;margin:0 0 0 auto;padding:0;list-style:none}
.wk2 .wt-steps li{display:flex;align-items:center;gap:4px;color:var(--mut);font-weight:500;white-space:nowrap}
.wk2 .wt-steps li+li::before{content:"";width:6px;height:1px;background:var(--line2);margin:0 4px}
.wk2 .wt-steps i{width:16px;height:16px;border-radius:50%;border:1.5px solid var(--line2);display:grid;place-items:center;font-style:normal;font-size:var(--w11);font-weight:700;color:var(--mut)}
.wk2 .wt-steps em{font-style:normal;font-weight:400;color:var(--mut)}
.wk2 .wt-steps li.done{color:var(--ink2)}
.wk2 .wt-steps li.done i{border-color:var(--chk);background:var(--chk);color:var(--page)}
.wk2 .wt-steps li.warn{color:var(--ink2)}
.wk2 .wt-steps li.warn i{border-color:var(--warn);color:var(--warn)}
.wk2 .wt-steps li.warn em{color:var(--warn)}
.wk2 .wt-steps li.cur{color:var(--ink)}
.wk2 .wt-steps li.cur i{border-color:var(--acc);color:var(--acc);box-shadow:0 0 0 2px var(--accs)}
.wk2 .wt-steps li.cur em{color:var(--ink2)}
.wk2 .wt-steps .wt-lnk{font-weight:500}
.wk2 .wt-stb{display:flex;align-items:center;gap:4px;height:26px;padding:0 7px 0 3px;border-radius:var(--wr2);border:1px solid var(--accf);background:var(--accs)}
.wk2 .wt-stb:hover{filter:brightness(1.15)}
.wk2.wt .wt-focus{margin-left:0;padding:0 6px}
/* Today strip */
.wk2 .wt-strip{display:flex;align-items:stretch}
.wk2 .wt-strip>.wt-sh{flex:none}
.wk2 .wt-strip.off>.wt-sh{flex:1}
.wk2 .wt-strip:not(.off)>.wt-sh{flex-direction:column;align-items:flex-start;justify-content:center;gap:0;padding-top:2px;padding-bottom:4px}
.wk2 .wt-strip:not(.off)>.wt-sh .wt-st{min-height:calc(var(--wf)*1.9)}
.wk2 .wt-strip:not(.off)>.wt-sh>.wt-sm{padding-left:24px;line-height:1.2}
.wk2 .wt-strip>.wt-sb{border-top:0;border-left:1px solid var(--line);flex:1;min-width:0;display:flex;align-items:center;container-type:inline-size}
.wk2 .wt-tdg{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) minmax(0,.85fr) minmax(0,1.1fr);gap:4px 10px;padding:4px var(--wpad) 5px;width:100%}
.wk2 .wt-ti{display:flex;flex-direction:column;gap:1px;min-width:0;cursor:default}
.wk2 .wt-tdl{display:flex;align-items:center;gap:6px;font-weight:600;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.3}
.wk2 .wt-tdl i{width:7px;height:7px;border-radius:50%;flex:none}
.wk2 .wt-tdl b{font-weight:600;color:var(--ink)}
.wk2 .wt-ti p{margin:0;color:var(--ink2);font-size:var(--w12);line-height:20px;max-height:40px;overflow:hidden;display:flex;flex-wrap:wrap;align-items:center;gap:0 6px;min-width:0}
.wk2 .wt-ti p b{color:var(--ink);font-weight:600}
.wk2 .wt-ti p>span{min-width:0;overflow-wrap:break-word}
.wk2 .wt-ti p>span>.wt-bdg{margin-right:4px}
.wk2 .wt-ti p>.wt-cl2{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}
.wk2 .wt-ti .btn{height:20px;padding:0 7px;font-size:var(--w11);flex:none}
.wk2 .wt-ti .btn svg{width:11px;height:11px}
.wk2 .wt-ti.live .wt-tdl i{background:var(--acc)}.wk2 .wt-ti.live .wt-tdl{color:var(--acc)}
.wk2 .wt-ti.used .wt-tdl i{background:var(--warn)}.wk2 .wt-ti.used .wt-tdl{color:var(--warn)}
.wk2 .wt-ti.long .wt-tdl i{background:var(--up)}.wk2 .wt-ti.short .wt-tdl i{background:var(--dn)}
.wk2 .wt-ti.todo .wt-tdl i{background:var(--ink)}
.wk2 .wt-ti.ok .wt-tdl i{background:var(--chk)}.wk2 .wt-ti.ok .wt-tdl{color:var(--chk)}
.wk2 .wt-ti.plain .wt-tdl i{background:var(--mut)}.wk2 .wt-ti.plain .wt-tdl{color:var(--ink2)}
/* week timeline */
.wk2 .wt-leg{display:flex;align-items:center;gap:4px 12px;color:var(--mut);font-size:var(--w11);white-space:nowrap}
.wk2 .wt-leg span{display:inline-flex;align-items:center;gap:4px}
.wk2 .wt-tl{min-width:0}
.wk2 .wt-row{display:flex;position:relative}
.wk2 .wt-row+.wt-row{border-top:1px solid var(--line)}
.wk2 .wt-row .wt-g{width:calc(var(--wf)*9.5);flex:none;padding:0 6px 0 calc(var(--wpad) - 2px);border-right:1px solid var(--line);display:flex;flex-direction:column;justify-content:center;gap:2px;min-width:0}
.wk2 .wt-row svg.wt-p{flex:1;display:block;min-width:0}
.wk2 .wt-pw{flex:1;position:relative;min-width:0}
.wk2 .wt-pw svg.wt-p{width:100%;height:auto}
.wk2 .wt-lab{font-size:var(--w11);color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.wk2 .wt-mini .wt-g{gap:1px;cursor:pointer;text-align:left}
.wk2 .wt-mini .wt-g:hover{background:var(--soft);--wbg:var(--soft)}
.wk2 .wt-lane.first{border-top-color:var(--line2)}
.wk2 .wt-gl1{display:flex;align-items:center;gap:4px;min-width:0}
.wk2 .wt-gl1 .wt-sym{font-weight:700;white-space:nowrap}
.wk2 .wt-gl2{display:flex;gap:8px;align-items:center;color:var(--ink2);font-size:var(--w12)}
.wk2 .wt-gl3{color:var(--mut);font-size:var(--w11);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.wk2 .wt-mini .wt-gl1 .wt-sym{font-weight:600}
.wk2 .wt-mini .wt-gl2{gap:6px;font-size:var(--w11)}
.wk2 .wt-mini.pk2 .wt-gl1 .wt-sym{font-weight:700}
.wk2 .wt-prim .wt-g{justify-content:flex-start;padding-top:10px;padding-bottom:10px;gap:4px;background:var(--sel);box-shadow:inset 2px 0 0 var(--acc);--wbg:var(--sel)}
.wk2 .wt-prim .wt-gl1 .wt-sym{font-size:var(--w14)}
.wk2 .wt-pgpx{font-size:var(--w18);font-weight:700;letter-spacing:-.01em;line-height:1.1}
.wk2 .wt-pglv{display:grid;grid-template-columns:auto 1fr;gap:1px 6px;font-size:var(--w11);color:var(--mut);margin-top:4px}
.wk2 .wt-pglv b{font-weight:500;color:var(--ink2);text-align:right}
.wk2 .wt-pgres{color:var(--ink2);font-size:var(--w11);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.wk2 .wt-jump{font-size:var(--w11);font-weight:500;color:var(--acc);text-decoration:none;margin-top:auto}
.wk2 .wt-star{display:inline-flex;color:var(--line2);flex:none;position:relative;z-index:2}
.wk2 .wt-star:hover{color:var(--ink2)}
.wk2 .wt-star.on{color:var(--star)}
.wk2 .wt-msg{position:absolute;left:12px;right:calc(var(--wf)*5.6 + 12px);bottom:12px;display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:8px 12px;border:1px solid var(--line2);border-radius:var(--wr2);background:color-mix(in srgb,var(--card) 92%,transparent);color:var(--ink2);font-size:var(--w12)}
.wk2 .wt-msg span{color:var(--mut)}
.wk2 .wt-msg .wt-msgt{color:var(--ink2)}
/* svg text */
.wk2 .wt-x{font-family:Inter,system-ui,sans-serif;font-variant-numeric:tabular-nums}
.wk2 .wt-axd{font-size:var(--w12);font-weight:600;fill:var(--ink2)}
.wk2 .wt-axd.td{fill:var(--ink)}
.wk2 .wt-axs{font-size:var(--w11);fill:var(--mut)}
.wk2 .wt-halo{paint-order:stroke;stroke:var(--card);stroke-width:3px;stroke-linejoin:round}
.wk2 .wt-plv{font-size:var(--w11);fill:var(--ink2)}
.wk2 .wt-trl{font-size:var(--w11);font-weight:600}
.wk2 .wt-nowl{font-size:var(--w11);font-weight:600;fill:var(--ink)}
.wk2 .wt-rl{font-size:var(--w11);fill:var(--mut)}
.wk2 .wt-rl.hi{fill:var(--ink2);font-weight:500}
.wk2 .wt-rl.live{fill:var(--acc);font-weight:600}
.wk2 .wt-pax{font-size:var(--w11);fill:var(--mut)}
.wk2 .wt-ptag{font-size:var(--w11);font-weight:600}
.wk2 .wt-mpx{font-size:var(--w11);fill:var(--ink2)}
.wk2 .wt-chax{font-size:var(--w11);fill:var(--ink2)}
.wk2 .wt-chax.td{fill:var(--ink);font-weight:600}
.wk2 .wt-chl{font-size:var(--w11);fill:var(--mut);paint-order:stroke;stroke:var(--bar);stroke-width:3px;stroke-linejoin:round}
.wk2 .wt-chl.b{fill:var(--ink2)}
.wk2 .wt-chtr{font-size:var(--w11);font-weight:600;paint-order:stroke;stroke:var(--bar);stroke-width:3px;stroke-linejoin:round}
/* Markets watchlist */
.wk2 .wt-wl{display:grid;grid-template-columns:18px minmax(0,1fr) auto calc(var(--wf)*4.2);column-gap:6px;row-gap:1px;align-items:center;padding:4px calc(var(--wpad) - 4px);position:relative;--wbg:var(--card)}
.wk2 .wt-wl+.wt-wl{border-top:1px solid var(--line)}
.wk2 .wt-wl.grp{border-top-color:var(--line2)}
.wk2 .wt-wl:hover{background:var(--soft);--wbg:var(--soft)}
.wk2 .wt-wl.pick{background:var(--soft);--wbg:var(--soft)}
.wk2 .wt-wl.sel{background:var(--sel);box-shadow:inset 2px 0 0 var(--acc);--wbg:var(--sel)}
.wk2 .wt-wlb{position:absolute;inset:0;z-index:1;border-radius:0}
.wk2 .wt-s1{display:flex;align-items:center;gap:3px;min-width:0;line-height:18px}
.wk2 .wt-wl .wt-star svg{width:12px;height:12px}
.wk2 .wt-wl .wt-sym{font-weight:500;color:var(--ink2);white-space:nowrap}
.wk2 .wt-wl.pick .wt-sym,.wk2 .wt-wl.sel .wt-sym{font-weight:700;color:var(--ink)}
.wk2 .wt-px{text-align:right;color:var(--ink);font-weight:500;white-space:nowrap}
.wk2 .wt-pc{text-align:right;font-size:var(--w12);font-weight:500;white-space:nowrap}
.wk2 .wt-s2{grid-column:2 / 4;display:flex;align-items:center;gap:6px;min-width:0;line-height:16px;white-space:nowrap;overflow:hidden}
.wk2 .wt-s2 .m{font-size:var(--w11)}
.wk2 .wt-res{grid-column:4;text-align:right;color:var(--mut);font-size:var(--w11);white-space:nowrap}
.wk2 .wt-wl.pick .wt-res{color:var(--ink);font-weight:600}
.wk2 .wt-wl.bk .wt-res{color:var(--ink2)}
.wk2 .wt-sc{font-weight:600;font-size:var(--w11)}
.wk2 .wt-sc small{font-weight:400;color:var(--mut);font-size:calc(var(--wf)*.77)}
.wk2 .wt-wl.out .wt-sc{color:var(--mut)}
.wk2 .wt-chipb,.wk2 .wt-pipb,.wk2 .wt-wl .wt-star{position:relative;z-index:2}
.wk2 .wt-chipb{display:inline-flex;border-radius:var(--wr3)}
.wk2 .wt-chipb:hover .wt-chip{filter:brightness(1.25)}
.wk2 .wt-wlf{padding:6px var(--wpad) 8px;border-top:1px solid var(--line);color:var(--mut);font-size:var(--w11);display:flex;flex-wrap:wrap;align-items:center;gap:2px 8px}
.wk2 .wt-wlf span{display:inline-flex;align-items:center;gap:4px}
.wk2 .wt-pips{display:flex;gap:3px;align-items:center}
.wk2 .wt-pips i,.wk2 .wt-pipb{width:10px;height:10px;border-radius:2px;border:1.5px solid var(--line2);display:block}
.wk2 .wt-pips i.y,.wk2 .wt-pipb.y{background:var(--chk);border-color:var(--chk)}
.wk2 .wt-pips i.na{background:var(--line2);border-color:var(--line2)}
.wk2 .wt-pips i.q,.wk2 .wt-pipb.q{border-style:dashed;border-color:var(--warn)}
.wk2 .wt-pipb:hover{outline:1px solid var(--ink2);outline-offset:1px}
/* bias chip */
.wk2 .wt-chip{display:inline-flex;align-items:center;justify-content:center;height:18px;padding:0 6px;border-radius:var(--wr3);font-size:var(--w11);font-weight:700;letter-spacing:.04em;text-transform:uppercase;white-space:nowrap;flex:none;line-height:1}
.wk2 .wt-wl .wt-chip{height:16px;padding:0 5px}
.wk2 .wt-chip.long{background:color-mix(in srgb,var(--up) 14%,transparent);color:var(--pro)}
.wk2 .wt-chip.short{background:color-mix(in srgb,var(--dn) 15%,transparent);color:var(--dn)}
.wk2 .wt-chip.wait{background:var(--line);color:var(--mut)}
.wk2 .wt-chip.none{border:1px dashed var(--line2);color:var(--mut);font-weight:600;text-transform:none;letter-spacing:0}
/* icon strips (collapsed side columns) */
.wk2 .wt-rail{display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 0;background:var(--card);border:1px solid var(--line);border-radius:var(--wr);overflow:auto;min-height:0;max-height:calc(100vh - 32px)}
.wk2 .wt-rx{width:calc(100% - 8px);height:28px;border-radius:var(--wr3);border:1px solid var(--line2);background:var(--soft);display:grid;place-items:center;color:var(--ink2);flex:none;margin-bottom:4px}
.wk2 .wt-rx:hover{color:var(--ink)}
.wk2 .wt-rh{font-size:var(--w11);color:var(--mut);margin:4px 0 2px}
.wk2 .wt-rail hr{width:60%;border:0;border-top:1px solid var(--line);margin:6px 0}
.wk2 .wt-ra{width:calc(100% - 8px);min-height:calc(var(--wf)*2.6);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;border-radius:var(--wr3);position:relative;font-size:var(--w11);font-weight:600;color:var(--ink2);flex:none;--wbg:var(--card);text-align:center;padding:3px 0}
.wk2 .wt-ra:hover{background:var(--soft);--wbg:var(--soft);color:var(--ink)}
.wk2 .wt-ra.pick{background:var(--soft);--wbg:var(--soft);color:var(--ink)}
.wk2 .wt-ra.sel{background:var(--sel);box-shadow:inset 2px 0 0 var(--acc);--wbg:var(--sel);color:var(--ink)}
.wk2 .wt-bm{position:absolute;top:4px;right:4px}
.wk2 .wt-v{writing-mode:vertical-rl;transform:rotate(180deg);font-size:var(--w11);white-space:nowrap;padding:4px 0}
.wk2 .wt-i{width:16px;height:16px}
.wk2 .wt-ra .wt-mk{display:inline-block;min-width:24px;height:20px;line-height:20px}
/* plan */
.wk2 .wt-pl>.wt-sh,.wk2 .wt-pl>.wt-sh .wt-st{min-height:calc(var(--wf)*2.8)}
.wk2 .wt-pln{font-size:var(--w18);font-weight:700;letter-spacing:-.01em}
.wk2 .wt-pl>.wt-sh>.wt-sm{display:flex;align-items:center;gap:8px;color:var(--ink2);font-size:var(--wf)}
.wk2 .wt-plres{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.wk2 .wt-ck{display:flex;flex-wrap:wrap;gap:2px 14px;font-size:var(--w12);color:var(--ink2);padding:6px var(--wpad) 8px;border-bottom:1px solid var(--line)}
.wk2 .wt-ck span{white-space:nowrap}
.wk2 .wt-ck i{font-style:normal;font-weight:700;margin-right:4px}
.wk2 .wt-ck i.y{color:var(--chk)}.wk2 .wt-ck i.n{color:var(--dn)}.wk2 .wt-ck i.q{color:var(--warn)}
.wk2 .wt-plb{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.wk2 .wt-pll{min-width:0;border-right:1px solid var(--line)}
.wk2 .wt-plr{min-width:0}
.wk2 .wt-plw{border-top:1px solid var(--line)}
.wk2 .wt-c{padding:2px var(--wpad) 10px;min-width:0;display:flex;flex-direction:column;gap:6px}
.wk2 .wt-chart{padding:0 var(--wpad) 4px;min-width:0}
.wk2 .wt-chart svg{display:block}
.wk2 .wt-hint{color:var(--mut);font-size:var(--w12);margin:0}
.wk2 .wt-ctl{display:grid;grid-template-columns:calc(var(--wf)*6.4) minmax(0,1fr);row-gap:6px;column-gap:8px;align-items:center}
.wk2 .wt-ctl>span{color:var(--ink2);font-size:var(--w12)}
.wk2 .wt-seg{display:inline-flex;flex-wrap:wrap;background:var(--page);border:1px solid var(--line2);border-radius:var(--wr2);padding:2px;gap:2px;justify-self:start}
.wk2 .wt-seg button{height:24px;padding:0 8px;border-radius:6px;color:var(--ink2);font-weight:500;white-space:nowrap}
.wk2 .wt-seg button:hover{color:var(--ink)}
.wk2 .wt-seg button.on{background:var(--accf);color:var(--ink)}
.wk2 .wt-seg button.on.L{background:color-mix(in srgb,var(--up) 18%,transparent);color:var(--pro)}
.wk2 .wt-seg button.on.S{background:color-mix(in srgb,var(--dn) 18%,transparent);color:var(--dn)}
.wk2 .wt-lv{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:var(--w12);font-weight:600}
.wk2 .wt-lv i{font-style:normal;font-weight:400;color:var(--mut);margin-right:2px}
.wk2 .wt-qc .qc{gap:4px;padding:0;border:0}
.wk2 .wt-qc .qc>b{font-size:var(--w11);font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--mut)}
.wk2 .wt-qc .qr{font-size:var(--w12);color:var(--ink2)}
.wk2 .wt-qc .qt{font-size:var(--w12);font-weight:600;color:var(--ink)}
.wk2 .wt-qc .qm.y{color:var(--chk)}.wk2 .wt-qc .qm.n{color:var(--dn)}
.wk2 .wt-qc .qb{display:flex;gap:4px;flex-wrap:wrap;margin-top:2px}
.wk2 .wt-tgr{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));border:1px solid var(--line);border-radius:var(--wr2);overflow:hidden}
.wk2 .wt-tgr>div{padding:4px 4px 6px;min-width:0}
.wk2 .wt-tgr>div+div{border-left:1px solid var(--line)}
.wk2 .wt-tgr>div.td{background:var(--sel)}
.wk2 .wt-tgr h4{margin:0 0 2px;font-size:var(--w11);font-weight:600;color:var(--mut)}
.wk2 .wt-tgr>div.td h4{color:var(--ink)}
.wk2 .wt-tgr p{margin:0;display:flex;align-items:center;gap:4px;font-size:var(--w12);white-space:nowrap;cursor:default;line-height:1.5}
.wk2 .wt-tgr p.past{color:var(--mut)}
.wk2 .wt-tgr p.live{color:var(--acc);font-weight:600}
.wk2 .wt-tgr p svg{flex:none}
.wk2 .wt-none{color:var(--mut);font-size:var(--w11)}
.wk2 .wt-notes textarea{width:100%;min-height:44px;resize:vertical;background:var(--page);color:var(--ink);border:1px solid var(--line2);border-radius:var(--wr2);padding:6px 8px;font:inherit;font-size:var(--wf);line-height:1.4}
.wk2 .wt-notes textarea::placeholder{color:var(--mut)}
.wk2 .wt-pkg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;padding:0 var(--wpad) var(--wpad)}
.wk2 .wt-pkg figure{margin:0;min-width:0}
.wk2 .wt-pkg .shot{width:100%;aspect-ratio:16/10;border-radius:var(--wr3);border-color:var(--line)}
.wk2 .wt-ph{height:calc(var(--wf)*4.9);border-radius:var(--wr3);border:1px solid var(--line);background:var(--bar);display:grid;place-items:center;font-size:var(--w11)}
.wk2 .wt-pkg figcaption{margin-top:4px;font-size:var(--w11);font-weight:500;color:var(--ink2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* right column */
.wk2 .wt-stx{padding:2px var(--wpad) 10px}
.wk2 .wt-rule{display:grid;grid-template-columns:30px minmax(0,1fr);gap:8px;padding:6px 0;align-items:start}
.wk2 .wt-rule+.wt-rule{border-top:1px solid var(--line)}
.wk2 .wt-mk{font-weight:700;font-size:var(--w12);text-align:center;border-radius:5px;height:20px;line-height:20px}
.wk2 .wt-mk.y{color:var(--chk);background:color-mix(in srgb,var(--chk) 10%,transparent)}
.wk2 .wt-mk.n{color:var(--dn);background:color-mix(in srgb,var(--dn) 12%,transparent)}
.wk2 .wt-mk.w{color:var(--warn);background:color-mix(in srgb,var(--warn) 12%,transparent)}
.wk2 .wt-mk.i{color:var(--mut);background:var(--soft)}
.wk2 .wt-rule p{margin:0;font-size:var(--w12)}
.wk2 .wt-rule p small{display:block;color:var(--mut);font-size:var(--w11);margin-top:2px}
.wk2 .wt-lossp{display:inline-flex;gap:2px;vertical-align:-1px;margin-left:4px}
.wk2 .wt-lossp i{width:7px;height:7px;border-radius:50%;border:1.2px solid var(--mut)}
.wk2 .wt-lossp i.x{background:var(--dn);border-color:var(--dn)}
.wk2 .wt-net{display:flex;align-items:baseline;gap:10px}
.wk2 .wt-net b{font-size:var(--w18);font-weight:700;letter-spacing:-.01em}
.wk2 .wt-net span{font-weight:600}
.wk2 .wt-nets{color:var(--mut);font-size:var(--w12);margin:0 0 6px}
.wk2 .wt-nets b{color:var(--ink);font-weight:600}
.wk2 .wt-trd{display:grid;grid-template-columns:calc(var(--wf)*4.4) 18px calc(var(--wf)*3.9) minmax(0,1fr) calc(var(--wf)*3.6);gap:4px;align-items:center;padding:4px 0;font-size:var(--w12)}
.wk2 .wt-trd+.wt-trd{border-top:1px solid var(--line)}
.wk2 .wt-trd .t{color:var(--mut)}
.wk2 .wt-trd .a{font-weight:600}
.wk2 .wt-trd .bar{height:6px;position:relative}
.wk2 .wt-trd .bar::before{content:"";position:absolute;left:50%;top:-3px;bottom:-3px;width:1px;background:var(--line2)}
.wk2 .wt-trd .bar i{position:absolute;top:0;bottom:0;border-radius:2px}
.wk2 .wt-trd .r{text-align:right;font-weight:600}
.wk2 .wt-rev p{margin:0 0 8px;color:var(--ink2);font-size:var(--w12)}
@media (max-width:1100px){.wk2 .wt-plb{grid-template-columns:minmax(0,1fr)}.wk2 .wt-pll{border-right:0;border-bottom:1px solid var(--line)}.wk2 .wt-tdg{grid-template-columns:minmax(0,1fr) minmax(0,1fr);row-gap:4px}.wk2 .wt-steps{margin-left:0}}
@container (max-width:730px){.wk2 .wt-tdg{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
@media (min-width:1800px){
 @container (max-width:842px){.wk2 .wt-tdg{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
 .wk2.wt{--wf:15px;--wgap:8px;--wpad:16px;--wr:12px;--wlc:280px;--wrc:300px;--wrcs:48px}
 .wk2 .wt-plb{grid-template-columns:minmax(0,1fr) minmax(0,1.1fr)}
}
/* END MARKET DESK WEEK TIMELINE */
</style>''')

# 4 render(): mount the week timeline on the Week tab
R(r'''  if(S.view==="cal")ecLoad(false);if(S.view==="exec")exMount();if(S.view==="charts")chMount();''',
  r'''  if(S.view==="cal")ecLoad(false);if(S.view==="exec")exMount();if(S.view==="charts")chMount();if(S.view==="plan")wtMount();''')

# 5 JS: the week timeline (wt* helpers, WT state, badge sprite) before wkHtml
R(r'''function wkHtml(){const mon=S.ws,today=nyToday(),R=wkGrade(mon),G=R.G,P=plans(mon);if(desk&&desk.fs&&!EC.news&&!EC.loading)ecLoad(false);''',
  r'''/* ---------- MARKET DESK WEEK TIMELINE (15 Dec 2026): the Week tab, built from design C round 3b (the approved pick) ----------
   Left: the Markets watchlist (12 assets, badges, grade pips). Centre: the week header with the 4 steps, the Today strip, the week timeline as the main view
   (a primary lane for the selected asset, smaller lanes for the other pick and every biased asset, news diamonds, sessions, now, week high / low / 50%, trades),
   then the plan for the selected asset. Right: rules, week so far, Friday review. Every section collapses; the side columns collapse to icon strips; Focus collapses both.
   Data: plans(S.ws) + wkGrade for bias and grades, beActive / wkNews for the windows, dkLoadData per asset for prices (lazy, cached in DK.data),
   S.trades + deskTrades() for trades, DK.pos for the open position, ecNowNY() for now. Layout state: localStorage mdWeekUi {lc,rc,focus,pre,off}. No R:R overlay. */
const WT_KEY="mdWeekUi",WT_SECS=["today","timeline","watch","plan","qc","chart","pack","inputs","trig","notes","rules","week","review"],WT_DEF_OFF={chart:true};
const WT={ui:{lc:true,rc:true,focus:false,pre:null,off:{}},load:{},fail:{},q:[],run:0,t:0,lane:{},C:null,ro:null,roW:0,rz:0,drawnW:0,chartW:0,sc:{lc:0,rc:0},mh:{},tick:0};
(function(){const U=WT.ui;let s=null;try{s=JSON.parse(localStorage.getItem(WT_KEY)||"null")}catch(e){s=null}
  /* first visit: with the app's nav column, the centre is narrow below 1800 px, so the right column starts as its icon strip */
  U.rc=(window.innerWidth||1440)>=1800;if(!s||typeof s!=="object"||Array.isArray(s))return;
  if(typeof s.lc==="boolean")U.lc=s.lc;if(typeof s.rc==="boolean")U.rc=s.rc;if(typeof s.focus==="boolean")U.focus=s.focus;
  if(s.pre&&typeof s.pre==="object"&&typeof s.pre.lc==="boolean"&&typeof s.pre.rc==="boolean")U.pre={lc:s.pre.lc,rc:s.pre.rc};
  if(s.off&&typeof s.off==="object")for(const k of WT_SECS)if(typeof s.off[k]==="boolean")U.off[k]=s.off[k]})();
const wtSave=()=>{try{localStorage.setItem(WT_KEY,JSON.stringify(WT.ui))}catch(e){}};
const wtOff=id=>id in WT.ui.off?WT.ui.off[id]:!!WT_DEF_OFF[id];
function wtToggle(id){const off=!wtOff(id);if(off===!!WT_DEF_OFF[id])delete WT.ui.off[id];else WT.ui.off[id]=off;wtSave()}
const wtF=()=>(window.innerWidth||1440)>=1800?15:13;
const WT_DN=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"];
const wtSg=v=>v>0?"+":v<0?"\u2212":"";
const wtR=r=>r==null||!isFinite(r)?"\u2013":wtSg(r)+Math.abs(r).toFixed(2)+"R";
const wtUsd=u=>u==null||!isFinite(u)?"\u2013":wtSg(u)+"$"+Math.round(Math.abs(u)).toLocaleString("en-US");
const wtPc=p=>{if(p==null||!isFinite(p))return"";const r=Math.round(p*100)/100;return wtSg(r)+Math.abs(r).toFixed(2)+"%"};
const wtFx=(v,d)=>v==null||!isFinite(v)?"\u2013":(+v).toFixed(d);
const wtHm=m=>{const mm=((Math.round(m)%1440)+1440)%1440;return String(Math.floor(mm/60)).padStart(2,"0")+":"+String(mm%60).padStart(2,"0")};
const wtDayN=m=>WT_DN[((Math.floor(m/1440)%7)+7)%7];
const wtAnd=L=>L.length<2?L.join(""):L.slice(0,-1).join(", ")+" and "+L[L.length-1];
const wtMC=typeof OffscreenCanvas!=="undefined"?(()=>{try{return new OffscreenCanvas(1,1).getContext("2d")}catch(e){return null}})():null;
const wtTw=(s,px,wt)=>{if(wtMC){wtMC.font=(wt||400)+" "+px+"px Inter, system-ui, sans-serif";return wtMC.measureText(String(s)).width}return String(s).length*px*.55};
function wtNice(r){if(!(r>0))return 1;const p=Math.pow(10,Math.floor(Math.log10(r))),n=r/p;return(n<1.5?1:n<3?2:n<7?5:10)*p}
/* minutes from Sunday 00:00 ET of the week (the beActive base), for now */
function wtNow(mon){const n=ecNowNY();if(!/^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(n))return null;return(dt(n.slice(0,10)).getTime()-dt(add(mon,-1)).getTime())/6e4+(+n.slice(11,13))*60+(+n.slice(14,16))}
/* a time in the price files' clock (New York wall-clock seconds) in words: "Thu 10 Dec 09:30", or "Thu 10 Dec" */
const wtWhen=(t,day)=>{const d=new Date(t*1000);return WT_DN[d.getUTCDay()]+" "+d.getUTCDate()+" "+MON[d.getUTCMonth()]+(day?"":" "+String(d.getUTCHours()).padStart(2,"0")+":"+String(d.getUTCMinutes()).padStart(2,"0"))};
const wtWeekLab=mon=>{const fri=add(mon,4);return(+mon.slice(8))+(mon.slice(5,7)!==fri.slice(5,7)?" "+MON[+mon.slice(5,7)-1]:"")+"\u2013"+(+fri.slice(8))+" "+MON[+fri.slice(5,7)-1]};

/* ---- asset badges: one inline SVG sprite (the only colours outside the tokens: muted flag colours, gold, oil) ---- */
const WT_SPRITE='<svg class="wt-sprite" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg"><defs><clipPath id="wt-clip"><circle cx="10" cy="10" r="10"/></clipPath>'+
  '<g id="wt-uj"><rect width="20" height="20" fill="#2E3F72"/><path d="M0 0L20 20M20 0L0 20" stroke="#D8DDE4" stroke-width="4"/><path d="M0 0L20 20M20 0L0 20" stroke="#B4424C" stroke-width="1.4"/><path d="M10 0V20M0 10H20" stroke="#D8DDE4" stroke-width="6"/><path d="M10 0V20M0 10H20" stroke="#B4424C" stroke-width="3.4"/></g></defs>'+
  '<symbol id="wt-fl-us" viewBox="0 0 20 20"><g clip-path="url(#wt-clip)"><rect width="20" height="20" fill="#D8DDE4"/><path d="M0 1.43H20M0 7.14H20M0 12.86H20M0 18.57H20" stroke="#B4424C" stroke-width="2.86"/><rect width="10" height="11.43" fill="#2E3F72"/><g fill="#D8DDE4"><circle cx="2.6" cy="2.6" r=".75"/><circle cx="5.4" cy="2.6" r=".75"/><circle cx="8.2" cy="2.6" r=".75"/><circle cx="4" cy="5.6" r=".75"/><circle cx="6.8" cy="5.6" r=".75"/><circle cx="2.6" cy="8.6" r=".75"/><circle cx="5.4" cy="8.6" r=".75"/><circle cx="8.2" cy="8.6" r=".75"/></g></g></symbol>'+
  '<symbol id="wt-fl-eu" viewBox="0 0 20 20"><g clip-path="url(#wt-clip)"><rect width="20" height="20" fill="#2D4A8A"/><g fill="#D4B13F"><circle cx="10" cy="4.2" r="1.05"/><circle cx="12.9" cy="5" r="1.05"/><circle cx="15" cy="7.1" r="1.05"/><circle cx="15.8" cy="10" r="1.05"/><circle cx="15" cy="12.9" r="1.05"/><circle cx="12.9" cy="15" r="1.05"/><circle cx="10" cy="15.8" r="1.05"/><circle cx="7.1" cy="15" r="1.05"/><circle cx="5" cy="12.9" r="1.05"/><circle cx="4.2" cy="10" r="1.05"/><circle cx="5" cy="7.1" r="1.05"/><circle cx="7.1" cy="5" r="1.05"/></g></g></symbol>'+
  '<symbol id="wt-fl-gb" viewBox="0 0 20 20"><g clip-path="url(#wt-clip)"><use href="#wt-uj"/></g></symbol>'+
  '<symbol id="wt-fl-jp" viewBox="0 0 20 20"><g clip-path="url(#wt-clip)"><rect width="20" height="20" fill="#D8DDE4"/><circle cx="10" cy="10" r="5" fill="#B4424C"/></g></symbol>'+
  '<symbol id="wt-fl-ch" viewBox="0 0 20 20"><g clip-path="url(#wt-clip)"><rect width="20" height="20" fill="#B4424C"/><path d="M8.4 4.6h3.2v3.8h3.8v3.2h-3.8v3.8H8.4v-3.8H4.6V8.4h3.8z" fill="#D8DDE4"/></g></symbol>'+
  '<symbol id="wt-fl-au" viewBox="0 0 20 20"><g clip-path="url(#wt-clip)"><rect width="20" height="20" fill="#2E3F72"/><use href="#wt-uj" transform="scale(.5)"/><g fill="#D8DDE4"><circle cx="5" cy="15" r="1.7"/><circle cx="14.6" cy="4.6" r="1"/><circle cx="17" cy="9.4" r="1"/><circle cx="12.6" cy="11" r="1"/><circle cx="14.6" cy="16" r="1.1"/></g></g></symbol>'+
  '<symbol id="wt-fl-nz" viewBox="0 0 20 20"><g clip-path="url(#wt-clip)"><rect width="20" height="20" fill="#2E3F72"/><use href="#wt-uj" transform="scale(.5)"/><g fill="#B4424C" stroke="#D8DDE4" stroke-width=".5"><circle cx="14.6" cy="4.8" r="1.1"/><circle cx="17" cy="9.6" r="1.1"/><circle cx="12.4" cy="10.8" r="1.1"/><circle cx="14.6" cy="16" r="1.2"/></g></g></symbol>'+
  '<symbol id="wt-fl-gold" viewBox="0 0 20 20"><circle cx="10" cy="10" r="10" fill="#B8953F"/><circle cx="10" cy="10" r="7.6" fill="none" stroke="#8A6E2C" stroke-width="1"/><text x="10" y="13.4" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="8.6" font-weight="700" fill="#2B2210">Au</text></symbol>'+
  '<symbol id="wt-fl-oil" viewBox="0 0 20 20"><circle cx="10" cy="10" r="10" fill="#2A2118"/><path d="M10 3.6C8.6 6.2 5.8 9.4 5.8 12.1a4.2 4.2 0 0 0 8.4 0c0-2.7-2.8-5.9-4.2-8.5z" fill="#D08A2E"/></symbol>'+
  '<symbol id="wt-fl-dxy" viewBox="0 0 20 20"><circle cx="10" cy="10" r="10" fill="#2E5A44"/><path d="M12.9 6.6c-.6-.9-1.6-1.3-2.9-1.3-1.7 0-2.8.9-2.8 2.2 0 3 5.8 1.7 5.8 4.9 0 1.4-1.2 2.4-3 2.4-1.4 0-2.5-.5-3.1-1.5M10 3.6v12.8" fill="none" stroke="#D8DDE4" stroke-width="1.6" stroke-linecap="round"/></symbol></svg>';
const WT_CCY={EUR:"eu",GBP:"gb",USD:"us",JPY:"jp",CHF:"ch",AUD:"au",NZD:"nz"},WT_SOLO={XAUUSD:"gold",USOIL:"oil",UKOIL:"oil",DXY:"dxy"};
const WT_CODE={EURUSD:"EUR",GBPUSD:"GBP",USDJPY:"JPY",AUDUSD:"AUD",USDCHF:"CHF",NZDUSD:"NZD",XAUUSD:"XAU",USOIL:"OIL",US100:"100",US500:"500",US30:"US30",DXY:"DXY"};
const wtCode=a=>WT_CODE[a]||(/^[A-Z]{6}$/.test(a)?(a.slice(0,3)==="USD"?a.slice(3):a.slice(0,3)):a.slice(0,4));
function wtBadge(a,sz){sz=sz||18;const o='<svg class="wt-bdg" width="'+sz+'" height="'+sz+'" viewBox="0 0 18 18" aria-hidden="true">';
  const b=WT_SOLO[a]?[WT_SOLO[a]]:/^US(100|500|30)$/.test(a)?["us"]:/^[A-Z]{6}$/.test(a)&&WT_CCY[a.slice(0,3)]&&WT_CCY[a.slice(3)]?[WT_CCY[a.slice(0,3)],WT_CCY[a.slice(3)]]:null;
  if(!b)return o+'<circle cx="9" cy="9" r="9" class="wt-bdg0"/><text x="9" y="12" text-anchor="middle" class="wt-bdgt">'+esc(String(a).slice(0,2))+'</text></svg>';
  if(b.length===1)return o+'<use href="#wt-fl-'+b[0]+'" width="18" height="18"/></svg>';
  return o+'<use href="#wt-fl-'+b[0]+'" width="13" height="13"/><circle class="wt-ring" cx="12.5" cy="12.5" r="6.2"/><use href="#wt-fl-'+b[1]+'" x="7" y="7" width="11" height="11"/></svg>'}

/* ---- small shared bits ---- */
const WT_CHEV='<svg class="wt-chev" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>';
const wtStar=on=>'<svg width="13" height="13" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.6l1.9 4.1 4.5.5-3.4 3 1 4.4L8 11.4l-4 2.2 1-4.4-3.4-3 4.5-.5z" style="fill:'+(on?"currentColor":"none")+'" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/></svg>';
const wtIco=d=>'<svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+d+'"/></svg>';
const WT_IN="M5.5 3.5 9 7l-3.5 3.5M2 3.5 5.5 7 2 10.5",WT_OUT="M8.5 3.5 5 7l3.5 3.5M12 3.5 8.5 7 12 10.5";
const wtColx=c=>'<button type="button" class="wt-bt wt-colx" data-wcol="'+c+'" aria-expanded="true" aria-label="'+(c==="lc"?"Collapse the markets column to icons":"Collapse the rules column to icons")+'" title="Collapse to icons">'+wtIco(c==="lc"?WT_OUT:WT_IN)+'</button>';
function wtSec(id,o){const off=wtOff(id),lvl=o.sub?3:2;
  return '<section class="wt-sec'+(o.sub?" wt-sub":"")+(o.cls?" "+o.cls:"")+(off?" off":"")+'" data-wsec="'+id+'" id="wt-s-'+id+'">'+
    '<div class="wt-sh">'+(o.pre||"")+'<h'+lvl+' class="wt-shd"><button type="button" class="wt-bt wt-st" data-wtog="'+id+'" aria-expanded="'+(!off)+'" aria-controls="wt-b-'+id+'"'+(o.label?' aria-label="'+esc(o.label)+'"':"")+'>'+WT_CHEV+o.title+'</button></h'+lvl+'>'+
    (o.meta?'<span class="wt-sm'+(o.metaHide?" wt-hoff":"")+'">'+o.meta+'</span>':"")+(o.sum?'<span class="wt-ss">'+o.sum+'</span>':"")+(o.extra?'<span class="wt-sx">'+o.extra+'</span>':"")+'</div>'+
    '<div class="wt-sb" id="wt-b-'+id+'">'+(off&&o.lazy?"":o.body)+'</div></section>'}
function wtChip(g){return g.b?'<span class="wt-chip '+g.b+'">'+g.b+'</span>':g.p.bias==="wait"?'<span class="wt-chip wait">Wait</span>':'<span class="wt-chip none">No bias</span>'}
const wtDia=(x,y,r,hi,st)=>{const live=st==="live",op=st==="past"?";opacity:.5":"";
  return hi?'<path d="M'+x+" "+(y-r)+"L"+(x+r)+" "+y+"L"+x+" "+(y+r)+"L"+(x-r)+" "+y+'Z" style="fill:'+(live?"var(--acc)":"var(--ink)")+op+'"/>':
    '<path d="M'+x+" "+(y-r+.6)+"L"+(x+r-.6)+" "+y+"L"+x+" "+(y+r-.6)+"L"+(x-r+.6)+" "+y+'Z" style="fill:var(--card);stroke:'+(live?"var(--acc)":"var(--ink2)")+';stroke-width:1.3'+op+'"/>'};
const wtDiaI=hi=>'<svg width="10" height="10" viewBox="-5 -5 10 10" aria-hidden="true">'+wtDia(0,0,4,hi,"next")+'</svg>';
const wtState=(w,now)=>now==null?"next":w.s<=now&&now<=w.e?"live":w.e<now?"past":"next";
const wtEvName=e=>e.txt.replace(/^USD /,"");
/* the windows of an asset this week, from beActive (via wkNews), in minutes from Sunday 00:00 ET */
function wtWins(g){return((g&&g.n&&g.n.win)||[]).map(w=>({s:w.s,e:w.e,d:w.a.d,a:w.a.hm,b:w.b.hm,hi:w.ev.some(e=>e.imp==="High"),ev:w.ev.map(e=>({t:e.t,hm:wtHm(e.t),imp:e.imp,txt:e.txt}))}))}
function wtWinTip(a,w,now){const st=wtState(w,now);return a+" \u00b7 "+wtDayN(w.s+30)+" "+(+w.d.slice(8))+" "+MON[+w.d.slice(5,7)-1]+" \u00b7 be active "+w.a+"\u2013"+w.b+" ET\n"+w.ev.map(e=>e.hm+"  "+e.imp+"  "+e.txt).join("\n")+(st==="live"?"\nOpen now":st==="past"?"\nDone":"")}
const WT_SHORT=[[/Retail Sales/,"Retail Sales","Retail"],[/Flash (Manufacturing|Services) PMI/,"Flash PMI","PMI"],[/Federal Funds Rate|FOMC/,"FOMC","FOMC"],[/GDP/,"GDP","GDP"],
  [/Unemployment Claims/,"Claims","Claims"],[/Philly Fed/,"Philly Fed","Philly"],[/Existing Home Sales/,"Home Sales","Homes"],[/Core PCE/,"Core PCE","PCE"],[/UoM Consumer Sentiment/,"UoM Sentiment","UoM"],
  [/Building Permits/,"Building Permits","Permits"],[/Empire State/,"Empire State","Empire"],[/Crude Oil Inventories/,"Crude Inventories","Crude"],[/Official Bank Rate/,"Bank Rate","Rate"],
  [/Claimant Count/,"Claimant Count","Claimant"],[/Average Earnings/,"Earnings","Earnings"],[/ZEW/,"ZEW","ZEW"],[/Tankan/,"Tankan","Tankan"],[/CPI/,"CPI","CPI"],[/Non-Farm|NFP/,"NFP","NFP"]];
function wtShort(e,tiny){const n=e.txt.replace(/^[A-Z]{3} /,""),cc=/^[A-Z]{3} /.test(e.txt)&&!/^USD /.test(e.txt)?e.txt.slice(0,4):"";
  for(const [re,s,t] of WT_SHORT)if(re.test(n))return cc+(tiny?t:s);return cc+n.replace(/ (m\/m|q\/q|y\/y|3m\/y)$/,"").slice(0,tiny?8:16)}
function wtWinLabel(w,maxW,px){const ev=w.ev.slice().sort((p,q)=>(q.imp==="High")-(p.imp==="High")),t=(ev.find(e=>e.imp==="High")||ev[0]).hm;
  const S1=[...new Set(ev.map(e=>wtShort(e,false)))],T1=[...new Set(ev.map(e=>wtShort(e,true)))];
  const v=[t+" "+S1.join(", "),t+" "+S1[0]+(S1.length>1?" +"+(S1.length-1):""),t+" "+T1[0]+(T1.length>1?" +"+(T1.length-1):""),t];
  return v.find(x=>wtTw(x,px)<=maxW)||t}

/* ---- prices: one lane per asset from the 15m file (DK.data), loaded lazily, three at a time, re-rendered as each arrives ---- */
const wtCanLoad=()=>!!(desk&&desk.fs&&fsOn);
function wtNeed(list){if(!wtCanLoad())return;for(const a of list){if(!a||DK.data[a]||WT.load[a]||WT.q.indexOf(a)>=0||(WT.fail[a]&&Date.now()-WT.fail[a]<60000))continue;WT.q.push(a)}wtPump()}
function wtPump(){while(WT.run<3&&WT.q.length){const a=WT.q.shift();if(DK.data[a])continue;WT.run++;WT.load[a]=1;
  dkLoadData(a).then(()=>{delete WT.fail[a]},()=>{WT.fail[a]=Date.now()}).then(()=>{WT.run--;delete WT.load[a];
    /* re-render when the selected asset or a pick arrives, and once when the queue drains (not after every asset) */
    if(!WT.C||a===WT.C.sel||WT.C.picks.indexOf(a)>=0||(!WT.run&&!WT.q.length))wtSoon();wtPump()})}}
function wtSoon(){clearTimeout(WT.t);WT.t=setTimeout(()=>{if(S.view==="plan")wtRefresh()},120)}
/* while a field in the tab has focus (the plan notes), only the drawings are redrawn */
function wtRefresh(){const a=document.activeElement;if(a&&main.contains(a)&&/^(TEXTAREA|INPUT|SELECT)$/.test(a.tagName))wtDraw();else render()}
/* the side columns keep their scroll position through every re-render of the tab (one capture listener, added once) */
main.addEventListener("scroll",e=>{const t=e.target;if(S.view==="plan"&&t&&t.classList&&t.classList.contains("wt-full")){const k=t.parentNode&&t.parentNode.classList.contains("wt-rc")?"rc":"lc";WT.sc[k]=t.scrollTop}},true);
function wtScrollBack(){for(const k of ["lc","rc"]){const el=main.querySelector(".wk2.wt .wt-"+k+" .wt-full");if(el&&WT.sc[k]&&el.scrollTop!==WT.sc[k])el.scrollTop=WT.sc[k]}}
function wtLane(a,mon){const D=DK.data[a];if(!D||!D.m15)return null;const k=mon+"|"+(D.at||0)+"|"+D.m15.length,c=WT.lane[a];if(c&&c.k===k)return c;
  const base=dt(add(mon,-1)).getTime()/1000,ws=base+17*3600,we=base+(5*1440+17*60)*60,toM=t=>(t-base)/60,dec=D.dec||2;
  const R=D.m15.filter(x=>x[0]>=ws&&x[0]<we),last=D.m15[D.m15.length-1],d1=D.d1||[];
  const o={k,a,dec,px:last?last[4]:null,dayChg:null,prev:null,empty:!R.length,src:"15m",first:Math.min(D.m15.length?D.m15[0][0]:Infinity,D.h4&&D.h4.length?D.h4[0][0]:Infinity)};if(o.first===Infinity)o.first=null;
  /* % today: the shown price against the close of the last daily bar before the trading day of that price (New York, 17:00 roll, like lvMerge) */
  if(last){const td=Math.floor((last[0]+25200)/86400)*86400;let pb=null;for(let i=d1.length-1;i>=0;i--)if(d1[i][0]<td){pb=d1[i];break}
    o.pxDay=ymd(new Date(td*1000));if(pb&&pb[4]){o.prev=pb[4];o.prevDay=ymd(new Date(pb[0]*1000));o.dayChg=(last[4]-pb[4])/pb[4]*100}}
  /* where the 15m history does not reach back to the week's start (an older week), the lane uses the 4H closes for the part before it,
     each at its bar's close; a week older than the whole 15m file is drawn from the 4H closes alone, when the 4H file covers it */
  const f15=D.m15.length?D.m15[0][0]:Infinity,H=f15>ws+3600?(D.h4||[]).filter(x=>x[0]>=ws-3*3600&&x[0]<we&&x[0]+14400<=f15):[],tc=x=>Math.min(x[0]+14400,we);
  const P=H.map(x=>[tc(x),x[1],x[2],x[3],x[4],x[0]+7200]).concat(R.map(x=>[x[0],x[1],x[2],x[3],x[4],x[0]]));
  if(P.length){let hi=-Infinity,lo=Infinity,hiT=0,loT=0;for(const x of P){if(x[2]>hi){hi=x[2];hiT=x[5]}if(x[3]<lo){lo=x[3];loT=x[5]}}
    Object.assign(o,{empty:false,src:H.length?(R.length?"4H+15m":"4H"):"15m",from:H.length&&R.length?toM(R[0][0]):null,hi,lo,hiT:Math.max(1020,toM(hiT)),loT:Math.max(1020,toM(loT)),
      last:P[P.length-1][4],open:P[0][1],lastM:toM(P[P.length-1][0]),path:P.map(x=>[toM(x[0]),x[4]])})}
  const lw=D.m15.filter(x=>x[0]>=ws-7*86400&&x[0]<ws);if(lw.length){let h=-Infinity,l=Infinity;for(const x of lw){if(x[2]>h)h=x[2];if(x[3]<l)l=x[3]}o.lwHi=h;o.lwLo=l}
  o.h4=(D.h4||[]).filter(x=>x[0]>=ws-7*86400&&x[0]<we).map(x=>[toM(x[0]),x[1],x[2],x[3],x[4]]);
  WT.lane[a]=o;return o}
/* the New York trading day now (it rolls at 17:00), and "% today" in words: "Today +0.12% from the Mon close 1.08500" (a stale price names its own day) */
function wtTradeDay(){const n=ecNowNY();if(!/^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(n))return nyToday();return +n.slice(11,13)>=17?add(n.slice(0,10),1):n.slice(0,10)}
const wtDayChgTxt=L=>(L.pxDay===wtTradeDay()?"Today ":WD[dt(L.pxDay).getUTCDay()]+" "+(+L.pxDay.slice(8))+" "+MON[+L.pxDay.slice(5,7)-1]+" ")+wtPc(L.dayChg)+" from the "+WD[dt(L.prevDay).getUTCDay()]+" close "+wtFx(L.prev,L.dec);
/* the prices of the open week and the picks are re-read every minute while the tab is open (the files the daily job and the live feed write) */
setInterval(()=>{if(S.view!=="plan"||document.hidden||!wtCanLoad()||!WT.C)return;const L=[WT.C.sel].concat(WT.C.picks).filter((a,i,x)=>a&&x.indexOf(a)===i&&DK.data[a]);
  WT.tick++;wtPackCheck(WT.C.mon,WT.C.sel,WT.tick%5===0);
  Promise.all(L.map(a=>dkLoadData(a,true).catch(()=>{}))).then(()=>{if(S.view==="plan")wtRefresh()})},60000);
/* the chart pack: which assets have one this week (the same check and cache as packScan, which re-renders only the Journal), then a re-render here.
   Every minute a pack that was not built yet is looked for again (the daily job draws it after the New York close), and every 5 minutes the
   selected asset's images are re-read and swapped in place when the job has redrawn them. */
function wtPack(mon){if(!fsOn||PACK[mon])return;PACK[mon]={};
  Promise.all(assets().map(a=>desk.fs.exists(full(dirFor(mon,a)+"/chartpack-1-bias.png")).then(x=>{if(x)PACK[mon][a]=1}).catch(()=>{}))).then(()=>{if(S.ws===mon&&S.view==="plan")wtSoon()})}
function wtPackCheck(mon,a,reread){if(!fsOn||!a||!PACK[mon])return;
  if(!PACK[mon][a]){desk.fs.exists(full(dirFor(mon,a)+"/chartpack-1-bias.png")).then(x=>{if(!x||PACK[mon][a])return;PACK[mon][a]=1;for(const [,rel] of packOf(mon,a)){delete IMG[rel];IMGWAIT[rel]=0}if(S.ws===mon&&S.view==="plan")wtSoon()}).catch(()=>{});return}
  if(!reread)return;for(const [,rel] of packOf(mon,a)){const old=IMG[rel];if(!old||!/^data:/.test(old))continue;
    desk.fs.readFile(full(rel),"base64").then(b=>{const u="data:"+mimeOf(rel)+";base64,"+b;if(u===IMG[rel])return;IMG[rel]=u;document.querySelectorAll('img[data-rel="'+CSS.escape(rel)+'"]').forEach(i=>{i.src=u;i.hidden=false})}).catch(()=>{})}}

/* ---- one read of everything the tab draws ---- */
function wtPicksKey(G){const ranked=G.filter(g=>!g.ref&&g.score>=3).sort((x,y)=>y.score-x.score||(WK_RANK[y.cls]||0)-(WK_RANK[x.cls]||0));const pk=[],used={};for(const g of ranked)if(pk.length<2&&!used[g.cls]){pk.push(g.a);used[g.cls]=1}return pk.join()}
/* assets with a bias but no daily read, and whether either answer could change the picks (same pick rule as wkGrade, on a copy) */
function wtMissing(R){const miss=R.G.filter(g=>!g.ref&&g.b&&g.p.gDaily==null),base=R.picks.map(g=>g.a).join();let change=false;
  for(const m of miss)for(const v of [true,false]){const G=R.G.map(g=>g===m?Object.assign({},g,{score:g.score-(g.pts[1]?1:0)+(v?1:0)}):g);if(wtPicksKey(G)!==base)change=true}
  return{miss:miss.map(g=>g.a),change}}
function wtMarks(mon){const base=dt(add(mon,-1)).getTime()/1000,out=[];
  for(const t of S.trades){if(!t||t.week!==mon||!t.asset)continue;const tx=/^(\d?\d):(\d\d)/.exec(t.time||""),tm=tx&&+tx[1]<24?tx[1].padStart(2,"0")+":"+tx[2]:"";
    out.push({asset:t.asset,side:t.side==="short"?"short":"long",date:t.date||"",time:tm,m:t.date&&tm?(dt(t.date).getTime()/1000-base)/60+(+tm.slice(0,2))*60+(+tm.slice(3,5)):null,entry:num(t.entry),exit:t.exit==null?"":String(t.exit),r:num(t.r),usd:num(t.usd)})}
  for(const t of deskTrades()){if(t.week!==mon)continue;const p=DK.pos[t.id.slice(5)];
    out.push({asset:t.asset,side:t.side,date:t.date,time:t.time,m:p&&p.t>0?(p.t-base)/60:null,entry:p?num(p.entry):null,exit:"",r:num(t.r),usd:num(t.usd)})}
  return out.sort((x,y)=>(x.m==null?1e9:x.m)-(y.m==null?1e9:y.m))}
/* open Chart desk positions (no R:R lines are drawn for them: Today names them, the lanes mark the entry). In the current week every
   position still open counts, whatever week it was opened in (a swing trade from last week is still held); past and upcoming weeks keep their own. */
function wtPos(mon){const out=[],cur=weekOf(nyToday())===mon,base=dt(add(mon,-1)).getTime()/1000;for(const p of Object.values(DK.pos||{})){if(!p||!p.sym||!(p.t>0)||!(p.dir===1||p.dir===-1))continue;if(!cur&&(p.week||dkWeekOf(p.t))!==mon)continue;
    if(p.exitMode==="manual"&&p.exitPrice!==""&&p.exitPrice!=null)continue;let o=null;try{o=dkOutcome(p)}catch(e){o=null}
    if(!o||(o.kind!=="open"&&o.kind!=="nodata"))continue;const m=(p.t-base)/60;out.push({sym:p.sym,side:p.dir>0?"long":"short",R:o.kind==="open"&&isFinite(o.R)?o.R:null,entry:num(p.entry),m,t:p.t,before:m<1020})}return out.sort((x,y)=>x.m-y.m)}
function wtCtx(mon,today,R,sel){const G=R.G,BY={};G.forEach(g=>BY[g.a]=g);if(!BY[sel])sel=(R.picks[0]||G[0]||{}).a;
  const ranked=R.picks.concat(R.backups),rest=G.filter(g=>!g.ref&&ranked.indexOf(g)<0).sort((x,y)=>y.score-x.score);
  const nowM=wtNow(mon),M0=1020,M1=5*1440+1020,fri=add(mon,4);
  return{mon,today,R,G,BY,sel,order:ranked.concat(rest,G.filter(g=>g.ref)),picks:R.picks.map(g=>g.a),nowM,M0,M1,inWk:nowM!=null&&nowM>=M0&&nowM<=M1,
    cur:weekOf(today)===mon,past:fri<today,done:fri<today||(nowM!=null&&nowM>M1),tw:S.trades.concat(deskTrades()).filter(t=>t.week===mon),marks:wtMarks(mon),pos:wtPos(mon)}}
/* the four checks in words */
function wtNextOwn(g,now){let best=null;for(const w of wtWins(g))for(const e of w.ev)if((now==null||e.t>now)&&(!best||e.t<best.e.t||(e.t===best.e.t&&/^USD /.test(best.e.txt)&&!/^USD /.test(e.txt))))best={w,e};
  if(!best)return"none left this week";const same=best.w.ev.filter(e=>e.t===best.e.t).length-1;return wtDayN(best.e.t)+" "+best.e.hm+" "+wtEvName(best.e)+(same>0?" +"+same:"")}
function wtChecks(g,C){const n=g.n,nw=n?wtWins(g).length:0,news=!n?["q","Own news: loading the calendar"]:n.ok?["y","Own news: "+nw+" window"+(nw>1?"s":"")+", next "+wtNextOwn(g,C.nowM)]:["n","Own news: "+n.txt];
  if(g.ref)return[["y","Reference: sets the DXY check for the pairs"],news];
  const x=g.x,d=(C.BY.DXY&&C.BY.DXY.p.bias)||"",want=g.b?(g.a.slice(0,3)==="USD"?g.b:(g.b==="long"?"short":"long")):"";
  return[[g.b?"y":"n","Bias "+(g.b||(g.p.bias==="wait"?"wait":"not set"))],
    [!g.b?"n":g.p.gDaily===true?"y":g.p.gDaily===false?"n":"q",!g.b?"Daily: no bias to check":g.p.gDaily===true?"Daily agrees":g.p.gDaily===false?"Daily does not agree":"Daily not read yet"],news,
    x.na?["y","DXY n/a, counts"]:x.ok?["y","DXY "+d+", agrees"]:x.txt==="\u2013"?["n","DXY: needs a bias first"]:d==="long"||d==="short"?["n","DXY "+d+", wants "+want]:["n",x.txt]]}
const wtCkI=c=>c==="y"?"\u2713":c==="q"?"?":"\u2717";

/* ---- header: the week, the switcher, the 4 steps, Focus ---- */
function wtHead(C){const R=C.R,real=C.G.filter(g=>!g.ref),nB=real.filter(g=>g.b).length,biased=real.filter(g=>g.b),graded=biased.filter(g=>g.p.gDaily!=null).length,mr=wtMissing(R);
  const starred=C.G.filter(g=>g.p.star),pStar=R.picks.filter(g=>g.p.star).length,starOk=R.picks.length>0&&pStar===R.picks.length&&starred.length===R.picks.length;
  const gState=biased.length&&graded===biased.length?"done":mr.miss.length&&!mr.change&&R.picks.length===2?"warn":"open";
  const S4=[["Bias",nB>=Math.min(6,real.length)?"done":"open",nB+"/"+real.length],
    ["Grade",gState,gState==="done"?"":graded+"/"+biased.length+(mr.miss.length?" \u00b7 "+mr.miss.map(a=>'<button type="button" class="wt-bt wt-lnk" data-wsel="'+esc(a)+'" title="No daily read yet: opens '+esc(a)+'">'+esc(a)+'</button>').join(", "):"")],
    ["Pick",R.picks.length===2?"done":"open",R.picks.length+"/2"],["Star",starOk?"done":"open",pStar+"/"+R.picks.length]],cur=S4.findIndex(s=>s[1]==="open");
  const U=WT.ui,prevW=add(C.mon,-7),nextW=add(C.mon,7);
  return '<header class="wt-wkh"><h1 title="'+(C.past?"A past week":C.done?"This week closed at Fri 17:00":C.cur?"This week \u00b7 bias from the Friday close":"Weekend prep \u00b7 bias from the Friday close")+' \u00b7 times in ET">Week of '+wtWeekLab(C.mon)+'</h1>'+
    '<div class="wt-sw" role="group" aria-label="Week"><button type="button" class="wt-bt wt-icb" data-act="prev" aria-label="Previous week" title="Week of '+wtWeekLab(prevW)+'">'+wtIco("M8.5 3.5 5 7l3.5 3.5")+'</button>'+
    '<button type="button" class="wt-bt wt-swt" data-act="wktoday" aria-pressed="'+C.cur+'" title="'+(C.cur?"This is the current week":"Back to the current week")+'">This week</button>'+
    '<button type="button" class="wt-bt wt-icb" data-act="next" aria-label="Next week" title="Week of '+wtWeekLab(nextW)+'">'+wtIco("M5.5 3.5 9 7l-3.5 3.5")+'</button></div>'+
    (C.cur&&!C.done?"":'<span class="wt-past">'+(C.past?"A past week":C.done?"Week closed":"An upcoming week")+'</span>')+
    '<ol class="wt-steps" aria-label="Weekend steps">'+S4.map((s,i)=>{const c=s[1]==="done"?"done":s[1]==="warn"?"warn":i===cur?"cur":"",inner='<i>'+(s[1]==="done"?"\u2713":i+1)+'</i>'+s[0]+(s[2]?' <em>'+s[2]+'</em>':"");
      return '<li class="'+c+'"'+(i===cur?' aria-current="step"':"")+'>'+(i===3&&s[1]==="open"&&R.picks.length&&!C.done?'<button type="button" class="wt-bt wt-stb" data-act="wkstar" title="Star '+esc(R.picks.map(g=>g.a).join(" and "))+' so they show first in Chart">'+inner+'</button>':inner)+'</li>'}).join("")+'</ol>'+
    '<button type="button" class="btn sm wt-focus" data-wfocus="1" aria-pressed="'+U.focus+'" title="Collapse both side columns; press again to restore them">'+wtIco("M2 5V2h3M12 5V2H9M2 9v3h3M12 9v3H9")+'Focus</button></header>'}

/* ---- Today: four facts in one row (two by two when the centre is narrow); a line may wrap to two lines, and each cell's full sentence is its tooltip ---- */
function wtToday(C){const now=C.nowM,picks=C.picks.length?C.picks:[C.sel].filter(Boolean),wins=[];for(const a of picks)for(const w of wtWins(C.BY[a]))wins.push([a,w]);
  const live=now==null?[]:wins.filter(([a,w])=>wtState(w,now)==="live"),next=wins.filter(([a,w])=>now==null||w.s>now).sort((p,q)=>p[1].s-q[1].s);
  const todayT=C.marks.filter(t=>t.date===C.today),nToday=C.tw.filter(t=>t.date===C.today).length,allowed=nToday<1;
  const names=L=>[...new Set(L.flatMap(([a,w])=>w.ev.map(wtEvName)))];
  const cell=(cls,lab,body,tip)=>'<div class="wt-ti '+cls+'"'+(tip?' title="'+esc(tip)+'"':"")+'><span class="wt-tdl"><i></i>'+lab+'</span><p>'+body+'</p></div>';
  let h="";const sum=[];
  if(live.length){const w=live[0][1],rel=[...new Set(w.ev.map(e=>e.hm))],imp=[...new Set(w.ev.map(e=>e.imp))],as=[...new Set(live.map(l=>l[0]))],lab=(allowed?"Be active now ":"Window open ");
    const what=wtAnd(names(live))+" at "+rel.join(", ")+", "+(imp.length===1?(w.ev.length>1?"both ":"")+imp[0]:imp.join(" and "));
    h+=cell("live",lab+'<b>'+w.a+"\u2013"+w.b+'</b>','<span class="wt-cl2">'+esc(what)+'</span>',lab+w.a+"\u2013"+w.b+" ET: "+what+". For "+wtAnd(as)+".");sum.push(lab+w.a+"\u2013"+w.b)}
  else{const n0=next[0],nx=n0?names(next.filter(x=>x[1].s===n0[1].s)):[];
    h+=cell("plain",n0?'Next window <b>'+wtDayN(n0[1].s+30)+" "+n0[1].a+"\u2013"+n0[1].b+'</b>':"No window open",'<span class="wt-cl2">'+esc(n0?wtAnd(nx):C.R.picks.length?"No trigger windows left this week for the picks":"No picks yet, so no trigger windows")+'</span>',n0?"Next trigger window "+wtDayN(n0[1].s+30)+" "+n0[1].a+"\u2013"+n0[1].b+" ET: "+wtAnd(nx)+".":"");
    sum.push(n0?"Next window "+wtDayN(n0[1].s+30)+" "+n0[1].a:"No windows left")}
  /* a past or upcoming week, and the current week after Friday's close, sum the week up instead of today's trade allowance */
  if(!C.cur||C.done){const s=stats(C.tw),nR=C.marks.reduce((a,t)=>a+(t.r||0),0);
    h+=cell("plain",C.past?"Past week":C.done?"Week closed":"Upcoming week",'<span>'+(C.tw.length?C.tw.length+" trade"+(C.tw.length>1?"s":"")+" \u00b7 "+esc(wtR(nR))+" \u00b7 "+esc(s.wr)+" won":"No trades")+'</span>');sum.push(C.tw.length+" trades")}
  else if(now!=null&&now<C.M0){h+=cell("plain","Market closed","<span>Opens Sun 17:00 ET</span>","The week opens Sunday 17:00 ET.");sum.push("opens Sun 17:00")}
  else if(allowed){h+=cell("plain","Trade allowed","<span>One a day at most; none taken today</span>","One trade a day at most: none taken today.");sum.push("trade allowed")}
  else{h+=cell("used","Done for today",todayT.length?todayT.map(t=>'<span>'+wtBadge(t.asset)+'<b>'+esc(t.asset+" "+t.side)+'</b> <span class="'+((t.r||0)>=0?"wt-up":"wt-dn")+'">'+esc(wtR(t.r))+'</span>'+(t.time?" \u00b7 "+esc(t.time):"")+'</span>').join(" "):"<span>"+nToday+" trade today</span>",
      "Done for today: "+todayT.map(t=>t.asset+" "+t.side+(t.time?" at "+t.time:"")+", "+wtR(t.r)).join("; ")+". The one trade a day is used.");sum.push("done for today")}
  const P=C.pos[0];
  if(P){const lw=wtWins(C.BY[P.sym]).find(w=>wtState(w,now)==="live"),rt=lw?[...new Set(lw.ev.map(e=>e.hm))].join(", "):"";
    h+=cell(P.side,"Holding",'<span>'+wtBadge(P.sym)+'<b>'+esc(P.sym+" "+P.side)+'</b>'+(P.R!=null?' <b class="'+(P.R>=0?"wt-up":"wt-dn")+'">'+esc(wtR(P.R))+'</b>':' <span class="m">R when prices load</span>')+(C.pos.length>1?' <span class="m">+'+(C.pos.length-1)+'</span>':"")+'</span>',
      "Holding "+C.pos.map(p=>p.sym+" "+p.side+(p.R!=null?", "+wtR(p.R):"")+(p.before?", opened "+wtWhen(p.t)+" ET":"")).join("; ")+"."+(lw?" Held into the "+rt+" release.":""));sum.push("holding "+P.sym+" "+P.side+(P.R!=null?" "+wtR(P.R):""))}
  else h+=cell("plain","No open position","<span>Nothing is held</span>");
  const starred=C.G.filter(g=>g.p.star).map(g=>g.a),pk=C.picks,need=pk.length&&(C.R.picks.some(g=>!g.p.star)||starred.some(a=>pk.indexOf(a)<0)),lose=starred.filter(a=>pk.indexOf(a)<0),mr=wtMissing(C.R);
  const note=mr.miss.length?wtAnd(mr.miss)+" "+(mr.miss.length>1?"have":"has")+" no daily read; "+(mr.change?"it can change the picks.":"it can\u2019t change the picks."):"";
  /* a week that is over asks for nothing: it only says what the picks were */
  if(C.done){h+=cell("plain","Picks",'<span>'+esc(pk.length?wtAnd(pk)+(C.R.picks.every(g=>g.p.star)?", starred":", not starred"):"None passed 3 of 4")+'</span>');sum.push(pk.length?"picks "+pk.join(" and "):"no picks")}
  else if(!pk.length){h+=cell("todo","Left to do",'<span class="wt-cl2">Grade the assets: none passes 3 of 4 yet</span>',note);sum.push("grading left")}
  else if(need){h+=cell("todo","Only step left",'<button type="button" class="btn sm pri" data-act="wkstar">'+wtStar(true)+'Star '+esc(pk.join(" and "))+'</button><span class="wt-cl2">'+esc(lose.length?wtAnd(lose)+" "+(lose.length>1?"lose their stars":"loses its star"):"they show first in Chart")+'</span>',
      "Star "+wtAnd(pk)+". "+(lose.length?wtAnd(lose)+" "+(lose.length>1?"lose their stars.":"loses its star."):"They show first in Chart.")+(note?" "+note:""));sum.push("star the picks")}
  else{h+=cell("ok","Steps done",'<span class="wt-cl2">'+esc(wtAnd(pk))+' starred, first in Chart</span>',note);sum.push("steps done")}
  return wtSec("today",{cls:"wt-strip",title:"Today",meta:C.cur&&now!=null?wtHm(now)+" ET":wtWeekLab(C.mon),metaHide:true,sum:"\u00b7 "+esc(sum.join(" \u00b7 ")),body:'<div class="wt-tdg">'+h+'</div>'})}

/* ---- the week timeline: one axis, the primary lane for the selected asset, smaller lanes for the other pick and the biased assets ---- */
function wtCentreW(){const vw=window.innerWidth||1440,big=vw>=1800,U=WT.ui,pad=2*Math.max(16,Math.min(28,vw*.02)),lc=U.lc?(big?280:236):56,rc=U.rc?(big?300:256):(big?48:40);return vw-(S.navC?64:268)-pad-lc-rc-2*(big?8:6)}
/* the Today strip goes two by two when its box is narrower than this (the same widths as the @container rules in the CSS) */
const wtTd2=()=>{const f=wtF();return wtCentreW()-2-Math.round(f*6.6)-1<(f>13?842:730)};
function wtHeights(nPk,nOth){const f=wtF(),vh=window.innerHeight||900,hPk=Math.round(f*4.4),hOth=Math.round(f*2.9),AH=Math.round(f*2.6);
  /* the week header and the Today strip can wrap: their measured heights (wtMount) are used once the tab is on screen */
  const hdr=WT.mh.h||36,today=WT.mh.t||(wtOff("today")?Math.round(f*2.3)+2:wtTd2()?Math.round(f*7.4)+2:Math.round(f*3.8)+2);
  const chrome=16+hdr+6+today+6+Math.round(f*2.3)+2+AH+1+8;
  let H=Math.max(260,Math.min(vh-chrome-nPk*(hPk+1)-nOth*(hOth+1),Math.round(vh*.52)));if(WT.ui.focus)H=Math.max(H,Math.round(vh*.5));return{H,hPk,hOth,AH}}
function wtTlSec(C){const now=C.nowM,wins=[];for(const a of (C.picks.length?C.picks:[C.sel]))for(const w of wtWins(C.BY[a]))wins.push(w);
  const live=wins.find(w=>wtState(w,now)==="live"),nx=wins.filter(w=>now==null||w.s>now).sort((p,q)=>p.s-q.s)[0];
  const sum=(live?"Window open "+live.a+"\u2013"+live.b+" \u00b7 ":"")+(nx?(e=>"next "+wtDayN(e.t)+" "+e.hm+" "+wtShort(e,false))(nx.ev.find(e=>e.imp==="High")||nx.ev[0]):"no windows left");
  return wtSec("timeline",{title:"Week timeline",meta:"Sun 17:00 \u2013 Fri 17:00 ET \u00b7 15m closes \u00b7 pick an asset in Markets to switch the main lane",metaHide:true,sum:esc(sum),lazy:true,
    extra:'<span class="wt-leg"><span>'+wtDiaI(true)+'High</span><span>'+wtDiaI(false)+'Medium</span><span>shaded: Asia \u00b7 London \u00b7 New York</span></span>',body:'<div class="wt-tl" id="wtTl">'+(wtOff("timeline")?"":wtTlRows(C))+'</div>'})}
/* a lane with no prices in the week: an older week than the price history says where the history starts, so it does not read as a market with no prices */
function wtEmptyTxt(L,a,C){const ws=(dt(add(C.mon,-1)).getTime()/1000)+17*3600;return L.first&&L.first>ws?"The "+a+" price history starts "+wtWhen(L.first,true)+": older weeks have no lane.":"No prices for "+a+" in this week"+(C.past?"":" yet")+"."}
function wtNoPx(a){return !(desk&&desk.fs)?"The lanes read your cTrader prices, so they draw in the installed SFP Journal app.":!fsOn?"":WT.fail[a]?"No cTrader prices for "+a+" yet.":"Loading prices\u2026"}
function wtTlRows(C){const f=wtF(),sm=f*.846,GUT=Math.round(f*9.5),PR=Math.round(f*5.6),el=document.getElementById("wtTl"),cw=el&&el.clientWidth||0;WT.drawnW=cw;
  const W=Math.max(420,Math.floor((cw||wtCentreW()-2)-GUT-1)),pw=W-PR,M0=C.M0,M1=C.M1,X=m=>(m-M0)/(M1-M0)*pw,now=C.nowM,xn=C.inWk?X(now):null;
  const sel=C.sel,pk=C.picks.filter(a=>a!==sel),oth=C.order.filter(g=>g.b&&C.picks.indexOf(g.a)<0&&g.a!==sel).map(g=>g.a),LH=wtHeights(pk.length,oth.length);
  const bands=H=>{let s="";for(let d=0;d<=5;d++){const b0=d*1440;for(const [a,b,op] of [[1200,1440,.025],[1560,1740,.045],[1860,2040,.045]]){const s0=Math.max(M0,b0+a),s1=Math.min(M1,b0+b);if(s1<=s0)continue;
        s+='<rect x="'+X(s0).toFixed(1)+'" y="0" width="'+(X(s1)-X(s0)).toFixed(1)+'" height="'+H+'" style="fill:var(--ink);opacity:'+op+'"/>'}}
      for(let d=1;d<=5;d++)s+='<line x1="'+X(d*1440).toFixed(1)+'" x2="'+X(d*1440).toFixed(1)+'" y1="0" y2="'+H+'" style="stroke:var(--line2)"/>';
      return s+'<line x1="'+pw+'" x2="'+pw+'" y1="0" y2="'+H+'" style="stroke:var(--line)"/>'};
  const nowLine=H=>xn==null?"":'<line x1="'+xn.toFixed(1)+'" x2="'+xn.toFixed(1)+'" y1="0" y2="'+H+'" style="stroke:var(--acc);stroke-width:1.5"/>';
  const svg=(H,s,lab)=>'<svg class="wt-p" width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'"'+(lab?' role="img" aria-label="'+esc(lab)+'"':' aria-hidden="true"')+'>'+s+'</svg>';
  const ctx={f,sm,W,PR,pw,X,xn,now,bands,nowLine,svg,C};
  /* axis: days, sessions, now */
  const AH=LH.AH;let ax=bands(AH);
  if(X(1440)>wtTw("Sun",sm)+8)ax+='<text class="wt-x wt-axs" x="4" y="'+Math.round(f*1.1)+'">Sun</text>';
  for(let d=1;d<=5;d++){const x=X(d*1440),day=add(C.mon,d-1);ax+='<text class="wt-x wt-axd'+(day===C.today?" td":"")+'" x="'+(x+5).toFixed(1)+'" y="'+Math.round(f*1.1)+'">'+WT_DN[d]+" "+(+day.slice(8))+'</text>'}
  for(let d=0;d<=5;d++)for(const [n,a,b] of [["Asia",1200,1440],["London",1560,1740],["New York",1860,2040]]){const s0=d*1440+a,s1=d*1440+b;if(s0<M0||s1>M1)continue;const w=X(s1)-X(s0);if(w<wtTw(n,sm)+4)continue;
    const cx=(X(s0)+X(s1))/2;if(xn!=null&&Math.abs(cx-xn)<f*2.2+wtTw(n,sm)/2)continue;ax+='<text class="wt-x wt-axs" x="'+cx.toFixed(1)+'" y="'+(AH-5)+'" text-anchor="middle">'+n+'</text>'}
  if(xn!=null){ax+=nowLine(AH);const pwl=f*3.6,ph=f*1.2;ax+='<rect x="'+(xn-pwl/2).toFixed(1)+'" y="'+(AH-ph-2).toFixed(1)+'" width="'+pwl.toFixed(1)+'" height="'+ph.toFixed(1)+'" rx="4" style="fill:var(--accf)"/><text class="wt-x wt-nowl" x="'+xn.toFixed(1)+'" y="'+(AH-ph*.3-2).toFixed(1)+'" text-anchor="middle">'+wtHm(now)+'</text>'}
  ax+='<text class="wt-x wt-axs" x="'+(W-4)+'" y="'+Math.round(f*1.1)+'" text-anchor="end">Price</text>';
  let h='<div class="wt-row wt-ax"><div class="wt-g" title="Week in ET, Sun 17:00 to Fri 17:00. Shaded: Asia 20:00\u201300:00, London 02:00\u201305:00, New York 07:00\u201310:00.'+(xn!=null?" The blue line is now.":"")+'"><span class="wt-lab">ET'+(xn!=null?" \u00b7 now "+wtDayN(now)+" "+wtHm(now):C.past?" \u00b7 past week":C.done?" \u00b7 week closed":" \u00b7 upcoming week")+'</span></div>'+svg(AH,ax)+'</div>';
  h+=wtPrim(C.BY[sel],LH.H,ctx);
  pk.forEach((a,i)=>{h+=wtMini(C.BY[a],LH.hPk,ctx,true,i===0)});
  oth.forEach((a,i)=>{h+=wtMini(C.BY[a],LH.hOth,ctx,false,i===0&&!pk.length)});
  return h}
function wtScale(L,marks,top,bot){const tr=marks.map(t=>t.entry).filter(v=>v!=null&&isFinite(v));let lo=Math.min(L.lo,...tr),hi=Math.max(L.hi,...tr);const pad=(hi-lo||Math.abs(hi)*.001||1)*.07;lo-=pad;hi+=pad;
  return{lo,hi,Y:v=>bot-(Math.min(hi,Math.max(lo,v))-lo)/(hi-lo)*(bot-top)}}
function wtShade(W,X,H,now,k){let s="";for(const w of W){const x0=X(w.s),x1=Math.max(X(w.e),x0+2),st=wtState(w,now);
    s+='<rect x="'+x0.toFixed(1)+'" y="0" width="'+(x1-x0).toFixed(1)+'" height="'+H+'" style="fill:'+(st==="live"?"var(--acc)":"var(--ink)")+';opacity:'+((st==="live"?.18:st==="past"?.035:.07)*(k||1)).toFixed(3)+'"/>'}return s}
/* the week's trades (a small triangle at the entry, with the R it made) and the open position (hollow, "Open"); no stop or target */
function wtMarksSvg(L,marks,pos,c,Y,lab,H){const {X,f,sm,xn}=c;let s="";const yAt=m=>{let best=null;for(const p of L.path||[])if(p[0]<=m)best=p[1];return best};
  for(const t of marks){if(t.m==null||t.m<c.C.M0||t.m>c.C.M1)continue;const ep=t.entry!=null?t.entry:yAt(t.m);if(ep==null)continue;const cx=X(t.m),cy=Y(ep),Lg=t.side==="long",r=lab?f*.34:f*.26;
    s+='<path d="'+(Lg?"M"+cx.toFixed(1)+" "+(cy-r).toFixed(1)+"L"+(cx+r).toFixed(1)+" "+(cy+r*.8).toFixed(1)+"L"+(cx-r).toFixed(1)+" "+(cy+r*.8).toFixed(1)+"Z":"M"+cx.toFixed(1)+" "+(cy+r).toFixed(1)+"L"+(cx+r).toFixed(1)+" "+(cy-r*.8).toFixed(1)+"L"+(cx-r).toFixed(1)+" "+(cy-r*.8).toFixed(1)+"Z")+'" style="fill:'+(Lg?"var(--up)":"var(--dn)")+';stroke:var(--card);stroke-width:1"/>';
    if(lab&&t.r!=null){const lt=wtR(t.r),left=xn!=null&&cx+r+3+wtTw(lt,sm,600)>xn-4,ly=lab===2?Math.min(H-3,Math.max(f*.9,cy+f*.33)):!Lg?cy-r-4:cy+r+f*.95;
      s+='<text class="wt-x wt-trl wt-halo" x="'+(left?cx-r-3:cx+r+3).toFixed(1)+'" y="'+ly.toFixed(1)+'"'+(left?' text-anchor="end"':"")+' style="fill:'+(t.r>=0?"var(--pro)":"var(--dn)")+'">'+lt+'</text>'}
    s+='<rect x="'+(cx-9).toFixed(1)+'" y="'+(cy-9).toFixed(1)+'" width="18" height="18" style="fill:transparent"><title>'+esc(t.asset+" "+t.side+" \u00b7 "+wtDayN(t.m)+" "+t.time+" ET \u00b7 "+wtR(t.r)+"\nEntry "+(t.entry!=null?t.entry:"\u2013")+(t.exit?" \u00b7 exit "+t.exit:"")+" \u00b7 "+wtUsd(t.usd))+'</title></rect>'}
  for(const p of pos){if(p.entry==null||p.m>c.C.M1)continue;const early=p.m<c.C.M0,r=lab?f*.34:f*.26,cx=early?X(c.C.M0)+r+2:X(p.m),cy=Y(p.entry),Lg=p.side==="long";
    /* opened before this week: pinned at the week's start, with a dotted lead-in at the entry price */
    if(early)s+='<line x1="0" x2="'+cx.toFixed(1)+'" y1="'+cy.toFixed(1)+'" y2="'+cy.toFixed(1)+'" style="stroke:'+(Lg?"var(--up)":"var(--dn)")+';stroke-opacity:.6;stroke-dasharray:1 2"/>';
    s+='<path d="'+(Lg?"M"+cx.toFixed(1)+" "+(cy-r).toFixed(1)+"L"+(cx+r).toFixed(1)+" "+(cy+r*.8).toFixed(1)+"L"+(cx-r).toFixed(1)+" "+(cy+r*.8).toFixed(1)+"Z":"M"+cx.toFixed(1)+" "+(cy+r).toFixed(1)+"L"+(cx+r).toFixed(1)+" "+(cy-r*.8).toFixed(1)+"L"+(cx-r).toFixed(1)+" "+(cy-r*.8).toFixed(1)+"Z")+'" style="fill:var(--card);stroke:'+(Lg?"var(--up)":"var(--dn)")+';stroke-width:1.4"/>';
    if(lab){const lt="Open"+(p.R!=null?" "+wtR(p.R):"")+(early?" \u00b7 since "+wtWhen(p.t,true):"");s+='<text class="wt-x wt-trl wt-halo" x="'+(cx+r+3).toFixed(1)+'" y="'+(Lg?cy+r+f*.95:cy-r-4).toFixed(1)+'" style="fill:var(--ink2)">'+esc(lt)+'</text>'}
    s+='<rect x="'+(cx-9).toFixed(1)+'" y="'+(cy-9).toFixed(1)+'" width="18" height="18" style="fill:transparent"><title>'+esc("Open "+p.sym+" "+p.side+" from "+p.entry+(p.R!=null?" \u00b7 "+wtR(p.R):"")+(early?"\nOpened "+wtWhen(p.t)+" ET, before this week":""))+'</title></rect>'}
  return s}
/* the news band of the primary lane: a diamond per release (High filled, Medium hollow, the live one blue, past dimmed), a dotted keyframe guide down through the price, names where they fit */
function wtNews(wins,c,H,NB){const {X,f,sm,pw,now}=c;let s='<line x1="0" x2="'+pw+'" y1="'+NB+'" y2="'+NB+'" style="stroke:var(--line)"/>';
  const dy=Math.round(f*.85),rows=[Math.round(f*2.0),Math.round(f*3.0)],end=[-1e9,-1e9];
  wins.forEach((w,i)=>{const rt=Math.min(...w.ev.map(e=>e.t)),xd=X(rt),st=wtState(w,now),x0=Math.max(0,xd-4);
    s+='<line x1="'+xd.toFixed(1)+'" x2="'+xd.toFixed(1)+'" y1="'+(dy+5)+'" y2="'+H+'" style="stroke:'+(st==="live"?"var(--acc)":"var(--ink)")+';stroke-opacity:'+(st==="live"?.5:st==="past"?.08:.16)+';stroke-dasharray:2 3"/>';
    const nx2=wins[i+2]?X(Math.min(...wins[i+2].ev.map(e=>e.t)))-4:pw,cls="wt-x wt-rl wt-halo "+(st==="live"?"live":st==="past"?"past":w.hi?"hi":"");let done=false;
    for(let r=0;r<2&&!done;r++){if(x0<end[r]+6)continue;const maxW=Math.min(nx2,pw)-x0-8,lab=wtWinLabel(w,maxW,sm),lw=wtTw(lab,sm);
      if(lw<=maxW&&lab.length>5){s+='<text class="'+cls+'" x="'+x0.toFixed(1)+'" y="'+rows[r]+'">'+esc(lab)+'</text>';end[r]=x0+lw;done=true}}
    for(let r=0;r<2&&!done;r++){const xe=Math.min(pw-4,xd+4),maxW=xe-end[r]-8;if(maxW<wtTw("00:00",sm)+2)continue;const lab=wtWinLabel(w,maxW,sm),lw=wtTw(lab,sm);
      if(lw<=maxW){s+='<text class="'+cls+'" x="'+xe.toFixed(1)+'" y="'+rows[r]+'" text-anchor="end">'+esc(lab)+'</text>';end[r]=xe;done=true}}});
  for(const w of wins){const seen={};for(const e of w.ev)seen[e.t]=seen[e.t]||e.imp==="High";const st=wtState(w,now);for(const t in seen)s+=wtDia(+X(+t).toFixed(1),dy,f*.38,seen[t],st)}
  return s}
function wtHover(wins,a,c,y0,hh){let s="";for(const w of wins){const x0=c.X(w.s),x1=Math.max(c.X(w.e),x0+2);s+='<rect x="'+(x0-5).toFixed(1)+'" y="'+y0+'" width="'+(x1-x0+10).toFixed(1)+'" height="'+hh+'" style="fill:transparent"><title>'+esc(wtWinTip(a,w,c.now))+'</title></rect>'}return s}
function wtLastSvg(L,c,Y,up,r,op,lab){const {X,xn,now,f,sm,pw}=c,xl=X(L.lastM),y=Y(L.last).toFixed(1),col=up?"var(--up)":"var(--dn)",gap=xn!=null&&now-L.lastM>30,when=(L.lastM<now-1440?wtDayN(L.lastM)+" ":"")+wtHm(L.lastM);
  let s="";if(gap)s+='<line x1="'+xl.toFixed(1)+'" x2="'+xn.toFixed(1)+'" y1="'+y+'" y2="'+y+'" style="stroke:'+col+';stroke-opacity:.35;stroke-dasharray:1 3"/>';
  if(op)s+='<line x1="'+(gap?xn:xl).toFixed(1)+'" x2="'+pw+'" y1="'+y+'" y2="'+y+'" style="stroke:'+col+';stroke-opacity:'+op+';stroke-dasharray:1 2"/>';
  if(gap&&lab){const t="last "+when+" ET",w=wtTw(t,sm),right=xn-xl>w+14;s+='<text class="wt-x wt-plv wt-halo wt-lst" x="'+(right?xl+7:xl-7).toFixed(1)+'" y="'+(+y-6).toFixed(1)+'"'+(right?"":' text-anchor="end"')+'>'+t+'</text>'}
  return s+'<circle cx="'+xl.toFixed(1)+'" cy="'+y+'" r="'+r+'" style="fill:'+col+'"><title>'+esc("Last 15m close "+wtFx(L.last,L.dec)+" at "+wtDayN(L.lastM)+" "+wtHm(L.lastM)+" ET"+(gap?", "+wtDur(now-L.lastM)+" before now":""))+'</title></circle>'}
const wtDur=m=>m<90?Math.round(m)+" min":m<2880?Math.round(m/60)+" h":Math.round(m/1440)+" days";
function wtPrim(g,H,c){const {f,sm,PR,pw,X,xn,now,bands,nowLine,svg,C}=c,a=g.a,L=wtLane(a,C.mon),wins=wtWins(g).filter(w=>w.e>=C.M0-30&&w.s<=C.M1),NB=Math.round(f*3.4);
  const marks=C.marks.filter(t=>t.asset===a),pos=C.pos.filter(p=>p.sym===a);
  let s=bands(H)+wtShade(wins,X,H,now)+wtNews(wins,c,H,NB),msg=null,gl="";
  if(L&&!L.empty){const dec=L.dec,fv=v=>wtFx(v,dec),top=NB+Math.round(f*.9),bot=H-Math.round(f*.9),{lo,hi,Y}=wtScale(L,marks.concat(pos),top,bot),eq=(L.hi+L.lo)/2,xe=X(L.lastM);
    const step=wtNice((hi-lo)/Math.max(3,Math.round((bot-top)/(f*3.6)))),up=L.last>=L.open,tags=[[L.hi,"var(--line2)","var(--ink)"],[eq,"var(--card)","var(--ink2)"],[L.lo,"var(--line2)","var(--ink)"],[L.last,up?"var(--up)":"var(--dn)",up?"var(--page)":"var(--ink)"]],tagY=tags.map(t=>Y(t[0]));
    for(let v=Math.ceil(lo/step)*step;v<=hi;v+=step){const y=Y(v);if(y<top-1||y>bot+1)continue;s+='<line x1="0" x2="'+pw+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" style="stroke:var(--line)"/>';
      if(tagY.every(ty=>Math.abs(ty-y)>f*1.15))s+='<text class="wt-x wt-pax" x="'+(pw+6)+'" y="'+(y+f*.33).toFixed(1)+'">'+fv(v)+'</text>'}
    for(const [v,t,k,da,op] of [[L.hi,L.hiT,"Week high","4 3",.55],[eq,Math.max(L.hiT,L.loT),"50%","1 3",.45],[L.lo,L.loT,"Week low","4 3",.55]]){const y=+Y(v).toFixed(1);
      s+='<line x1="'+X(t).toFixed(1)+'" x2="'+pw+'" y1="'+y+'" y2="'+y+'" style="stroke:var(--ink);stroke-opacity:'+op+';stroke-dasharray:'+da+'"/><text class="wt-x wt-plv wt-halo" x="'+(pw-6)+'" y="'+(k==="Week low"?y+f*1.05:y-4).toFixed(1)+'" text-anchor="end">'+k+'</text>'}
    s+='<polyline points="'+L.path.filter(p=>p[0]>=C.M0&&p[0]<=C.M1).map(p=>X(p[0]).toFixed(1)+","+Y(p[1]).toFixed(1)).join(" ")+'" style="fill:none;stroke:var(--ink);stroke-width:1.5;stroke-linejoin:round"/>';
    if(L.src!=="15m")s+='<g class="wt-src"><title>'+(L.src==="4H"?"This week is older than the 15m price history, so the lane is drawn from the 4H closes":"The 15m price history starts "+wtDayN(L.from)+" "+wtHm(L.from)+": the lane before it is drawn from the 4H closes")+'</title><text class="wt-x wt-plv wt-halo" x="6" y="'+(NB+f*1.3).toFixed(1)+'">'+(L.src==="4H"?"4H closes":"4H closes to "+wtDayN(L.from)+" "+wtHm(L.from))+'</text></g>';
    s+='<circle cx="'+X(L.hiT).toFixed(1)+'" cy="'+Y(L.hi).toFixed(1)+'" r="2.4" style="fill:var(--ink)"/><circle cx="'+X(L.loT).toFixed(1)+'" cy="'+Y(L.lo).toFixed(1)+'" r="2.4" style="fill:var(--ink)"/>';
    /* the last price sits at the last candle; when that is more than two bars before now, a faint connector runs to the now line and says when it was */
    s+=wtLastSvg(L,c,Y,up,3.4,.7,true);
    s+=wtMarksSvg(L,marks,pos,c,Y,1,H)+nowLine(H);
    const T=tags.map((t,i)=>({y:tagY[i],v:t[0],bg:t[1],fg:t[2]})).sort((p,q)=>p.y-q.y),gap=f*1.3;for(let i=1;i<T.length;i++)if(T[i].y-T[i-1].y<gap)T[i].y=T[i-1].y+gap;const over=T[T.length-1].y-(H-f*.7);if(over>0)T.forEach(t=>t.y-=over);
    for(const t of T)s+='<rect x="'+(pw+1)+'" y="'+(t.y-f*.62).toFixed(1)+'" width="'+(PR-2)+'" height="'+(f*1.24).toFixed(1)+'" rx="3" style="fill:'+t.bg+(t.bg==="var(--card)"?";stroke:var(--line2)":"")+'"/><text class="wt-x wt-ptag" x="'+(pw+5)+'" y="'+(t.y+f*.33).toFixed(1)+'" style="fill:'+t.fg+'">'+fv(t.v)+'</text>';
    const ch=L.last-L.open;
    gl='<div class="wt-pgpx">'+fv(L.last)+'</div><div class="wt-gl3"><span class="'+(ch>=0?"wt-up":"wt-dn")+'">'+wtPc(L.open?ch/L.open*100:0)+'</span> this week</div>'+
      '<div class="wt-pglv" title="Week high, 50% and week low so far; trigger windows this week"><span>High</span><b>'+fv(L.hi)+'</b><span>50%</span><b>'+fv(eq)+'</b><span>Low</span><b>'+fv(L.lo)+'</b><span>Windows</span><b>'+wins.length+'</b></div>'}
  else{s+=nowLine(H);msg=L&&L.empty?wtEmptyTxt(L,a,C):wtNoPx(a);
    gl='<div class="wt-pglv"><span>Windows</span><b>'+wins.length+'</b></div>'}
  s+=wtHover(wins,a,c,0,NB);
  const g1='<div class="wt-gl1">'+wtBadge(a)+'<span class="wt-sym">'+esc(a)+'</span><button type="button" class="wt-bt wt-star'+(g.p.star?" on":"")+'" data-star="'+esc(a)+'" aria-pressed="'+!!g.p.star+'" aria-label="'+(g.p.star?"Unstar ":"Star ")+esc(a)+'" title="'+(g.p.star?"Starred: shows first in Chart":"Not starred")+'">'+wtStar(g.p.star)+'</button></div>'+
    '<div class="wt-gl2">'+wtChip(g)+'<span class="wt-pgres">'+(g.ref?"Reference":g.res[0]+" \u00b7 "+g.score+"/4")+'</span></div>'+gl+'<button type="button" class="wt-bt wt-lnk wt-jump" data-wjump="plan" title="The plan for '+esc(a)+' is under the timeline">Plan below</button>';
  const box=msg==null?"":'<div class="wt-msg">'+(msg?'<span class="wt-msgt">'+esc(msg)+'</span>':"")+(desk&&desk.fs&&!fsOn?'<span>The timeline reads your candles from <b>'+esc(dkDir())+'</b>.</span><button type="button" class="btn sm pri" data-act="grant">Allow folder access</button>':"")+'</div>';
  return '<div class="wt-row wt-lane wt-prim sel" data-wlane="'+esc(a)+'"><div class="wt-g">'+g1+'</div><div class="wt-pw">'+svg(H,s,a+(L&&L.src==="4H"?" 4H closes":L&&L.src==="4H+15m"?" 4H then 15m closes":" 15m price")+" this week, with its news windows")+box+'</div></div>'}
function wtMini(g,H,c,isPick,first){const {f,pw,X,xn,now,bands,nowLine,svg,C}=c,a=g.a,L=wtLane(a,C.mon),wins=wtWins(g).filter(w=>w.e>=C.M0-30&&w.s<=C.M1);
  let s=bands(H)+wtShade(wins,X,H,now,.8);
  if(L&&!L.empty){const marks=isPick?C.marks.filter(t=>t.asset===a):[],pos=isPick?C.pos.filter(p=>p.sym===a):[],top=Math.round(f*.95),bot=H-4,{Y}=wtScale(L,marks.concat(pos),top,bot),xe=Math.max(X(L.lastM),xn!=null?xn:0);
    for(const [v,t] of [[L.hi,L.hiT],[L.lo,L.loT]]){const y=Y(v).toFixed(1);s+='<line x1="'+X(t).toFixed(1)+'" x2="'+xe.toFixed(1)+'" y1="'+y+'" y2="'+y+'" style="stroke:var(--ink);stroke-opacity:.3;stroke-dasharray:3 3"/>'}
    s+='<polyline points="'+L.path.filter(p=>p[0]>=C.M0&&p[0]<=C.M1).map(p=>X(p[0]).toFixed(1)+","+Y(p[1]).toFixed(1)).join(" ")+'" style="fill:none;stroke:var(--ink2);stroke-width:1.1;stroke-linejoin:round;opacity:.9"/>';
    s+=wtLastSvg(L,c,Y,L.last>=L.open,2.4,0,false);
    if(isPick)s+=wtMarksSvg(L,marks,pos,c,Y,H>=f*4?2:0,H);
    s+='<text class="wt-x wt-mpx" x="'+(pw+6)+'" y="'+(H/2+f*.33).toFixed(1)+'">'+wtFx(L.last,L.dec)+'</text>'}
  else s+='<text class="wt-x wt-mpx" x="'+(pw+6)+'" y="'+(H/2+f*.33).toFixed(1)+'">'+(L&&L.empty?(L.first&&L.first>(dt(add(C.mon,-1)).getTime()/1000)+61200?"no history":"no prices"):desk&&desk.fs&&fsOn&&!WT.fail[a]?"loading":"\u2013")+'</text>';
  for(const w of wins){const seen={};for(const e of w.ev)seen[e.t]=seen[e.t]||e.imp==="High";for(const t in seen)s+=wtDia(+X(+t).toFixed(1),Math.round(f*.5)+1,f*.26,seen[t],wtState(w,now))}
  s+=nowLine(H)+wtHover(wins,a,c,0,Math.round(f*1.1));
  const g1='<span class="wt-gl1">'+wtBadge(a)+'<span class="wt-sym">'+esc(a)+'</span>'+(g.p.star?'<span class="wt-star on" title="Starred: shows first in Chart">'+wtStar(true)+'</span>':"")+'</span><span class="wt-gl2">'+wtChip(g)+'<span class="m">'+(g.ref?"Ref":g.res[0])+'</span></span>';
  return '<div class="wt-row wt-lane wt-mini'+(isPick?" pk2":"")+(first?" first":"")+'" data-wlane="'+esc(a)+'"><button type="button" class="wt-bt wt-g" data-wsel="'+esc(a)+'" title="Show '+esc(a)+' in the main lane" aria-label="Show '+esc(a)+' in the main lane">'+g1+'</button>'+svg(H,s)+'</div>'}

/* ---- Markets watchlist (left column): two lines per asset, picks first; the bias chip cycles the bias, the daily pip cycles the daily read, the star toggles the star ---- */
function wtPip(g,i,C){if(g.ref)return"";if(i===3&&g.x.na)return"na";if(i===1&&g.b&&g.p.gDaily==null)return"q";if(i===2&&!g.n)return"q";return g.pts[i]?"y":""}
function wtWatch(C){let prev="";
  const rows=C.order.map((g,i)=>{const a=g.a,pk=C.picks.indexOf(a)>=0,grp=pk?"pick":g.res[2]==="bk"?"bk":g.res[2]==="out"?"out":"ref",gb=i>0&&grp!==prev;prev=grp;const L=wtLane(a,C.mon),on=C.sel===a;
    const px=L&&L.px!=null?wtFx(L.px,L.dec):desk&&desk.fs&&fsOn&&!WT.fail[a]?"\u2026":"\u2013",pc=L?wtPc(L.dayChg):"",pcc=!L||L.dayChg==null||Math.round(L.dayChg*100)===0?"wt-fl":L.dayChg>0?"wt-up":"wt-dn";
    const tip=a+" \u00b7 "+g.res[0]+(g.ref?"":" \u00b7 "+g.score+" of 4")+" \u00b7 "+g.res[1]+"\n"+wtChecks(g,C).map(k=>wtCkI(k[0])+" "+k[1]).join("\n")+(L&&!L.empty?"\nWeek range "+wtFx(L.lo,L.dec)+"\u2013"+wtFx(L.hi,L.dec)+" \u00b7 last "+wtFx(L.last,L.dec):"")+(L&&L.prev!=null?"\n"+wtDayChgTxt(L):"");
    const daily=g.b&&!g.ref?'<button type="button" class="wt-bt wt-pipb '+wtPip(g,1,C)+'" data-wg="gDaily" data-wa="'+esc(a)+'" aria-label="'+esc(a)+' daily agrees with the weekly bias: tap to change" title="Daily agrees: tap to change"></button>':'<i class="'+wtPip(g,1,C)+'"></i>';
    return '<div class="wt-wl '+grp+(gb?" grp":"")+(on?" sel":"")+'">'+
      '<button type="button" class="wt-bt wt-wlb" data-wsel="'+esc(a)+'" aria-pressed="'+on+'" aria-label="'+esc(a+", "+g.res[0]+(g.ref?"":", "+g.score+" of 4")+(L&&L.px!=null?", last "+wtFx(L.px,L.dec):"")+(g.p.star?", starred":""))+'" title="'+esc(tip)+'"></button>'+
      wtBadge(a)+'<span class="wt-s1"><span class="wt-sym">'+esc(a)+'</span><button type="button" class="wt-bt wt-star'+(g.p.star?" on":"")+'" data-star="'+esc(a)+'" aria-pressed="'+!!g.p.star+'" aria-label="'+(g.p.star?"Unstar ":"Star ")+esc(a)+'" title="'+(g.p.star?"Starred: shows first in Chart":"Not starred")+'">'+wtStar(g.p.star)+'</button></span>'+
      '<span class="wt-px">'+px+'</span><span class="wt-pc '+pcc+'">'+pc+'</span>'+
      '<span class="wt-s2"><button type="button" class="wt-bt wt-chipb" data-wbias="'+esc(a)+'" aria-label="'+esc(a)+' weekly bias: '+(g.b||"none")+'. Tap to change" title="Weekly bias: tap to change">'+wtChip(g)+'</button>'+
      (g.ref?'<span class="m">for the pairs</span>':'<span class="wt-pips"><i class="'+wtPip(g,0,C)+'"></i>'+daily+'<i class="'+wtPip(g,2,C)+'"></i><i class="'+wtPip(g,3,C)+'"></i></span><span class="wt-sc">'+g.score+'<small>/4</small></span>')+'</span>'+
      '<span class="wt-res">'+(g.ref?"Reference":g.res[0])+'</span></div>'}).join("");
  const leg='<div class="wt-wlf"><span><span class="wt-pips"><i class="y"></i><i class="y"></i><i class="y"></i><i class="y"></i></span>bias \u00b7 daily \u00b7 own news \u00b7 DXY</span><span><span class="wt-pips"><i class="na"></i></span>n/a counts</span><span><span class="wt-pips"><i class="q"></i></span>not read</span><span>3 of 4 to pick \u00b7 % today</span></div>';
  return wtSec("watch",{title:"Markets",meta:C.G.length+" \u00b7 picks first",metaHide:true,sum:esc(C.picks.length?"Picks "+C.picks.join(" \u00b7 "):"No picks yet"),extra:wtColx("lc"),body:rows+leg})}
function wtLeftRail(C){const bm=g=>g.b?'<svg class="wt-bm" width="8" height="7" viewBox="0 0 8 7" aria-hidden="true"><path d="'+(g.b==="long"?"M4 0 8 7H0z":"M0 0h8L4 7z")+'" style="fill:'+(g.b==="long"?"var(--up)":"var(--dn)")+'"/></svg>':"";
  return '<nav class="wt-rail" aria-label="Markets, collapsed"><button type="button" class="wt-bt wt-rx" data-wcol="lc" aria-expanded="false" aria-label="Expand the markets column" title="Expand">'+wtIco(WT_IN)+'</button><span class="wt-rh">Markets</span>'+
    C.order.map(g=>{const L=wtLane(g.a,C.mon);return '<button type="button" class="wt-bt wt-ra'+(C.picks.indexOf(g.a)>=0?" pick":"")+(C.sel===g.a?" sel":"")+'" data-wsel="'+esc(g.a)+'" aria-pressed="'+(C.sel===g.a)+'" aria-label="'+esc(g.a)+'" title="'+esc(g.a+" \u00b7 "+(g.b||"no bias")+" \u00b7 "+g.res[0]+(g.ref?"":" "+g.score+"/4")+(L&&L.px!=null?" \u00b7 "+wtFx(L.px,L.dec)+(L.dayChg!=null?" "+wtPc(L.dayChg):""):""))+'">'+wtBadge(g.a,20)+'<span>'+esc(wtCode(g.a))+'</span>'+bm(g)+'</button>'}).join("")+
    '<hr><button type="button" class="wt-bt wt-ra" data-act="backup" aria-label="Back up now" title="Back up now'+(S.settings&&S.settings.lastBackup?" \u00b7 last "+esc(S.settings.lastBackup):"")+'"><svg class="wt-i" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 2.5h9l2 2v9h-11z"/><path d="M5 2.5v3.5h5.5V2.5M5 13.5V9.5h6v4"/></svg></button></nav>'}

/* ---- plan for the selected asset, under the timeline ---- */
function wtPlan(C){const g=C.BY[C.sel];if(!g)return"";const a=g.a,p=g.p,b=g.b,Lg=b==="long",mon=C.mon,L=wtLane(a,mon),wins=wtWins(g);
  /* flLevels feeds only the Quick check (asked for once the tab's own load has the asset, so its files are not read twice);
     the week high / low / last and the 50% shown here are the lane's, so they match the timeline */
  const lv=fsOn&&DK.data[a]?flLevels(a,mon):null,LL=L&&!L.empty?L:null;
  const dec=LL?LL.dec:lv?lv.dec:2,f=v=>wtFx(v,dec),hi=LL?LL.hi:lv?lv.hi:null,lo=LL?LL.lo:lv?lv.lo:null,last=LL?LL.last:lv?lv.last:null,eq=hi!=null?(hi+lo)/2:null;
  const go='<button type="button" class="btn sm" data-exsym="'+esc(a)+'" data-wgo="exec">Open in Chart</button><button type="button" class="btn sm" data-wgo="journal">Open in Journal</button>';
  const prof={"":"Not yet",low:"Low formed",high:"High formed"};
  const inS=wtSec("inputs",{sub:true,title:"Steps 1 and 2",meta:"from the Friday close",metaHide:true,sum:esc((b||p.bias||"no bias")+(b&&!g.ref?" \u00b7 daily "+(p.gDaily===true?"yes":p.gDaily===false?"no":"not read"):"")+" \u00b7 profile "+(prof[p.wprof||""]||"Not yet").toLowerCase()),
    body:'<div class="wt-c"><div class="wt-ctl"><span>Weekly bias</span><div class="wt-seg" role="group" aria-label="Weekly bias">'+[["long","Long","L"],["short","Short","S"],["wait","Wait",""]].map(([k,t,c])=>'<button type="button" class="wt-bt'+(p.bias===k?" on "+c:"")+'" data-bias="'+k+'" aria-pressed="'+(p.bias===k)+'">'+t+'</button>').join("")+'</div>'+
    (b&&!g.ref?'<span>Daily agrees</span><div class="wt-seg" role="group" aria-label="Daily agrees">'+[["1","Yes",true],["0","No",false]].map(([k,t,v])=>'<button type="button" class="wt-bt'+(p.gDaily===v?" on":"")+'" data-wday="'+k+'" data-wa="'+esc(a)+'" aria-pressed="'+(p.gDaily===v)+'">'+t+'</button>').join("")+'</div>':"")+
    '<span>Weekly profile</span><div class="wt-seg" role="group" aria-label="Weekly profile">'+[["","Not yet"],["low","Low formed"],["high","High formed"]].map(([k,t])=>'<button type="button" class="wt-bt'+((p.wprof||"")===k?" on":"")+'" data-wprof="'+k+'" aria-pressed="'+((p.wprof||"")===k)+'">'+t+'</button>').join("")+'</div></div>'+
    '<div class="wt-hint">'+(b?(Lg?"Long: buy in discount, below the 50%"+(eq!=null?" "+f(eq):"")+", after the week\u2019s low forms.":"Short: sell in premium, above the 50%"+(eq!=null?" "+f(eq):"")+", after the week\u2019s high forms."):g.ref?"Sets the DXY check for the pairs.":"Set it from the weekly and daily chart at the Friday close.")+'</div></div>'});
  const W=g.n?g.n.win:null,days=[1,2,3,4,5];
  const tgS=wtSec("trig",{sub:true,title:"Trigger windows",meta:wins.length?wins.length+" this week \u00b7 be active 30 minutes before each medium or high release \u00b7 ET":"none this week",metaHide:true,sum:esc(wins.length?wins.length+" windows \u00b7 next "+wtNextOwn(g,C.nowM):g.n?g.n.txt:"loading the calendar"),
    body:'<div class="wt-c">'+(wins.length?'<div class="wt-tgr">'+days.map(d=>{const day=add(mon,d-1),ws=wins.filter(w=>w.d===day||(d===1&&w.d<day));
      return '<div class="'+(day===C.today?"td":"")+'"><h4>'+WT_DN[d]+" "+(+day.slice(8))+'</h4>'+(ws.length?ws.map(w=>{const st=wtState(w,C.nowM);return '<p class="'+(st==="live"?"live":st==="past"?"past":"")+'" title="'+esc(wtWinTip(a,w,C.nowM))+'"><svg width="9" height="9" viewBox="-4.5 -4.5 9 9" aria-hidden="true">'+wtDia(0,0,3.6,w.hi,st==="past"?"next":st)+'</svg>'+(w.d!==day?WT_DN[dt(w.d).getUTCDay()]+" ":"")+w.a+"\u2013"+w.b+'</p>'}).join(""):'<span class="wt-none">None</span>')+'</div>'}).join("")+'</div>'
      :'<div class="wt-hint">'+(W==null?(desk&&desk.fs?"Loading the calendar\u2026":"Open the SFP Journal app on your Mac once to load this week\u2019s calendar."):esc(g.n.txt)+": no "+esc(a)+" trades this week.")+'</div>')+'</div>'});
  let qc="";if(lv&&b){try{qc=quickCheck(a,Lg,lv)}catch(e){qc=""}}
  const jumps='<div class="qb"><button type="button" class="btn sm" data-qa="'+esc(a)+'">Weekly + daily chart</button><button type="button" class="btn sm" data-godesk="'+esc(a)+'" data-tf="h4">4H</button><button type="button" class="btn sm" data-godesk="'+esc(a)+'" data-tf="h1">1H</button><button type="button" class="btn sm" data-godesk="'+esc(a)+'" data-tf="m15">15m</button></div>';
  const lvl=hi!=null?'<div class="wt-lv"><span><i>Week high so far</i> '+f(hi)+'</span><span><i>Week low so far</i> '+f(lo)+'</span><span><i>Last</i> '+f(last)+'</span></div>':"";
  const qcS=wtSec("qc",{sub:true,title:"Quick check",meta:b?"today, against the "+b+" bias":"needs a long or short bias",metaHide:true,sum:esc(qc?"today against the "+b+" bias":b?"waiting for prices":"needs a bias"),
    body:'<div class="wt-c wt-qc">'+lvl+(qc||('<div class="wt-hint">'+(!b?"Runs once a long or short bias is set.":!(desk&&desk.fs)?"Reads your cTrader prices in the installed SFP Journal app.":!fsOn?"Allow folder access to read the prices.":"Reading prices\u2026")+'</div>'+jumps))+'</div>'});
  const pk=packOf(mon,a),built=fsOn&&!(PACK[mon]&&!PACK[mon][a]);
  const packS=wtSec("pack",{sub:true,title:"Chart pack",meta:"drawn by the daily job after each New York close",metaHide:true,sum:esc(built?"4 images \u00b7 click one to enlarge":fsOn?"not built yet":"in the Mac app"),
    body:'<div class="wt-pkg">'+pk.map(([t,rel])=>'<figure>'+(built?shot(rel,null):'<span class="m wt-ph">'+(fsOn?"Not built yet":"In the Mac app")+'</span>')+'<figcaption>'+esc(t)+'</figcaption></figure>').join("")+'</div>'});
  if(fsOn)wtPack(mon);
  const ntS=wtSec("notes",{sub:true,title:"Plan notes",sum:esc(p.plan||"empty"),body:'<div class="wt-c wt-notes"><textarea data-pf="plan" rows="2" placeholder="What you are watching this week">'+esc(p.plan||"")+'</textarea></div>'});
  const chS=wtSec("chart",{sub:true,title:"4H chart",lazy:true,meta:"last week and this week \u00b7 weekend closed up \u00b7 new in this tab",metaHide:true,sum:esc(L&&!L.empty?a+" "+wtFx(L.last,L.dec)+" \u00b7 week "+wtFx(L.lo,L.dec)+"\u2013"+wtFx(L.hi,L.dec):"collapsed"),body:'<div class="wt-chart" id="wtChart">'+(wtOff("plan")||wtOff("chart")?"":wtChartSvg(C))+'</div>'});
  const body='<div class="wt-ck">'+wtChecks(g,C).map(k=>'<span><i class="'+k[0]+'">'+wtCkI(k[0])+'</i>'+esc(k[1])+'</span>').join("")+'</div>'+
    '<div class="wt-plb"><div class="wt-pll">'+inS+tgS+'</div><div class="wt-plr">'+qcS+packS+ntS+'</div></div><div class="wt-plw">'+chS+'</div>';
  return wtSec("plan",{cls:"wt-pl",label:"Plan for "+a,title:wtBadge(a)+'<span class="wt-pln">'+esc(a)+'</span>',meta:wtChip(g)+' <span class="wt-plres">'+esc(g.res[0]+" \u00b7 "+g.res[1]+(g.ref?"":" \u00b7 "+g.score+" of 4"))+'</span> <span class="m">'+esc(g.cls)+'</span>',extra:go,body})}
/* the 4H chart (new in this tab, collapsed until opened): last week runs straight into this week, no zones of any kind */
function wtChartSvg(C){const g=C.BY[C.sel];if(!g)return"";const a=g.a,L=wtLane(a,C.mon);if(!L||L.empty||!L.h4.length)return'<p class="wt-hint">'+esc(L&&L.empty?"No prices for "+a+" in this week.":wtNoPx(a)||"Allow folder access to draw the chart.")+'</p>';
  const el=document.getElementById("wtChart"),f=wtF(),W=Math.max(360,Math.floor((el&&el.clientWidth)||wtCentreW()-2-2*(f>13?16:12))),H=Math.round(f*19.2),dec=L.dec,fv=v=>wtFx(v,dec);WT.chartW=el&&el.clientWidth||0;
  const PR=Math.round(f*5.4),PB=Math.round(f*1.6),PT=6,pw=W-PR,ph=H-PB-PT,M0=C.M0,M1=C.M1,T=m=>m<M0?m+2*1440:m,T0=T(M0-7*1440),X=m=>(T(m)-T0)/(M1-T0)*pw;
  const Cs=L.h4,lwH=L.lwHi!=null?L.lwHi:L.hi,lwL=L.lwLo!=null?L.lwLo:L.lo;let lo=Math.min(lwL,L.lo,...Cs.map(c=>c[3])),hi=Math.max(lwH,L.hi,...Cs.map(c=>c[2]));const pad=(hi-lo||1)*.06;lo-=pad;hi+=pad;
  const Y=v=>PT+(hi-v)/(hi-lo)*ph,eq=(L.hi+L.lo)/2,yl=Y(L.last),step=wtNice((hi-lo)/5),xn=C.inWk?X(C.nowM):null,xl=X(L.lastM),gap=xn!=null&&C.nowM-L.lastM>30,up=L.last>=L.open;
  let s='<rect x="0" y="'+PT+'" width="'+pw+'" height="'+ph+'" style="fill:var(--bar)"/>';
  for(let v=Math.ceil(lo/step)*step;v<=hi;v+=step){const y=Y(v);s+='<line x1="0" x2="'+pw+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" style="stroke:var(--line)"/>'+(Math.abs(yl-y)<f*1.15?"":'<text class="wt-x wt-chax" x="'+(pw+6)+'" y="'+(y+4).toFixed(1)+'">'+fv(v)+'</text>')}
  for(const d of [-6,-5,-4,-3,-2,1,2,3,4,5]){const xx=X(d*1440),day=add(add(C.mon,-1),d);s+='<line x1="'+xx.toFixed(1)+'" x2="'+xx.toFixed(1)+'" y1="'+PT+'" y2="'+(PT+ph)+'" style="stroke:var(--line)"/><text class="wt-x wt-chax'+(day===C.today?" td":"")+'" x="'+(xx+3).toFixed(1)+'" y="'+(H-4)+'">'+WT_DN[((d%7)+7)%7]+" "+(+day.slice(8))+'</text>'}
  const xw=X(M0);s+='<line x1="'+xw.toFixed(1)+'" x2="'+xw.toFixed(1)+'" y1="'+PT+'" y2="'+(PT+ph)+'" style="stroke:var(--line2);stroke-width:1.5"/>';
  for(const [v,k] of [[lwH,"Last week high"],[lwL,"Last week low"]]){const y=Y(v);s+='<line x1="0" x2="'+xw.toFixed(1)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" style="stroke:var(--mut);stroke-opacity:.6;stroke-dasharray:2 4"/><text class="wt-x wt-chl" x="4" y="'+(k==="Last week high"?y-4:y+f).toFixed(1)+'">'+k+" "+fv(v)+'</text>'}
  for(const [v,k,da] of [[L.hi,"Week high","4 3"],[eq,"50%","1 3"],[L.lo,"Week low","4 3"]]){const y=Y(v);s+='<line x1="'+xw.toFixed(1)+'" x2="'+pw+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" style="stroke:var(--ink);stroke-opacity:'+(k==="50%"?.45:.6)+';stroke-dasharray:'+da+'"/><text class="wt-x wt-chl b" x="'+(pw-4)+'" y="'+(k==="Week low"?y+f:y-4).toFixed(1)+'" text-anchor="end">'+k+" "+fv(v)+'</text>'}
  const cwid=Math.max(1.5,pw/((M1-T0)/240)*.62);
  for(const c of Cs){const cx=X(c[0]+120),u=c[4]>=c[1];s+='<line x1="'+cx.toFixed(1)+'" x2="'+cx.toFixed(1)+'" y1="'+Y(c[2]).toFixed(1)+'" y2="'+Y(c[3]).toFixed(1)+'" style="stroke:'+(u?"var(--up)":"var(--dn)")+'"/><rect x="'+(cx-cwid/2).toFixed(1)+'" y="'+Y(Math.max(c[1],c[4])).toFixed(1)+'" width="'+cwid.toFixed(1)+'" height="'+Math.max(1,Math.abs(Y(c[1])-Y(c[4]))).toFixed(1)+'" style="fill:'+(u?"var(--up)":"var(--dn)")+'"/>'}
  for(const t of C.marks.filter(t=>t.asset===a&&t.m!=null&&t.entry!=null)){const cx=X(t.m),cy=Y(t.entry),Lg=t.side==="long",r=4;
    s+='<path d="'+(Lg?"M"+cx.toFixed(1)+" "+(cy+2).toFixed(1)+"l"+r+" "+(r*1.5)+"h"+(-2*r)+"z":"M"+cx.toFixed(1)+" "+(cy-2).toFixed(1)+"l"+r+" "+(-r*1.5)+"h"+(-2*r)+"z")+'" style="fill:'+(Lg?"var(--up)":"var(--dn)")+'"/>'+
      (t.r!=null?'<text class="wt-x wt-chtr" x="'+(cx+r+3).toFixed(1)+'" y="'+(Lg?cy+r*1.5+f*.35:cy-r*1.5+f*.1).toFixed(1)+'" style="fill:'+(t.r>=0?"var(--pro)":"var(--dn)")+'">'+wtR(t.r)+'</text>':"")+
      '<rect x="'+(cx-7).toFixed(1)+'" y="'+(cy-9).toFixed(1)+'" width="14" height="18" style="fill:transparent"><title>'+esc(t.asset+" "+t.side+" \u00b7 "+wtDayN(t.m)+" "+t.time+" ET \u00b7 entry "+t.entry+(t.exit?" \u00b7 exit "+t.exit:"")+" \u00b7 "+wtR(t.r)+" \u00b7 "+wtUsd(t.usd))+'</title></rect>'}
  const my=PT+ph-8;for(const w of wtWins(g)){if(w.e<M0-7*1440||w.s>M1)continue;const seen={};for(const e of w.ev)seen[e.t]=seen[e.t]||e.imp==="High";for(const t in seen)s+=wtDia(+X(+t).toFixed(1),my,3.8,seen[t],wtState(w,C.nowM));
    s+='<rect x="'+(X(w.s)-5).toFixed(1)+'" y="'+(my-8)+'" width="'+(X(w.e)-X(w.s)+10).toFixed(1)+'" height="16" style="fill:transparent"><title>'+esc(wtWinTip(a,w,C.nowM))+'</title></rect>'}
  if(xn!=null)s+='<line x1="'+xn.toFixed(1)+'" x2="'+xn.toFixed(1)+'" y1="'+PT+'" y2="'+(PT+ph)+'" style="stroke:var(--acc);stroke-width:1.2"/>';
  /* the last line starts at the last candle; a gap of more than two 15m bars to now is drawn faint and says when the last price was */
  if(gap){const t="last "+(L.lastM<C.nowM-1440?wtDayN(L.lastM)+" ":"")+wtHm(L.lastM)+" ET",w=wtTw(t,f*.846),right=xn-xl>w+12;
    s+='<line x1="'+xl.toFixed(1)+'" x2="'+xn.toFixed(1)+'" y1="'+yl.toFixed(1)+'" y2="'+yl.toFixed(1)+'" style="stroke:'+(up?"var(--up)":"var(--dn)")+';stroke-opacity:.35;stroke-dasharray:1 3"/><text class="wt-x wt-chl wt-lst" x="'+(right?xl+5:xl-5).toFixed(1)+'" y="'+(yl-5).toFixed(1)+'"'+(right?"":' text-anchor="end"')+'>'+t+'</text>'}
  s+='<line x1="'+(gap?xn:xl).toFixed(1)+'" x2="'+pw+'" y1="'+yl.toFixed(1)+'" y2="'+yl.toFixed(1)+'" style="stroke:'+(up?"var(--up)":"var(--dn)")+';stroke-dasharray:1 2"/><rect x="'+(pw+1)+'" y="'+(yl-f*.62).toFixed(1)+'" width="'+(PR-2)+'" height="'+(f*1.24).toFixed(1)+'" rx="3" style="fill:'+(up?"var(--up)":"var(--dn)")+'"/><text class="wt-x wt-ptag" x="'+(pw+6)+'" y="'+(yl+f*.33).toFixed(1)+'" style="fill:'+(up?"var(--page)":"var(--ink)")+'">'+fv(L.last)+'</text>';
  return '<svg width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+esc(a)+' 4H candles, last week and this week">'+s+'</svg>'}

/* ---- right column: rules, week so far, Friday review (same rules and counts as before) ---- */
function wtRight(C){const R=C.R,tToday=C.tw.filter(t=>t.date===C.today).length,loss={};C.tw.forEach(t=>{const v=val(t);if(v!==null&&v<0)loss[t.asset]=(loss[t.asset]||0)+1});
  const drop=R.picks.some(x=>(loss[x.a]||0)>=2),todayT=C.marks.filter(t=>t.date===C.today);
  const lossRow=R.picks.map(x=>esc(x.a)+' <span class="wt-lossp" aria-label="'+(loss[x.a]||0)+' of 2 losses" title="'+esc(x.a+" "+(loss[x.a]||0)+"/2")+'">'+[0,1].map(i=>'<i class="'+(i<(loss[x.a]||0)?"x":"")+'"></i>').join("")+'</span>').join(" \u00b7 ");
  let h=wtSec("rules",{title:"Rules",meta:"this week",metaHide:true,pre:wtColx("rc"),sum:esc(tToday+"/1 trade today"+(drop?" \u00b7 drop an asset":"")),body:'<div class="wt-stx">'+
    '<div class="wt-rule"><span class="wt-mk '+(tToday>=1?"w":"y")+'">'+tToday+'/1</span><p>One trade a day at most'+(tToday>=1?": done for today":"")+'<small>'+(tToday>=1?esc("Used today"+(todayT.length?" by "+todayT.map(t=>t.asset+" "+t.side+(t.time?" at "+t.time:"")).join(", "):"")):"None taken today")+'</small></p></div>'+
    '<div class="wt-rule"><span class="wt-mk '+(drop?"n":"y")+'">'+(drop?"\u2717":"\u2713")+'</span><p>Two losses on an asset: drop it for the week<small>'+(lossRow||"No picks yet")+'</small></p></div>'+
    '<div class="wt-rule"><span class="wt-mk w">!</span><p>A close beyond the week\u2019s extreme against your bias: stop that asset for the week, no flipping<small>Not checked by the app: read it on the chart</small></p></div>'+
    '<div class="wt-rule"><span class="wt-mk i">i</span><p>Swing trades in the swing account; Topstep is day trading, London and New York only</p></div></div>'});
  const s=stats(C.tw),nR=C.marks.reduce((a,t)=>a+(t.r||0),0),nU=C.marks.reduce((a,t)=>a+(t.usd||0),0),hasR=C.marks.some(t=>t.r!=null),mx=Math.max(1,...C.marks.map(t=>Math.abs(t.r||0)));
  h+=wtSec("week",{title:"Week so far",meta:C.cur&&C.nowM!=null&&!C.done?"to "+wtDayN(C.nowM)+" "+wtHm(C.nowM):C.cur&&C.done?"week closed":"week of "+wtWeekLab(C.mon),metaHide:true,sum:'<span class="'+(nR>=0?"wt-up":"wt-dn")+'">'+esc(wtR(nR)+" "+wtUsd(nU))+'</span> \u00b7 '+C.tw.length+' trades',body:'<div class="wt-stx">'+
    '<div class="wt-net"><b class="'+(nR>=0?"wt-up":"wt-dn")+'" title="Net this week in R">'+esc(hasR||!C.marks.length?wtR(nR):"\u2013")+'</b><span class="'+(nU>=0?"wt-up":"wt-dn")+'" title="Net this week in $">'+esc(wtUsd(nU))+'</span></div>'+
    '<div class="wt-nets">Net this week \u00b7 <b>'+C.tw.length+'</b> trades \u00b7 win rate <b>'+esc(s.wr)+'</b></div>'+
    (C.marks.length?C.marks.map(t=>{const wd=Math.abs(t.r||0)/mx*50;return '<div class="wt-trd"><span class="t">'+esc(t.m!=null?wtDayN(t.m)+" "+t.time:t.date)+'</span>'+wtBadge(t.asset)+'<span class="a">'+esc(t.asset)+'</span><span class="bar"><i style="'+((t.r||0)>=0?"left:50%;width:"+wd+"%;background:var(--up)":"right:50%;width:"+wd+"%;background:var(--dn)")+'"></i></span><span class="r '+((t.r||0)>=0?"wt-up":"wt-dn")+'">'+esc(t.r!=null?wtR(t.r):wtUsd(t.usd))+'</span></div>'}).join(""):'<p class="wt-hint">No trades this week yet.</p>')+'</div>'});
  h+=wtSec("review",{title:"Friday review",meta:"Fri "+(+add(C.mon,4).slice(8))+" "+MON[+add(C.mon,4).slice(5,7)-1]+" after the close",metaHide:true,sum:"End-of-week review",body:'<div class="wt-stx wt-rev"><p>End-of-week review, Friday after the close: did each trade follow the bias, the trigger and the rules? The Journal keeps the charts and the coach note for this week.</p><button type="button" class="btn sm" data-wgo="journal">Open the week in Journal</button></div>'});
  return h}
function wtRightRail(C){const R=C.R,tToday=C.tw.filter(t=>t.date===C.today).length,loss={};C.tw.forEach(t=>{const v=val(t);if(v!==null&&v<0)loss[t.asset]=(loss[t.asset]||0)+1});
  const drop=R.picks.some(x=>(loss[x.a]||0)>=2),nR=C.marks.reduce((a,t)=>a+(t.r||0),0),nU=C.marks.reduce((a,t)=>a+(t.usd||0),0);
  return '<nav class="wt-rail" aria-label="Rules and week, collapsed"><button type="button" class="wt-bt wt-rx" data-wcol="rc" aria-expanded="false" aria-label="Expand the rules column" title="Expand">'+wtIco(WT_OUT)+'</button>'+
    '<button type="button" class="wt-bt wt-ra" data-wtopen="rules" aria-label="Rules: one trade a day, '+tToday+' of 1 used" title="One trade a day: '+tToday+'/1 used today"><span class="wt-mk '+(tToday>=1?"w":"y")+'">'+tToday+'/1</span></button>'+
    '<button type="button" class="wt-bt wt-ra" data-wtopen="rules" aria-label="Rules: two losses on an asset, '+(drop?"broken":"kept")+'" title="'+esc("Two losses on an asset: "+(R.picks.map(x=>x.a+" "+(loss[x.a]||0)+"/2").join(", ")||"no picks"))+'"><span class="wt-mk '+(drop?"n":"y")+'">'+(drop?"\u2717":"\u2713")+'</span></button>'+
    '<hr><button type="button" class="wt-bt wt-ra" data-wtopen="week" aria-label="'+esc("Week so far: "+wtR(nR)+", "+wtUsd(nU))+'" title="'+esc("Week so far: "+wtR(nR)+" \u00b7 "+wtUsd(nU)+" \u00b7 "+C.tw.length+" trades")+'"><span class="wt-v '+(nR>=0?"wt-up":"wt-dn")+'">'+esc(wtR(nR)+" \u00b7 "+wtUsd(nU))+'</span></button>'+
    '<hr><button type="button" class="wt-bt wt-ra" data-wtopen="review" aria-label="Friday review" title="Friday review after the close"><svg class="wt-i" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 1.8h6l3 3v9.4H4z"/><path d="M10 1.8v3h3M6.3 8h4.4M6.3 10.8h4.4"/></svg></button></nav>'}

/* ---- the tab ---- */
function wkHtml(){const mon=S.ws,today=nyToday(),R=wkGrade(mon),G=R.G;if(desk&&desk.fs&&!EC.news&&!EC.loading)ecLoad(false);if(db)dkSubscribe();''')

# 6 JS: wkHtml body = the week timeline
R(r'''  const nBias=G.filter(g=>!g.ref&&g.b).length,nReal=G.filter(g=>!g.ref).length,fri=add(mon,4),past=fri<today;
  const step=(on,n,t)=>'<li class="'+(on?"on":"")+'"><i>'+n+'</i><span>'+t+'</span></li>';
  let h='<div class="wk2"><header class="wkh"><div><span class="m">'+(past?"A past week":"Weekend prep · bias from the Friday close")+' · ET</span><h1>Week of '+(+mon.slice(8))+(mon.slice(5,7)!==fri.slice(5,7)?" "+MONL[+mon.slice(5,7)-1].slice(0,3):"")+'–'+(+fri.slice(8))+' '+MONL[+fri.slice(5,7)-1].slice(0,3)+'</h1></div>'+
    '<div class="pill"><button type="button" data-act="prev" aria-label="Previous week">‹</button><button type="button" data-act="today">This week</button><button type="button" data-act="next" aria-label="Next week">›</button></div>'+
    '<ol class="wks" aria-label="Weekend steps">'+step(nBias>=Math.min(6,nReal),"1","Bias "+nBias+"/"+nReal)+step(G.some(g=>g.p.gDaily!=null),"2","Grade")+step(R.picks.length>0,"3","Pick "+R.picks.length+"/2")+step(R.picks.length>0&&R.picks.every(g=>g.p.star),"4","Star the picks")+'</ol></header>';
  /* grading table */
  const tk=(v,na)=>na?'<span class="m">n/a, counts</span>':v===true?'<span class="ok">✓</span>':v===false?'<span class="no">✗</span>':'<span class="m">?</span>';
  h+='<section class="card wkg" aria-label="Grading"><div class="sec"><h2>Bias and grade</h2><span class="m">Steps 1–2 · a pick passes 3 of the 4 checks: bias set, daily agrees, own news, agrees with DXY (n/a counts)</span></div>'+
    '<div class="scroll"><table class="wkt"><thead><tr><th scope="col" style="width:18%">Asset</th><th scope="col" style="width:14%">Weekly bias</th><th scope="col" style="width:13%">Daily agrees</th><th scope="col" style="width:38%">Own news this week</th><th scope="col" style="width:17%">Agrees with DXY</th></tr></thead><tbody>';
  for(const g of G){const on=g.a===sel,p=g.p,bt=g.b?g.b.toUpperCase():(p.bias==="wait"?"No bias":"Set");
    h+='<tr class="'+(on?"sel":"")+'"><th scope="row"><button type="button" class="link wka" data-wsel="'+esc(g.a)+'">'+esc(g.a)+'</button> <span class="m">'+esc(g.cls)+'</span></th>'+
      '<td><button type="button" class="wkb '+(g.b||"none")+'" data-wbias="'+esc(g.a)+'" aria-label="'+esc(g.a)+' weekly bias: '+(g.b||"none")+'. Tap to change">'+bt+'</button></td>';
    if(g.ref){h+='<td colspan="0" class="m">–</td><td>'+(g.n?(g.n.ok?'<span class="ok">✓</span> ':"")+esc(g.n.txt):'<span class="m">Loading…</span>')+'</td><td class="m">sets the pairs’ check</td></tr>';continue}
    h+='<td>'+(g.b?'<button type="button" class="wkt2" data-wg="gDaily" data-wa="'+esc(g.a)+'" aria-label="Daily agrees with the weekly bias: tap to change">'+tk(p.gDaily)+'</button>':'<span class="m">–</span>')+'</td>'+
      '<td>'+(g.n?(g.n.ok?'<span class="ok">✓</span> ':'<span class="no">✗</span> ')+esc(g.n.txt):'<span class="m">Loading the calendar…</span>')+'</td>'+
      '<td>'+(g.x.na?tk(null,true):g.x.txt==="–"?'<span class="m">–</span>':'<span class="'+(g.x.ok?"ok":"no")+'">'+esc(g.x.txt)+'</span>')+'</td>'+
      '</tr>'}
  h+='</tbody></table></div></section>';
  /* plan of the selected asset + picks and rules */
  const g=G.find(x=>x.a===sel);
  h+='<div class="wkcols">';
  if(g){const p=g.p,lv=flLevels(g.a,mon),dec=lv?lv.dec:2,f=v=>v.toFixed(dec),L=g.b==="long";let qc="";if(lv&&g.b){try{qc=quickCheck(g.a,L,lv)}catch(e){qc=""}}
    h+='<section class="card wkp" aria-label="Plan for '+esc(g.a)+'"><div class="wkph"><h2>'+esc(g.a)+'</h2>'+(g.b?'<span class="tag '+g.b+'">'+g.b+'</span>':'<span class="tag wait">no bias</span>')+'<span class="wkr '+g.res[2]+'">'+g.res[0]+'</span><span class="m" style="margin-left:auto">'+esc(g.cls)+'</span></div>'+
      '<div class="wk3"><div><span class="m">1 · Weekly bias</span><b>'+(g.b?(L?"Long: buy in discount":"Short: sell in premium"):"Set it from the weekly + daily chart")+'</b><span class="m">'+(g.b?(p.gDaily===true?"Daily agrees":p.gDaily===false?"Daily disagrees":"Daily: not graded yet"):"Friday close")+'</span></div>'+
      '<div><span class="m">2 · Weekly profile</span><div class="wkseg" role="group" aria-label="Weekly profile">'+[["","Not yet"],["low","Low formed"],["high","High formed"]].map(([k,t])=>'<button type="button" data-wprof="'+k+'" class="'+((p.wprof||"")===k?"on":"")+'">'+t+'</button>').join("")+'</div><span class="m">'+(g.b?"Enter after the week’s "+(L?"low":"high")+" forms; stop beyond it, target the other end":"–")+'</span></div>'+
      '<div><span class="m">3 · Trigger news</span><b>'+(g.n&&g.n.win.length?g.n.win.length+" window"+(g.n.win.length>1?"s":""):"None this week")+'</b><span class="m">'+(g.n&&g.n.win.length?g.n.win.map(w=>DN3(w.a.d)+" "+w.a.hm).join(" · "):(g.n?esc(g.n.txt):"Loading…"))+'</span></div></div>'+
      (lv?'<div class="wklv"><span class="mono"><i>Week high so far</i> '+f(lv.hi)+'</span><span class="mono"><i>Week low so far</i> '+f(lv.lo)+'</span><span class="mono"><i>Last</i> '+f(lv.last)+'</span></div>':(desk&&desk.fs?'<p class="m" style="margin:0">Reading prices…</p>':""))+
      (qc?'<div class="wkqc">'+qc+'</div>':"")+
      '<div class="wkpk"><span class="lab">Chart pack <span class="m">· drawn by the daily job after each New York close</span></span><div class="wkpg">'+packOf(mon,g.a).map(([t,rel])=>'<div class="wkpc">'+(fsOn&&!(PACK[mon]&&!PACK[mon][g.a])?shot(rel,null):'<span class="m wkph2">'+(fsOn?"Not built yet":"In the Mac app")+'</span>')+'<span>'+esc(t)+'</span></div>').join("")+'</div></div>'+
      '<label class="fld"><span>Plan notes</span><textarea data-pf="plan" rows="3" placeholder="What you are watching this week">'+esc(p.plan||"")+'</textarea></label>'+
      '<div class="wkgo"><button type="button" class="btn sm" data-exsym="'+esc(g.a)+'" data-wgo="exec">Open in Chart</button><button type="button" class="btn sm" data-wgo="journal">Open in Journal</button></div></section>'}
  if(fsOn)packScan(mon);
  /* picks */
  const st=G.filter(x=>x.p.star).map(x=>x.a),need=R.picks.some(x=>!x.p.star)||st.some(a=>!R.picks.some(x=>x.a===a));
  h+='<aside class="wkside"><section class="card wkpi"><h2>This week’s picks</h2>'+(R.picks.length?R.picks.map(x=>'<button type="button" class="wkpb" data-wsel="'+esc(x.a)+'"><b>'+esc(x.a)+'</b><span class="tag '+x.b+'">'+x.b+'</span><span class="m">'+esc(x.cls)+'</span><span style="margin-left:auto"></span>'+(x.p.star?'<span title="Starred: shows first in Chart">★</span>':"")+'</button>').join(""):'<p class="no" style="margin:0">No asset passes 3 of the 4 checks yet'+(nBias?": no trades unless that changes.":": set your biases first.")+'</p>')+
    '<span class="m">'+(R.backups.length?"Backups: "+R.backups.slice(0,3).map(x=>x.a).join(", "):"No backups")+'</span>'+
    (R.picks.length&&need?'<button type="button" class="btn sm pri" data-act="wkstar">Star the picks for Chart</button><span class="m">Stars only the picks'+(st.length?" (now starred: "+esc(st.join(", "))+")":"")+'</span>':R.picks.length?'<span class="ok">✓ Picks are starred in Chart</span>':"")+'</section>';
  /* rules for the week, from this week's journal trades */
  const tw=S.trades.concat(deskTrades()).filter(t=>t.week===mon),tToday=tw.filter(t=>t.date===today).length,loss={};tw.forEach(t=>{const v=val(t);if(v!==null&&v<0)loss[t.asset]=(loss[t.asset]||0)+1});
  const lossTxt=R.picks.map(x=>x.a+" "+(loss[x.a]||0)+"/2").join(" · ")||"–";
  h+='<section class="card wkru"><h2>Rules for the week</h2><ul><li><b class="'+(tToday>=1?"no":"ok")+'">'+tToday+'/1</b><span>One trade a day at most'+(tToday>=1?": done for today":"")+'</span></li>'+
    '<li><b class="'+(R.picks.some(x=>(loss[x.a]||0)>=2)?"no":"ok")+'">L</b><span>Two losses on an asset: drop it for the week · '+esc(lossTxt)+'</span></li>'+
    '<li><b class="m">!</b><span>A close beyond the week’s extreme against your bias: stop that asset for the week, no flipping</span></li>'+
    '<li><b class="m">i</b><span>Swing trades in the swing account; Topstep is day trading, London and New York only</span></li></ul></section></aside></div>';
  /* triggers for the picks */
  const days=[0,1,2,3,4].map(k=>add(mon,k));
  h+='<section class="card wktr" aria-label="Triggers"><div class="sec"><h2>Triggers for your picks</h2><span class="m">Medium and high impact releases only · be active from 30 minutes before · ET</span></div><div class="wkdays">';
  for(const d of days){const ev=[];R.picks.forEach((x,i)=>((x.n&&x.n.win)||[]).filter(w=>w.a.d===d).forEach(w=>ev.push({a:x.a,w,i})));
    h+='<div class="wkday'+(d===today?" td":"")+'"><b>'+DN3(d)+' '+(+d.slice(8))+'</b>'+(ev.length?ev.map(e=>'<div class="wkev'+(e.i?"":" p1")+'"><span class="mono">'+e.w.a.hm+'–'+e.w.b.hm+'</span><span><b>'+esc(e.a)+'</b> '+esc(e.w.ev.map(x=>x.txt.replace(/^[A-Z]{3} /,"")).slice(0,2).join(", "))+(e.w.ev.length>2?" +"+(e.w.ev.length-2):"")+'</span></div>').join(""):'<span class="m">'+(R.picks.length?"No trigger: stay flat":"–")+'</span>')+'</div>'}
  h+='</div></section>';
  /* week so far */
  const s2=stats(tw);
  h+='<section class="wkso">'+[["Net this week",'<span class="'+cls(s2.net)+'">'+fmt(s2.net)+'</span>'],["Trades",s2.n],["Win rate",s2.wr]].map(([k,v])=>'<div class="card"><span class="m">'+k+'</span><b class="mono">'+v+'</b></div>').join("")+'<div class="card wide"><span class="m">End-of-week review · Friday after the close</span><span>Did each trade follow the bias, the trigger and the rules? The Journal keeps the charts and the coach note for this week.</span></div></section>';
  return h+'</div>'}''',
  r'''  const C=WT.C=wtCtx(mon,today,R,sel),U=WT.ui;
  /* prices: the selected asset first, then the picks, the biased assets, the rest (the watchlist shows every last price) */
  wtNeed([sel].concat(C.picks,C.order.filter(g=>g.b).map(g=>g.a),C.order.map(g=>g.a)));
  return '<div class="wk2 wt'+(U.lc?"":" wt-lc-off")+(U.rc?"":" wt-rc-off")+(U.focus?" wt-focus-on":"")+'">'+WT_SPRITE+
    '<aside class="wt-side wt-lc" aria-label="Markets">'+(U.lc?'<div class="wt-full">'+wtWatch(C)+'</div>':wtLeftRail(C))+'</aside>'+
    '<div class="wt-main">'+wtHead(C)+wtToday(C)+wtTlSec(C)+wtPlan(C)+'</div>'+
    '<aside class="wt-side wt-rc" aria-label="Rules, week so far and the Friday review">'+(U.rc?'<div class="wt-full">'+wtRight(C)+'</div>':wtRightRail(C))+'</aside></div>'}
/* after the tab is in the page: redraw the lanes and the chart to the real width of their boxes, and keep them fitted when the window resizes */
function wtDraw(){if(S.view!=="plan")return;const R=wkGrade(S.ws),C=WT.C=wtCtx(S.ws,nyToday(),R,S.wselCur);const el=$("wtTl");if(el)el.innerHTML=wtOff("timeline")?"":wtTlRows(C);const ch=$("wtChart");if(ch)ch.innerHTML=wtOff("plan")||wtOff("chart")?"":wtChartSvg(C)}
function wtMount(){const el=$("wtTl"),ch=$("wtChart");wtScrollBack();
  const hh=(main.querySelector(".wk2.wt .wt-wkh")||{}).offsetHeight||0,th=(main.querySelector('.wk2.wt [data-wsec="today"]')||{}).offsetHeight||0,moved=(hh&&hh!==WT.mh.h)||(th&&th!==WT.mh.t);
  if(hh)WT.mh.h=hh;if(th)WT.mh.t=th;
  if(moved&&el&&!wtOff("timeline"))wtDraw();else if((el&&!wtOff("timeline")&&el.clientWidth&&Math.abs(el.clientWidth-WT.drawnW)>1)||(ch&&!wtOff("plan")&&!wtOff("chart")&&ch.clientWidth&&Math.abs(ch.clientWidth-WT.chartW)>1))wtDraw();
  if(!WT.ro&&typeof ResizeObserver!=="undefined"){WT.ro=new ResizeObserver(en=>{if(S.view!=="plan")return;const w=Math.round(en[0].contentRect.width);if(w&&w!==WT.roW){const first=!WT.roW;WT.roW=w;if(first)return;clearTimeout(WT.rz);WT.rz=setTimeout(wtDraw,40)}});WT.ro.observe(main)}}
window.addEventListener("resize",()=>{if(S.view!=="plan")return;clearTimeout(WT.rz);WT.rz=setTimeout(wtDraw,80)});''')

# 7 click handler: week timeline sections, side columns, Focus, jumps, daily pips
R(r'''  if(d.chsym){if(d.chsym!==CH.sym){CH.sym=d.chsym;CH.key="";try{localStorage.setItem("sfpChSym",CH.sym)}catch(x){}}render();return}
  if(d.wsel){S.wsel=d.wsel;S.sel=d.wsel;render();return}''',
  r'''  if(d.chsym){if(d.chsym!==CH.sym){CH.sym=d.chsym;CH.key="";try{localStorage.setItem("sfpChSym",CH.sym)}catch(x){}}render();return}
  if(d.wtog){wtToggle(d.wtog);render();return}
  if(d.wcol){const U=WT.ui,k=d.wcol==="rc"?"rc":"lc";U[k]=!U[k];if(U[k]&&U.focus){U.focus=false;U.pre=null}wtSave();render();return}
  if(d.wfocus){const U=WT.ui;if(U.focus){const p=U.pre||{lc:true,rc:true};U.lc=p.lc;U.rc=p.rc;U.focus=false;U.pre=null}else{U.pre={lc:U.lc,rc:U.rc};U.lc=false;U.rc=false;U.focus=true}wtSave();render();return}
  if(d.wtopen){const U=WT.ui,id=d.wtopen;if(id==="watch")U.lc=true;else U.rc=true;if(U.focus){U.focus=false;U.pre=null}if(wtOff(id))wtToggle(id);wtSave();render();const el=$("wt-s-"+id);if(el&&el.scrollIntoView)el.scrollIntoView({block:"nearest"});return}
  if(d.wjump){const id=d.wjump;if(wtOff(id))wtToggle(id);render();const el=$("wt-s-"+id);if(el&&el.scrollIntoView)el.scrollIntoView({behavior:"smooth",block:"start"});return}
  if(d.wday!=null&&d.wa){const p=plans()[d.wa]||{},v=d.wday==="1";savePlan(d.wa,{gDaily:p.gDaily===v?null:v});render();return}
  if(d.wsel){S.wsel=d.wsel;S.sel=d.wsel;render();return}''')

# 8 click handler: "This week" button
R(r'''    case"today":S.ws=weekOf(nyToday());S.day="";S.form=null;S.month="";S.view="week";break;
    case"clearday":S.day="";break;''',
  r'''    case"today":S.ws=weekOf(nyToday());S.day="";S.form=null;S.month="";S.view="week";break;
    case"wktoday":S.editEv=false;S.ws=weekOf(nyToday());S.day="";S.form=null;S.month="";break;
    case"clearday":S.day="";break;''')

# 9 dkSubscribe: positions refresh the Week tab
R(r'''  db.collection("positions").onSnapshot(s=>{if(drwBusy())return;DRW.ver++;const m={};s.docs.forEach(x=>{m[x.id]=Object.assign({id:x.id},x.data())});DK.pos=m;if(S.view==="desk")dkUi(true);else if(S.view==="insights")render();else if(S.view==="review"&&!main.contains(document.activeElement))render()},e=>dkToast("Couldn't load positions ("+e.code+")"));''',
  r'''  db.collection("positions").onSnapshot(s=>{if(drwBusy())return;DRW.ver++;const m={};s.docs.forEach(x=>{m[x.id]=Object.assign({id:x.id},x.data())});DK.pos=m;if(S.view==="desk")dkUi(true);else if(S.view==="insights")render();else if(S.view==="review"&&!main.contains(document.activeElement))render();else if(S.view==="plan"&&!main.contains(document.activeElement))wtRefresh()},e=>dkToast("Couldn't load positions ("+e.code+")"));''')

# 10 ecSub: calendar sync refreshes the Week tab (focus guard)
R(r'''  db.collection("calweeks").onSnapshot(s=>{const m={};s.docs.forEach(x=>{m[x.id]=x.data()});const first=!EC.cw;EC.cw=m;if(!(desk&&desk.fs)&&(S.view==="cal"||S.view==="week"))render();else if(first)ecSync()},e=>{EC.sub=false})}''',
  r'''  db.collection("calweeks").onSnapshot(s=>{const m={};s.docs.forEach(x=>{m[x.id]=x.data()});const first=!EC.cw;EC.cw=m;if(!(desk&&desk.fs)&&(S.view==="cal"||S.view==="week"||(S.view==="plan"&&!main.contains(document.activeElement))))render();else if(first)ecSync()},e=>{EC.sub=false})}''')

# 11 shell wins: the timeline's full-window geometry, measured against the M3+M4 shell instead of the old sidebar shell.
# 11a CSS: the sticky side columns and their icon strips were capped at the old full window (100vh); the shell's full height is
#     var(--mdh) (below the top bar and the Mac drag strip), as M3+M4 did for every other 100vh in the app.
R('.wk2 .wt-side{position:sticky;top:0;max-height:calc(100vh - 32px);','.wk2 .wt-side{position:sticky;top:0;max-height:calc(var(--mdh) - 32px);')
R('overflow:auto;min-height:0;max-height:calc(100vh - 32px)}','overflow:auto;min-height:0;max-height:calc(var(--mdh) - 32px)}')
# 11b JS wtCentreW: the centre column's width subtracted the old sidebar (268 px, or 64 px with the removed nav collapse). On the Week tab
#     the M3+M4 shell's left column is 224 px (212 px card + 6 px gutters, T-7) at every width above 860 px, and S.navC no longer applies.
R('return vw-(S.navC?64:268)-pad-lc-rc-2*(big?8:6)}','return vw-224-pad-lc-rc-2*(big?8:6)}')
# 11c JS wtHeights: the lanes fill the window height; the window now starts below the 54 px top bar (and the 28 px Mac drag strip in
#     the installed app), i.e. the height the shell calls --mdh.
R('vh=window.innerHeight||900,','vh=(window.innerHeight||900)-54-(document.documentElement.classList.contains("desk")?28:0),')

open(P,'w',encoding='utf-8',newline='').write(s)
print('M9M2 (week timeline) applied; sha256', hashlib.sha256(s.encode()).hexdigest())
