# EventItem

One line of the round feed: time, game icon, who did what.

**Consumer provides:** `time` ("1:42", round clock), `icon` (a game icon name), `who` and `side` (the name is set in `ct-ink` / `t-ink`), the action text as children, optional `meta` (weapon, damage).

- `past` dims events before the playhead; `current` tints the one under the playhead `accent-soft`.
- Clicking an event seeks the replay to it.
- Keep the text short: "Smoke · Xbox", "Planted B", "killed n0rb3r7".
