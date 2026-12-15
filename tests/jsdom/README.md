# jsdom harness (no browser needed)

Used for M2W because no real browser was available in Claude's cloud workspace. It renders every tab of an app file in Node + jsdom with fake data, so it checks structure, not pixels.

- `npm install` (jsdom only), then:
- Baseline: `node render.js <base.html> $MD_WORK/out/base` (copy the before-file to `$MD_WORK/base.html`; `MD_WORK` defaults to `/home/claude/work`).
- Candidate: `./run_all.sh <candidate.html> <label>`
  - out-of-scope tabs (Chart, Chart desk, Journal, Review, Insights) and every sidebar must render byte-identical;
  - in-scope tabs keep every `data-*`, `aria-*`, `role` hook, control count and order; lost text is listed for review;
  - zero page errors;
  - `csslint.js`: every added or changed CSS rule must be rooted at `.wk2`, `.chw`, `.chg`, `.ec` or `#studyEl`; no `:root` change.
- Fixed clock 2026-12-15 08:10 New York. `fixture.json` and the price files are synthetic (made by `make_fixture.js` / `prices.js`); no journal data.
- `node week_timeline.js <app.html>`: focused checks of the Week tab (the week timeline): 12 assets in Markets, lanes and news diamonds, collapse / strips / Focus saved in `mdWeekUi`, asset switching, bias / daily / star / profile / notes edits reaching the db, week switching, no folder access and the web app, no `undefined` / `NaN` / `null` text, no page errors.
