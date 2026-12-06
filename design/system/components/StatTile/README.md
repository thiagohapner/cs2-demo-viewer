# StatTile

One number that matters, with a label, an optional delta and an optional tick chart.

**Consumer provides:** `label`, `value` (pre-formatted: "8,574", "78.3%"), optional `delta` (a number or a signed string; positive shows in `accent-ink`, negative in `danger-ink`), optional `bars` with the `highlight` index of the current period and `reflect` for the faint mirrored ticks underneath.

- Full size (`stat-xl`) inside a `Card size="xl"` for the hero metric; `compact` (`stat`) inside `.rl-tile` grids of two.
- **Dimmed secondary part.** A string value is split by `Num`: decimals and units are dimmed ("78**.3%**", "1**.24**", "71**%**"), money is dimmed after the thousands ("$4**,350**"). Round times ("0:14") and plain counts ("8,574") stay whole: every digit of a time or a count matters. The dimmed part is `ink-dim` (`ink-on-stage-dim` on smoked stage glass): figures 24px and up only, 3:1 or better on every ground. Pass `dim={false}` to switch it off.
- Without React, write the same markup: `<span class="rl-num">78<span class="rl-dim">.3%</span></span>`.
- `icon` takes a Material Symbol, or a game icon with `gameIcon`.
- One highlighted bar at most. Don't add axes; the tile is a glance, the full chart is behind the ↗ button.
