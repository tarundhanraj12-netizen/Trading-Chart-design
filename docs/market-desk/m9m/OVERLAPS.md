# Merge of GitHub PR #2 + PR #3 into the M2–M9 line: overlaps

Rule (DECISIONS T-18, as refined for T-21): `app/market-desk.html` = the M9 build (`ad02d55b…`) + `design/build/m9m_merge_m2w.py` (PR #2, M2W) + `design/build/m9m2_week_timeline.py` (PR #3, week timeline). Inside the Week (`plan`), Charts (`charts`), Calendar (`cal`) and Studies (`study`) tab content, main wins. Where main's edits meet the top bar, the Chart tab (`exec`) or the left column (the old sidebar), the M2–M9 shell wins.

How the ports were checked: the change set of the merged build against the M9M build equals PR #3's change set against `637f311`, line for line, except rows 3–5 below. The change set of the M9M build against M9 equals M2W's change set against M1, except rows 1–2. Every one of PR #3's 10 hunks hits text that M2–M9 never touched.

## Overlaps and what won

| # | Where | What main did | What the shell did | Result | Why |
|---|---|---|---|---|---|
| 1 | Charts, `chMount()` Lightweight Charts options | M2W: axis text `#BBC4CE`, grid `#121821`, borders `#1A212C`, background `transparent`, font Inter 11.5 | M2: text `--ink-chart` (`#D1D4DC`), grid `--grid`, borders `--line`, background `--plot`, font system 11 | **Shell for colours, main for font.** Inter 11.5 is ported. The hex colours are **not ported** | M2 already moved these colours to tokens. Grid, borders and background are the same values as M2W's (M2W also paints the pane `var(--plot)` in CSS). **The one visible difference:** Charts axis text is `#D1D4DC` (M2, same as the Chart tab), not M2W's `#BBC4CE` |
| 2 | Charts CSS: `.chw .chp`, `.chw .chg.one .chp` heights | `calc(… 100vh …)` | M3+M4 changed every full-window `100vh` to `var(--mdh)`, the height below the 54 px top bar (and the 28 px Mac drag strip) | **Shell:** `var(--mdh)` | The same conversion M3+M4 made for the app's other nine `100vh` heights |
| 3 | Week CSS: `.wk2 .wt-side` and `.wk2 .wt-rail` max-height | `calc(100vh - 32px)` | same as row 2 | **Shell:** `calc(var(--mdh) - 32px)` | Sticky side columns would otherwise be 54 px (82 px in the Mac app) taller than the area they sit in |
| 4 | Week JS: `wtCentreW()` (centre column width, used for the lane width before the tab is measured) | subtracts the old sidebar: 268 px, or 64 px with the nav collapsed (`S.navC`) | M3+M4: no sidebar nav, no nav collapse (`navc` forced off); on the Week tab the left column is 224 px (212 px card + 6 px gutters, T-7) at every width above 860 px | **Shell:** subtracts 224 | Main's number described a sidebar that no longer exists. jsdom at 1440×900: lanes 745 px wide (main 701) |
| 5 | Week JS: `wtHeights()` (how tall the lanes are so the week fits the screen) | `vh = window.innerHeight` | M3+M4: the content starts below the top bar (54 px) and, in the installed app, the drag strip (28 px) | **Shell:** `vh = innerHeight − 54 − (28 in the Mac app)` | Same height the shell calls `--mdh`. jsdom at 1440×900 with folder access (Mac-app mode): main lane 336 px (main 418 = 82 px more). If `--mdtop`/`--mddrag` ever change, this line must change with them |
| 6 | Left column on the Week tab | main's Week sits beside the old 268 px sidebar (nav + calendar) and has its own Markets column | M3+M4 shows the 212 px left card (calendar, month stats, folder, Back up now) on every tab; only the Chart tab replaces it | **Shell kept as is.** Week = left card + timeline (Markets / centre / right column) | Same structure as main (sidebar + timeline); the left card's HTML is byte-identical to M9 on all 9 tabs |
| 7 | `render()` | PR #3 adds `if(S.view==="plan")wtMount();` | M3+M4 changed the lines above it (top bar render, `navc` off) | Both kept; no shared text | — |
| 8 | Click handler | PR #3 adds `data-wtog`, `data-wcol`, `data-wfocus`, `data-wtopen`, `data-wjump`, `data-wday` handlers and `case "wktoday"` | M5–M9 added Chart-tab hooks | Both kept | No name is used by the shell (checked); `data-wa` is M1's existing hook, reused by main |
| 9 | `dkSubscribe()` positions, `ecSub()` calendar sync | refresh the Week tab (with a focus guard) | untouched by M2–M9 | Main's lines as is | Shared price cache `DK.data`: the M9 watchlist fills it on the Chart tab, the timeline on the Week tab; `week_timeline.js` "no price file read twice" passes |
| 10 | Copy "Execution" → "Chart" (M2W, `wkHtml`) | 4 strings in the old Week tab | M3 named the tab "Chart" in the top bar | Ported (consistent with the shell), then replaced by PR #3's `wkHtml` | Other "Execution" strings (a Week toast, Review's button, chart-pack names) are the same on both lines |
| 11 | Old Week CSS | M2W added `.wk2` Week rules; PR #3 deleted them | M2's unscoped carry-forward rules (e.g. `.wkev.p1` → `--accs`) | Main's deletion ported; M2's rules stay (now unused on Week, as on main) | — |
| 12 | Studies frame `#studyEl` | M2W: side and bottom gutters, bordered iframe | M3+M4: `.desk .study{padding-top:0}` | Both kept | No property in common |
| 13 | CSS order | M2W appended its block at the end of the main style (on M1) | M3–M9 blocks are at the end of the main style | M2W + timeline blocks go after the M9 block | Every main rule is scoped to `.wk2/.chw/.chg/.ec/#studyEl`; no shell rule uses those roots. csslint against M9: 372 added, 0 changed, 0 removed, 0 unscoped |
| 14 | Tokens | main's CSS uses `var(--…)` | M2 added and renamed tokens | Nothing to map | Every token main uses exists in M9; the `--w*`, `--wbg`, `--wl*`, `--wr*` names are the timeline's own properties, set on `.wk2.wt` |
| 15 | Keyboard, storage | PR #3: no shortcuts; one new key `mdWeekUi` | M5–M9 shortcuts all check `S.view==="exec"`; M2–M9 keys are `sfp*` | No clash | — |

## Not ported, or ported differently
- M2W's hard-coded hex colours in `chMount()` (row 1). Confirmed: this is the only M2W edit that does not port. M2W's font change there is ported.
- Main's geometry that assumed the old shell (rows 2–5). These are adapted, not dropped.
- Main's own colour literals in the Week timeline's badge sprite (11 flag colours inside SVG strings) are kept: they are main's content inside the Week tab.

## Open
- Row 1: should the Charts tab's axis text be `--ink2` (`#BBC4CE`, M2W's look) or stay `--ink-chart` (`#D1D4DC`, the Chart tab's)? This build keeps M2's. Only Tarun can choose.
- Rows 3–5 change pixel geometry. jsdom computes no layout, so the fit at 1440×900 and 1920×1080 still needs a browser check (not run here).
