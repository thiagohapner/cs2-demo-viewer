# IconButton

A round button holding one Material Symbol, for compact repeated actions.

**Consumer provides:** `icon` (a Material Symbols Rounded name) and `label`, which is required: it becomes the accessible name and the tooltip.

- `arrow_outward` in a card's top-right corner (`Card onOpen`) means "open the full view".
- `sunken` inside cards, `raised` on the page, `primary` for the one action, `stage`/`stage-solid` on the map (zoom, play).
- Don't use it for a destructive action without a confirmation.
