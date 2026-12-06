# PlaybackBar

The glass control strip along the bottom of the map stage: round navigation, play, the round timeline and the scrubber.

**Consumer provides:** `round` (current, 1-based), `rounds` (winner side per round, which colours the timeline), `time` (round clock), `progress` (0–1 within the round), `playing` and `onToggle`.

- Lives inside the stage, `space-4` from its edges, full width.
- The play button is the stage's one solid control (`glass-stage-active`).
- The scrubber thumb is ringed in `accent-stage`; round markers use `ct`/`t` at reduced opacity, the current one outlined in white.
