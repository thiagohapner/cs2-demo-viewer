# RadarLab (CS2 demo viewer)

## Design system

The RadarLab design system lives in `design/system/`. Use it for all UI work in `viewer/`. (The old `viewer/brand.html` page was retired on 2026-12-06; the design system is the brand book.)

- Source of truth: the artifact https://claude.ai/artifact/FFevZtBGZH8QxPcnNyDdEc. `design/system/` is a copy of it. When the user asks to re-sync, copy the artifact's `project/` files over this folder, then run `uv run python design/build_tokens.py`. It rebuilds `tokens.css` from `tokens.json` and copies `tokens.css` to `viewer/ds/tokens.css` and `components/bundle.css` to `viewer/ds/components.css` (the site only publishes `viewer/`, so the viewer loads these copies). Never edit the copy by hand to change the design; change the artifact first.
- `design/system/README.md` is the brand book (colour roles, type, glass, the stage, do's and don'ts). Read it before restyling anything.
- `design/system/tokens.css` holds every token as a CSS variable, light by default and dark under `data-theme="dark"`. It is generated from `tokens.json`. Use the variables (`var(--action)`, `var(--radius-lg)`…) instead of hard-coded colours, sizes or radii.
- `design/system/components/bundle.css` has the component classes (`.rl-btn`, `.rl-card`, `.rl-glass`, `.rl-map`…). The viewer is plain HTML/JS, so use these classes and the markup shown in each `components/<Name>/README.md` and `preview.html`. `bundle.js` is the React reference implementation; don't add React to the viewer for it.
- Game icons are not from the system: keep using the user's own set in `design/icons/` and `viewer/icons.js`.

## Radar Bleed (fixed layout rule)

The replay screen follows Radar Bleed, defined in `docs/radar-bleed.md` (built in `viewer/index.html`, code marked `RADAR BLEED`). The map is the full-screen background, never a box on a page. A blurred, enlarged copy of the radar bleeds out to the screen edges and moves with pan and zoom, and all UI floats on top. The design system decides every colour and component look. It never changes the items in the "Fixed" column of that doc. Where the brand book describes the stage as a box (`MapStage`), apply its colours and treatment to the full-screen scene instead.
