# MapTitle

The map name, set as a light heading directly on the bare stage. It names the replay; it does not lead the screen (the score is larger).

**Consumer provides:** `name` in sentence case as players say it ("Dust2", "Inferno", never "DUST2" or "de_dust2"), an optional `caption` (the technical name, rounds, context) and `size` (`xl` = 32px, the default; `l` = 26px on small screens).

- Weight 300, tracking -0.02em: calm and editorial, never shouting. No card or glass behind it.
- Hierarchy on the replay screen: logo, then the match and its score, then the map title, then the controls.
- Colour `ink-on-stage-bare`: black on the pale stage, near-white on the dark stage. The caption is `ink-muted`.
- One per screen. Place it where the radar leaves room (top-left of the stage in the viewer), clear of the glass widgets.
- Without React: `<h1 class="rl-map-title">Dust2<small>de_dust2 · 30 rounds</small></h1>`.
