# Market Desk: Tarun's target vision (14 Dec 2026)

`market-desk-vision-2026-12-14.png` is Tarun's rough picture of where Market Desk is heading. It is **context, not a spec**. Nothing in it gets built during the current scope freeze (Mac verification first, then the Product Finish milestone). Each new element needs Tarun's explicit approval.

## Gap against the current candidate (`app/journal.html`, `e371b8db…`)
| In the vision | Today | Kind of change |
|---|---|---|
| Dark theme, one visual system across the top nav, panels and chart | Light theme; left navigation | **Product Finish** (visual) |
| Top horizontal navigation with tabs (Week, Calendar, Plan, Chart, Chart Desk, Studies, Journal, Review, Insights) | Collapsible left navigation | Product Finish (layout) |
| Asset picker with flag + "cTrader CFD" | Plain select + starred chips | Product Finish |
| Timeframe segment, chart-type buttons, layout button, Replay, "ICT Everything" and "Zones" dropdowns, Layers, undo/redo, fullscreen | TF buttons, Scale, Layers (ICT/Zones inside), Replay, Refresh, ⋯, Focus, Panels | Mostly regrouping (Product Finish). **Redo, chart types and layouts are new features.** |
| PDH/PDL dashed lines, FVG and zone boxes drawn on the chart | ICT Everything + zones overlays already exist (their own styling) | Visual only; **calculations must not change** |
| Left "Markets" watchlist with live price and % change | Asset select + starred chips; prices only on the open chart | **New feature** (needs live prices for all assets) |
| "Workflow" checklist (Market Context, Key Levels, Scenarios, Execution, Review) and "Today's Focus" | Not present | **New feature**; must follow Tarun's actual process |
| "Quick links" | Navigation | Product Finish / new |
| Right panel tabs: Context, Drawings, Layers, Memory | Panels sidebar: Session rules, Be active, Zones | Regrouping + **new** (Drawings list, Memory = spec v3 snapshots stage) |
| Market Context: weekly/daily high/low | Partly derivable from existing data | **New** display |
| Sessions bar (Asia / London / New York, active one highlighted) | Session rules panel; ICT session boxes on the chart | **New** display |
| Bottom panel: Positions / Trades / Journal / Notes / Plan / News with P&L and R | Positions on the chart; journal elsewhere | **New feature** |
| Search, notifications, user avatar | Not present | New feature |
