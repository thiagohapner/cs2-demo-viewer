# StatTile

One number that matters, with a label, an optional delta and an optional tick chart.

**Consumer provides:** `label`, `value` (pre-formatted: "8,574", "60%"), optional `delta` (a number or a signed string; positive shows in `accent-ink`, negative in `danger-ink`), optional `bars` with the `highlight` index of the current period and `reflect` for the faint mirrored ticks underneath.

- Full size (`stat-xl`) inside a `Card size="xl"` for the hero metric; `compact` (`stat`) inside `.rl-tile` grids of two.
- `icon` takes a Material Symbol, or a game icon with `gameIcon`.
- One highlighted bar at most. Don't add axes; the tile is a glance, the full chart is behind the ↗ button.
