# MapTitle

The map name, set large and light directly on the bare stage: the one display title of the replay screen.

**Consumer provides:** `name` in sentence case as players say it ("Dust2", "Inferno", never "DUST2" or "de_dust2"), an optional `caption` (the technical name, rounds, context) and `size` (`xl` = `display-xl`, the default; `l` = `display-l` on small screens).

- Weight 300, tracking -0.04em: calm and editorial, never shouting. No card or glass behind it.
- Colour `ink-on-stage-bare`: black on the pale stage, near-white on the dark stage. The caption is `ink-muted`.
- One per screen. Place it where the radar leaves room (bottom-left of the stage by default), clear of the glass widgets.
- Without React: `<h1 class="rl-map-title">Dust2<small>de_dust2 · 30 rounds</small></h1>`.
