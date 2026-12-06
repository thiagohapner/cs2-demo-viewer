# PlayerRow

One player in a team list: avatar with a side ring, name, a sub-line, and K / D.

**Consumer provides:** `name`, `kills`, `deaths`, `side` (`ct` or `t`, drives the avatar ring), optional `sub` ("102 ADR"), optional `photo` URL, `selected` and `onClick`.

- The selected player turns `surface-inverse` (black row in light theme) and is the one followed on the map.
- Without a photo the avatar shows the first three letters of the name.
- Keep team lists inside a `Card` whose eyebrow states the side and score.
