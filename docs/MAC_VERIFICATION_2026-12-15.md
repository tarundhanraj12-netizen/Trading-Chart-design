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

## Test artifact (approved by Tarun 15 Dec 07:56 IST)
- Slug `6095e2e6-c221-42e1-8299-f59209dd0423`, "SFP Journal TEST (Mac verification)", private.
- Files: index.html = candidate `e371b8db…` byte-identical; calendar.json `c3bbc7ed…`.
- Capabilities = production's: db (owner), desktop, sample images, user. Contract 0.2.99.
- Production artifact `1860610f…` not touched (declaration read only).

## A. Artifact runtime (L2)
| ID | Result | Evidence |
|---|---|---|
| A1–A13 | Pending | |
