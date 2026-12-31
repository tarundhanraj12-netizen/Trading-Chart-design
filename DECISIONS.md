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

## T-48 · The Studies tab is a freeform board and nothing else (M34, 22 Dec 2026)
- **Asked by Tarun:** "i told you design the studies tab , like freeform , i dont want all those thing int that tab" (22 Dec); on 17 Dec, "studies was a freeform based board ... it was like freeform , infact much more better than that". He picked the board alone over the board plus the study view.
- **Reference:** his own SFP Board page in Claude (a whiteboard that read `~/SFP Journal`, the same thing the old Studies frame loaded as `board.html`).
- **Decision:** Studies shows one board in `#studyEl` and nothing else: a dotted canvas, sticky notes (six colours), text, rectangles, ellipses, arrows that stay joined to the cards they connect, a pen, pictures pasted, dropped or picked from a file, move and resize, multi-select (Shift-click or Shift-drag), bring to front / send to back, duplicate, delete, undo and redo, zoom and pan, several boards (new, rename, delete with a question), and a Week drawer that lays out his week's plan as stickies with his chart pack beside them, or adds one chart or plan at a time. Shortcuts: V select, H hand (or hold Space), S sticky, T text, R rectangle, O ellipse, A arrow, P pen, Delete, ⌘Z / ⇧⌘Z, ⌘D, ⌘A, Enter to edit, Esc, ⇧1 fit, ⌘-scroll or pinch to zoom.
- **Saving:** by itself, 0.4 s after a change. Mac app: `<journal folder>/studies/boards.json`, pictures in `studies/board/`, and the file as it was copied to `studies/backups/boards-<NY date>.json` before the day's first change. A file that can't be read is left as it is and the board says so. Without file access: this browser's IndexedDB.
- **Not changed or removed:** the Plan board, Notes, Week vs plan and Playbook views are no longer shown, but their code stays (where the Playbook goes is still open), and their data (`studies/studies.json`, the journal's `studynotes` and `playbook` records) is not read, changed or deleted. No sample charts or plan text are built in; the drawer reads only his own week plans and chart packs. The week plan itself is only read, never changed, from the board.

## T-49 · Hyperliquid perps on the Chart tab, beside the cTrader markets (M35, 23 Dec 2026)
- **Asked by Tarun:** "can we add all perps charts too there", "i like hyperliquid , i mean we can have both , cant we", then "Yes, add it now" (23 Dec, Claude Duet). Trading restarts in January, so forex charts must behave as before.
- **Decision:** the Chart tab's left column gets a PERPS · HYPERLIQUID section under MARKETS: his own perps list (BTC, ETH, SOL to start; kept in this browser as `sfpPerps`, a new storage key) plus the perp on the chart, and an **All perps** finder listing every listed Hyperliquid perp (main perp dex, delisted left out), busiest first, with a search box and a star to keep or remove one. A perp opens on the same chart as any market (1m to M, drawings, positions, overlays, Replay). Its id is `HL:<coin>`, shown as `<coin>-PERP` and "Hyperliquid perp". The search box is new for this one list: with about 200 perps there is no other way to find one (rule 7 lists search as out of scope; this is his ask).
- **Data:** Hyperliquid's public market data (no account, wallet or key), read by `marketdata/hyperliquid.py` (standard library only, kept apart from the cTrader feed so a native rebuild can reuse it, and so another exchange can be a second module with the same calls). `mac-app/server.py` answers `/api/perps/markets`, `/api/perps/chart?coin=` and `/api/perps/live?coin=` from it, on demand only. First open of a coin: about 1 day of 1m, 7 days of 5m, 21 days of 15m, 1500 1H, 1100 4H and 1000 daily candles. While a perp is on the chart the app asks every second; the server moves the running candle to Hyperliquid's mid price once a second and re-reads each timeframe's latest candles every 20 s. It keeps under 900 request weight a minute (Hyperliquid allows 1200) and answers from what it holds when it would go over.
- **Times:** like the cTrader files, candle times are New York wall-clock. Daily candles are Hyperliquid's own (00:00–00:00 UTC), labelled with that UTC date; 4H candles start at Hyperliquid's UTC hours (19:00, 23:00, 03:00 … New York in winter). The space right of a perp's last candle doesn't skip weekends.
- **Not changed:** the 12 cTrader markets, their files, the cTrader live feed program, the session rules and every forex chart (checked against M34: same MARKETS rows, same EURUSD candles and space). The zone alert monitor and the Claude connector still read cTrader prices only, so a watched zone on a perp gets no alert yet.
- **Mac update:** rerun the install command; it now also fetches `marketdata/` next to `server.py`. The live feed program needs nothing new.

## T-50 · Every Hyperliquid perp, Tradeify Perps' markets first (M36, 23 Dec 2026)
- **Asked by Tarun:** "i am only able to find cryptos , not nq es , oil , gold , there is nothing there", then "i want the complete markets which are available on new tradiefy perps" (23 Dec).
- **Why only crypto showed:** M35 read Hyperliquid's own perp market, which lists crypto only. Indices, commodities and stocks are on builder-deployed (HIP-3) markets, e.g. trade.xyz's `xyz:XYZ100` (Nasdaq 100) and `xyz:SP500`.
- **Decision:** the server's list now reads every perp market (`perpDexs` and `allPerpMetas`, or one `metaAndAssetCtxs` per market if that fails) and gives each perp a group (Indices, Commodities, FX, Stocks and more, Crypto), a plain name ("Nasdaq 100", "WTI crude oil"), a short code (NQ, ES, CL, GC) and search words (futures roots and the app's symbols, e.g. US100, XAUUSD, USOIL). All perps opens on a **Tradeify Perps** group: the 39 markets on Tradeify Perps' help page "Markets and leverage" (read 23 Dec; reviews say 40), in Tradeify's order and names, mapped to trade.xyz's market (crypto to Hyperliquid's own), then any other market with the same ticker. A Tradeify market Hyperliquid doesn't list is named under the group. Live mids come from each market's own `allMids`.
- **Source of the mapping:** Tradeify's tickers (XYZ100, SP500, GOLD, CL, BRENTOIL, …) are trade.xyz's. A third-party listing of trade.xyz markets (perpex.co, data of 22 Dec) shows all 32 non-crypto Tradeify tickers there. Not checked against Hyperliquid itself from the cloud (blocked); the app checks it on the Mac each time it loads the list.
- **Not changed:** crypto keeps `BTC-PERP`; ids stay `HL:` + coin (`HL:xyz:XYZ100`); the forex markets, MARKETS rows and panel layout.

## T-51 · Perps on every tab, one icon set, no company names on screen (M37, 23 Dec 2026)
- **Asked by Tarun:** "and add to all tabs like week calendar etc", "with symbols", then "Remove company names like hyperliquid and tradiefy" (23 Dec). He also said to work as a team; a separate reviewer, tester and market checker went over this before it was opened.
- **Every tab:** perps he adds with the star in All perps (`sfpPerps`, only what he saved, not the Chart tab's starting BTC/ETH/SOL) join his markets on the Week, Calendar, Journal (tiles, weekly profile, Be active), Insights (filter, by asset), the Chart tab's asset menu and the Studies board's Week drawer (`assetsAll()`). Their candles load as on the Chart tab. Remove on the Journal takes a perp out of that list; a perp can't be renamed. The Chart tab's MARKETS rows are unchanged (perps have their own PERPS section there).
- **Same market, same rules:** a perp that is one of his cTrader markets (Nasdaq 100 = US100, S&P 500 = US500, gold = XAUUSD, WTI and Brent = USOIL, EUR = EURUSD, GBP = GBPUSD, JPY = USDJPY, DXY) takes that market's news, Treasury auctions, index earnings, oil reports, DXY check and session class (`mkTw`, `pvAlias`). Any other perp gets US dollar news. Contract value of a perp = 1.
- **Icons:** one function, `mkIcon(a,px)` / `mkIconSvg(a,px)` (design/build/m37_market_icons.js), for every market and every tab: cTrader markets keep their flags; a perp that is one of them shows that market's icon; other perps get a drawn coin (usual colour for BTC, ETH, SOL, XRP, BNB, HYPE, ZEC, DOGE), a stock tile with its ticker, the element symbol (Ag, Cu, Pt, Pd), a flame for natural gas or an index badge. Nothing is downloaded and no company logos are drawn. The Journal's market tiles now show icons for every market.
- **No company names:** the section is PERPS; All perps groups by type (Indices, Commodities, Crypto, Stocks, FX, More), his prop firm's markets first in each, in its order, then the rest by volume; a repeated name is numbered ("Gold (2)"). Names read "Nasdaq 100 perp", "Perp"; messages and tooltips name no exchange or firm. Source names stay in code and in this file.
- **Checked:** forex renders the same as M36 on Week, Calendar, Review and Insights; Journal differs only by the tile icons; the Calendar rows match the old Calendar (248/248). Market check (public trackers, 22–23 Dec): all 39 of the prop firm's markets are listed on Hyperliquid under the coins used (crypto on its own market, the rest as `xyz:`), at sane prices. The firm has made gold close-only since 21 Dec; the chart still shows it.

## T-52 · The Markets card in groups by market type (M38, 23 Dec 2026)
- **Asked by Tarun:** "i think we need to do complete market watchlist redesign, since it is not easy to navigate now", "same layout we design earlier for our market watchlist", "Remove company names like hyperliquid and tradiefy", then, on the grouped proposal, "segregate get them in the market watchlist as per their type" (23 Dec).
- **Layout:** the Dec 16 board's rows (docs/design-fidelity/board-Desk-1440.png, spec §5 "Watchlist row"): round symbol (the shared `mkIcon`), symbol, weekly bias, price, change; MARKETS with "+". The rows now sit in groups: This week (markets starred in his plan, as the spec's "starred first"), Indices (DXY included), Commodities, Crypto, Stocks, Forex, More. Empty groups are not drawn. Each group folds on its header; the folds are kept in this browser (`sfpWlFold`, new key).
- **Two additions to the board, shown to Tarun before building:** a search box (the All perps box, `[data-pvq]`) that finds his markets by symbol or full name ("gold", "euro", "nasdaq") and lists every other market under them; and the group headers. With his 12 markets plus the perps, one flat list was too long to use.
- **Each market once:** a perp that is one of his cTrader markets (`mkTw`: Nasdaq 100 = US100, gold = XAUUSD …) is shown once, as his market, since those perps now chart from the same cTrader prices; while such a perp is on the chart it keeps its own row so the current market is always marked. Tooltips give the full name ("EURUSD · Euro / US Dollar").
- **Unchanged:** prices, changes, bias, the live refresh, picking a market, the perps list and its stars (`sfpPerps`), the folded strip, every other tab. No company names.
- **Checks:** tests/jsdom/m38_watchlist.js 28/28; m35_perps (two checks rewritten for the grouped card: A1 compares each cTrader row's name, price, change and tooltip; B1 looks for the Crypto group instead of the old PERPS header), m36_perps_markets, m37_every_tab, csslint (scope `#side .wl*` added), m21_m23, m27, m28, m30, m31, m34, week_timeline pass. Real-browser screenshots (headless Chromium, synthetic data) at 1440 and 1920. Not run on the Mac.

## T-53 · Each perp takes its candles from the best source for its kind; no raw codes on screen (M39, 23 Dec 2026)
- **Asked by Tarun:** "there are not candles visible accross all timeframes", then "shall we try some other than hyperliquid , it doesnt seem convininet and has a budget and sometime doesnt even loads on time , can we discuss it", and on the suggested mix by market type, "even if it diiefers in pricing the structure should remains the sam" (23 Dec).
- **Sources:**
  - The Nasdaq 100, S&P 500, Dow, gold, WTI and FX perps chart from his own cTrader files (US100, US500, US30, XAUUSD, USOIL and the pairs), with his live feed, through the same cache as those markets. Prices differ a little from his prop firm's; the structure is the same. If his files for that market are missing or more than 4 days old, the server's candles are used.
  - Crypto comes from Binance USD-M futures public data (`marketdata/binance.py`: klines in pages of up to 1500, ticker price for the running candle, 6 s timeout, 1800 weight a minute of Binance's 2400). Coins map BTC → BTCUSDT and kPEPE → 1000PEPEUSDT; only trading USDT perpetuals count. After any failed read, crypto goes to Hyperliquid for 5 minutes. A non-JSON answer, such as a block page, counts as a failure.
  - Everything else (stocks, Brent, silver, copper, platinum, natural gas, other builder markets) stays on Hyperliquid. Silver, copper, platinum, natural gas and Brent can't come from cTrader yet: his live feed and files carry only his 13 symbols. The deep-history store task can add them.
  - The market list (names, groups, his prop firm's markets) is still read from Hyperliquid. `marketdata/perps.py` routes each request, and the server loads `marketdata/` as a package.
- **Loading:** a market's first load now reads its six timeframes at once rather than one after another.
- **Clear errors:** errors give their reason. When the server on his Mac is an older one, the chart and All perps say to run the install command again. The install command now waits for the old server to stop, and also stops a Market Desk server left on port 8765 from an older copy.
- **No raw codes:** every market printed as text, title or label goes through `mkName` (the M39 patch rewrites `esc(<market>)` outside attributes, plus a few joined strings). `tests/jsdom/m39_no_codes.js` scans every tab for "HL:" text. Forex text is unchanged, since `mkName(x)` is `x` for every non-perp market.
- **Why candles were missing (not confirmed from here):** the cloud can't reach either price source, and his diagnostic output hasn't come in. This change removes the likely causes: slow sequential first loads, an old server still answering, and no reason shown.

## T-54 · Price history kept on his Mac, so Replay goes back on 1m, 5m and 15m (M40, 23 Dec 2026)
- **Asked by Tarun:** "i cant market replay on 15m 5m chart. , istorical data, on both forex and perps , dont know how much have you downloaded , you may use a local storage for it if you want", then "even on 1m" (23 Dec).
- **Why it ran out:** forex had 14 days of 5m and 15m in the cBot's files (not exported since 11 Dec) plus the live feed's window (1m 3 days); perps had 1 day of 1m, 7 days of 5m and 21 days of 15m in the server's memory.
- **Decision: a local candle store** (`marketdata/candle_store.py`), two SQLite files in `~/TradingCharts/history`, next to the price files:
  - `forex.db`, written by the cTrader live feed: every candle it gets (1m, 5m, 15m; UTC seconds, prices in 1/100000 as cTrader sends them). In the background, one request at a time and only when nothing else waits, it fills back 1m 30 days, 5m 180 days and 15m 365 days (or as far as cTrader has: 10 days without candles = the end). After a pause it fills the hole since the newest candle kept. `live_bars.json`, `live.json` and `trades.json` are unchanged.
  - `perps.db`, written by Market Desk's server for each perp opened on the chart in the last 30 days, from the source the chart uses (T-53): crypto from Binance back to the same 30/180/365 days, other perps Hyperliquid's latest 5000 candles per timeframe (1m about 3.5 days, 5m 17 days, 15m 52 days, 1H 208 days). Caught up every hour; it reads only while that source's request budget is less than half used, so the chart comes first. A perp shown from its cTrader twin's files (Nasdaq 100, S&P 500, gold, WTI, FX) gets the twin's forex history instead.
  - The stores only grow. Size: forex about 40 MB after the first fill, about 200 MB a year; a perp about 25 MB a year.
- **App (M40):** `GET /api/history?sym=` answers a market's kept candles (1m 30 days, 5m 180 days, 15m a year, perps' 1H and up longer). The chart adds them to what it already loads: older candles before the first one (forex 1H and 4H get the older 15m candles, built as the app builds them), newer ones after the last (as live candles are added). The loaded candles themselves are untouched, so the chart opens on the same candles; Replay and scrolling have more to go back to. Read once per market, again every 5 minutes. Off the Mac app, nothing changes.
- **Update on the Mac:** the live feed is its own program: it needs its update command as well as the install command.
- **Not checked from here:** cTrader's real depth and span limits for 1m (taken as 3.5 days per request, the fake server enforces it) and Binance's and Hyperliquid's real answers (the cloud can't reach them). A refused request shows in the live feed's log as "Candle store: …".

## T-55 · A perp is shown once only when it is the same contract (M41, 23 Dec 2026)
- **Found by** the perps work after M39: a Brent perp he keeps (`xyz:BRENTOIL`) had no row in the grouped Markets card (M38) unless it was on the chart. M38 hid any perp whose `mkTw` (the twin used for news and session rules) is one of his markets, and Brent's twin is USOIL, though Brent charts from its own prices.
- **Decision:** the card hides a perp only when M39's `pvCt` says it is the same contract and charts from his own files (Nasdaq 100, S&P 500, Dow, gold, WTI, the FX pairs). Brent now has its own row under Commodities, beside his WTI. News and rules still follow `mkTw`, unchanged. Tarun: "Merge PR 35 too" (23 Dec).
- **Checks:** tests/jsdom/m38_watchlist.js D4 (fails before M41, passes after), 29/29; m35_perps, m36_perps_markets, m37_every_tab, m39_sources, m39_no_codes, m40_history, csslint pass.

## T-56 · Every market can be added from every tab (M42, 23 Dec 2026)
- **Asked by Tarun:** "why dont we have all these markets on other tabs too ?" (23 Dec). Before this, the other tabs showed his 12 markets plus only the perps he had starred in the Chart tab's list.
- **One Add markets panel:** a + on the Week tab's and the Calendar's Markets columns, and "+ Add markets" on the Journal, open the same panel: a search box (symbol or full name) and every market, his own and every perp, in the Markets card's groups (Indices, Commodities, Crypto, Stocks, Forex, More), with the shared icons and no company names. His markets read "In your list". Add puts a perp in his list (`sfpPerps`, the same list as the stars on the Chart tab), so it shows on the Week, Calendar, Journal, Insights, the Chart tab's Markets card and the Studies board's Week drawer at once; Added takes it out again. The list keeps at most 30 perps, as before; at 30 the panel says so and Add is off.
- **Why a panel and not every market listed on every tab:** the perps list has a few hundred markets. Listed on the Journal or the Week tab, they would bury his own, and each listed market loads its prices. The Week and Calendar Markets columns keep their order (picks first), since that order is what those tabs are for.
- **Type groups:** the Journal's market tiles sit under type headers, and the Insights market filter uses the same groups (optgroups), whenever more than one type is there. Stocks that aren't in his prop firm's list go under More, as in All perps.
- **Reused, not rebuilt:** the panel uses the Markets card's groups, search and names (`WL_G`, `wlGroup`, `wlMatch`, `wlName`) and the perps list's types and search (`pvType`, `pvMatch`). The Journal's own-symbol field is unchanged ("+ Your own symbol").
- **Unchanged:** the Chart tab (its Markets card already lists every market), the Studies board's layout, the Review tab (it lists positions, not markets), forex charts and prices.
- **Checks:** tests/jsdom/m42_everywhere.js 36/36. m37_every_tab now takes out the M42 additions before comparing with the M36 build (71/71).

## T-57 · Years of history on every timeframe, without lag (M43, 23 Dec 2026)
- **Asked by Tarun:** "i want more data atleast like 50 years of data for all of them whenever possible , accross all the timeframes i have", "Find out way also such that there must be no lag at all", "Do all the fixes and then give me install at last" (23 Dec).
- **How far back (each as far as its source holds, up to):** 1H, 4H and D 50 years; 15m 10 years; 5m 5 years; 1m 2 years. 1m and 5m are capped for disk.
  - Forex, indices, gold and oil: the cTrader live feed now also keeps 1H, 4H and D (cTrader's own candles; store only, `live_bars.json` unchanged) and fills back D first, then 4H, 1H, 15m, 1m, 5m, one request at a time when nothing else waits (about 1,200 requests a symbol, a few hours for all 13). How far cTrader really goes back can't be seen from here; the feed's log says "Candle store: <market> <tf> goes back to <date>" where it ends. The twin perps (Nasdaq 100, S&P 500, gold, WTI, FX) use the same.
  - Crypto perps: Binance, the same targets, back to each pair's first day (BTC since 2019).
  - Stock and other perps: Hyperliquid serves only its latest 5000 candles of each timeframe (1m about 3.5 days … D 13 years), then the store grows.
  - Not added: Dukascopy (free forex 1m back to 2003). Its terms for automated downloads weren't checked, and a second forex source would mix prices; it can be a later back-fill-only source if he wants it.
- **Disk:** about 50 MB a forex symbol once filled (about 650 MB for his 13), growing about 200 MB a year; about 80 MB a crypto perp that's been opened. Measured on made-up data: 1.5 million candles of one symbol = 58 MB.
- **No lag (M43):** the store is indexed by market, timeframe and time. Only the Chart tab's market reads history. A chart opens with the newest 5000 kept candles of each timeframe added to what it already loads; as the view comes within 1500 candles of the oldest one held, the next 20000 older are read and put in front (`GET /api/history?sym=&tf=&before=`), up to 100000 a timeframe in the chart. Replay holds the last 30000 candles before its point and a step forward appends the candle instead of redrawing them all. Back-fill reads only when the live feed has nothing waiting (cTrader) or under half the request budget (perps).
- **Measured** (headless Chrome 131, 1440×900, EURUSD with 1.5 million made-up candles kept, M41 vs M43, two runs each): opening the Chart tab about 0.8–1.3 s both; timeframe switch 74–204 ms → 74–116 ms; scrolling back: M41 stopped at 30 days of 1m, M43 adds 20000 candles in 0.2–0.6 s each time, with one frame of 56–159 ms as they go in (growing with the candles held); Replay step on 1m (median / 95th percentile, including the next frame) 62–66 / 114–116 ms → 45–60 / 83–110 ms with three times the candles loaded; memory 40 MB → 13–28 MB.
- **Not changed:** the candles loaded from his files and the live feed; other tabs load as before M40.

## T-58 · Chart tab interactions like TradingView's desktop app (CI1–CI4, 23 Dec 2026)
- **Asked by Tarun (23 Dec):** a chart right-click menu, a symbol search dialog and drawing selection (handles, axis highlights, floating toolbar, drawing right-click menu), built by a lead plus three parallel subagents, merged into `feat/chart-interactions`, one PR he reviews. Then: "yep, go ahead … the chart shouldnt lag at all … do all the quality checks and it should be practical and ready to use for a trader."
- **He approved the plan's eight points with "yep". The lead's reading:**
  1. The coder builds the shared pieces (CI1), so the rule that the lead never writes code stands.
  2. Rule 7 is lifted for this work only: symbol search and chart alerts are now in scope. The other out-of-scope items (indicators, chart type, layout buttons, redo, avatar …) stay out.
  3. Drawings may gain **optional, additive** stored fields: hidden, visual order, timeframes it shows on, line style, line width, text, template name, and fill colour (`fc`, added 23 Dec at CI4 so line and fill colour can differ, as Tarun asked). Stored geometry (times, prices) and existing fields are unchanged. A drawing without the new fields looks and behaves exactly as before. This replaces the M11 deferral of per-drawing show/hide.
  - New storage, all additive and written only on a user action: `settings/chart` keys `alerts`, `chartTpl` (chart templates) and `drwTpl` (drawing templates); localStorage `mdVLock` (locked vertical line) and `mdSymRecent` (recent symbols).
  4. Alerts are stored price lines (per symbol, in `settings/chart`), drawn on the chart. No notification and no server or monitor change.
  5. The plain letters that already do something on the chart (f, and l/s for positions) keep doing it, and so do the Option+letter drawing tools (⌥F, ⌥H, ⌥T, ⌥J, ⌥V). Any other plain letter typed over the chart opens symbol search with that letter. (Corrected 23 Dec after review: the drawing tools are Option+letter, not plain letters.)
  6. "Remove N indicators" counts the ICT and Zones overlays that are on. It turns them off, and ⌘Z or Layers turns them back on.
  7. Direction is never suggested: the menu always offers both a sell and a buy at the cursor's price. "Limit" or "stop" only says where the price sits against the last price. Each item places a **planned** position with the existing risk reward tool. No order is sent and no broker API is called.
  8. Four milestones, one stop: Tarun reviews them all at the PR.
- **Known limit, accepted by the lead (CI4 review):** after a drag, a stored point maps back to the screen within about ±1.9 px of the release pixel on the time axis (up to 3.2 px for a clone, which is two round trips). This comes from Lightweight Charts 4.1.3: its screen-to-time and time-to-screen conversions are not exact inverses. Existing drawings show the same error on main, and CI2 adds none of its own. Removing it would mean changing the protected LWC workarounds (`lgX`), so it is recorded here, not counted as passing the 0.00 px rule. Stored values equal the engine's own mapping of the release pixel exactly.
- **Added requirement: no lag.** The chart must be as fast as before. Nothing new may run on each frame, or on a pointer move, while no drawing is selected and no menu is open. Pointer work runs once per frame. A before/after benchmark (pan, zoom, crosshair, drag) must show no slowdown beyond measurement noise.
- **Later the same day (23 Dec), Tarun:** "go ahead, and do it yourself autonoumsly, i will be out for a while", then "When the pull request is ready and all tests pass, merge it into main yourself, then give me the install command." This replaces the brief's "do not merge it yourself": he approves pushing `feat/chart-interactions`, opening the PR and merging it into `main`, **only** once the full suite and the lag benchmark pass and the reviewer approves. If anything fails, the lead leaves the PR open and reports instead of merging.
- **Named, not numbered (23 Dec, integration):** parallel work on main kept taking milestone numbers and decision numbers (M36 to M43, T-50 to T-57: perps, grouped Markets card, price history, every market from every tab, years of history), so this work is named **CI1 to CI4** (CI = chart interactions: CI1 shared pieces, CI2 chart menu, CI3 symbol search, CI4 drawing selection) and this decision is **T-58**, the last number at the time. Main's own files, markers and decisions keep their numbers. Main's decisions that bind this work: T-51 (no company names, one icon set), T-52 (the Markets card groups), T-53 (`mkName`: no raw codes on screen; every market printed as text in our menus, dialogs, search rows, table view, toasts, alert labels and the object tree goes through it), T-55 (a perp that is the same contract as one of his markets is shown once, as his market).
- **Final review fixes (24 Dec):** a chart template stores and loads only the chart-appearance keys (`ict`, `zones`, `posFill`); drawing defaults (`drw`), drawing templates (`drwTpl`), alerts and saved templates are never part of one.
- **Not tested:** Not tested on the actual Mac, live cTrader or live perp prices; test data in jsdom and headless Chrome only.
- **Lag trade-off accepted by Tarun (24 Dec):** "go ahead merge now and give me install command", after he was told the one open gate. On test data in headless Chrome, dragging a selected rectangle on a plain chart costs about 13.6% more script time than main (limit 10%). The cause is the 8 resize handles and the axis highlights redrawn on each drag frame. Frames stayed at 16.7 ms (60 fps), with no long tasks. Every other lag check passes, including a drag with alerts on screen (−10%). A follow-up will cut the handle markup and the style recalculations. The cost is recorded as a known limit, not as a pass.

## T-59 · The Studies board edits on double-click, copies, groups and arranges (SB1, 24 Dec 2026)
- **Asked by Tarun:** "i cant edit text after double clicking, it always creates a new note, for all tools also i need copy paste features", then features from Apple Freeform's picture bar and Arrange popover, "also add group together feature too" (24 Dec).
- **Decision:**
  - Double-clicking an item edits it; double-clicking empty board space still makes a sticky.
  - ⌘C, ⌘X and ⌘V for every item type and across boards.
  - ⌘G and ⇧⌘G group and ungroup (optional `g` field on items).
  - An Arrange popover for 2 or more selected items: align ×6, distribute ×2, group and ungroup.
  - A picture bar: Replace, non-destructive Crop with Reset crop (optional crop fields), and Preview.
  - Everything is undoable and saved; old boards load unchanged.
- **Named SB1, not numbered:** parallel sessions take M numbers.
- **Limits:**
  - Arrows have no text.
  - A grouped picture has no picture bar until it is ungrouped.
  - Replace drops the picture's caption and crop.
  - Resizing a group doesn't scale font sizes or pen widths.
- **Tested** with jsdom and headless Chrome on test data (sb1 85/85, m34_board 49/49). Not tested on the actual Mac. Tarun approved merging after the lead's own check, without a separate reviewer, to save usage.

## T-60 · The Markets column is resized by dragging, and hides when dragged closed (WL1, 24 Dec 2026)
- **Asked by Tarun:** the collapsible market watch "dragrable and resizable with mouse", like TradingView's watchlist, then "i mean all tabs", and "there is no minimum size it can completely hide when dragged beyond a limit" (24 Dec).
- **Decision:**
  - On the Chart, Week and Calendar tabs, dragging the edge of the Markets column resizes it. All three tabs share one width (`sfpWlW`, new key), and a tab with no saved width keeps its old default.
  - There is no minimum width. Below 60 px the column hides completely and only the grab edge stays. Double-click restores the width.
  - Widest is half the window, keeping the chart at least 480 px and the Calendar list at least 560 px.
  - From 320 px, Chart rows also show the absolute change, worked out from the same prices as the percentage.
  - It is off on narrow windows where columns stack.
- **Tested** with jsdom and headless Chrome on test data (wl1 46/46 and 19/19). The lag bench passes. Not tested on the actual Mac. Tarun approved the merge.

## CP1 · Chart pictures in the Claude connector, off until Tarun switches them on (24 Dec 2026)
- **Asked by Tarun:** a tool in the Market Desk connector that sends him pictures of his charts with his zones (passed on from his market-watcher chat, 24 Dec). Asked whether to build it into the cloud-server kit or right after Sunday's move as its own PR, he answered "Do whatever you want", so it is its own PR, separate from the kit.
- **Decision:**
  - New tool `get_chart_picture` (symbol, timeframe, optional `drawing_id`) answers with an MCP image of the app's own Chart tab, drawn by Market Desk itself in a headless Chromium (Playwright), not a second chart drawing.
  - The picture browser is read-only: every save the page tries is answered locally and never reaches the app; no other site is reachable; a fresh profile each time, so his open window doesn't change.
  - Off by default. Playwright and Chromium live in `~/.market-desk-connector/` (`connector/setup_chart_pictures.sh`), never in the connector's own Python, which stays standard library only. While off, `tools/list` is unchanged, so Sunday's move is unaffected.
  - Code sits in new files (`connector/chart_picture.py`, `connector/chart_pictures.py`); `market_desk_mcp.py` only gains the switch, the tool hook and image answers.
  - On the cloud server it installs through the kit's optional step `server/extras/chart-pictures.sh` (`MD_EXTRAS=chart-pictures`), as the connector's own user; installing never switches it on.
- **Named CP1, not numbered:** parallel sessions take M numbers.
- **Limits:** one picture at a time, 75 seconds at most; Market Desk must be running on the same machine; the first picture after a restart is slower while Chromium starts.
- **Tested** with unit tests and a stand-in for the browser (connector 48/48, including 15 new). **Not tested with a real browser**: the cloud sandbox where it was built has no Chromium, so the first real picture is the setup script's test on the server.

## PL1 · The Claude connector lists every perp (list_perps), version 1.3.0 (25 Dec 2026)
- **Asked by Tarun:** "Add the list tool" (25 Dec), after a weekly high and low scan could only cover the 41 busiest perps because the connector answers only for a market it is named.
- **Decision:**
  - New read-only tool `list_perps`: every perp in the market list the app itself reads (Hyperliquid's own crypto market and every builder market), with id, name, ticker, group, venue, price, 24h change, 24h traded volume, whether Tradeify offers it, and `charted_from` when the chart draws it from a cTrader market's files.
  - Optional filters: group, minimum 24h volume, search words, Tradeify only; sort by volume (default), name or group; 200 at a time with an offset for the next page, so one answer stays a reasonable size.
  - It uses the same `perp_get("markets")` as name lookups: Market Desk's server while it is open, else `marketdata/` directly. One market-list read per call, cached by `marketdata` for 30 seconds, so it adds no load on Hyperliquid's request budget.
  - This branch also merges `claude/connector-weekly` (weekly candles in `get_candles`, 1.2.0), which runs on the Mac but was never merged into `main`; without it the cloud server would deploy 1.1.0 and lose `1w`.
- **Tested** with unit tests on made-up perps (connector 56/56, 7 new). **Not tested against live Hyperliquid**: the cloud sandbox where it was built can't reach api.hyperliquid.xyz.

## WD1 · Remove a market from the Markets column on every tab (25 Dec 2026)
- **Asked by Tarun:** "At week tab there is no option to delete markets, once you add, this way the list keeps on gettijg longer and longer, there is also a delete button i want to add this accross all tabs in marketwatchlist", with a picture of a watchlist row whose change column turns into a bin on hover (25 Dec). Then "You test and merge it and give me install command".
- **Decision:**
  - A bin shows at the right end of every row of his markets in the Markets column of the Chart, Week and Calendar tabs, on hover or keyboard focus, covering the change (Chart, Week) or the star (Calendar). The Delete key on a focused row does the same. Calendar's "All markets" row has none.
  - It removes the market from his list the same way the Journal's existing Remove does: his own markets leave `settings/app` `assets`, a perp leaves `sfpPerps`. Plans, trades, zones, drawings and watches are not touched, so adding the market back brings them back.
  - No confirmation question, as in his picture; instead an Undo note shows for 8 seconds and puts the market back in its place.
  - Removing the market on the chart moves the chart to the next market on the list. Removing the market the Calendar is filtered on goes back to All markets.
  - His last own market can't be removed: an empty list would bring back the default twelve.
- **Named WD1, not numbered:** parallel sessions take M numbers.
- **Tested** with jsdom on test data (wd1_remove 33/33; csslint pass; m35 34/34, m36 15/15, m38 29/29, m42 36/36, week_timeline 97/97, ci3 98/98). wl1_resize (3 lines) and m37_every_tab (2 lines) check that a tab's HTML is the same as before their own milestone; those lines now differ only by the bins, which a strip-and-compare of all 7 tabs confirmed. **Not tested in a real browser** (the hover look): the cloud sandbox can't download a browser. Not tested on the actual Mac. Tarun asked for the merge after testing.

## WF1 undone · No flags on the Markets rows (25 Dec 2026)
- **Asked by Tarun:** "undo the flag" (25 Dec), after WF1 (PR 43, merge `6f9c982`) went into main.
- **Decision:** PR 43 is reverted; `app/market-desk.html` is back to the WD1 build (`c48a6a0f…`), so the delete button stays. A `sfpFlags` key left in a browser by the flag build is no longer read by anything and is harmless.

## T-61 · Side and bottom panels resize by drag; plain L and S open symbol search (PN1 + KS1, 25 Dec 2026)
- **Asked by Tarun:** "can you do the same for all panels", with width adjustable "just like trading view". Then, about L and S: "pressing any key on keyboard allows me to search open that market on charts tab, this is the feature we build previously". Approval: "test and merge it yourself and give me the install command" (25 Dec).
- **PN1:**
  - The Chart right panel and bottom panel (vertical), the Week right column and the Calendar right column resize by dragging their edge.
  - Each panel has one size shared across tabs (`sfpRpW`, `sfpBpH`, new keys).
  - There is no minimum: a panel hides completely below about 60 px, and double-click restores it. The chart keeps at least 480 px of width and 240 px of height, and the Calendar list keeps at least 560 px.
- **KS1:**
  - Plain `l` and `s` no longer pick the long and short risk-reward tools; they open symbol search like every other letter.
  - `f` is still page-owned. The toolbar buttons and Option+Shift B/S are unchanged.
  - This changes T-58's "f, l, s are page-owned" to "f is page-owned".
- **Checks (adaptive, layout-level, approved 24 Dec):**
  - Rebased on main `a5f3601` (WD1). pn1 48/48 and 21/21 browser, ks1 11/11, wd1 33/33, ci3 98/98, wl1 46/46.
  - **Bench not a clean pass:** two 5-run benches each failed one script-time line, a different line each time (crosshair +14.6 ms, then drag +26.5 ms). p95 frame time and long tasks were unchanged in every run, and the per-run values of both builds overlap. The lead reads this as noise and accepts it.
  - The lead rebuilt the app from main and the SHA matched (`f957626b…`). Not tested on the actual Mac.

## T-62 · Claude's connector reads the whole chart (CA1, 27 Dec 2026)
- **Asked by Tarun:** put Market Desk on the cloud so Claude Duet can be his trading assistant, with full access to the charts. Read-only: "I will draw on charts", and the Watch stays as it is. Approval: "okay merge and deploy" (27 Dec).
- **Decision:**
  - New read-only tool `get_chart_state(symbol, timeframe)`, connector 1.4.0. It returns every drawing (positions with R, lots and outcome), alert lines, ICT levels, session rules, ranges, Market Context and Today's Focus.
  - The values are read from the running app in the chart-pictures headless browser, through the app's new read-only `mdState()` (`ca1_state.py`). Nothing is re-computed in Python, so session rules are identical to the screen.
  - The tool is behind the same switch as chart pictures.
  - This also fixes `get_chart_picture`'s ready check: it always timed out, because `EX` and `S` aren't page globals.
- **Review fixes:**
  - A missing, errored or stale news calendar now reports news rules as "not checked", never "clear".
  - A manual exit has no close time.
  - Truncation drops the oldest entries first.
- **Checks (full):**
  - Reviewer CHANGES NEEDED, then fixed and spot-checked by the lead.
  - Connector 65 OK, server 19/19.
  - Real Chrome vs the rendered page 15/15 with a good, a stale and a missing calendar.
  - ci4 250/250, m28 33/33, csslint pass.
  - Not tested yet under real Playwright on the server, on the actual Mac, or from a Claude client.
- **Known limits:**
  - ICT and Layers ticks are stored per browser, so the app's defaults are reported.
  - No London or New York high/low (the app computes none).
  - The server cannot reach the Nasdaq earnings calendar.

## T-63 · Server kit fixes found while going live (SK2, 27 Dec 2026)
- **Source:** the first real setup on Tarun's server (DigitalOcean Bangalore, 2 GB, Ubuntu 24.04), done by the lead with Tarun's go-ahead: "you may finish the job yourself on auto mode and also go for few additional required job … all by yourself" (27 Dec).
- **Found and fixed:**
  1. `copy-from-mac.sh` refused the copy: on the Mac, a read-only open of a `.backup` copy of the WAL-mode price databases fails. The lead reproduced it; `verify_copy.py` now opens with `immutable=1` and a quoted path. Nothing was put in place before the fix, as designed.
  2. Chart pictures failed to install: `libatomic1` was missing. It is now installed by `extras/chart-pictures.sh`.
  3. The health and backup timers were enabled but never started until a reboot. They are now `enable --now`.
  4. `mdesk crash-test` aborted on systemd 255 (`systemctl kill` errors on auxiliary processes). It now kills only the main process and carries on. The lead's manual run showed every service comes back by itself in 5–30 s.
- **Checks:** tests/server 23/23, tests/connector 65 OK. Real-server effect verified by the lead after deploy.

## T-64 (27 Dec 2026): CL2, price history on the cloud server; connector 1.4.1
- **Source:** found by the lead in the server QA Tarun asked for ("run a test simulation and quality check"), done under "you may finish the job yourself on auto mode and also go for few additional required job"; Tarun: "okay, merge and deploy when it's done".
- **Problem:** the data_live price files end 11 Dec. Opened at the cloud address the chart read no kept history (`hsOn()` allowed only 127.0.0.1/localhost), and the connector's get_candles merged only the files and the live feed: both showed a hole 11–24 Dec.
- **Fix:** history whenever Market Desk's own server serves the page (`window.SFP_LOCAL`, set only by the shim; verified on the server's page). `hsBridge()` reads older 1m/5m/15m pages (max 5 each) until they meet the files; the newest page is re-read hourly. get_candles merges GET /api/history the same way (files, kept candles outside them, live on top); without the app, as before. App SHA 0175aeed… → 78643c53698eace9….
- **Review:** APPROVE. Accepted low limits: a tab not re-read for more than ~3.5 trading days of 1m keeps an interior hole until reload; the bridge stops at HS_MAX (~70 trading days of stale files); connector 4H/D after the files is built from the newest 20000 15m candles. Only the Chart tab reads kept history (unchanged since M43). The root cause, nothing refreshing data_live, is not fixed here.
- **Checks:** tests/connector 69 OK; server 23, marketdata 47, mac_app 14; jsdom cl2_history 18/18 (base 12/18), m40 30/30, m43 20/20; reviewer's own chart-vs-connector comparison: 0 missing / extra / different.

## T-65 (27 Dec 2026): SK3, the deploy gate's Caddy line
- **Source:** seen in the CL2 deploy output ("ok   caddy: not set up yet" while Caddy was running); Tarun: "go ahead and build wahtever you can".
- **Change:** wording only. The deploy gate still leaves Caddy out on purpose (a Caddy fault unrelated to a new version must not roll a good deploy back); its line now says "caddy: checked by mdesk status". Lighter checks: tests/server 25 OK, lead read the diff.

## T-66 (28 Dec 2026): RR2, the long / short tool like TradingView's
- **Source:** Tarun's screenshots (24 Dec) and "go ahead and build wahtever you can"; Tarun, 28 Dec: "yes to both, merge and deploy" (to the two questions below).
- **What:** on hover or selection, Target and Stop labels (distance, %, ticks, Amount) and a centre box (Open/Closed PnL, Qty in lots, Risk/reward ratio); handles at target, entry and stop plus a right-edge width handle; price-axis highlights and a time-axis band while selected; the floating toolbar gets target and stop fill colours. An unselected, unhovered position draws byte-identical to before. dkOutcome / dkRiskUsd / dkLots are unchanged; Amount and Qty come from the existing risk settings and are left out when there is no risk in $; the box's PnL is risk $ × dkOutcome's R (the loaded candles' last close), so it always agrees with the R tag. App SHA 78643c53… → 3cc08f045b20dff4….
- **Schema (Tarun's OK, question 1):** three new optional fields on stored positions, `te` (width end time), `tfc` and `sfc` (target and stop fill colours), written only by a user action. No existing field changes; journal.html and older builds ignore and keep them. A `te` not after `t` (e.g. after a rollback moved `t`) is ignored.
- **Lag (Tarun's OK, question 2):** chart_bench `--extra position` (a position selected) fails one line, crosshair script +20–31%. p95 frame unchanged, no new long tasks, every other line passes; the plain run passes. Diagnosis, confirmed by the reviewer's move counter: the new, smaller toolbar covers less of the bench's sweep path, so the chart receives 111 pointer moves against 66; the toolbar-hidden control passes. Recorded as a FAIL accepted by Tarun, not as a pass.
- **Review:** CHANGES NEEDED (a width drag reset the stored result; the PnL and R tag could disagree; stale `te`; magnet snapping on a sideways entry drag; minor items), all fixed; re-review APPROVE. Tests: rr2_position 75/75, rr2_browser 20/20, m28_rr 33/33, ci1–ci4 / pn1 / wl1 browser tests pass, unit suites OK; older jsdom tests fail identically on main.

## T-67 (29 Dec 2026): SV1, use the server app only; the Mac as backup
- **Source:** Tarun: "the market desk app on my mac and server are different and both of them dont sync … what is the relevant solution"; the lead recommended server-only with the Mac as backup; Tarun: "okay , i think you should build the change to", "go ahead", and on 29 Dec, to merge, push and deploy: "yep , go ahead , if it isnt harmfull".
- **Data check (29 Dec, through both connectors):** week plan, journal, USOIL and ZEC zones and Watches are the same. Only the Mac has the AMD zones drawn 27 and 29 Dec, and the server still has an AMD zone deleted on the Mac, so the Mac's copy is the newer one and is copied once to the server.
- **What:** `server/copy-from-mac.sh --no-history` (copies records, not price history); `mac-app/use-server.sh <url>` / `--off` (the launchers open the server; asks before disabling the Mac's live feed, zone monitor, connector and public link, and records what it disabled so `--off` restores it); `mac-app/pull-backup.sh` (downloads the server's newest backup, keeps 14; `--install-daily` adds a 23:30 LaunchAgent). Nothing runs until Tarun runs these himself.
- **Checks (lighter: scripts, not app code):** tests/mac_app 27 OK, tests/server 28 OK, rerun by the lead; the lead read every delete and launchctl line (fixed paths only). Evidence: tests with stand-ins for ssh/scp/launchctl; not yet run on the real Mac or server.

## T-68 (29 Dec 2026): SK4, the doctor's Nasdaq check
- **Source:** Tarun: "go ahead and fix the earnings calendar"; to push and deploy: "yep go ahead".
- **Diagnosis (lead, on the server):** the earnings calendar was never broken. The app's own request (urllib, the app's User-Agent, Accept: application/json) gets HTTP 200 from Nasdaq in 0.1 s, and the server's file had every one of Nasdaq's 4 large-company earnings for the next 14 days (`[0, false]` in the log means nothing new). Only `mdesk doctor` failed: it asked Nasdaq for "/" with another User-Agent, which Nasdaq never answers from a server (curl: HTTP/1.1 timeout, HTTP/2 INTERNAL_ERROR).
- **Change:** the doctor's Nasdaq check sends the app's request (API path, same headers); a test keeps the two equal. Other checks unchanged. Lighter checks: tests/server 29 OK (rerun by the lead), tests/mac_app 27 OK; lead read the diff.

## T-69 (31 Dec 2026): DH1, deep history for perps on the server
- **Source:** Tarun: "no chart i checked has deep histroy , amd , ada , eth , sol everyhthing , fix it , it is bugging me"; to push and deploy: "yep , go ahead".
- **Diagnosis (coder, headless Chrome on the server; confirmed by the lead's store and API reads):** forex, BTC and SOL page back correctly (M43 and CL2 work). 124 of 134 kept perps had no candles: the perps back-fill read coins in opened order, each with up to two years of 1m, so later coins (ETH, ADA) waited hours, and `/api/history` answered empty while the page re-asked only after about 2 minutes. All 134 were marked opened on the server from 10:39 UTC on 31 Dec (cause not found).
- **Fix:** the perp the chart reads (browser `Sec-Fetch-Site: same-origin`, not the connector) is filled first, then perps never read, then the rest in turn; only reads that add candles count; empty or failed answers are left 1 h / 10 min; a dormant coin stops after 15m, 1H and D answer empty; a new perp's first read is 5000 candles per timeframe and leaves 300 request weight for another chart; Binance back-fill pages are 5000 candles; `/api/history` waits up to 8 s for a new perp's first candles (at most 4 held). No stored value or schema changes; app page unchanged (3cc08f04…). The Mac gets the same changes (shared code).
- **Review:** CHANGES NEEDED twice (focused or empty coins could starve the back-fill; connector reads took the focus and could be held 8 s; the chart's own budget; dormant coins lost D; build-log retry time), all fixed; re-review approved the code. Tests: marketdata 62, server 29, mac_app 27, connector 69, monitor 33, rerun by the lead; tests/perf/dh1_browser.py fails on 8039b57 and passes on the fix; reviewer's starvation probes 10/10. Real Binance from the Mac: 15m and 1H within 8 s in 6 of 6 opens.
- **Limits:** stock perps (xyz:GOOGL, xyz:AMD) stay at Hyperliquid's newest 5000 candles per timeframe: the contracts are new. Deep stock history needs another source (open; Tarun left the choice to the lead).

## T-70 (31 Dec 2026): DH2/DH3, missing timeframes first, and each source keeps going
- **Source:** found by the lead after the DH1 deploy: ETH on the server had years of 1m/5m/15m (from the old code) but no 1H, 4H or D, waiting behind fine back-fill. Tarun: "wait for the reviewer, then deploy the safer one".
- **Change (marketdata/candle_store.py only):** any kept perp's timeframe with nothing stored is read first (the chart's perp before all); back-fill goes D → 4H → 1H → 15m → 5m → 1m; a full source no longer ends the pass, and while the chart's perp is filling the other source gets one perp or 3 s at a time; a missing timeframe that failed 4 times since it last succeeded (about a 30 min outage; 429 never counts) waits its turn; /api/history holds for every missing timeframe. No stored value or schema change; in-memory state only.
- **Review:** DH2 (1b832e2) APPROVE with low findings; their fixes (b0c44eb) had two HIGH regressions (the chart's perp waited for the other source's whole list; always-failing perps could starve a source); fixed in DH3 (3a050c8), APPROVE, and the reviewer chose DH3 over DH2 as the safer head. Probes (fake sources, 130 empty perps): unopened ETH's D in the first pass (DH1: 129 min); a chart perp gets all six timeframes in 21 s (Binance, slow reads) / 69 s (Hyperliquid), about 3-6 s slower than DH2, deepest history about 25% later on slow reads; always-failing perps 10/10. Suites: marketdata 78, server 29, mac_app 27, connector 69, monitor 33, rerun by the lead; dh1_browser.py passes.
- **Not tested before deploy:** real Binance/Hyperliquid, the server's read speed, the Mac.
