# Technical debt and risk register

Open items that could affect trust in the charts, the journal or the data. Each one is closed only with evidence.

Severity:
- **H**: could mislead a trading decision or lose data
- **M**: wrong or confusing, but visible
- **L**: polish

| # | Item | Sev | Status | Notes |
|---|---|---|---|---|
| 1 | **Nothing since 11 Dec has run in the installed Mac app**: database, `desk.fs`, `settings/chart` persistence, real data volumes. | H | Open | Mac verification A/B. |
| 2 | **Open API program never connected to real cTrader.** Symbol names SpotCrude / NAS100 / USDX / US500 / US30 assumed; digits, M1 history depth, rate limits, reconnect, sleep, token refresh untested; candles not compared with cTrader. | H | Open | Mac verification C. 1m is **not operational** until C passes. |
| 3 | **A test install could overwrite a real backup.** With a fresh database and file access on `~/SFP Journal`, the app's first-load auto-backup writes `backups/sfp-journal-<today>.json` with an empty journal, replacing today's real file. | H | Open: avoided by procedure | Checklist P2: scope the test app's file access to `~/SFP Journal Test`. A code-level guard (never overwrite a backup with an emptier one) is a candidate fix, **needing approval**. |
| 4 | **D/W/M placement change**: a point placed on D in an older version (stored at 00:00) now shows about ⅓ candle right on D. | M | Open | How many such drawings exist in the real data is unknown. Count them read-only during verification, from the **test** copy only. |
| 5 | **DST changeover weeks and holiday sessions** not tested. ET is stored as wall-clock UTC seconds. | M | Open | Need a DST/holiday test data set. |
| 6 | **CME daily open treated as 17:00** like FX (matches the existing daily candles). The 17:00–18:00 gap has no candles. | L | Accepted for now | |
| 7 | **Chart library quirk.** LWC 4.1.3 `logicalToCoordinate` returns 0 for fractional logicals and `coordinateToLogical` returns integers. Worked around (`lgX`, `monL`/`sesL`), not removed. | M | Mitigated | Any new code must use `lgX` / `drwL`, never `logicalToCoordinate` directly. The e2e oracle test catches regressions. |
| 8 | **One ~320 KB HTML file** with global state and string-built UI. A change in one area can break another. | M | Open | Mitigated by the regression suite (`tests/harness/reg.sh`, `reg2.sh`, `e2e.py`). |
| 9 | **Tests are not automated.** They are tied to Claude's workspace paths (`/tmp/fh`, `/tmp/t`); no CI. | M | Open | A one-command runner, later. |
| 10 | **1m history is about 24 h only**, from the live feed; there is no 1m file. | L | By design | Documented in the app's empty state. |
| 11 | **No visible data-freshness warning** when the cBot CSV export is stale or has gaps (only the live feed has a badge). | M | Open | Not a feature to add now; listed so it isn't forgotten. |
| 12 | **The journal backup does not cover positions, drawings, chart settings or calendar weeks.** Confirmed in code: `backup()` writes only `settings/app`, `weeks` and `trades`. **Long/short positions are journal trades that Insights and Review read; they are in no backup.** | **H** | Open | Report only; a fix needs approval. Until then, the P1 copies are the only backup of positions and drawings for the local app. The artifact database has none outside the artifact. |
| 13 | Tests used **synthetic data**: fake feed candles, flat weekend bars, test drawings and positions. | M | Known | No L0 result counts as a real-data pass. |
| 14 | **Insights/Review with real positions data** not re-checked since the drawing engine landed. | M | Open | A7. |
| 15 | UX: the toolbar wraps to 2 rows under about 1000 px of chart area; legend notes truncate. | L | Accepted | Product Finish milestone. |
| 16 | **Calendar (M10c): `.el-main` sets `container-type:inline-size; container-name:elc`, but no `@container elc` rule uses it.** Unused containment on the Calendar's centre column. | L | Open | Found in the M10c review; logged in M10d (16 Dec). Remove, or use it, in a later Calendar pass; no visible effect today. |
| 17 | **Calendar (M10c): 35 unscoped `.ec-*` rules at the top of the stylesheet** (`.ec-top` … `.ec-tb`, 28 classes) belong to the Calendar before M10c; the reading list renders none of these classes, so they are dead CSS. | L | Open | Found in the M10c review; logged in M10d (16 Dec). Removing them is a CSS-only cleanup for a later pass (`csslint.js` would need to allow it). |
