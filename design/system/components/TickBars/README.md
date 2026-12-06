# TickBars

A row of thin rounded bars for a small trend: kills per round, utility per round, matches per week.

**Consumer provides:** `values` (8–24 numbers), optional `highlight` index (the current round or best period, in `accent`), `reflect` for faint mirrored ticks below a hairline, and a `label` for screen readers.

- Bars are `ink` on the page and `ink-on-stage` on the map; the highlight is `accent` / `accent-stage`.
- No axes or values on the bars: pair with a `StatTile` value.
