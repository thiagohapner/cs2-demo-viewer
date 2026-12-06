# GameIcon

RadarLab's own CS2 icons: grenade silhouettes for panels and feeds, simpler effect symbols for the chips on the map.

**Consumer provides:** `name` (smoke, flash, he, molotov, incendiary, fire, decoy, c4, kill, death). Optional `size` (default 20), `chip` for the dark disc with a coloured ring used on the map, `tone="ink"` to draw in the current text colour instead of the utility colour.

- Colours come from the `util-*` tokens, the same in the feed, the legend and on the map.
- Always paired with a word nearby (legend label, feed text, table header). The icon is never the only cue.
- Map chips are 30px with an 18px symbol; don't scale them below 24px.
