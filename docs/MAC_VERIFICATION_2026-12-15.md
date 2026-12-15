# Mac verification: 15 Dec 2026 (live log)

Candidate: `app/journal.html` SHA-256 `e371b8db…` (unchanged at start). Mac: iMac (x64), Claude desktop 19.9903.1, folders `~/TradingCharts` and `~/SFP Journal` connected.

## P. Production protection
| ID | Result | Evidence |
|---|---|---|
| P1 | **Passed** | Backup folder `~/SFP Journal/backups/2026-12-15 before mac-verification/` (journal-data.json, Local App index/preview, all earlier backups, live/). Hashes in `P1-sha256.txt` there. journal-data `4871af2d…`, Local App index `ba3a5a69…`, sfp-journal-2026-12-14.json `bdb4d2e8…`. |
| P2 | **Partly**, limitation | The app asks for `full-access` (whole disk); folder scoping can't be enforced by the platform. Mitigation without code change: the test DB's `settings/app` was pre-set to `{folder:"~/SFP Journal Test", lastBackup:"2026-12-14"}` before first launch, so (a) all saves/backups target the test folder, (b) no automatic backup on first load (the code backs up only when lastBackup is missing or > 6 days old). Read-only on TradingCharts relies on app behaviour. |
| P3 | Pending | |
| P4 | Pending (end of session) | |

## Findings before tests
1. **Chart data stale:** newest `data_live` candles 2026-12-11 07:25 ET; this morning's daily_update logged "Nothing new from cTrader". The cBot export hasn't run since 11 Dec. Affects A3/A9 freshness, not layout/drawing tests.
2. **Mac `openapi/live_feed.py` is not the repo version** (Mac `3a585ec7…`, repo `067d7459…` with M1). Swap needed before C, with approval.
3. No feed running: `live/live.json` last written 2026-12-11 12:58.
4. Confirmed in code: with the default folder, first load with file access and no lastBackup would write `~/SFP Journal/backups/sfp-journal-<NY date>.json`. NY date was 14 Dec, so it would have overwritten the real 14 Dec backup. Prevented by the P2 seed.

## Investigation: stale data and the two feed programs (files read only, nothing changed)
**Stale `data_live`: cause is upstream of the journal, not a pipeline bug.**
- The JournalExporter cBot (runs inside cTrader) last finished an export at `feed/feed_done.txt` = 2026-12-11 12:28:52 UTC (13 symbols). Its 1-second live writer last wrote `live/live.json` at 12:58 UTC the same day.
- `daily_update.py` runs every 10 minutes and works as designed: it compares `feed/feed_done.txt` with `data_live/.last_build` and logs "Nothing new from cTrader since the last run" (log lines 13–15 Dec).
- So cTrader with the cBot has not been running (or the cBot is stopped) since 11 Dec 18:28 IST; 12–13 Dec was also the weekend.
- Mac `JournalExporter.cs` = repo `cbot/JournalExporter.cs` (`5b01c3c0…`, identical).
- **To fix:** Tarun starts cTrader and the JournalExporter cBot. No code change.

**Open API program: Mac and repo differ, Mac program never run.**
- Mac `~/TradingCharts/openapi/live_feed.py` `3a585ec7…` is the 14 Dec morning version: M5 + M15 only (`M5, M15 = 5, 7`; no M1/`bar1`/`m1`).
- Repo `live-feed/live_feed.py` `067d7459…` (commit f9c4dff, reliability pass) adds M1 history and `bar1`. The app's 1m timeframe needs it.
- `~/TradingCharts/live/live_feed.log` does not exist, so the Open API program has **never run** on the Mac (setup not done). C1–C7 are entirely untested.
- **Not replaced.** Waiting for Tarun's approval to copy the repo version to the Mac before section C.

## Test artifact (approved by Tarun 15 Dec 07:56 IST)
- Slug `6095e2e6-c221-42e1-8299-f59209dd0423`, "SFP Journal TEST (Mac verification)", private.
- Files: index.html = candidate `e371b8db…` byte-identical; calendar.json `c3bbc7ed…`.
- Capabilities = production's: db (owner), desktop, sample images, user. Contract 0.2.99.
- Production artifact `1860610f…` not touched (declaration read only).

## A. Artifact runtime (L2)
| ID | Result | Evidence |
|---|---|---|
| A1–A13 | Pending | |
