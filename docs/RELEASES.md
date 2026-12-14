# Builds: known-good record and rollback path

A build replaces another only after it is verified. Each entry has its commit, SHA-256, test record and evidence level (see `MAC_RUNTIME_CHECKLIST.md`):
- **L0:** browser simulation
- **L1:** local Mac
- **L2:** artifact runtime
- **L3:** real cTrader

| Build | File | SHA-256 | Commit | Tests | Level reached | Status |
|---|---|---|---|---|---|---|
| Live 11 Dec | published artifact `1860610f…` v`1796990986-d0e5` | `e4f8bdb15141049f9b02c8aeea994a645b23650b510f883775e26cf816d6e955` | not in repo | used in production since 11 Dec | L2 (in use) | **Production. Known good.** |
| Stage 3B approved | `baselines/journal-stage3b-approved.html` | `304eec7d1fe1f8210dbd1e7f939056c269e73c98bbeb5b3eecf794180611d870` | `9c6402d` | full regression, MARKET_DESK_LOG | L0 | Frozen baseline. Has the left-edge placement bug. |
| Primary before UX | `baselines/journal-primary-before-ux-890332de.html` | `890332de8a6134ac542cc7e7262b4df15d8f00e557683cfb0a3cbc0c1a366e4e` | `d87e49f` | full regression + e2e, MARKET_DESK_LOG "Reliability pass" | L0 | Rollback for the UX pass. |
| **Primary (candidate for Mac verification)** | `app/journal.html` | `e371b8dbf8d6c6bcdac853db3d32e54665112f826c1bc5f04d79da3620b7cb04` | `4c6d7e3` | full regression + e2e, MARKET_DESK_LOG "UX refinement pass" | L0 | **Frozen until verified.** |

## Rollback
- **Code:** `git checkout <commit> -- app/journal.html`, or copy the baseline file. Check its SHA-256 against this table.
- **Production:** never changed without approval. If a future publish goes wrong, republish the backed-up live `index.html` (`e4f8bdb1…`) and `calendar.json` (`c3bbc7ed…`), kept in Claude's workspace (`stage0/`) and to be copied to the Mac.
- **Data:**
  - Journal: the app's backups in `~/SFP Journal/backups/`, plus the timestamped copies taken in checklist step P1.
  - Drawings and chart settings: not covered by a separate backup yet (TECH_DEBT #12).
