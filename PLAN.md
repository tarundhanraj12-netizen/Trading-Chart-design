# PLAN.md: Market Desk working plan

Maintained by the tech lead. The authoritative milestone definitions are in `docs/F0_REVIEW.md` §5 / §5a. This file tracks status, the current step and blockers. It never replaces that plan.

## Repo state (verified 15 Dec 2026, on this Mac)
- `main` HEAD = `7742248` (M1). Matches both handovers. Tarun froze `main` until he approves the next commit.
- Working branch: `setup/agent-team` (this agent setup only, no app changes).
- `app/journal.html` `e371b8db…` ✓, `baselines/` `890332de…` ✓ `304eec7d…` ✓, `app/market-desk.html` `b3bbb910…` (M1) ✓.

## Milestones
| Step | Work (F0_REVIEW §5) | Status |
|---|---|---|
| M0 | Byte copy of journal.html | Done, committed `343775d` |
| M1 | Dark tokens, dark always, embedded Inter | Done, committed and accepted `7742248` |
| M2 | Hard-coded colours → tokens; LWC dark colours; U4 + approved U5; M1 carry-forward list | **Done, committed** `2cf7704` (`bb218bca`) |
| M3+M4 | Top bar replaces sidebar nav; left column = 212 px card + 6 px gutters (T-7) | **Done, committed** `f26af6c` (`3ad3a78f…`). Reviewer APPROVE. Push to `main` pending Tarun's GitHub login |
| M5 | Chart-tab grid at 1440 board sizes | **Done, committed** `9028b74` (`682026ee`) |
| M6 | Independent L/R/B collapse, 8-state matrix | **Done, committed** `db8455c` (`4d38161e`) |
| M7 | Toolbar row as cards | **Done, committed** `d3b036f` (`c860fe24`) |
| M8 | Drawing rail as attached card | **Done, committed** `81c2972` (`c92f8c77`) |
| M9 | 11-asset watchlist | **Done, committed** `8148289` (`ad02d55b`) |
| M10 | Workflow, quick links, calendar fold, footer | **Built, awaiting merge** on `claude/m10-workflow` (M10 `69d4c748…`, then M10b `136c608b…`: Charts axis dimmer grey + timer focus fix). T-21 delivery: PR into `main` by Tarun |
| M10c | Calendar tab as one reading list, no chart (T-20) | **Built, awaiting review** on `claude/m10c-calendar` from `6f162a4` (`136c608b…` → `c6686b38…`, `design/build/m10c_calendar.py`). jsdom checks pass; the MARKETS rows and right-panel cards were checked in a real browser at 1440 |
| M10d | Remove the Chart desk and Charts tabs; Chart tab axis in the dimmer grey; desk-only workflow rows open Review (T-23) | **Built, awaiting review** on `claude/m10d-tabs` from `c15f984` (`c6686b38…` → `e3d1835b…` after review round 1, `design/build/m10d_tabs.py`). jsdom checks pass; the MARKETS rows and right-panel cards were checked in a real browser at 1440 |
| M11 | Right panel shell + tabs + strip | **Built, awaiting review** on `claude/m11-right-panel` from `bb30643` (`e3d1835b…` → `ff0a7bc6…` after review round 1; first build `7de06c6c…`; `design/build/m11_right_panel.py`). jsdom checks pass; the MARKETS rows and right-panel cards were checked in a real browser at 1440 |
| M12 | Market Context + ICT Everything cards | **Built, awaiting review** on `claude/m12-m13` (cherry-picked from `claude/m12-context` `733f116`, rebuilt on week-match `0bc562f`: `7b93f964…` → `65399da1…`; first built on M11 `ff0a7bc6…` → `29765372…`; `design/build/m12_context.py`). Grouped with M13 in one PR (T-25). jsdom checks pass; the MARKETS rows and right-panel cards were checked in a real browser at 1440 |
| M13 | Sessions card + Today's Focus (+ Chart tab MARKETS overlap fix, T-25) | **In pull request 9** on `claude/m12-m13` with M12 (`65399da1…` → `2e8f3642…`; `design/build/m13_sessions_focus.py`). jsdom checks pass; the MARKETS rows and right-panel cards were checked in a real browser at 1440 |
| M14 | Bottom panel + R/$ summary | **Built, in one PR with M15** on `claude/m14-m16` from main `3a755bd` (`2e8f3642…` → `77d9f0f0…`; `design/build/m14_bottom_panel.py`). Tabs Positions · Trades · Journal · Plan · News and this week's R / $, all read from existing data; new key `sfpExBt` only. `tests/jsdom/m14_bottom_panel.js` 16/16; checked in a real browser at 1440 (expanded and collapsed) |
| M15 | Chart styling (legend, last-price pill, labels) | **Built** (`77d9f0f0…` → `46f6e098…`; `design/build/m15_chart_legend.py`): legend at the spec's 12.5 / 500 with tabular figures. CSS only. The last-price pill (LWC's own label, already up / down coloured) and the level / zone labels are left as they are, so placement and the opacity matrix are unchanged |
| M16 | Fidelity QA + Mac checklist for the new candidate | **Partly done**: real-browser QA at 1440 with the bottom panel open and collapsed, no fixes needed. Today's Focus moved into the slot under the right panel beside the bottom panel (Tarun's yes, 2026-12-16; `design/build/m16_focus_slot.py`); it goes back to the Context tab when the bottom panel or the right panel is collapsed. Open: 1920, the other collapse states, and the Mac run (docs/MAC_RUNTIME_CHECKLIST.md) |

## Current work: Chart interactions CI1–CI4 (DECISIONS T-58)
Branch `feat/chart-interactions`, rebuilt on main `81b89a8` (M43; perps on every tab, the grouped Markets card, `mkName`, price history, every market from every tab; main used M36 to M43 and T-50 to T-57 while this was built). So this work is **named, not numbered: CI1 shared pieces, CI2 chart right-click menu, CI3 symbol search, CI4 drawing selection (CI = chart interactions), decision T-58**. Base `app/market-desk.html` = `77e941c59b5223c7b6f22ca2ac1858e4d45889356118179bb8e354d58d58781a` (main 81b89a8); current build (CI1–CI4 plus the T-53 Positions-table fix) = `a5325364929264bd11d52bc215aae496f53aff37028cae0c3e70db745e1e8bd6`. Frozen SHAs verified 23 Dec ✓. Ports 8765 (his real app) and 8766 (his connector) are never used or stopped: tests run in memory or in headless Chrome.
**Delivers:** CI1 shared pieces (`mdMenu` popover/menu, `mdDlg`, `mdFtb`, `mdKeys` shortcut registry, one popover style in tokens, `drwPatch` = undo snapshot + save); CI2 chart right-click menu (planned orders, alerts, object tree, table view, templates); CI3 symbol search (chips from the data: the Markets card's own groups in its order; right column says CFD / Perp, never a company; every market name through `mkName`; a perp that is his market is listed once); CI4 drawing selection (rectangle first: handles, axis highlights, floating toolbar, drawing menu, clone, copy / paste, settings; every change undoable and saved).
**Acceptance:** the items in Tarun's brief (T-58), each with a jsdom test (`tests/jsdom/ci1…ci4`) and a real-Chrome test (`tests/perf/ci1…ci4_browser.js`). Existing drawings and the risk reward tool behave as before apart from the added selection, handles and menus. No broker call. Live feed, server, Studies and Journal byte-identical. No lag: `tests/perf/chart_bench.js` alternating A/B against main `--compare` PASS (pan, zoom, crosshair, drag, selected-drag, idle).
**Regression:** every `tests/jsdom/*.js`, `run_all.sh`, `tests/mac_app`, `tests/marketdata`, `tests/perf/*_browser.js`; every check that passes on main passes on the final build, differences only the documented obsolete-replaced ones (build log, Integration).
**Evidence level reachable:** browser test (test data). It is not an actual-Mac result until Tarun installs from the branch.
**Order:** CI1 → CI2, CI3, CI4 (built in parallel, then named CI1–CI4 and stacked in that order on main 81b89a8) → full suite → review → PR → merge into main once all pass (Tarun, 23 Dec).

## Earlier: M10 (T-11)
**Built 16 Dec, awaiting merge.** Branch `claude/m10-workflow` from the PR #2/#3 merge `2cb2004` (base `9539ccd4…`); result `69d4c74806068dcc8b4a16d010cdf0dcba3d184277caa3c9e5f08dd003e890e8`, built by `design/build/m10_workflow.py`. Delivery per T-21: Tarun opens the PR into `main`. Checks (jsdom, test data): D/links/strip/fold/backup `tests/jsdom/m10_workflow.js` PASS 220/220; R only `exec.side.html` differs; `week_timeline.js` 97/97; 0 page errors on 9 tabs. V ±4 and e2e 0.00 px: not run here (no browser). Details: build log, M10 section; outputs in `docs/market-desk/m10/`. Then stop for Tarun's OK before M11.

**Delivers** (F0 §5 M10, U6): the rest of the Chart-tab left column, as on the board:
- WORKFLOW (5 steps with states read from existing `CHK` ticks and trades; read-only display, no new manual checkboxes);
- QUICK LINKS (4, each going to an existing view or action);
- the calendar fold;
- the footer (Charts folder and Back up now).

The M6 left strip gains FLOW and LINKS (spec §7).

**Acceptance:**
- D: ticks equal the Week tab;
- backup output identical;
- links reach the same views as today;
- V ±4;
- R;
- e2e 0.00 px.

**Base:** `2cb2004` / `9539ccd4` (the PR #2/#3 merge; was `8148289` / `ad02d55b` before T-21).

## Previous milestone: M9: done `8148289` (`ad02d55b`), reviewer APPROVE
All 13 rows filled (T-17). First paint not slower.

### M9 plan (as executed)
**Delivers** (F0 §5 M9): the MARKETS watchlist card at the top of the Chart-tab left column, per the board and spec:
- 11 assets, each with flag/short code, last price, % change and Tarun's weekly bias mark from `plans()`;
- **bias is never inferred from price**;
- a click switches the asset through the same path as the M7 asset list.

The M6 left strip gains the MARKETS short codes and bias marks (spec §7).

**Acceptance:**
- D: every asset's price, change and bias equal the source (`DK`/`LV`, the Week tab plan);
- no extra price loads beyond what the existing paths do;
- click equals the asset list;
- V ±4 against the board left column;
- R;
- e2e 0.00 px.

**Base:** `81c2972` / `c92f8c77`.

## Previous milestone: M8: done `81c2972` (`c92f8c77`), reviewer APPROVE
Rail card matches the board within 0 px. See `docs/reviews/m8.md` for the text-delete note.

### M8 plan (as executed)
**Delivers** (F0 §5 M8): the drawing rail as an attached card, as on the board. Touches `drwRail`, the tools, `drwBar` and `exBarPlace`, at the container/CSS level only.

**Acceptance:**
- every tool draws;
- the drawing bar stays clear of the legend, axis and panels in the 4 M6 states (000, 001, 110, 111) and the rest;
- placement 0.00 px;
- G identical; stored drawings identical;
- R.

**Base:** `d3b036f` / `c860fe24`.

## Previous milestone: M7: done `d3b036f` (`c860fe24`), reviewer APPROVE
55/55 controls identical; V worst 1.3 px (T-16).

### M7 plan (as executed)
**Delivers** (F0 §5 M7): the toolbar row as separate cards, as on the board:
- asset button + list (replaces the `<select>`, calls `exSet`);
- segmented 8 timeframes;
- price scale, Replay, ICT, Zones, Layers, undo, Focus/full screen.

Reuse `exSet`, `exPs*`, `exRp*`, the ICT/Zones menus, `exLayHtml`, undo and `exFocus`. Markup and CSS only.

**Existing toolbar items the board doesn't show** (pick pills, toolbar Offline/Live pill, "…" menu, refresh, Panels chevron):
- no function may be lost; each is kept, moved or merged;
- the toolbar feed pill may go, because the top bar shows the feed (handover: "stays until M7").

**Acceptance:**
- every control exercised;
- V ±4 against the board toolbar;
- R, e2e 0.00 px, mdtabs;
- §5a T1/T5 spot-check in all-open and all-collapsed.

**Base:** `db8455c` / `4d38161e`.

## Previous milestone: M6: done `db8455c` (`4d38161e`), reviewer APPROVE
All 8 states pass T1–T8 and S1–S5. Narrow windows deferred to M16 (T-15).

### M6 plan (as executed)
**Delivers** (F0 §5 M6, §5a; spec §7):
- independent collapse: left → 56 px strip, right → 40 px strip, bottom → 36 px bar;
- each panel's state remembered under its own key; first launch all open (H).

**Interim strip content** (T-14): only controls whose features already exist. Assets, flow and links arrive in M9/M10; Context/Drawings tabs and Today's Focus in M11–M13. No dead icons.

**The Panels toggle** (button + `]`) becomes the right-panel collapse (T-14).

**Acceptance:**
- the full §5a matrix: T1–T8 in all 8 states, plus S1–S5;
- plot sizes per spec §7 (±4);
- placement 0.00 px;
- Focus restores all 3 flags and the plot;
- R.

**Base:** `9028b74` / `682026ee`.

## Previous milestone: M5: done `9028b74` (`682026ee`), reviewer APPROVE
All regions match the board within 0 px; plot 800×554 (+4 at the limit). Bottom panel empty until M14 (T-13).

### M5 plan (as executed)
**Delivers** (F0_REVIEW §5 row M5): the Chart-tab grid at the 1440 board sizes, with the existing chart mounted in the chart card. Reuse `exMount` and the resize handling; change only the `execHtml` containers.

**Base:** `2cf7704` / `bb218bca`.

**Targets at 1440×900** (handover table and boards `board-Desk-1440*.png`; F0 §5a overrides the spec's "about 810×520"):
- top bar 54;
- left 212, main 914, right 290, gutters 6;
- toolbar row 48; rail 44;
- bottom panel 190 expanded;
- plot 796×554 with everything open.

**Acceptance:**
- V: regions within ±4 px of the board;
- Focus restores the exact layout and chart ranges;
- placement 0.00 px;
- R (all regression scripts identical to base except the intended layout);
- 9 tabs: no page errors; the other tabs unchanged.

Collapse behaviour is M6, not M5.

**Level:** browser test (test data).

## Previous milestone: M2: done `2cf7704` (`bb218bca`), reviewer APPROVE
Colour tokens, LWC dark, U4, U5 (C–F, J), carry-forward, T-12 legibility additions. Every check passed. Studies is not covered (iframe).

### M2 plan (as executed)
**Delivers** (F0_REVIEW §5 row M2, decisions C–G and J, carry-forward list):
- hard-coded colour literals → tokens, tab by tab;
- Lightweight Charts background/grid/text for Chart, Chart desk and Charts;
- U4: stored drawing colours below 3:1 painted in light ink `#D1D4DC` on dark, at paint time only;
- U5:
  - C: ICT opening verticals α .40 → .81;
  - D, E: box outline and watermark stay decorative;
  - F: fills matched to today's white-chart strength; Zones blue labels `#5B8CFF`; stop fill .27;
  - J: fill strength on dark = today's.
- Carry-forward: `.wkev.p1` → `var(--accs)`; `--faint` → `--mut` only in the verified spots (`.tile.done` "—", next-month days in the highlighted week, out-of-month days on result days).

**Base:** `f26af6c` / `3ad3a78f`.

**Acceptance:**
- the U5 audit (`design/audit/contrast.py`) runs as a test with **0 FAIL** (D and E are recorded as decorative);
- C: text contrast ≥ 4.5:1, lines/icons ≥ 3:1;
- G: ICT/Zones/drawing SVG geometry identical to M3+M4, colour attributes ignored;
- S: stored drawings byte-identical after render;
- placement 0.00 px;
- 9 tabs: no light surfaces left, no page errors;
- R: drawing tools, opacity 3A/3B, price scale, Replay, live, failure/empty states, timeframes;
- frozen SHAs unchanged.

**Level:** browser test (test data).

## Previous milestone: M3+M4 (Tarun chose this, 15 Dec; T-3)
**Delivers:**
- the 54 px top bar (brand, 9 tabs, feed pill, NY time) replaces the sidebar nav;
- the sidebar becomes the 212 px left column (calendar, month stats, legend, folder, Back up now);
- the existing uncommitted script `design/build/m3m4_shell.py`, from the handover zip.

**Base:** M1 `b3bbb910…`. **Expected candidate:** `056793b9…` (latest, never re-tested). `a0fbff81…` was the version tested earlier.

**Acceptance** (F0_REVIEW §5, rows M3 and M4, plus HANDOVER_BRIEF §6):
- All 9 tabs reachable through the top bar, with functions identical: `mdtabs.py` 49/49.
- V: top bar 54 px and left column 212 px at 1440×900 (±4 px).
- Calendar values and day clicks identical; the fold is remembered after a reload; month navigation works.
- Back up now writes the same file. **Test home only.**
- Placement oracle `e2e.py`: 0.00 px (US500 + EURUSD × 15m/1H/D × all states).
- `tf.py` output identical to M1. `err.py` and `empty.py` same as M1.
- Widths 1920/1440/1280/1180/960: no overflow, no page scroll.
- No page errors.
- Legacy `tabs.py` recorded as obsolete (removed nav-collapse button) and replaced by `mdtabs.py`.
- Before/after 9-tab screenshots at 1440×900.
- Frozen SHAs unchanged.

**Evidence level reachable:** browser test (test data). Not actual Mac.

**Known and accepted:**
- "SFP Journal" stays in `<title>`, toasts and install messages.
- The Chart-tab left column holds only the calendar fold and footer until M9/M10.
- The toolbar Offline/Live pill stays until M7.

## Blockers: need Tarun
1. ~~Test harness on this Mac~~: the coder adapted the harness outside the repo, and Tarun approved the Playwright venv (T-4). Test-home settings: T-6.
   - **Prep review (reviewer, 15 Dec): CHANGES NEEDED.**
     - `srv.sh` saved the subshell PID, so `stop.sh` could leave a test server on 8765.
     - An absolute test folder would leak the username into screenshots.
     - The day-click, Back up now and calendar-values checks were missing.
   - **Fixes:** sent back to the coder with the test-phase brief. The harness fixes are proven: start/stop/foreign-listener cases all pass.
   - **Test run on `056793b9` (15 Dec):**
     - **Passed:** all automated checks (mdtabs 49/49; e2e 0.00 px; tf/err/empty byte-identical to the Mac M1 reference; widths; D1; D2).
     - **FAILED visual check:** "December 2026" overlaps the `›` button in the 212 px calendar header.
     - **Lead decision:** match the Week board (compact glyph buttons, full title). The coder found this needs a geometry change, so Tarun chose T-7 (a 212 px card with 6 px gutters).
   - **Candidate `3ad3a78f` (15 Dec):**
     - **All checks pass:** mdtabs 51/51 (intended test change), e2e 0.00 px, tf/err/empty identical to M1, widths, D1, D2, calhdr (12 months × 4 widths + 192-month sweep), V card x=6 w=212.
     - **Staged, not committed:** 69 files.
     - **Lead verified:** independent rebuild gives the same SHA; staged diff has no personal paths or data; port free.
     - **Reviewer: APPROVE** (15 Dec).
       - Needs Tarun: the 1920 geometry (spec §4 says 286 + 8; the build keeps 212 + 6).
       - Note: on test data the 28 px Mac drag band shows above the top bar (by design until it's tested on the Mac).
     - **Preview open** in the browser pane (test data, test server via `srv.sh`). Stop it with `stop.sh` before M2's tests.
     - **Committed** `f26af6c` on `setup/agent-team` (Tarun approved commit + push, 15 Dec).
     - **Push to `main` failed:** this Mac has no GitHub credentials. Tarun runs the push himself.
     - 1920 geometry deferred to M16 (lead's recommendation, not yet confirmed by Tarun).
2. **Evidence label for tests run on this Mac** with test data (D-P3).

## Next actions (once unblocked)
1. **Coder:** extract `~/Downloads/market-desk-handover.zip` into a scratch folder outside the repo. Build the test home there and adapt the paths in `mkfh.sh`, `srv.sh` and the `t/` scripts. Confirm that port 8765 is free.
2. **Coder:** restore `design/build/m3m4_shell.py` and apply it to M1. Confirm the result is `056793b9…`.
3. **Coder:** re-run the full set on it:
   - `mdtabs.py`, `e2e.py` (0.00 px), `tf.py`, `err.py`, `empty.py` and `widths.py`;
   - 9-tab screenshots;
   - record the legacy `tabs.py` as obsolete, replaced by `mdtabs.py`.
4. **Coder:** update the build log with an M3+M4 section and stage one commit. No push.
5. **Reviewer:** review. **Lead:** report to Tarun and **stop**.
6. Then M2, including the carry-forward list: `.wkev.p1` cards, `--faint` on tinted surfaces, the Studies note, and Inter on the Mac.

## Optional housekeeping (needs Tarun's OK)
- Move the current regression scripts (code only, no data) from the zip into `tests/` in their own commit, so ChatGPT can review them too.

## M13 Sessions card and Today's Focus (right panel, Context tab; F0 §5 M13) + Chart tab MARKETS rows (T-25)
**Built 16 Dec, awaiting review.** Branch `claude/m12-m13` (one PR with M12, T-25); base `65399da1649be81d72d22459dd91f5af349ce25030e3c97f7da35fac3da09474` → result `2e8f3642ba274955491c3022c8ebe4cf54a67a5b1d932705467a168125d98e01`, built by `design/build/m13_sessions_focus.py`. Details and checks: build log § M13; outputs `docs/market-desk/m13/`.
**Delivers:**
- Sessions card (replaces the raw Session rules block): London 02:00–05:00 / New York 07:00–10:00 ET, the one the panel's own suggestion (`exSugg`) picks highlighted; the same rule rows (✓ / ! / ✗ / –, label, detail under the label);
- Today's Focus: today's column of the existing Be active grid (`slActiveHtml`), chart's asset first, then the other starred assets; read only;
- Be active this week: the same grid in its own card, closed at first; all three collapsible, state in `sfpExCards`; Replay: both stay today's, with a line saying so;
- Chart tab MARKETS rows: CSS-only grid fix (no overlap at the 212 px column; ellipsis on the name; font sizes unchanged).
**Acceptance (F0 §5 M13):** D: rule results identical to today's panel (24 asset × date cases, rows diffed); R: regression set (all pass, build log).
**Open for a browser/Mac check:** 1440 × 900 screenshots of the Chart tab (MARKETS rows, the three cards), V ±4, contrast, e2e 0.00 px.
**Left out (T-25):** Asia in the session bar; the windows done / total count and one-trade-a-day status; the strip's Today's Focus icon; the replay day's own rules.

## M12 Market Context and ICT Everything cards (right panel, Context tab; F0 §5 M12)
**Built 16 Dec, awaiting review; rebuilt 16 Dec on week-match (T-25).** Now on branch `claude/m12-m13` (commit cherry-picked from `claude/m12-context` `733f116`). Base = the week-match build `7b93f96442cb91cd84e82579cd6df957fdc52a0328ed284f35bdde5eef58e7bc` (PR 8, `0bc562f`) → result `65399da1649be81d72d22459dd91f5af349ce25030e3c97f7da35fac3da09474`, built by `design/build/m12_context.py` (base SHA updated; the CSS block now goes after the M11W block; every other replacement unchanged). On M11 (`ff0a7bc6…`) it built `29765372…` after the review fixes (first build `0a215a6d…`). Details and checks: build log § M12; outputs `docs/market-desk/m12/`.
**Delivers** (both cards at the top of the Context tab; Session rules and Be active this week stay below, unchanged, until M13):
- Market Context (read only, facts the app already computes for the chart's asset): symbol, "cTrader CFD", the weekly bias tag = Tarun's plan bias (`plans()`, never from price), price and % change (the MARKETS row, `mdWlRow`), Weekly high / low (the Week tab's week so far, `wtLane`), Daily high / low (the D1 candle of the price's trading day), PDH / PDL (the D1 candle before it), Weekly profile (the workflow's line, `mdFlow`); loading and no-files lines as the chart's;
- ICT Everything: the ICT switch (`data-exlay="ict"`, as the menu), one tick per ICT item (15, `data-ictk`) and SD count (`data-ictn`), through the existing change handler (same `ICTO`, same `sfpIct`); `exIctSync()` keeps every open copy (toolbar ICT menu, Layers tab, card) alike; "Range profile today" = the chart's range table "Suggested SD";
- strip: the weekly bias as vertical text at its foot (long / short only).
**Left out (no existing computation or not this card's):** the absolute point change next to the % (the app has none); Defaults and the ICT strength slider (stay in the ICT menu / Layers tab). The spec's "items that are on" is built as all 15 items with their ticks (an off item must be reachable to turn it on).
**Open for a browser/Mac check:** V ±4 against board-Desk-1440 (cards, strip), e2e 0.00 px, screenshots, contrast.
**Resolved in the review fixes (build log § M12):** the cards' open / closed state is remembered across restarts in `sfpExCards`; the card's daily high / low and PDH / PDL are the Zones overlay's own days (`wlDays`), so they match the PDH / PDL the chart draws.

## M11 Right panel shell + tabs (Context, Drawings, Layers) + collapsed strip; Panels toggle retired (F0 §5 M11)
**Built 16 Dec, awaiting review.** Branch `claude/m11-right-panel` from `bb30643`; base `e3d1835b19d8b02c6abba59631f859825b24538bfdc1685a503b59d1e76ee045` → result `ff0a7bc6d8b126134bd799b072b2a28b9a588a79f0c3b535d5765c4713397688` (review round 1: panel class `exrp` → `exrpn`, Layers moved, jump-to, signature refresh; first build `7de06c6c…`), built by `design/build/m11_right_panel.py`. Details and checks: build log § M11; outputs `docs/market-desk/m11/`.
**Delivers:**
- tab bar Context · Drawings · Layers + collapse chevron (board-Desk-1440); tab remembered in `sfpExRTab`;
- Context = the panel's existing content (Session rules, Be active this week, Zones list), byte-identical, until M12/M13 replace it (T-14);
- Drawings = the asset's stored drawings (read only; swatch via U4, name, label); a row jumps to the drawing (timeframe via `exSetTf` only when the chart's timeframe has no candles at it, time scale scrolled only when it is out of view; view only) and selects it (`drwSel`); delete (`drwDelete`, ⌘Z);
- Layers = `exLayHtml()` in the panel; the toolbar Layers icon opens the right panel at Layers (F0 §5 "Layers moved"; the pop-up copy is gone); toolbar ICT / Zones menus unchanged;
- strip: expand, Context, Drawings (count), Layers, each opening that tab; Panels label / floating button retired (`]`, `sfpExSide` unchanged).
**Acceptance:** Layers identical (controls, effects, stored values); Drawings list = stored drawings; R; collapse remembered; 8 states 0 errors; other tabs and the left column byte-identical; frozen SHAs.
**Open for a browser/Mac check:** V ±4 (tab bar, strip), e2e 0.00 px, screenshots, §5a T1–T8 pixel parts, R regression.
**Deferred, pending Tarun:** per-drawing show/hide in the Drawings tab (spec §5). It would need a new stored flag on a drawing (a schema change), so it is not built; the existing all-drawings switch (Layers / rail eye) stays the only hide.
**Note for Tarun:** drawings store times and prices, no timeframe (they show on every timeframe). "Jump to the drawing's timeframe" is built as: keep the chart's timeframe when its candles reach the drawing, else the nearest timeframe whose candles do.

## M10d Remove the Chart desk and Charts tabs (T-23)
Order: M10c → **M10d** → M11. Tarun's requests of 16 Dec in Claude Duet (quoted in DECISIONS T-23).
**Built 16 Dec, awaiting review.** Branch `claude/m10d-tabs` from `c15f984`; base `c6686b38d3dabe501bc969dafcc9b81e72529aff00a881a5d12f4167b08ab848` → result `e3d1835b19d8b02c6abba59631f859825b24538bfdc1685a503b59d1e76ee045` (review round 1: closed positions counted after the Chart tab loads candles, `data-goex` switches like the Chart tab's own buttons, M10c Calendar follow-ups; first build `ea17609a…`), built by `design/build/m10d_tabs.py`. Details and checks: build log § M10d; outputs `docs/market-desk/m10d/`.
**Delivers:**
- top bar with 7 tabs (Week, Calendar, Studies, Chart, Journal, Review, Insights); no way left into `desk` or `charts` (top bar, Week / Journal 4H·1H·15m buttons → Chart tab, Review's "Chart desk" button removed, Chart-tab double-click jump removed);
- saved `sfpView` `desk` / `charts` → Chart tab (`exec`), no error, keys left as stored;
- Charts tab code and CSS removed (`chRes` kept for the Chart tab); Chart desk UI code kept, unreachable; all position / feed / backup data behaviour unchanged;
- Chart tab axis text `--ink2` (#BBC4CE) instead of `--ink-chart`;
- M10 workflow: Execution / Review rows open Review (this week) when the week's trades are desk-only.
**Acceptance:** the four requests exactly; Week / Journal / Review / Insights totals with a closed desk trade identical to M10c; 7 views 0 errors; `run_all.sh` vs M10c only intended differences; `m10_workflow.js`, `week_timeline.js`, `calendar_list.js` pass; frozen SHAs unchanged.
**Open for a browser/Mac check:** V ±4, e2e 0.00 px, screenshots of the top bar and the Chart tab axis (the rendered grey), R regression; the legacy Playwright scripts that open the Chart desk or the Charts tab (`tests/harness/s3b.py`, `s3c.py`, `smoke1.py` and `tests/test_draw.py`, all run by `reg.sh`, the R regression; `eur_s3c.py`, `tabs.py`, `snap3*.py`, `eur_snap3.py`, `eur_test_draw.py`, `old11.py`, `tests/prof.py desk`) are obsolete for those steps.
**For the lead:** CLAUDE.md still says 9 tabs (code map `render()` line, rule 7, milestone loop step 3, lean mode "Tests").

## M10c Calendar tab (T-20)
Order: PR #2/#3 merge → M10 → **M10c** → M11.
**Built 16 Dec, awaiting review.** Branch `claude/m10c-calendar` from `claude/m10-workflow` `6f162a4`; base `136c608b…` → result `c6686b38d3dabe501bc969dafcc9b81e72529aff00a881a5d12f4167b08ab848`, built by `design/build/m10c_calendar.py` (port of the approved round 3 reference build `1431b8e`, with the 14 review/test fixes and the M10 shell's 54 px top bar and 212 px left column read at run time). Details, checks and what was not run: build log § M10c; outputs `docs/market-desk/m10c/`.
Open for a browser/Mac check: V ±4, e2e 0.00 px, shots at 1440 and 1920, real overflow, R regression.
Choices made in the build (Tarun may change): Focus ends when the tab is left or the page reloads (T-20 read strictly); at 1440 with the Claude panel shown even one open side column leaves the list under 560 px, so a column opened by hand lays over the list instead of squeezing it.

The brief as queued:
**Delivers:** the Calendar tab (view `cal`) redesigned per the Claude Duet brief (approved by Tarun, 16 Dec): no chart; a header in the Week-tab style; the asset/error/sync notes; a pinned 7-day jump strip; one week table with pinned heads (Time · impact · Cur. · Event · Actual · Forecast · Previous; right-aligned tabular numbers; bond auctions read "4.69% · 2.4×"); collapsible day sections with today in blue, empty days as one line, and "Sun · evening"; a time rail grouped by time; earnings and holidays inside their day; one "now" line in today only; past days folded to a one-line summary; a left Markets column (All + 12 badges, same filter as the asset buttons) and a right Be active column (unchanged logic); both columns fold to strips; Focus; layout saved per tab; the table keeps at least ~560 px.
**Acceptance:**
- Rows and Be active windows identical to M10 for every asset × filter, except the three approved changes in T-20.
- No chart, price lanes or Month view. 24-hour times; no text under 11 px; tokens only; Inter 13 px base.
- Day jump works at every width, including page scroll at ≤860 px. No overflow at list widths of 574, 828 and 1000 px. Shots at 1440 and 1920.
- Focus/Claude-panel rule per T-20. R regression, e2e 0.00 px, frozen SHAs.
