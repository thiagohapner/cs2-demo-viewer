# Meter

A rating on a fixed scale: a filled pill up to the value, hatched ticks for the rest, the scale below.

**Consumer provides:** `value`, `max` (default 5), `label`, optional `valueText` ("3.1 / 5"), optional `scale` labels.

- `accent` (default) for the metric you are highlighting; `inverse` (black fill) for the rest in a list of meters.
- Use for ratings and scores with a known range (0–5, 0–100). For proportions of a whole, use `Ring`.
