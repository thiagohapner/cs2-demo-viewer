RadarLab is a CS2 demo viewer and analysis tool for players who want to see what really happened in a match, not just the scoreboard. The look is a calm, almost architectural world: the radar floats in greyscale on the stage (pale sage in light theme, near-black slate in dark), glass widgets sit over it, and solid cards below hold the match details and filters. Colour is rare and always means something: one green for what is live, selected or won, blue and orange for the two sides, a colour per grenade.

## Principles

1. **Grey stage, solid frame.** The radar sits in greyscale on `surface-stage` (`MapStage`, full-screen in the viewer): pale sage in light theme, near-black slate in dark. Below it, `surface-page` holds filters and match cards on `surface-raised`; in dark theme the page continues from the stage without a seam. Light is the default theme.
2. **One green.** `accent` marks what is selected, won, live or measured. It is a fill and a signal, never a button. Blue (`ct`) and orange (`t`) are reserved for the two sides.
3. **One solid pill is the action.** The primary action is a solid pill: white with black text in dark theme and on the stage (Search, Play), black with white text in light theme (`action`). One per view.
4. **Glass floats on the stage, everything else is solid.** Widgets over the map are smoked glass (`Glass surface="stage"`, white text); one panel at a time may be pale frosted glass (`surface="stage-light"`, black text). Cards, tables and lists below the stage are solid `surface-raised`.
5. **Numbers are the content.** Big, calm figures in `stat-xl`, small context beside them (a `+37` delta, a tick chart, a ring). The less important part of a figure is dimmed so the eye lands on what matters. No chart junk.

## Content fundamentals

- **Voice:** direct, plain, a little dry, like a good analyst talking to a teammate. Short sentences, no hype, no exclamation marks, no emoji.
- **Person:** speak to the player as "you"; RadarLab never says "we" in the product.
- **Casing:** sentence case everywhere: buttons, titles, labels and the big display titles ("Add match", "Utility thrown", "Dust2"). Capitals only in `eyebrow` labels and table headers.
- **CS2 terms as players say them:** CT and T, HE, molotov, flash, smoke, decoy, C4, ADR, KAST, K/D, eco, force, retake, entry. Map names as `de_dust2` in data, "Dust2" in prose.
- **Numbers:** tabular figures; `0:14` for round time, `R07` for round numbers in data, `60%` without a space, thousands with a comma (`8,574`).
- **Dimmed secondary part:** in big figures, decimals and units are dimmed ("78**.3%**", "1**.24**", "71**%**") and money is dimmed after the thousands ("$4**,350**"). Times ("0:14") and plain counts ("8,574") stay whole. Use `Num` (or `<span class="rl-dim">`); the dimmed part is `ink-dim`, or `ink-on-stage-dim` on smoked glass. Only on figures 24px and up, where 3:1 is enough; smaller numbers stay whole.
- **Real copy, for reference:** "Read the round. Not the scoreboard." · "Every path, every grenade, every trade, replayed on the radar, in one view." · "Watch every round with radar precision and tick-level detail." · Buttons: "Add match", "Open the viewer", "Search".

## Colour

- Page `surface-page`, cards `surface-raised`, tiles and rows inside cards `surface-sunken`. Text is `ink`; secondary text `ink-muted`. `ink-faint` only for disabled labels or numbers repeated elsewhere.
- Primary action: `action` with `on-action`. Hover `action-hover`. Secondary buttons are `surface-raised` pills with `ink`.
- Accent fills (`accent`, text on it `on-accent`, always black): meter fill, progress, the highlighted tick bar, the "selected" chip. Green as text or icon uses `accent-ink`. Selected rows tint `accent-soft`.
- Sides: `ct`/`t` for fills (dots, rings, round markers), `ct-ink`/`t-ink` when the side colour is text on a light or dark surface.
- Results: wins use `accent`, losses `danger` (`danger-ink` as text). Always pair with a word or icon ("Won", "Lost", kill or death icon): green and red are never told apart by hue alone.
- The map stage: a gradient `stage-light` → `surface-stage` → `stage-deep`: pale sage in light theme, near-black slate in dark. The radar bleed and vignette use the same tokens. The radar is greyscale on it (`map-filter`, `map-blend`, `map-opacity`, `map-shadow`; dark theme swaps in the `-dark` variants for dark, low-contrast relief).
- The replay viewer opens in dark theme; people can switch to light, and their choice is kept.
- On the stage, white text and green go on smoked glass (`glass-stage` with `ink-on-stage`, `ink-on-stage-muted`, `accent-stage`); black text goes on frosted glass (`glass-stage-light`, `ink-on-stage-glass-light`). Text directly on the bare stage (the map title, callouts, distance labels) is `ink-on-stage-bare`: black in light theme, near-white in dark. Focus on the stage is `focus-stage`.
- **Colour on the stage only where it matters.** The map stays grey. The selected player's path is `path-focus` (2.5px, the one bright line); other paths are `path-ct` / `path-t` at half strength (1.5px). CT/T dots, `util-*` chips, kills and deaths are at full strength. A bombsite may get the neutral `site-tint`.
- The brand palette, for brand moments (cover, social, marketing): `green-spring`, `green-field`, `green-deep`, `green-night`, `grey-sage`, `grey-mist`, `grey-silver`, `grey-graphite`, `black`. A spring-to-night gradient (`green-spring` → `green-deep` → `green-night`) is allowed on brand surfaces only, never in the product UI.

## Type

- Three Red Hat families from Google Fonts: **Red Hat Display** (`display`) for titles and big numbers, **Red Hat Text** (`text`) for interface copy, **Red Hat Mono** (`mono`) for data, timestamps and eyebrows.
- `display-xl` and `display-l` are light (300) with tight tracking, in sentence case: calm and editorial. Use them for the big numbers that lead a screen, such as the score. The map name is a light heading (`MapTitle`, 32px), smaller than the score.
- Card titles are `title`; body is `body`; small UI is `label`; metadata is `caption`.
- Numbers: `stat-xl` for the one figure that matters on a tile, `stat` for supporting ones; always `font-variant-numeric: tabular-nums`.
- Eyebrows and table headers: `eyebrow`, uppercase, `ink-muted`.

## Layout, shape and depth

- 4px grid: `space-2` between things inside a card, `space-4` between cards, `space-5` card padding, `space-6` page gutter.
- Corners are soft but tight: cards `radius-lg` (18px), tiles and rows `radius-sm` (10px), featured widgets `radius-xl` (24px). Buttons, tags and segmented controls stay `radius-pill`.
- Depth comes from surface steps and one soft shadow (`shadow-card`), not borders. Hairlines (`line`) separate table rows only.
- Liquid glass on the stage: `glass-stage` (smoked) or `glass-stage-light` (frosted) + `shadow-glass-stage` + `backdrop-filter: blur(var(--blur-glass)) saturate(160%)`, with a bright rim from `glass-stage-rim`. The active item or the solid pill inside it is `glass-stage-active` with black text. Over the page (sheets, sticky filters): `glass-fill`, `glass-rim`, `shadow-glass`.
- Under the stage, filters are outline pills with a chevron (`Button variant="outline" iconRight="expand_more"`), separated by a small dot, like a breadcrumb of active filters.
- Featured widgets on the stage (the one big stat) use `radius-xl`; the corner ↗ button opens the full view.
- Controls are `control-md` (42px) tall; `control-lg` for the hero CTA and the play button.
- Motion: 150ms ease for hover and selection, 400ms for progress fills. No bounce, no parallax.

## States and accessibility

- Focus: a 2px solid `focus` ring with a 2px offset on every interactive element. It clears 3:1 on every surface in both themes.
- Hover: buttons step to `action-hover`; rows and ghost pills fill `surface-sunken` (on the stage, `glass-stage`).
- Selected: a row or segment turns `surface-inverse` with `ink-inverse`. In a table, the selected row tints `accent-soft`.
- Disabled: 40% opacity, no pointer.
- Every text pair in the notes meets 4.5:1 in both themes; fills and icons that carry meaning meet 3:1 against their ground.

## Iconography

- **Game icons are RadarLab's own** (see the Icons groups): CS2-style grenade silhouettes for panels, feeds and tables, and simpler effect symbols for the 16px chips on the map. 24×24, one filled path each, even-odd cut-outs. Draw them with `GameIcon` so they take `currentColor`; each has its `util-*` colour.
- Map chips: the effect symbol on a `surface-stage` disc with a 1.5px ring in the icon's colour (`GameIcon chip`).
- **Interface icons are Material Symbols Rounded**, filled, weight 500, optical size 24, at 20px in controls. Common ones: `add`, `arrow_outward`, `play_arrow`, `pause`, `skip_next`, `layers`, `zoom_in`, `grid_view`, `query_stats`, `radar`, `tune`.
- The arrow-in-a-circle (`arrow_outward` in an `IconButton`) in a card's top-right corner means "open the full view".
- No emoji, ever.

## Logo

- The mark: squared crosshair bars, a broken radar ring, and a green pixel at the centre. Bars in `ink` (or `white` on dark), the pixel always `green-field` or `green-spring`.
- Wordmark: "RadarLab" in Red Hat Display, weight 600, tracking -0.03em, with a ™ at 22% size. Use the `Logo` component.
- Give it clear space equal to the pixel's width times four. Never recolour the bars green, never put it on glass smaller than 24px.
