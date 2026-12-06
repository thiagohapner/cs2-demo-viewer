# Glass

Liquid glass: a clear, blurred panel with a bright rim, for controls that float over content.

**Where:** over the map stage, and over the page for floating sheets. On the stage, `surface="stage"` is dark smoked glass with white text: stat widgets, layers, legend, zoom, playback. `surface="stage-light"` is pale frosted glass with black text, for the one panel that should read like paper (round details, a player sheet). Over the page, the default surface is for the add-match sheet or a sticky filter bar (`strong` when content behind is busy). Everything else is a solid `Card`.

**Consumer provides:** the content, and something worth seeing behind it: glass over a flat grey page just looks grey.

- Stage glass: `glass-stage` or `glass-stage-light`, `glass-stage-rim`, `shadow-glass-stage`, `blur-glass`; text `ink-on-stage` / `ink-on-stage-glass-light`. Page glass: `glass-fill`, `glass-rim`, `shadow-glass`.
- At most one light panel on the stage at a time; the rest are dark.
- `shape="pill"` for toolbars (4px inset, radius-pill).
- On phones, flatten stage glass to `glass-stage` with no blur and no rim: the controls move below the map.
