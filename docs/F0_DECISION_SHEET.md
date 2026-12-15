# F0 decision sheet (15 Dec 2026)

Status: **F0 complete and awaiting Tarun's decision.**
- No implementation has started (no M0).
- `app/journal.html` `e371b8db…` and both baselines are unchanged.
- Production is untouched.

Full detail: `docs/F0_REVIEW.md` (rev 4) and `docs/MARKET_DESK_DESIGN_SPEC.md`. Mockups: https://claude.ai/artifact/7qCWpkWxJQ8NSvRjYF4uia

## What the evidence is (and isn't)
| Level | What was checked | Where | Status |
|---|---|---|---|
| **L0 mockup** | The generated mockup boards rendered in headless Chrome at 1440×900 / 1920×1080, measuring for all 8 panel states: chart plot size, region overlaps, clipping, strip element bounds, text sizes and contrast (from computed styles), target sizes, presence of tooltips | Claude's cloud browser | Done. `design/audit/m6check.json`, `docs/design-fidelity/eight-states.png`, `strip-zoom.png` |
| **L0 viewer** | All 14 boards opened full size in the real artifact viewer: they render, with no page errors | Claude's cloud copy of the viewer | Done |
| **Calculation** | U5/U4 contrast values: blending arithmetic on the colour literals in the code | `design/audit/contrast.py` / `.json` | Done (maths, not a visual test) |
| **Not tested** | Anything in the app itself: the redesign doesn't exist yet. M6 tests T1–T8 and S1–S5 are a **plan**. | — | **Not tested** |
| **Not tested** | Tooltip behaviour (hover timing, pointer pass-through). Only the presence of tooltips was checked. | — | **Not tested** (M6 T8) |
| **Not tested** | Rendering on your Mac: the Claude desktop app, Retina scaling, the bundled Inter font | — | **Not tested** (M16) |
| **Mac (separate track)** | P1 production backup + hashes done on the Mac. A1–A13, B1–B3 and C1–C7 for the current build: **not started**, waiting for the test folder and app install. | Your Mac | P1 passed; the rest pending |

Nothing above is described as passed unless it was run.

## Decisions A–J
| | Decision | Recommendation | Trade-off | Needs your explicit yes |
|---|---|---|---|---|
| **A** | Approve F0: spec, mockups, plan M0–M16, M6 8-state matrix | Approve | It starts a new file (`app/market-desk.html`) and many review stops; the current app stays untouched | **Yes**: this authorises M0 only, then phase by phase |
| **B** | U11 left-column collapse (56 px strip) | Include | +156 px chart width (up to 108% of today's area). The strip is dense: 11 assets at 1440 with 7 px spare; a 12th scrolls; codes are 9.5 px | **Yes** |
| **C** | U5 I7: ICT opening-time verticals | Meet 3:1 (opacity .40 → .81) | Clearly visible session markers, but stronger than today's faint look | **Yes** |
| **D** | U5 I9: CBDR/ASIA/FLOUT box outline | Keep decorative (1.12:1, equal to the fill) | Below the 3:1 line threshold by decision; a 3:1 outline adds hard borders the boxes never had | **Yes** (accepting a known below-threshold element) |
| **E** | U5 I10: box watermark text | Keep decorative (1.26:1) | Below the 4.5:1 text threshold by decision; at 4.5:1 it becomes large text over the candles. The info is also in the labels and the range table. | **Yes** (same) |
| **F** | Other U5 changes: 6 fills matched to today's white-chart strength, Zones blue labels → `#5B8CFF`, stop fill .20 → .27 | Approve | Same visual strength as today; labels become readable | **Yes** |
| **G** | U4: stored colours below 3:1 painted in light ink on dark (data unchanged) | Approve | Drawings in near-black become visible; the on-screen colour differs from the stored swatch, shown as "Ink" | **Yes** |
| **H** | Default panel state on first launch | All open (the vision); each panel remembers its state | Smallest chart (796×554) until you collapse something | Yes (or name a different default) |
| **I** | Acceptance size | 1440×900 (provisional) | If you trade at another size, boards and tests are re-measured for it | Confirm, or tell me your size |
| **J** | Fill strength on dark | Same as today | Faint by design; stronger fills would be a separate visual change | Confirm |

**Not in scope** (would need a separate decision later): search, alerts, avatar, chart-type, indicators, layout buttons, redo, the Memory tab, Notes, manual Today's Focus checkboxes.
