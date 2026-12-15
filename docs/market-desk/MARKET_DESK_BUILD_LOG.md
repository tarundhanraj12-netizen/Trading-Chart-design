# Market Desk build log

Evidence levels, always kept separate:
- **cloud mockup:** generated design boards in Claude's cloud browser
- **cloud application:** the app running in Claude's cloud browser on test data
- **actual Mac:** the app on Tarun's Mac with real files
- **live cTrader:** the feed on Tarun's real account, compared with cTrader

## M0: working copy (authorised by Tarun 15 Dec 10:14 IST)
| Check | Result | Level |
|---|---|---|
| `app/market-desk.html` created with `cp -p app/journal.html` | done | — |
| Byte comparison (`cmp`) | **identical** | — |
| SHA-256 `app/market-desk.html` | `e371b8dbf8d6c6bcdac853db3d32e54665112f826c1bc5f04d79da3620b7cb04` = source | — |
| SHA-256 `app/journal.html` (unchanged) | `e371b8db…` | — |
| Baselines unchanged | `890332de…`, `304eec7d…` | — |
| All 9 tabs, nav collapse/expand, calendar fold, reload | pass, 0 page errors (`m0_tabs.txt`) | cloud application |
| Drawing/position placement oracle: US500 + EURUSD × 15m/1H/D × load, zoom+pan, resize, panels, Focus, Replay, reload | **0.00 px** max error everywhere, 0 page errors (`m0_e2e.txt`) | cloud application |
| Actual Mac | not tested | — |
| Live cTrader | not tested | — |

Production artifact not touched. No other file changed.

## Decisions A–J (Tarun, 15 Dec ~10:20 IST): all recommendations approved
| | Decision |
|---|---|
| A | F0 approved (spec, mockups, plan M0–M16, M6 8-state matrix) |
| B | U11 left-column collapse: **included** |
| C | ICT opening-time verticals: **meet 3:1** (α .40 → .81) |
| D | CBDR/ASIA/FLOUT box outline: **decorative** (1.12:1, equal to the fill) |
| E | Box watermark: **decorative** (1.26:1, unchanged) |
| F | Other U5 changes approved (fills matched to today, Zones blue labels `#5B8CFF`, stop fill .27) |
| G | U4 paint-time light ink for stored colours below 3:1 (data unchanged) |
| H | First launch: all panels open; each remembers its state |
| I | Acceptance size 1440×900 |
| J | Fill strength on dark = today's |

**Pace (Tarun):** one step at a time, carefully. Each step is pushed to GitHub with evidence for ChatGPT's review, and stops for Tarun's OK before the next.
