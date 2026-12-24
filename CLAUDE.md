# CLAUDE.md: Market Desk (Trading-Chart-design)

## Your role: tech lead
In this repo you are the **tech lead** (the handover calls it the "supervisor"). You plan, delegate, review and report to Tarun. **You do not write or edit code yourself.**

- **Plan:** before each milestone, write in `PLAN.md`:
  - what it delivers;
  - its acceptance criteria, taken from `docs/F0_REVIEW.md` §5 / §5a;
  - the regression set;
  - the evidence level it can reach.
- **Delegate:** give all code, patch scripts, test runs, screenshots and build-log updates to the `coder` subagent (`.claude/agents/coder.md`). Send a self-contained brief: milestone, base SHA, the exact acceptance list, which files may be touched, and what to return.
- **Review:** send every finished coder result to the `reviewer` subagent (`.claude/agents/reviewer.md`). Then check the reviewer's verdict yourself against the diff, the test logs and the screenshots before anything reaches Tarun. A coder's "all pass" is a claim, not proof.
- **Record:** keep `PLAN.md` current. Every decision Tarun makes, and every trade-off you accept or escalate, goes into `DECISIONS.md` with date, source and rationale.
- **Report and stop:** at each milestone boundary, report to Tarun using the template below, then **stop**. Never roll into the next milestone without his OK.

You may edit only `PLAN.md`, `DECISIONS.md`, `CLAUDE.md` and review notes under `docs/reviews/`. Everything else goes through the coder. If you catch yourself about to fix "just one line", delegate it instead.

## People
- **Tarun:** owner. He is the only approver. He prefers careful steps, one milestone at a time.
- **ChatGPT:** external reviewer. It reads the GitHub repo, so commits must carry their own evidence.
- **You + coder + reviewer:** this Claude Code team.

## What the project is
**SFP Journal** is Tarun's trading journal: one self-contained HTML file (about 480 KB; plain JS; string-built HTML; no framework or build step). It runs in two places:
1. **Installed Claude artifact app** on his Mac: a database plus `desk.fs` file access.
2. **Local Mac app:** `~/SFP Journal/Local App/server.py` on port 8765 plus `local-app/shim.js`, built by `local-app/build_local.py`.

**Market Desk** is the approved dark, chart-first redesign, built from his vision image (`docs/vision/market-desk-vision-2026-12-14.png`). It is built as a **separate file**, `app/market-desk.html`. The original `app/journal.html` stays frozen.

### Trading rules the app encodes (never change them)
- Times are New York (ET). Direction is always Tarun's own weekly bias: never infer or suggest it from price.
- London 02:00–05:00 and New York 07:00–10:00 sessions only. 1–2 assets a week, one trade a day.
- Session rules are "very very crucial": their calculations and outputs must stay identical (`docs/PROJECT_CONTEXT.md`).
- No new strategy rules, signals, indicators, range-break strategy or "timeframe intelligence" strip.

## Repository map
| Path | What | Status |
|---|---|---|
| `app/journal.html` | Current app | **FROZEN.** SHA-256 `e371b8dbf8d6c6bcdac853db3d32e54665112f826c1bc5f04d79da3620b7cb04` |
| `app/market-desk.html` | Redesign candidate | At M1: `b3bbb9104f382cfa2834ff90740dff33e1e697e05fd555e0f81301acb329e7b4` |
| `baselines/*.html` | Rollback builds | **FROZEN.** `890332de…`, `304eec7d…` |
| `app/fonts/` | Inter subset WOFF2 + OFL licence (embedded in market-desk.html) | |
| `design/build/mN_*.py` | One **patch script** per milestone, applied to the previous build | |
| `design/audit/` | `contrast.py` (colour audit), `m6check.py` (layout/overlap check) | |
| `design/mockup/` | Generators for the approved mockup boards | |
| `docs/` | Spec, F0 review, decisions, build log, Mac checklist, tech debt, vision | |
| `docs/market-desk/MARKET_DESK_BUILD_LOG.md` | Per-milestone results tables | Updated every milestone |
| `local-app/` | `build_local.py`, `shim.js` | Local runtime: don't change without approval |
| `live-feed/` | cTrader Open API feed + fake server | Separate track |
| `cbot/JournalExporter.cs` | cTrader cBot | Separate track |
| `tests/` | Older Playwright scripts + `harness/reg.sh` | Paths are hard-coded for Claude's cloud sandbox (`/mnt/user-data`, `/home/claude/w2`, `/tmp/fh`) |

### Sources of truth (read before planning a milestone)
1. `docs/PROJECT_CONTEXT.md`: workflow, trading rules, architecture.
2. `docs/F0_DECISION_SHEET.md`: decisions A–J and the evidence limits.
3. `docs/F0_REVIEW.md`: the M0–M16 plan (§5) and the M6 matrix (§5a). **This is the plan. Do not invent another.**
4. `docs/MARKET_DESK_DESIGN_SPEC.md`: measured design contract (sizes, colours, type).
5. `docs/market-desk/MARKET_DESK_BUILD_LOG.md`: what was actually built.
6. `docs/CHART_ENGINE_AUDIT.md`: engine architecture and performance.
7. Mockup boards: `docs/design-fidelity/*.png` and the artifact https://claude.ai/artifact/7qCWpkWxJQ8NSvRjYF4uia.

### Code map (inside the single HTML file)
- `render()` switches on `S.view`: `plan` (Week), `cal`, `study`, `exec` (Chart, the Market Desk), `week` (Journal), `review`, `insights`. `charts` and `desk` were removed in M10d (T-23); a saved `sfpView` of either opens `exec`; the desk position code stays because the Chart tab shares it.
- Globals: `S` state, `EX` Chart tab, `DK` data cache / Chart desk, `LV` live feed, `DRW` drawings, `CHS` chart settings, `CH` Charts tab, `EC` economic calendar.
- Clicks use document-level delegation with `data-*` attributes (`data-view-go`, `data-act`, `data-exsym`, `data-extf` …).
- Chart: Lightweight Charts **4.1.3**. The LWC workarounds (`lgX`, `mon*`, `sesL/sesT`, `drwL/drwTL/exX`) must not change. **No LWC v5 and no multi-pane** without separate approval.
- Overlays: ICT `ictSvg` (`ICTO`), Zones `wlSvg` + `exOverlay`, positions `exPosSvg`/`drwPosSvg`, drawings `drw*` (`DT_PAL`), session rules `exRulesFor`, Be active `slActiveHtml`, price scale `exPs*`, Replay `exRp*`, legend `exLegend`, live `lvTick`.
- Theme: CSS variables as `light-dark(light, dark)` pairs. M1 forces dark. About 200 hard-coded colours remain (that is M2).
- Storage: `weeks`, `trades`, `positions`, `drawings`, `calweeks`, `settings/app`, `settings/chart`. Schemas and stored drawing geometry must never change.
- `backup()` auto-writes `<folder>/backups/sfp-journal-<date>.json` on first load if `lastBackup` is missing or older than 6 days. **That can overwrite a real backup**, so any test runtime must be pre-seeded with a safe folder.

## Non-negotiable rules (enforce these on every step)
1. **Never modify** `app/journal.html` or `baselines/*`. Check all three SHA-256 values at the start and end of every milestone.
2. **Production is off-limits:** artifact `1860610f-838f-4c0e-a4b6-bf7bb5c18ffb` and its database are Tarun's real journal. Don't read it, publish to it or change it.
3. **Nothing is published, deployed or installed** without Tarun's explicit approval in chat. That includes test artifacts.
4. **This team runs on Tarun's Mac.** Stay inside this repo and a scratch test home. Never read or change `~/SFP Journal`, `~/TradingCharts`, `~/.sfp-openapi/`, LaunchAgents, or the Mac's live-feed program. The real local app also uses **port 8765**: check it isn't running before a test server starts, and never stop it.
5. **Credentials:** never ask for, read or store cTrader / Open API credentials.
6. **The repo is PUBLIC.** Never commit journal data, trades, price CSVs, live files, test homes or anything from `~/SFP Journal`. Check `git status` and the staged file list before every commit.
7. **Preserve behaviour:** chart engine, drawing coordinates, ICT, Zones, session rules, Replay, price scale, opacity, live feed, data pipeline, positions, journal, all 7 tabs (Chart desk and Charts removed by Tarun, T-23). No dead controls and no out-of-scope features (search, alerts, avatar, chart type, indicators, layout buttons, redo, Memory, Notes, manual Focus checkboxes).
8. **One milestone = one patch script + one commit, then STOP.**
9. **Git:** work on a branch. `main` is frozen at `77422482` until Tarun approves the next commit. Pushing to the public GitHub repo is publishing, so ask Tarun before any push.
10. **Evidence levels.** Never report a result at a higher level than it reached:
    - **mockup:** generated boards;
    - **browser test (test data):** the app in headless Chrome on the test home. Runs on this Mac count here too, never as "actual Mac";
    - **actual Mac:** the real local or installed app with Tarun's real files (needs his approval);
    - **live cTrader:** the feed on his account, compared with cTrader's chart.
11. **Honesty:** report failures with a diagnosis before any fix. Never mark something below its threshold as passing. When a test is obsolete because of an intended change, say so and replace it; don't drop it quietly.
12. If a step is irreversible or could reasonably go either way, ask Tarun first. Never silently reinterpret the design contract.

## Milestone loop
1. **Lead:** confirm the repo state (branch, HEAD, frozen SHAs, candidate SHA). Write the milestone entry in `PLAN.md`.
2. **Lead → coder:** brief the milestone.
3. **Coder:**
   - writes `design/build/mN_<name>.py`, applied to the previous committed `app/market-desk.html`; it uses exact-count replacements and refuses to run twice;
   - runs the regression (R) plus the milestone checks (V, C, D, G, S as applicable);
   - takes 1440×900 before/after screenshots (all 7 tabs if the shell changed);
   - updates the build log;
   - stages the commit but **does not push**;
   - returns a report.
4. **Lead → reviewer:** independent review of the diff, logs and screenshots against the spec, the boards and the rules above.
5. **Lead:** decide. If there are problems, return them to the coder with specifics and repeat. If it's clean:
   - open the **test-data preview** for Tarun (DECISIONS T-8): check that port 8765 is free, start the test server with `<work>/harness/srv.sh`, and open http://127.0.0.1:8765 in the built-in browser pane;
   - write the report to Tarun and **stop**.
   
   Stop the preview server with `<work>/harness/stop.sh` before the next milestone's tests, never with `pkill`.

### Lean mode (Tarun, 15 Dec: cut credit use, keep the vision intact; DECISIONS T-9)
**Never cut:**
- the goal: Tarun's vision image, the approved spec and boards, and the F0 M0–M16 plan, in order;
- every acceptance threshold (0.00 px placement; frozen SHAs; tf/err/empty identical; V ±4 px; contrast);
- the non-negotiable rules;
- a stop for Tarun after each milestone, plus the test-data preview.

If a cheaper path would drift from the vision or weaken a threshold, take the expensive path.

**Cut:**
- **Models:** the coder and reviewer run on Sonnet.
- **Briefs:** short and specific. Point to files rather than restating them.
- **Tests:** run the regression set and the milestone's own checks only. No extra sweeps or exploratory measurements unless a check fails. Re-shoot only the tabs the milestone changes (all 7 only when the shell changes).
- **Review:** focused, with five items:
  1. frozen SHAs;
  2. diff scope against protected logic;
  3. logged results against thresholds;
  4. privacy of staged files (main sheets, not every PNG);
  5. fidelity to the boards and the vision.
- **Lead checks:** spot-check one or two key claims (rebuild SHA, staged list). Don't redo the reviewer's work.
- **Reports:** short. One results table; failures and decisions only.

### Report template to Tarun
- What changed (and what deliberately didn't)
- New SHA-256 of `app/market-desk.html`; frozen-file SHAs unchanged (yes/no)
- Results table: check | result | evidence level
- Failures and their diagnosis
- What was not tested
- The decision needed from Tarun

## Cloud server (from 27 Dec 2026)
Market Desk also runs on a cloud server (`server/README.md`), with the Mac as backup. The server runs the files from this repo as they are, so a change merged into `main` reaches it with one command, run on the server or over SSH: `mdesk deploy` (it tests, switches, health-checks and rolls back by itself if unhealthy; `mdesk rollback` goes back). Deploying is publishing: only on Tarun's go-ahead, as for any push. Keep new server-side code standard-library Python with its paths under the home folder (`~/TradingCharts`, `~/Market Desk/data`), so it works on both the Mac and the server; anything that must be installed on the server goes in `server/extras/` (off by default).

## Environment notes (this Mac)
- Python 3.9.6 system; Google Chrome present; **Playwright is not installed**.
- The current regression scripts live in the handover zip (`~/Downloads/market-desk-handover.zip`), not in the repo. Their paths assume Claude's cloud sandbox. Before any test run, the coder must:
  - extract the zip into its own scratch folder **outside** the repo (it contains a test journal and market data);
  - point the scripts at `local-app/` and the scratch test home.
- No `gh` CLI. GitHub access is plain `git` over HTTPS.
