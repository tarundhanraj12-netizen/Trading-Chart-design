# Mac verification: the authority for tomorrow's session

**Candidate under test:** `app/journal.html`, SHA-256 `e371b8dbf8d6c6bcdac853db3d32e54665112f826c1bc5f04d79da3620b7cb04`, commit `4c6d7e3`.

**Rollback builds:** `baselines/journal-primary-before-ux-890332de.html` (`890332de…`) and `baselines/journal-stage3b-approved.html` (`304eec7d…`).

**Production, never touched:** the live artifact `1860610f…` (version `1796990986-d0e5`), its database (Tarun's real journal), and the Mac's local `~/SFP Journal/Local App/index.html`.

## Evidence levels: every result says which one it reached
| Level | Meaning |
|---|---|
| **L0 Browser simulation** | Claude's cloud workspace: headless Chrome, local-app build, synthetic journal, a copy of the CSVs, a fake cTrader server. Everything reported so far is L0. |
| **L1 Local Mac** | The local app (`server.py` + `shim.js`) on Tarun's Mac with real files. |
| **L2 Artifact runtime** | The installed Claude app on the Mac: artifact database + `desk.fs`. A **separate private test artifact** with an empty database. |
| **L3 Real cTrader** | The Open API program connected to Tarun's real account, its candles compared with cTrader's own chart. |

A pass at one level is never reported as a pass at a higher level.

## Rules for the session
- **Changes:** no code changes during verification. A failure is recorded with steps, a screenshot and a diagnosis first; code changes only after Tarun approves a fix. The candidate's SHA-256 is checked at the start and end.
- **Approvals:** nothing is published without Tarun's explicit approval in chat: the test artifact, and anything in production.
- **Credentials:** Tarun types his Open API credentials only into the setup window on his Mac. Claude never sees them, asks for them or stores them.
- **Results:** each test gets **Passed**, **Failed**, **Not tested** or **Blocked** (with the reason), plus its evidence: a screenshot, a log line or a file hash.

## 0. Before anything runs: production protection
| ID | Step | Why |
|---|---|---|
| P1 | Back up on the Mac with timestamps: `~/SFP Journal/local-journal/journal-data.json`, `~/SFP Journal/backups/`, `~/SFP Journal/Local App/index.html`, `~/TradingCharts/live/`. Record the sha256 of each. | Rollback and proof that nothing changed. |
| P2 | **Test artifact file access:** read-only on `~/TradingCharts`; read-write **only** on a new `~/SFP Journal Test` (not `~/SFP Journal`). Set the test app's folder setting to `~/SFP Journal Test` before using any save, backup or chart-image action. | **Found in code review:** on first load with file access, the app makes an automatic backup when none is recorded. A fresh test database has none, so with the default folder it would write `~/SFP Journal/backups/sfp-journal-<today>.json` holding the **empty** test journal. That would **overwrite today's real backup** if one exists. Chart-image saves also write under the folder setting. |
| P3 | **Local-app test:** run a **second** `server.py` on another port, with its data path pointed at a copy of `journal-data.json` in `~/SFP Journal Test/`. Don't open `preview.html` against the real local journal. | The local runtime writes straight to `journal-data.json`. |
| P4 | At the end, re-check the sha256 of every P1 file except the live files. They must be unchanged. | Proof of no production writes. |

## A. Artifact runtime (L2): private test artifact, empty database
**Publish plan, waiting for approval:**
- **Files:** a new private artifact holding `index.html` (the candidate, byte-identical) and `calendar.json` (the 11 Dec copy, `c3bbc7ed…`).
- **Capabilities:** database (fresh), desktop file access as in P2, plus whatever else the live app declares that the candidate uses. Checked with `describe_capabilities` at publish time, **without reading production data**.
- **Install:** Tarun installs it on the Mac as a second app.

| ID | Test | Pass condition |
|---|---|---|
| A1 | Launch; all 9 tabs open | No error banners or console errors; empty-journal states are sensible. |
| A2 | `desk.fs` read | The Chart tab loads every asset's `data_live` CSVs. A missing file shows the in-chart message. |
| A3 | Live files read | The badge shows ● Live while a feed writes `~/TradingCharts/live/live.json`, and "Offline · last HH:MM:SS" about 15 s after it stops. |
| A4 | **Drawings persist** | Make one of each tool on EURUSD 15m. Reload → quit → relaunch → **Mac restart** → all there, same places (compare screenshots). |
| A5 | **Drawing recovery** | Delete one and ⌘Z; "Remove all" and ⌘Z. Both restored, and still there after a relaunch. |
| A6 | **Chart settings persist** | Line/fill opacity, "Use as default", ICT/Zones/Positions strength, price-scale Manual, menu collapsed, Panels state. Survive a relaunch and a restart. |
| A7 | Positions | Draw a long, edit SL/TP, relaunch. Insights and Review show it. |
| A8 | **App update** | Publish a second version of the *test* artifact (same file, label changed). Data from A4–A7 survives the update. |
| A9 | Timeframes | 1m (empty-state message unless the feed runs), 5m, 15m, 1H, 4H, D, W, M: candles, drawings in place, Replay on each. |
| A10 | Layout | Full screen, ~1400, ~1180, half screen; menu collapsed and expanded; Focus on/off restores the layout; Layers menu; Panels; drawing bar placement. |
| A11 | Performance | Timeframe switch, pan and zoom feel instant with real data volumes. Note any stutter with its asset/TF. |
| A12 | **Failure recovery** | (a) Rename one CSV → message → rename back + ↻ → recovers. (b) Stop the feed → Offline. (c) Mac sleep 5 min → wake → the feed resumes and the chart catches up. (d) Quit while dragging a drawing → relaunch → no corrupted drawing. |
| A13 | Folder safety | After A1–A12, `~/SFP Journal` (real) unchanged (P4). Writes went only to `~/SFP Journal Test`. |

## B. Local Mac app (L1), against a data copy (P3)
| ID | Test | Pass condition |
|---|---|---|
| B1 | Build `preview.html` from the candidate (`local-app/build_local.py`); serve it from the second server | Opens; all tabs. |
| B2 | A2–A7, A9–A12 as above, local storage | The same pass conditions. Data is in the copy only. |
| B3 | Server restart while the app is open | The app reconnects or shows a clear error; no data loss. |

## C. Real cTrader Open API (L3): separate, after A/B
| ID | Test | Pass condition |
|---|---|---|
| C1 | Tarun runs `Set up cTrader Live Feed.command` and types the credentials himself | They are saved in `~/.sfp-openapi/` (mode 600); the LaunchAgent starts. |
| C2 | `~/TradingCharts/live/live_feed.log` | App and account auth OK; **all 13 symbols found** (SpotCrude, NAS100, USDX, US500, US30 are assumptions); digits read; no errors. |
| C3 | M1 history | About 1440 one-minute candles per symbol; no rate-limit errors. |
| C4 | **Candle comparison** | EURUSD and US500, 10 sampled minutes each for 1m, 5m and 15m: open/high/low/close and New York time match cTrader's chart. Screenshot pairs. |
| C5 | Live updates | The last candle in the app moves with cTrader for 5 minutes; the bid matches within a tick. |
| C6 | Recovery | Kill the program (KeepAlive restarts it); network off/on; Mac sleep/wake; token refresh (if it can be forced). The feed resumes; no gaps in `live_bars.json`, or gaps refilled. |
| C7 | Only now | 1m can be called operational in the log. |

## Release-readiness report (filled in after the session)
| Area | Passed | Failed | Not tested | Blocked | Evidence |
|---|---|---|---|---|---|
| Production protection (P) | | | | | |
| Artifact runtime (A) | | | | | |
| Local Mac (B) | | | | | |
| Real cTrader (C) | | | | | |
