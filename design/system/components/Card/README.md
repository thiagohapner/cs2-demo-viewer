# Card

The solid container for everything that is not on the map: `surface-raised`, `radius-lg`, `shadow-card`, `space-5` padding.

**Consumer provides:** `title` (sentence case), optional `eyebrow` (context such as "Round 7"), content as children, and `onOpen` to get the round ↗ button in the top-right that opens the full view.

- `size="xl"` (radius-xl, space-6) for the one featured widget on a page.
- Inside a card, group content in `surface-sunken` tiles (`.rl-tile`) rather than borders.
- Don't nest cards, and don't make cards glass: glass is for floating controls only.
