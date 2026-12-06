# Button

A pill-shaped button; the black primary pill is the one action a view is for.

**Use** `variant="primary"` (default) once per view: "Add match", "Search", "Open the viewer". It is `action` with `on-action`: white in dark theme (the default), black in light. Everything else is `secondary` (a raised pill), `ghost`, or `outline` with `iconRight="expand_more"` for the filter pills in the band under the map ("This week", "Full buy", "CT side").

**On the map** use `stage` (dark glass, white label) and `stage-solid` (the white pill with a black label: Search, Play).

**Consumer provides:** the label (sentence case, verb first), an optional Material Symbols name in `icon`/`iconRight`, `onClick` or `href`.

- Do: "Add match", "Export round", "Open the viewer".
- Don't: two primaries side by side, green buttons (green is a signal, not an action), all-caps labels.
- Sizes: `sm` 32px in dense toolbars, `md` 42px default, `lg` 52px for the one hero CTA.
