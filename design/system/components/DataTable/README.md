# DataTable

A plain, dense table for scoreboards, round lists and match lists.

**Consumer provides:** `columns` (`key`, `label`, `numeric` for right-aligned tabular figures, optional `render`), `rows`, optional `selected` index and `onSelect`.

- Headers in `eyebrow` style; rows separated by `line` hairlines only; hover `surface-sunken`; selected row `accent-soft`.
- Results: wrap the cell in `.win` / `.loss`, and always write the word ("Won", "Lost").
- Put the table in a `Card`; scroll it horizontally on phones rather than hiding columns.
