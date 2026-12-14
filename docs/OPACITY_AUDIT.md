# Opacity audit: drawings and overlays (Market Desk, 14 Dec 2026)

Audited code: the Stage 2 candidate (`candidate-stage2` plus the Fit-session split). Nothing about opacity has been implemented. This is an audit and a proposal only.

## 1. Short answer

There is no opacity control anywhere today. Every transparency you see is a fixed number in the code. Nothing is stored and nothing can be changed by the user.

| Question | Answer today |
|---|---|
| Which drawing tools support opacity? | None. Some have a fixed fill strength (table below). |
| Are line and fill opacity independent? | No settings exist. In the code, lines are always fully opaque and fills have a fixed value. |
| Does opacity persist after reload? | Not applicable: there is nothing to store. |
| Is it stored per drawing? | No. A drawing stores only its colour, label, lock and the tool's own options. |
| Do ICT Everything and Zones have their own opacity? | No. Each has fixed, hard-coded transparencies. |

## 2. What each tool draws today (fixed values)

The colour comes from the drawing's own `color` (8 solid swatches, no alpha) unless noted.

| Tool | Line | Fill | Text | Notes |
|---|---|---|---|---|
| Trend, Ray, Extended, Arrow | solid, 1.5 px (2 px selected) | arrowhead only, solid | optional label | |
| Horizontal line / ray, Vertical line | solid | none | price or time tag, label | |
| **Rectangle** | solid, 0.8 px | **18 %** | optional centred label | |
| **Parallel channel** | 2 solid lines + middle dashed at **70 %** | **10 %** | label | |
| **Fibonacci** | each level in its **own fixed colour** (0 grey, 0.236 red, 0.382 orange, 0.5 green, 0.618 teal, 0.786 cyan, 1 grey; 0.705 blue; extensions red); diagonal dashed in the drawing colour | bands between levels **6 %** in the level colour | level + price text | The colour swatch only changes the diagonal, not the levels. |
| Price range / Date range | solid, 0.8 px | **12 %** | measurement tag | Price range is blue up / red down, whatever the swatch. |
| **Text** | none | none (a light box only while selected) | solid, 13 px bold | |
| **Long / Short position** | entry line grey; target / stop edges | target **20 %** green, stop **20 %** red | R, pips, $ risk tags | These are journal trades (`positions`), not drawings. Colours are fixed, with no swatches. |

**ICT Everything.** About 20 elements, each with its own fixed transparency: session fills at 6–20 %, box fills as rgba(…, .1–.4), lines solid or dashed. There is no global strength.

**Zones from your rules.** Zone bands at 5 %, labels at 90 %, and the best-zone highlight at 10 % blue. There is no global strength.

## 3. Where things are stored today (this matters for persistence)

- **Drawings:** one document each in the journal database, `drawings/<id>`, with fields `type, sym, t1, p1, t2, p2, color, text, lock, off, f705, fext`. The same code runs in both runtimes. The installed app saves to the artifact database; the local app saves through `shim.js` to `server.py`, which writes to disk. Fields the app doesn't recognise are kept as they are, so **new optional fields are safe for older copies**.
- **Positions:** `positions/<id>`, the journal trades that Insights reads.
- **ICT settings and layer switches:** browser `localStorage` (`sfpIct`, `sfpExLay`). These are per browser, so the installed app and the local app keep separate settings and they are not in the journal.
- **App settings:** one database document, `settings/app`.

## 4. Proposal (for approval, not built)

### 4.1 Data (backwards-compatible)
- **Per drawing:** two optional fields, `lo` (line opacity) and `fo` (fill opacity), each 0–1. A drawing without them looks exactly as it does today, so old drawings are unchanged and nothing is migrated.
- **Default per tool type:** a new database document, `settings/chart`:
  - `drw: { rect:{lo:1,fo:.18}, channel:{lo:1,fo:.10}, fib:{lo:1,fo:.06}, prange:{lo:1,fo:.12}, drange:{lo:1,fo:.12}, text:{lo:1,fo:0}, trend:{lo:1}, … }`
  - Starting values equal today's fixed numbers, so the first look is identical.
- **Overlays:** in the same document, `ict` (0–1, default 1), `zones` (0–1, default 1) and `posFill` (0–1, default .2).
- **Why the database and not localStorage:** it is saved like drawings in both runtimes and survives reloads and new browsers.
- **The order of precedence:** the drawing's own value, then the tool default, then today's built-in number.

### 4.2 Drawing (render only; geometry, hit areas and saving untouched)
- **Line:** `stroke-opacity = lo` on the drawing's lines and arrowhead. Its price/time tags and label use `max(lo, .6)`, so text stays readable.
- **Fill:** `fill-opacity = fo` replaces the fixed .18 / .10 / .06 / .12.
- **Fibonacci:** `lo` applies to every level line and level text; `fo` applies to the bands. The level colours stay as they are.
- **Channel:** `lo` for the two edges; the middle line stays at 70 % of `lo`.
- **Text:** `lo` is the text opacity. `fo` is an optional background box (default 0 = no box, as today), which is useful for readability over candles.
- **Long/short positions:** one global fill strength (`posFill`) in Layers. Per-position overrides are possible (`fo` on the position document, ignored by Insights), but I suggest not doing them at first, to keep trades separate from styling.
- **Floor:** line opacity has a 10 % floor, so a drawing can't become invisible yet still clickable. Fill can go to 0.
- **Hit areas:** the invisible strips used for clicking and dragging don't change, so selection and dragging behave exactly as now.

### 4.3 Overlays
- **ICT Everything:** its whole SVG output is wrapped in one `<g opacity="ict">`. The calculations and each element's relative transparency don't change; the layer as a whole just gets lighter.
- **Zones:** the same with `<g opacity="zones">`, including the best-zone highlight.
- These are visual only. The corner suggestion, sidebar rules, zone list and Be active stay exactly as they are.

### 4.4 Controls (see "13 Opacity proposal.png")
- **A. Selected drawing:** an "◐ Opacity" button in its floating bar opens Line and Fill sliders (Fill only for tools that have one), plus "Use as default for new [tool]" and "Back to the default".
- **B. Layers menu:** a slider under ICT Everything, Zones from your rules and Positions, shown only while that layer is on.

### 4.5 Undo, Chart desk, compatibility
- **Undo:** opacity changes go through the same save as a colour change, so ⌘Z undoes them.
- **Chart desk:** it uses the same engine, so per-drawing opacity shows there too. Overlay sliders are for the Chart tab only, since Chart desk has no ICT or zones overlay.
- **Older copies:** an older copy of the app (for example the live 11 Dec version) ignores the new fields and draws its fixed look.

### 4.6 Tests to run when built
- Every tool at 10 / 50 / 100 % line and 0 / 50 / 100 % fill: screenshot plus a check of the SVG attributes.
- Reload; the other runtime (local app vs installed app, same data); Chart desk shows the same; undo.
- ICT and zone positions are unchanged at every opacity (same shapes, only the group opacity differs).
- A drawing saved by the new version opens unchanged in the 11 Dec version.
- The drawing-tool test and the render benchmarks don't get worse.

## 5. Open questions for Tarun
1. Should the ICT and Zones sliders also apply in Focus Mode? Proposed: yes, the same values.
2. Should position fill be one global setting, or also per trade? Proposed: global only at first.
3. Should Fib level colours ever follow the swatch, or stay fixed as now? Proposed: stay fixed.
