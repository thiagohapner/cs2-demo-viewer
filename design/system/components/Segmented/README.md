# Segmented

A pill group of mutually exclusive options: the top navigation, time ranges, map layers.

**Consumer provides:** `items` (`value`, `label`, optional `icon`), and either `value` + `onChange` or `defaultValue`. Give the group a `label` for screen readers.

- The active item turns `surface-inverse` (black pill in light theme). On the map (`surface="stage"`) it is glass with a white active item.
- 2 to 6 items; labels one or two words. More than six: use a select.
- Don't mix icon-only and labelled items in one group.
