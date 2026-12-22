# DECISIONS.md: decision log

Every decision Tarun makes, and every trade-off the tech lead accepts or escalates, goes here. The newest entries go at the top of each section. Format: **ID · date · decision · source · rationale / consequences**.

Earlier design decisions are recorded in full in `docs/F0_DECISION_SHEET.md` and `docs/market-desk/MARKET_DESK_BUILD_LOG.md`. They are summarised here so this file is a complete index.

## Pending: waiting for Tarun
| ID | Question | Options | Lead's recommendation |
|---|---|---|---|
| D-P3 | Evidence label for headless-browser tests run on this Mac with test data | Treat as "browser test (test data)", the same tier as "cloud application" / new label | Same tier as cloud application, and never "actual Mac" |
| D-P5 | Move the current regression scripts (code only) into `tests/` | Yes, own commit / no | Yes, so ChatGPT can review them |

## Team and process
| ID | Date | Decision | Source | Notes |
|---|---|---|---|---|
| T-17 | 15 Dec 2026 | M9 watchlist rows must show price and % change for every asset with data files, not only already-cached ones. The first build showed "—" on 10 of 13 rows. The fix is a background, staggered load of each watchlist asset through the existing loaders, after the chart is ready, with a measured cost. The order follows Tarun's settings, not the board's sample order | Lead, under T-11 (vision over the cheaper path, T-9) | A mostly-empty watchlist drifts from the vision image. Extra file reads are accepted if the chart's own load and render are not slowed and nothing else changes |
| T-16 | 15 Dec 2026 | M7:<br>- the pick pills (USOIL SHORT, US100 SHORT) merge into the asset list, with picks starred first and a bias tag. Switching to a pick takes 2 clicks until M9, when the left MARKETS list gives one click;<br>- toolbar Offline/Live pill and Panels button removed (the top-bar pill and the M6 right chevron cover them);<br>- ICT and Zones cards show their rows of the existing Layers panel;<br>- an Undo card calls the existing `dkUndo`;<br>- board button sizes (40 px) instead of the spec's 32;<br>- the s2b "3 future buttons" probe now wraps (48 → 102). Accepted: Compare/Memory slots are out of scope (CLAUDE.md rule 7) | Lead, under T-11 | Matches the board with no lost function. Any future toolbar slot must fit the full 1440 row or go in the "…" menu |
| T-15 | 15 Dec 2026 | Spec §7 narrow-window rules (right column as an overlay below 1280; left strip below 1100) deferred to **M16**. M6 strips: left = expand, Calendar, Back up now; right = expand; bottom = chevron | Lead, under T-11 | They need per-width default state and a `matchMedia` re-render, which is more than M6's collapse scope. Below 1440 behaves as in M5 until then |
| T-14 | 15 Dec 2026 | M6 interim choices:<br>- the collapse strips contain only controls whose features exist today (expand, plus existing items such as the calendar and Back up now on the left, and Layers on the right if it fits the spec's slot); later milestones add the other spec icons;<br>- the existing Panels toggle (button, `]`, `sfpExSide`) becomes the right-panel collapse to the 40 px strip, instead of hiding the column completely | Lead, under T-11; Tarun informed | Avoids dead icons and two competing controls for one panel. Spec §7 strip contents are completed as M9–M13 land |
| T-13 | 15 Dec 2026 | M5 interim choices:<br>- the bottom panel is an **empty bordered card** (no text or controls) until M14 fills it; the space under the right column stays empty until M13;<br>- the Panels toggle is kept, defaulting to open, until M11 retires it;<br>- 1920 uses the 1440 values until M16 | Lead, under T-11; Tarun informed | The card is the vision's region: the 796×554 plot depends on it, and M6 needs it to collapse. No invented content. Plot measured 800×554, a pass at the ±4 limit (LWC auto price-scale width) |
| T-12 | 15 Dec 2026 | M2 legibility additions beyond the brief, needed for acceptance C:<br>(1) drawing label text lifted toward `--ink-chart` until 4.5:1 (paint time only);<br>(2) tag text white or `#05090E`, whichever passes;<br>(3) dimmed past rows and inactive chips use `--mut` text at full opacity instead of low opacity, so they stay visibly dimmer;<br>(4) Chart desk P/D overlay uses the candle red/green and `--mut` | Lead, under T-11; Tarun informed in chat | (1) and (4) extend U4/C. (3) was revised from the coder's opacity .85, which flattened the past/upcoming difference that Tarun scans |
| T-11 | 15 Dec 2026 | **Standing go-ahead for all remaining milestones (M2, M5–M16):** build → test → focused review → commit each milestone, then continue without waiting. The lead posts an update in chat after each milestone, with the test-data preview | Tarun: "go ahead for all the steps, keep updating me here in this chat" | Replaces the per-milestone stop. **Still escalated to Tarun:** real conflicts with the vision/spec, anything touching real data or the Mac, publishing or installing, and failures that can't be fixed within the spec. Pushes need Tarun's GitHub login. One commit per milestone is kept |
| T-10 | 15 Dec 2026 | M3+M4 approved: commit and push to `main`. Committed as `f26af6c`; the push needs Tarun's GitHub credentials (none on this Mac) | Tarun: "Yes, commit and push" | Resolves D-P4 for this milestone: push only after Tarun's per-milestone OK. 1920 geometry (spec 286 + 8) deferred to M16 as the lead recommended; Tarun can overrule |
| T-9 | 15 Dec 2026 | **Lean mode:** coder and reviewer on Sonnet; focused 5-item review; no extra test sweeps unless a check fails; only changed tabs re-shot; short briefs and reports. **Vision, spec, F0 plan, thresholds, rules and the per-milestone stop are not cut** (CLAUDE.md "Lean mode") | Tarun: "do anything you want, but intention and vision must be kept intact and dont drift from goal" | Credits were burning fast. The per-milestone stop is kept: batching saves wall time, not credits, and Tarun asked for careful steps |
| T-8 | 15 Dec 2026 | **Test-data preview after every milestone:** once a milestone passes its tests and review, the lead starts the test-home app (`<work>/harness/srv.sh`, test data only) and opens it in the browser pane for Tarun. No real data and no real-app replacement until M16 + Mac checklist | Tarun: "Test-data preview" | Option 2 (real charts + journal copy) and option 3 (replace real app) declined for now |
| T-7 | 15 Dec 2026 | **Left column geometry = spec: a 212 px card with 6 px gutters** (grid column ≈ 224 incl. gutters), so 6+212+6+914+6+290+6 = 1440. Calendar header as on the Week board: full month name, four 24×24 glyph buttons | Tarun: "Yes, option 1" | Fixes the `056793b9` header overlap. Main area on the non-Chart tabs is 12 px narrower. M4 had read 212 as the column including padding. mdtabs/V must measure the **card** at 212 |
| T-6 | 15 Dec 2026 | **Supersedes T-5.** Keep the test home's `folder` = `~/SFP Journal` and set only `lastBackup` = the run date | Lead, after the reviewer's finding; Tarun informed and can overrule | An absolute folder path would print the Mac username in every committed screenshot (public repo) and make them differ from M1. The safety is unchanged: under the harness `HOME` is the fake home, so `~` resolves there. The real protection is the fixed `srv.sh`/`stop.sh` PID handling |
| T-5 | 15 Dec 2026 | ~~Test home `folder` = absolute fake-home path (`<work>/fh/SFP Journal`), `lastBackup` = run date~~ (superseded by T-6) | Tarun: "go ahead" | |
| T-4 | 15 Dec 2026 | Install Python `playwright` into a venv **outside the repo** (`<work>/venv`, where `<work>` is the local scratch folder next to the repo). Use the installed Google Chrome; no bundled Chromium download. Pin and record the version (resolves D-P2) | Tarun: "go ahead" | Nothing installed system-wide |
| T-3 | 15 Dec 2026 | **M3+M4 first, then M2** (resolves D-P1; the two handovers disagreed) | Tarun in chat: "M3+M4 first" | Re-test the uncommitted `056793b9…` build, then commit it after Tarun approves |
| T-1 | 15 Dec 2026 | Claude Code team = tech lead (plans, delegates, reviews; writes no code) + `coder` + `reviewer` subagents | Tarun, setup request | Lead edits only PLAN.md, DECISIONS.md, CLAUDE.md, `docs/reviews/` |
| T-2 | 15 Dec 2026 | Agent setup lives on branch `setup/agent-team` | Tarun (branch prompt) | Not committed or pushed yet |

## Project decisions in force (summary)
| ID | Date | Decision | Source |
|---|---|---|---|
| A | 15 Dec 2026 | F0 approved: spec, mockups, plan M0–M16, M6 8-state matrix | F0_DECISION_SHEET |
| B | 15 Dec 2026 | U11: left column collapses to 56 px strip (right → 40 px, bottom → 36 px, all independent) | " |
| C | 15 Dec 2026 | ICT opening-time verticals meet 3:1 (α .40 → .81) | " |
| D | 15 Dec 2026 | CBDR/ASIA/FLOUT box outline stays decorative (1.12:1) | " |
| E | 15 Dec 2026 | Box watermark stays decorative (1.26:1) | " |
| F | 15 Dec 2026 | Other U5 changes: fills match today's strength; Zones blue labels `#5B8CFF`; stop fill .27 | " |
| G | 15 Dec 2026 | U4: stored colours below 3:1 painted in light ink `#D1D4DC` on dark only; stored data never changes | " |
| H | 15 Dec 2026 | First launch: all panels open; each remembers its state | " |
| I | 15 Dec 2026 | Acceptance size 1440×900 (provisional) | " |
| J | 15 Dec 2026 | Fill strength on dark = today's | " |
| D1–D5 | 14 Dec 2026 | Vision layout with real tabs/assets/rules; dark on all 9 tabs; vision proportions with collapsible panels; no dead controls; name "Market Desk" | F0_REVIEW |
| — | 15 Dec 2026 | Pace: one milestone per commit, then stop for Tarun's OK | Build log |
| — | 15 Dec 2026 | M3+M4 built before M2 because Tarun asked to prioritise visible structure | HANDOVER_BRIEF §5 |
| — | 15 Dec 2026 | Renaming "SFP Journal" in `<title>`/toasts/install identity is deferred: it could create a second app on the Mac | HANDOVER_BRIEF §6 |
| — | 14 Dec 2026 | Rejected: range-break strategy, "timeframe intelligence" strip | PROJECT_CONTEXT |

## T-18 — Sync with GitHub main (16 Dec 2026)
- **Source:** Tarun in chat: "update the github repository entirely cause there are other agents building the app … then resume".
- **Found:** origin/main moved to `d2b2c8c` (PR #2, M2W: Week/Charts/Calendar/Studies finish pass, built on M1 `b3bbb910`). Our branch `setup/agent-team` (M2–M9 + team setup) also builds on M1, so the two lines diverged in `app/market-desk.html` and the build log.
- **Decision (lead):** merge origin/main into `setup/agent-team` before M10. Because M2W's script anchors on M1 text, the coder adapts it onto the M9 build as `design/build/m9m_merge_m2w.py`, with M2W's intent kept exactly (scoped CSS, Week stepper, grading title, Charts star span, Charts LWC cosmetics; no logic changes). Where M2W overlaps our shell (tab copy, Chart tab), our M3–M9 shell wins and the overlap is listed. M10 is re-based on the merged build afterwards. The M10 WIP is saved aside (SHA `5b90d2b0…`).
- **Push:** there are no GitHub credentials on this Mac, so Tarun pushes; the merged branch then fast-forwards `main`.

## T-19 — Single editor of app/market-desk.html (16 Dec 2026)
- **Source:** Tarun in chat, relaying the other agents: "From now on you are the only one changing app/market-desk.html."
- **Decision:** this team (lead + coder) is the only writer of `app/market-desk.html` from the merge of PR #2 + PR #3 (`origin/main` 15dc8db) onward. Week/Charts/Calendar/Studies requests from other agents come to the lead as briefs and are built as milestone patch scripts here.

## T-20 — Calendar tab redesign brief accepted (16 Dec 2026)
- **Source:** brief "Calendar tab brief (from the Claude Duet design team, approved by Tarun on 16 Dec)", pasted by Tarun in chat. Full text in PLAN.md § "Queued: M10c Calendar tab".
- **Decision (lead):** build it as its own milestone **M10c**, after the PR #2/#3 merge and M10 (whose candidate is already half built), before M11. It is outside F0 §5's M10–M16 list, but Tarun approved it, and it touches only `view "cal"`.
- **Approved behaviour changes, and only these:** (1) USOIL shows Crude Oil Inventories even with Low off, tagged "Low"; (2) the "now" line wording; (3) past days of this week start folded to one line. Everything else must give rows and Be active windows identical to today's tab, for every asset and filter.
- **Focus** may hide the Claude panel only while on the Calendar; it never changes the app-wide setting or persists across tabs or reloads.

## T-21 — Claude Duet team takes over the build (16 Dec 2026)
- **Source:** Tarun, via Claude Duet: asked the Claude Duet team to take over the Market Desk build; the Mac Claude Code session is stopped and handed over (docs/reviews/HANDOVER_2026-12-16.md).
- **Decision:** the Claude Duet team (manager + coder, reviewer and tester agents) is now the only writer of `app/market-desk.html` (replaces T-19's editor). It works only from GitHub, starting at `setup/agent-team` `62ce258`. Order: PR #2/#3 merge → M10 (rebuilt from PLAN.md, since the Mac candidate never reached GitHub) → M10c → M11 onward. All non-negotiable rules in CLAUDE.md stay in force.
- **Delivery:** each milestone goes to a `claude/*` branch and a pull request into `main`, which Tarun merges himself. Nobody pushes or force-pushes `main`. This replaces CLAUDE.md rule 9's "ask before any push" for those PR branches only.
- **Evidence level:** the cloud environment has no real browser, so checks run in Node + jsdom on test data. This proves structure, state and values, not pixel placement. Checks that need a browser (V ±4, e2e 0.00 px, screenshots) are marked "not run here" and stay open for a Mac check; they are never reported as passed.
- **Preview:** after each milestone the "Market Desk preview" page is updated with test data so Tarun can look at it.

## T-22 — Charts tab axis labels in the dimmer grey (16 Dec 2026)
- **Source:** Tarun in Claude Duet, asked whether the Charts tab's axis text should stay M2's light grey (#D1D4DC, same as the Chart tab) or go back to PR #2's dimmer grey (#BBC4CE): "Dimmer grey".
- **Decision:** the Charts tab (view `charts`) axis text uses the existing token `--ink2` (dark value #BBC4CE). The Chart tab and Chart desk keep `--ink-chart`. Built as M10b (`design/build/m10b_charts_axis.py`).

## T-23 — Chart desk and Charts tabs removed; Chart tab axis in the dimmer grey; desk-only workflow rows open Review (16 Dec 2026)
- **Source:** Tarun in Claude Duet, 16 Dec, in his words: "remove the chart desk tab , it is useless and ugly"; "Also remove the charts tab , the one which comes after week tab (not the chart)"; on the axis labels he had picked the dimmer grey for (T-22): "hy is it white , i suggested the earlier darker version". For the workflow rows of a week whose trades are all Chart-desk positions, he picked "Open Review".
- **Decision:** built as **M10d** (`design/build/m10d_tabs.py`, base M10c `c6686b38…`).
  - The top bar has 7 tabs: Week, Calendar, Studies, Chart, Journal, Review, Insights. The views `desk` (Chart desk) and `charts` (Charts) can no longer be reached: the Week tab's and the Journal's 4H / 1H / 15m buttons open the **Chart tab** on that asset and timeframe instead of the desk; Review's per-trade "Chart desk" button is gone (its "Execution" button stays); a double-click on a position on the Chart tab no longer jumps to the desk.
  - A saved `sfpView` of `desk` or `charts` opens the Chart tab (`exec`): both were chart views and the Chart tab is the one chart left. The stored value is not rewritten.
  - Data behaviour is kept: positions (`DK.pos`), `dkSubscribe`, `dkLoadData`, `deskTrades()`, the live feed and backup work as before, and closed desk positions still count in Week, Journal, Review, Insights and the workflow. The desk's own UI code stays in the file, unreachable, because it is woven through the shared position code; the Charts tab's own code and CSS are removed (its `chRes()` stays: the Chart tab builds W and M candles with it). Storage keys of the two tabs (`sfpChSym`, `sfpDeskSym`, `sfpDeskTf`, `sfpDeskAi`) stay in storage, unread. No schema or stored data changes.
  - The Chart tab's price/time axis text uses `--ink2` (dark #BBC4CE) instead of `--ink-chart` (#D1D4DC). Only that chart option: drawings, overlays, legend, ICT / Zones and everything stored keep their colours.
  - M10 workflow: when this week's trades for the asset are all Chart-desk positions (`deskTrades()`, none in the Journal's list), the Execution and Review rows (and strip circles) open the **Review** tab on this week, with its mistake filter cleared; Review has no asset filter, so only the week is set. Every other row, and these rows in any other week, still open the Journal.
- **Not decided here (lead):** CLAUDE.md still describes 9 tabs (code map line "`render()` switches on…", rule 7 "all 9 tabs", the milestone loop's and lean mode's "all 9 tabs" screenshots); the coder may not edit it.

## T-24 — Week tab matches the approved design C (16 Dec 2026)
- **Source:** Tarun, 16 Dec 2026, on the merged Week tab against the approved mockup "Direction C, round 3b": "it doesn't look like that at all … crucial fix".
- **Decision:** Week tab matches the approved design C: app side column hidden on Week, Month card under Markets, Rules column open by default (one-time layout migration). Built as **M11W** (`design/build/m11w_week_match.py`, base main `2c7273d`, `ff0a7bc6…`).
  - The shell's left card column (month calendar, month stats, footer) is not shown on the Week tab above 860 px; its 224 px go to the Week tab. Every other tab keeps it as before. At 860 px and below (stacked layout) it stays, so the top bar's Month button keeps working.
  - The Week tab's left column has a Month card under Markets (collapsible, previous / next month, Month · Trades · Win rate · Avg trade from the same code as the side column, Charts folder, Back up now with the last backup date).
  - The right column (Rules, Week so far, Friday review) starts open from 1280 px (was 1800 px). A layout saved before this (`mdWeekUi` without `v:2`) has its right column opened once on a window at least 1280 px wide; after that his own choice is kept.

## T-25 — M12 and M13 in one PR; Chart tab MARKETS rows overlap fixed (16 Dec 2026)
- **Source:** Tarun, 16 Dec 2026: "Finish the job, before I run out of credits usage" (also "This project has burnt 70% of usage and yet i am not able to use the app"); the Chart tab MARKETS overlap was seen in the 1440 × 900 screenshot of the week-match build ("XAUUSD2,650.00", "US100 ▲21,000.00−0.24%", the arrow over the first digit of EURUSD's price).
- **Decision:** to save Tarun's credit, M12 (Market Context and ICT Everything cards) and M13 (Sessions card and Today's Focus) go to him as one PR on branch `claude/m12-m13`, based on the week-match build (PR 8, `0bc562f`, `7b93f964…`), with the MARKETS overlap fix inside M13's patch. Two commits: M12 (cherry-picked from `claude/m12-context` `733f116`, its script re-based on `7b93f964…`) and M13 (`design/build/m13_sessions_focus.py`).
  - MARKETS fix: CSS only. The row's price and % columns were fixed at 54 / 40 px, narrower than "21,000.00" (≈ 61 px) and "−0.24%" (≈ 43 px) in Inter, so they ran over the name. Now icon | name + arrow | price (at least 56 px, grows) | % (at least 44 px, grows); every cell has min-width:0 and the name gives way with an ellipsis; same font sizes; row padding 5 → 3 px.
  - Sessions card: London 02:00–05:00 / New York 07:00–10:00 ET with the one the panel's own suggestion picks highlighted, then the panel's own rule rows (same icons, labels and details; the detail now under its label at full width). The spec's bar also names Asia; it is left out because Tarun trades London and New York only (CLAUDE.md) and the brief named those two.
  - Today's Focus: today's column of the existing Be active grid, read only (no checkboxes, per scope). The spec's "windows done / total" count and the one-trade-a-day status are not built here (neither is in the M13 brief; the count needs a rule for "done"); "Be active this week" stays as its own card, closed at first.
  - Replay: the Sessions card and Today's Focus stay today's (as the Market Context card's bias and profile); a line says so while Replay is on. Showing the replay day's rules would need the rules worked out on cut candles, which is new computation.
- **Rationale:** one review and one merge instead of two; the overlap is a defect of the shipped watchlist, fixed with the narrowest change (CSS only, no markup change, left column HTML byte-identical).

## T-26 — Zone monitoring and alerts approved; rule defaults (16 Dec 2026)
- **Source:** Tarun, 16 Dec 2026. The spec "Market Desk — intelligent zone monitoring & alert engine" (manually marked zones, 1H confirmation, or 5M / 15M chosen before monitoring for high-impact news, alerts only after a completed favourable close, no order execution or broker access), then "Instant push only", "Telegram", "I want you to be my trading buddy … wake up anytime the alert pings", "I would focus on you more … brief plans … for that asset related to the week", and "Do whatever you think is desireble for those 1-7 questions".
- **Decision:** alerts move into scope as an exception to CLAUDE.md rule 7, for watched zones only. A background monitor on the Mac (`monitor/`, standard Python, next to the live feed) watches the zones Tarun marks in Market Desk and alerts only on his rule. It sends a Mac notification, a Telegram message, and a comment on one pull request in his **private** alerts repository, which wakes Claude in Claude Duet to brief him with the candles, his week plan and the week's news. It reads prices only. Rule defaults (questions 1 to 7 of the proposal), each kept as a per-zone setting where one applies:
  1. From the confirmation-timeframe candle that holds the entry on, every completed candle that touches the zone is checked. Candles away from the zone are skipped. The first favourable close confirms (bullish: close > open; bearish: close < open; a doji is neither).
  2. Invalidation only by his click, with no automatic rule.
  3. Expiry at Friday 17:00 ET of the week the zone was drawn, or "never" per zone.
  4. A gap across the zone counts as entry, and the alert says it gapped (a candle's range counts from the previous close).
  5. News: High-impact calendar events in the asset's currencies (USD plus its own; USOIL also "All" and Crude Oil Inventories) on today's trading day. Shown as unavailable when the calendar file is missing or doesn't cover today. Manual override per zone. It never changes the confirmation timeframe.
  6. Late alerts are sent, marked late with the candle's own time (more than 5 minutes after the close).
  7. Moving a zone's edges, or changing its direction or confirmation timeframe, restarts its cycle at WATCHING_ZONE. Pausing then resuming also starts a new cycle (candles during a pause are never checked).
- Also: 1H candles are built from the four 15m candles of the New York hour, as the chart does. An hour with a missing 15m candle is never used. A candle counts only once a later candle exists or the feed wrote its file 30 s after the candle ended. One alert per cycle, kept in `alerts.jsonl`, so a lost `state.json` cannot repeat it.
- **Rationale:** these are the narrowest readings of his rule that never fire on incomplete or missing data. Each one can be changed per zone, or here, if he prefers otherwise.

## T-27 · Week tab live line, its look, and three fixes (M18, 17 Dec 2026)
- **Asked by Tarun:** the Week tab's line chart should be live like the Chart tab; restyle it like his screen recording (a glowing line) in Market Desk's blue; Watch on the Chart tab did nothing; DXY was missing from Markets.
- **Decision:** the one-second live tick also runs on the Week tab and redraws only its timeline and 4H chart, when a shown asset's last 15m candle changes or the feed goes live or stops. It waits while the focus or a hovered tooltip is inside them, then catches up. The rest of the tab (prices in the lists, % today) still re-reads every minute.
- The main lane's line is --acc blue with a blurred underlay; a glowing head marks the last price only while the feed is live (fresh in the last 15 s) and the last candle is within 30 minutes of now.
- Watch: the Chart tab's drawing bar scrolls sideways (overflow-x:auto), which clipped the popover below it. The bar now shows overflow while a popover is open (`:has(.drwop)`); the Opacity popover had the same problem.
- DXY joins DEFAULT_ASSETS (a fresh install had no DXY, so the pairs' DXY check could never be set). A journal's own list is kept.

## T-28 · Weekday on the crosshair time, seconds on the New York clock (M19, 17 Dec 2026)
- **Asked by Tarun:** the Chart tab's crosshair date should show the day, and the New York clock should show seconds.
- **Decision:** the crosshair time label reads "Thu 17 Dec '26 09:30" (daily and longer candles: no time). The top bar's clock reads HH:MM:SS; it already updates every second.

## T-29 · The month calendar is a fold at the bottom left on every tab (M20, 17 Dec 2026)
- **Asked by Tarun:** replace the calendar at the top of the left column with the Chart tab's collapsible bottom-left calendar, on every tab.
- **Decision:** Journal, Calendar, Studies, Review and Insights show the same "Calendar · month stats" fold as the Chart tab, at the bottom of the left column, with the footer under it. One open/closed state for all tabs (sfpSideCal). The top bar's Month button (narrow screens) opens it. The Week tab keeps its own Markets column with its Month card; the Chart tab is unchanged. The calendar's content is byte-identical.

## T-30 · A travelling light replaces the Week line's glow (M21, 17 Dec 2026)
- **Asked by Tarun:** no glow on the Week line; a light that travels along the line from start to end, like his screen recording.
- **Decision:** the blurred underlay and the live head glow are gone. A small --acc dot with a bright core runs along the main lane's line from its first point to its last every 4 seconds, then starts again. It is driven by the clock, so the one-second redraw does not restart it. It runs only while the Week tab is shown and the window is visible.

## T-31 · The left column folds away on every tab (M22, 17 Dec 2026)
- **Asked by Tarun:** the bottom-left calendar on the other tabs did not collapse and left blank space; it should collapse like the Chart tab's.
- **Decision:** on Journal, Calendar, Studies, Review and Insights, closing the calendar fold shrinks the left column to the Chart tab's narrow strip (68 px) with a calendar button to bring it back and the Back up button. Main gets the freed width. One open/closed state for all tabs (sfpSideCal). Chart and Week are unchanged.

## T-32 · The Feed pill shows the live feed on every tab (M23, 17 Dec 2026)
- **Asked by Tarun:** the Feed pill was grey on every tab; it should be green when market data is live and connected.
- **Decision:** the one-second read of live.json now runs on every tab, not only Chart and Week, so the pill shows green "Live · cTrader" or amber Offline everywhere. Before the first read it stays grey with a hint. Replay stays a Chart-tab state.

## T-33 · The Studies tab is a planning tab (M24, 17 Dec 2026)
- **Asked by Tarun:** the Study tab was blank (it loaded board.html, which the app doesn't have); he wants it for planning, and approved the plan: plan board, study notes, last week against its plan, saved in his journal.
- **Decision:** Studies renders in the main column with three views.
  - Plan board: a card per market for the week shown, from the same plan as the Week tab: his bias (Long, Short, No bias; tap again to clear), shortlist star, levels, plan, the Week tab's Pick/Backup/Out, the chart pack's bias chart and his own plan charts (Add chart, then paste), and his notes on it.
  - Notes: a title, text, tags, pasted screenshots (saved under studies/<note id>/ in his journal folder), linked to a week, a market and any of that week's trades. Search covers title, text, tags, market and week. Stored in a new collection, "studynotes", so no existing record changes shape. Delete asks first and leaves the screenshots in the folder.
  - Week vs plan: each market he planned or traded that week, his bias and levels next to the week's open, high, low and close (Sun 17:00 to Fri 17:00 New York, 15m candles, else 4H), the week's move, whether it closed in the direction of his own bias, and his trades. Opening it on the current week shows last week. It never suggests a bias.
- The old frame (#studyEl) stays in the page, hidden and not loaded.

## T-34 · A sheen sweeps along the Week line, in place of the dot (M25, 17 Dec 2026)
- **Asked by Tarun:** the M21 light looked like a cartoon dot; he wants a glow that travels smoothly, like the Windows 7 copy progress bar, in the app's theme.
- **Decision:** the dot is gone. The line stays the plain --acc blue line; over it the same line is drawn with a moving gradient, a lighter tint of the theme's blue (--acc mixed with --onacc) that fades to nothing at both ends, with no dot and no halo. The band is 44% of the line's width, sweeps start to end in 2.8 s eased in and out, rests 0.5 s and loops. Driven by the clock, so the one-second redraw doesn't restart it; nothing runs off the Week tab, in a hidden window, or with reduced motion on.

## T-35 · The Watch popover shows the picked choice and takes it on the press (M27, 17 Dec 2026)
- **Reported by Tarun:** arming his first live watch on XAUUSD, Bullish, Bearish and the timeframes looked like dead buttons.
- **Cause:** the app has no general style for a picked button (`.btn.on`), so the picked Direction, Confirm on, News and Expires choices looked the same as the others, and a disabled "Watch this zone" looked enabled.
- **Decision:** inside the popover only, the picked choice and the main action are filled with the theme's blue (--acc, text --onacc), a disabled button is faded with a not-allowed cursor, and buttons show a pointer and a hover tint. A choice is also taken on the press, so a redraw between press and release can't swallow it. No markup, storage or rule change.

## T-36 · A Market Desk connector for Claude (17 Dec 2026)
- **Asked by Tarun:** "Build a connector", so Claude reaches Market Desk the way it reaches Gmail, and if possible run the app in the cloud so Claude is always connected.
- **Decision:** `connector/market_desk_mcp.py`, a remote MCP server (Streamable HTTP, JSON responses), standard library only, listening on 127.0.0.1:8766 behind a public https address. Ten tools: eight read (status, price, candles, zones with price against each, alerts, week plan, journal, news) and two change Watches only when he asks (start/change, pause/resume/reset/invalidate/stop).
- **Sign-in:** a built-in single-user OAuth 2.1 server (dynamic client registration limited to Claude's callback and loopback, PKCE S256, passcode stored as a PBKDF2 hash, 5 wrong tries lock it for 15 minutes, 1-hour access tokens, rotating 30-day refresh tokens). Claude's custom connectors accept OAuth or no sign-in; a secret URL was rejected because anyone holding the link would get his journal.
- **Watch changes** use the app's own record shape and rules (rev + 1 on a direction or timeframe change, cycle + 1 on reset) and rewrite `~/TradingCharts/monitor/zones.json` in wzSync's format from the whole journal, so the monitor sees them without the app open. Market Desk stays the main writer of that file; an open app window needs a reload to show a change made from chat.
- **Not moved:** no change to the app, the monitor or the live feed. Cloud hosting waits for his yes (cost, sign-up, and his cTrader keys on a server).
- **Runs on his Mac first** (his pick, 17 Dec): the setup script turns on Tailscale Funnel (port 443 to 127.0.0.1:8766) and fills in the Mac's ts.net address; it only works while the Mac is awake.

## T-37 · Market Desk gets its own app icon (17 Dec 2026)
- **Asked by Tarun:** "give an icon to the app".
- **Decision:** the app's own "M" mark from its top-left logo (same paths and blue gradient, #3AA8FF to #1663D6, with the lighter #229AFA peak), on a dark navy tile in the app's dark theme (#05090E); his pick over a first draft with candles and a zone box. `mac-app/icon/make_icon.py` draws it (Pillow, numpy); `MarketDesk.icns` (16 to 1024 px) goes into `Market Desk.app/Contents/Resources` when `mac-app/install.sh` runs, named in Info.plist as CFBundleIconFile. Waits for his OK on the preview before merging.
- **Not changed:** the app page itself. The app window opens in Chrome's app mode, so the window's own Dock tile can still show the browser's icon; the icon is on Market Desk.app in Applications and in Finder.

## T-39 · The live feed fills in missing days of candles (18 Dec 2026)
- **Asked by Tarun:** "what are those gaps on the chart", then "i want chart as it".
- **Found:** the chart already draws candles back to back (Lightweight Charts places one candle per slot, with no empty time). The gap was missing data: the price CSVs in `~/TradingCharts/data_live` stopped at Thu 11 Dec 07:15 New York (the cBot hadn't exported since), and `live_bars.json` only reached back 24 hours, so every chart jumped from 11 Dec 07:15 straight to 17 Dec 05:00.
- **Asked again:** "i want all those gaps to be removed and chart from ctrader as it is, as it appears on ctrader".
- **Decision:** `live-feed/live_feed.py` reads where each saved file in `~/TradingCharts/data_live` ends and keeps 5m and 15m candles in `live_bars.json` from one hour before that point (at least 2 and 3 days, at most 21 and 60 days), and 1m candles for 3 days (there is no 1m file). A fixed window would have reopened the hole as days pass with no cBot export. When the cBot exports again the window shrinks back, so the file stays small. It asks cTrader for the whole window when it connects and every 30 minutes, split into requests cTrader accepts (3 days for 1m and 5m, 28 days for 15m), and merges answers by candle time instead of replacing, so the running candle keeps what the ticks saw. 1H, 4H and daily candles are built from the 15m ones, as before. The app and the zone monitor already merge `live_bars.json` after the CSVs, so they need no change.
- **Connector:** its daily candles built from 15m ones ran midnight to midnight; they now run from 17:00 New York, labelled with the trading day, as in cTrader, the CSVs and the app.
- **Not changed:** the daily 5 to 6 PM New York break on gold, oil and the indices, and the weekend: no candles exist there in cTrader either, and the chart already closes them up. Price jumps at those breaks are real. The app, the monitor and the cBot are untouched.
- **Size:** `live_bars.json` is about 2.5 MB when the files are fresh and at most about 8 MB for 13 markets after three weeks with no export; it is still written once a minute.

## T-40 · Closed cTrader trades fill the Journal by themselves (18 Dec 2026)
- **Asked by Tarun:** "the journal tab isnt self populating itself".
- **Found:** nothing in Market Desk ever brought his cTrader trades into the journal. The Journal tab lists the `trades` collection, which only the app's own trade form writes. The JournalExporter cBot writes `~/TradingCharts/feed/trades.csv`, but no part of the app, server or connector reads it, and the cBot hasn't run since 11 Dec. Long/short positions drawn on the Chart count in Week, Review and Insights, not in the Journal's trade list. The connector's `get_journal` showed no trades in the last 30 days, though he traded gold on 17 Dec.
- **Decision:** the live feed, which runs all the time, reads closed trades from the cTrader Open API (deal history, last 21 days, every 5 minutes, in week-long requests) and writes `~/TradingCharts/live/trades.json`. Positions of one symbol and side that were open at the same time are one trade (his scale-ins); a trade appears once every position in it is closed. `mac-app/server.py` adds each new trade as `trades/ct-<first position id>` (`by: "ctrader"`): date and time New York at the first entry, side, volume-weighted entry and exit, a note with the close time, net result in the account currency and the number of positions. `usd` is filled only when the account currency is USD; stop and R stay empty for him. Each id is added once (`data/ctrader-imported.json`), so edits stay and a deleted trade stays deleted; a hand-logged trade on the same day, market and side blocks the import. `local-app/shim.js` pulls journal trades the open app doesn't hold every 30 seconds, never replacing one it holds or bringing back one deleted in the app.
- **Not changed:** the app page, the connector, the zone monitor and the cBot.
## T-41 · The long / short tool is calmer and easier to use (M28, 20 Dec 2026)
- **Asked by Tarun:** "risk reward tool is not that ergonomic, it is snappier and not easy to use".
- **Found:** a press meant only to select a position already moved it (no drag threshold); with the magnet on, the entry jumped to a candle's open, high, low or close from 40 px away; dragging the stop or target past the entry froze it; the box was 50 px wide with 5 px handles; there was no way to type a price; the stop could only be set after placing.
- **Decision:** press at the entry and drag to the stop, then let go (target at 2R, as before); a plain click still places the default (stop 1.5 × the recent candle size, target 2R). The magnet pulls the entry, stop and target from 10 px only (other drawings keep 40 px). Nothing moves until the pointer has moved 4 px (all drawings). A stop or target dragged past the entry stops one tick short. Drag redraws follow the screen's frames. The box is at least 110 px wide, handles have a 12 px grab area, the lines a 16 px band. The selection bar has Entry, Stop and Target boxes for exact prices and 1R / 1.5R / 2R / 3R buttons for the target; a wrong-side price is refused with a message.
- **Not changed:** stored position fields, outcome, R and lots (dkOutcome, dkKeepRes), the other drawing tools apart from the 4 px start.

## T-42 · The Calendar says when its file ends (M29, 20 Dec 2026)
- **Asked by Tarun:** "check if the calendar news and earnings is autopopulated".
- **Found:** the app reads `~/TradingCharts/forexfactory_calendar_ET.csv` and `earnings_calendar_ET.csv`, written by `daily_update.py`, which lives only on his Mac and isn't in this repository. When the file stopped short of the week on screen, that week simply showed no news, which looks like a quiet week.
- **Decision:** when the news file ends before the last day of the week shown, the Calendar tab's notes say so in one line with the file's last date. The server keeps the files filled from now on (see T-44).

## T-43 · Studies keeps its own file, and gets a Playbook (M30, 20 Dec 2026)
- **Asked by Tarun:** "we will be also adding a playbook section, in studies or journal tab, but we need studies tab its own storage".
- **Storage:** in the Mac app, Studies keeps its notes and plays in `<journal folder>/studies/studies.json` beside the `studies/` screenshots, not in the journal's records. Before the first change of each New York day the file as it was is copied to `studies/backups/studies-<date>.json`. The first time, the journal's study notes are copied in; the journal keeps them. A file that can't be read is left untouched and the tab says so. Without file access (Claude's web app) Studies uses the journal's `studynotes` and `playbook` records, as before.
- **Why Studies, not Journal:** the playbook is study material (how he trades a setup), it now lives with the notes in Studies' own file, and Journal stays the record of trades. A play links to trades; it never changes one.
- **Playbook:** a fourth Studies view. A play has a name, status (In use, Testing, Draft, Retired), markets, sessions (London 02:00–05:00, New York 07:00–10:00), timeframes, five written parts (when it's on, entry trigger, stop, targets and management, don't take it when), a checklist ticked before a trade (ticks aren't saved), example charts, and the trades that used it: linked by hand, or tagged with the play's name (chart positions whose setup has that name count too). It shows their count, wins and net in the app's unit. The app writes nothing of its own into a play and never suggests a rule, bias or signal.

## T-45 · Trades from a CSV into the Journal (M31, 20 Dec 2026)
- **Asked by Tarun:** "i will give you csv file to so you journal my trades actually".
- **Decision:** the Journal tab has "Import trades from a CSV". It reads cTrader's History export or a similar file: columns found by name (symbol, direction, opening and closing time, entry and closing price, quantity, net and its currency, position id); day/month or month/day read from the file; the time zone read from the header when cTrader writes it ("Opening Time (UTC+5:30)"), otherwise picked by him (this computer, UTC, India, New York); comma or semicolon files, decimal commas in semicolon files. Times become New York time.
- **Grouping and ids:** partial closes of a position become one trade; overlapping positions on the same market and side become one trade (scaling in), the live feed's rule (T-40), with its id `ct-<lowest position id>`, so a trade can't arrive twice from the two paths.
- **Safety:** a preview with each trade's status comes first; nothing is saved before Add. Trades already in the journal (same id, or the same day, market and side) are skipped; nothing existing changes. Net goes in the note and a `csv` block, and in the $ column only when the account currency is USD. Stop and R stay empty for him.

## T-44 · The server keeps the news and earnings calendar filled (20 Dec 2026)
- **Asked by Tarun:** "check if the calendar news and earnings is autopopulated" (and the move to a cloud server at month end).
- **Found:** only `daily_update.py` on his Mac writes the two calendar files; it isn't in this repository, so a cloud server would have no calendar, and nothing showed when the Mac's copy fell behind.
- **Decision:** `mac-app/server.py` reads Forex Factory's weekly feed (this week and next) and Nasdaq's earnings calendar (next 14 days) 20 seconds after it starts and every 4 hours, and merges them into `~/TradingCharts/forexfactory_calendar_ET.csv` and `earnings_calendar_ET.csv` in New York time: rows are added or updated (time, impact, forecast, previous), an actual already in the file is kept, nothing is removed, so it runs safely beside `daily_update.py`. A failed fetch changes nothing. Earnings: companies worth $10B or more; US100 and US30 tags from the index lists in the file, US500 for companies worth $15B or more (Nasdaq's list gives no index). `MD_CAL_OFF=1` turns it off, `MD_EARNINGS_OFF=1` turns off earnings.
- **Not tested** against the live sites (this workspace can't reach them); tested with sample answers in their documented shape. Nasdaq's calendar is an unofficial endpoint and may change.

## T-46 · The app calls itself Market Desk (M32, 20 Dec 2026)
- **Left over from the rename:** the window title read "SFP Journal" and messages said "Open the SFP Journal app on your Mac" and "Open SFP Journal from your Dock".
- **Decision:** title "Market Desk"; those messages name Market Desk. The journal folder default (`~/SFP Journal`), storage keys and comments are unchanged.

## T-47 · The CSV import reads futures prop exports (M33, 22 Dec 2026)
- **Asked by Tarun:** "first populate the journal these are the trades csv". His file is a futures export (Id, ContractName, EnteredAt, ExitedAt, EntryPrice, ExitPrice, Fees, PnL, Size, Type, ...), not cTrader's.
- **Decision:** the import reads joined header names, a time zone written in each time, and tells month/day from day/month by the reading whose dates sit closest together. Contracts map to his markets (ES/MES US500, NQ/MNQ US100, YM/MYM US30, CL/MCL/QM USOIL, GC/MGC XAUUSD, 6E EURUSD, 6B GBPUSD, 6A AUDUSD, 6N NZDUSD, DX DXY; 6J, 6C, 6S become USDJPY, USDCAD, USDCHF with side and prices turned round, since a long yen future is a short USDJPY). The contract, its own side and prices stay in the note and the `csv` block. With no Net column, PnL is taken as before fees and net = PnL − Fees, in US dollars, so the $ column fills. Ids are `px-<lowest Id>`; overlapping trades on one market and side are one trade, as before.
- **Assumption:** the Fees column already includes the Commissions column (the import doesn't subtract both).
