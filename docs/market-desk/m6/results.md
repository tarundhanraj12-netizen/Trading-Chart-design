# M6 results: independent collapse (browser test, test data)

Candidate `app/market-desk.html` SHA-256 `4d38161e5d827d585225943c2488bbd0209ebf0769016c168597bbdcc1a52f52`. Viewport 1440x928 = 28 px Mac drag strip + 1440x900 app area (as M5). Evidence level: **browser test (test data)**, Chrome via Playwright on the Mac; not the real app.

## Plot sizes (T1; LWC paneSize, excluding scales; limit +-4 px)

| L R B | board | expected | app US500 | delta | app EURUSD | delta | T1 |
|---|---|---|---|---|---|---|---|
| 0 0 0 | Desk-1440 | 796x554 | 800x554 | +4 x +0 | 794x554 | -2 x +0 | pass |
| 0 0 1 | Desk-1440-collapsed | 796x708 | 800x708 | +4 x +0 | 794x708 | -2 x +0 | pass |
| 0 1 0 | Desk-1440-right | 1046x554 | 1050x554 | +4 x +0 | 1044x554 | -2 x +0 | pass |
| 0 1 1 | Desk-1440-both | 1046x708 | 1050x708 | +4 x +0 | 1044x708 | -2 x +0 | pass |
| 1 0 0 | U11-left | 952x554 | 956x554 | +4 x +0 | 950x554 | -2 x +0 | pass |
| 1 0 1 | U11-left-bottom | 952x708 | 956x708 | +4 x +0 | 950x708 | -2 x +0 | pass |
| 1 1 0 | U11-left-right | 1202x554 | 1206x554 | +4 x +0 | 1200x554 | -2 x +0 | pass |
| 1 1 1 | U11-all | 1202x708 | 1206x708 | +4 x +0 | 1200x708 | -2 x +0 | pass |

Widths are +4 on US500 (the same +4 as M5: LWC's auto price-scale width is 64 here, 68 on the board); EURUSD is -2. Heights are exact.

## T1-T8 in the 8 states (each state: US500 and EURUSD; 15m + one rotated timeframe 5m/1H/D/W/M, 4 combinations)

| L R B | T1 plot | T2 resize/candles | T3 e2e 0.00 px (+resize) | T4 reload | T5 overlap/clip | T6 drawing bar | T7 Focus | T8 tooltips |
|---|---|---|---|---|---|---|---|---|
| 0 0 0 | pass | pass | pass | pass | pass | pass | pass | n/a (no strip) |
| 0 0 1 | pass | pass | pass | pass | pass | pass | pass | n/a (no strip) |
| 0 1 0 | pass | pass | pass | pass | pass | pass | pass | pass |
| 0 1 1 | pass | pass | pass | pass | pass | pass | pass | pass |
| 1 0 0 | pass | pass | pass | pass | pass | pass | pass | pass |
| 1 0 1 | pass | pass | pass | pass | pass | pass | pass | pass |
| 1 1 0 | pass | pass | pass | pass | pass | pass | pass | pass |
| 1 1 1 | pass | pass | pass | pass | pass | pass | pass | pass |

Combinations per state, in order: 000: US500 m15, US500 m5, EURUSD m15, EURUSD d1; 001: US500 m15, US500 mo1, EURUSD m15, EURUSD h1; 010: US500 m15, US500 w1, EURUSD m15, EURUSD m5; 011: US500 m15, US500 d1, EURUSD m15, EURUSD mo1; 100: US500 m15, US500 h1, EURUSD m15, EURUSD w1; 101: US500 m15, US500 m5, EURUSD m15, EURUSD d1; 110: US500 m15, US500 mo1, EURUSD m15, EURUSD h1; 111: US500 m15, US500 w1, EURUSD m15, EURUSD m5.

Stored drawings and positions byte-identical before and after the whole matrix: **True**. Page errors: none.

T3 counts: every combination checked at least 6 drawing/position endpoints (minimum shown in the JSON), worst error 0.00 px at load and after a window resize to 1180x760 and back.

## Order independence S1-S5

| Test | Result |
|---|---|
| S1 36 paths from all open: collapse L,R,B in 6 orders then expand in 6 orders | 216 steps, **0 failures**; flags, plot (T1), T5 at every step; T3 0.00 px at every step (min endpoints checked 19, refits 0); stored drawings identical: True; page errors none |
| S2 36 paths from all collapsed (expand then collapse) | 216 steps, **0 failures**; flags, plot (T1), T5 at every step; T3 0.00 px at every step (min endpoints checked 18, refits 0); stored drawings identical: True; page errors none |
| S3 200 seeded toggles (seed 20261215) | 200 steps, **0 failures**; T1/T5 every step, T3 every 10th; final state [1, 0, 1], reload: flags and plot [956, 708] pass (T4); stored identical: True |
| S4 Replay running | toggled L,R,B,L,R,B during Replay: same replay bar and replay UI kept at every step, plot per state, T3 0.00 px: True |
| S4 drawing selected | selection (e2eA_US500) and the drawing bar survive all 6 toggles: True |
| S4 mid-drag | pointer held down on a drawing, panel toggled with the pointer still down (L, R via `]`, B, L, R, B): drag continued and completed in all 6; no drag state left; numbers valid; stored copy equals memory; T3 0.00 px afterwards. **Note:** the drawing ends under the pointer in the new layout, so its time shifts by the width change (the same as dragging any chart object while the chart moves); not cancelled, not corrupted |
| S5 toggle, change timeframe/asset, toggle back | for L, R and B: EURUSD 1H, US500 D, EURUSD 15m, then back: 12 state/plot/T5 checks, T3 0.00 px on every new asset/timeframe: **0 failures** |

## Regression set R, G, V (compared with the M5 run `m5_cand`)
tf, err, empty, mdtabs (51/51), test_draw, s2, s3, s3a, s3b, s3c, smoke1, shots: output identical to M5. e2e: 0.00 px everywhere, only `ready_ms` differs. s2b_m5 and v3_m5: identical except layout-dependent numbers (s2b Focus `from` 779.63 vs 776.42 because the right panel now starts as a 40 px strip instead of being absent; v3 random id). G geometry dumps byte-identical to M5; stored drawings identical. V/Focus (`layout.py`) identical to M5.

## Limitations
- Native OS tooltips are not part of the DOM: T8 proves that every strip control has a `title`, that no tooltip element exists over the chart and that a drawing can be started at once.
- Narrow-window rules (spec 7) are not implemented (need state logic); deferred to M16.
- Tests ran at 1440x900 (plus a 1180x760 resize for T3). Test data only; not the real Mac app.
