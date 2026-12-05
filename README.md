# CS2 demo viewer

A local, browser-based viewer for Counter-Strike 2 demos. For every round it shows where each player
went, every grenade they threw (flight path and landing spot), kills, deaths and the bomb, on top of the
official radar for the map. Players can be shown one at a time or several at once.

Currently loaded: **FURIA vs 1win**, map 1 Cache (13–1) and map 2 Dust2 (13–6).

## Open the viewer

Double-click `viewer/index.html`. It runs entirely in the browser and needs no server or internet.

- Click a player in the left list to add or remove them from the map. The panels on the right follow
  the player added last; switch between selected players with the dropdown next to their name.
- **Round replay** plays a round in real time. **All rounds overlay** stacks every CT or T round.
- Scroll to zoom and drag to pan the map. Space plays and pauses, ← and → change round.

## Add a new match

1. Put the `.dem` files in the `demos` folder. Name them
   `<team-a>-vs-<team-b>-m<N>-<map>.dem` (e.g. `furia-vs-1win-m2-dust2.dem`) so the maps of one
   match are grouped together. A demo without `-m<N>-` becomes a match of its own.
2. Double-click **`Update matches.cmd`**. It only processes demos it hasn't seen yet (a few minutes per
   map). The first time it also sets up Python, which needs [uv](https://docs.astral.sh/uv/).
3. Open or refresh `viewer/index.html`. The newest match opens; with more than one match a dropdown
   at the top switches between them.

Once a demo is processed you can delete the `.dem` file; the match stays in the viewer.
Team display names (e.g. "The One" shown as "1win") live in `pipeline/aliases.json`.

If a map's radar is missing (new map or map update), refresh the radar images and their coordinate table:

```
.venv\Scripts\python pipeline\fetch_radars.py
```

## Layout

```
demos/                your .dem files (not tracked by git, they are 200-300 MB each)
Update matches.cmd    double-click: process new demos and refresh the viewer
viewer/
  index.html          the viewer (single file, no dependencies)
  matches/            one data file per match + index.js (generated)
  players/            player photos, <name in lowercase>.png
  radars/             radar images, from fetch_radars.py
pipeline/
  update.py           the one command: new demos -> data/ -> viewer/matches/
  extract.py          .dem -> data/<demo>.json
  build_data.py       data/*.json -> viewer/matches/<match>.js
  fetch_radars.py     downloads radar images + map_data.json
  map_data.json       radar coordinate table (game units -> radar pixels)
  aliases.json        team display names
data/                 intermediate JSON per demo (not tracked by git)
```

## Notes

- Demos are parsed with [demoparser2](https://github.com/LaihoE/demoparser). Radar images and their
  coordinates come from the [awpy-data](https://github.com/pnxenopoulos/awpy-data) releases.
- Positions are sampled every 0.5 s. Grenade landing areas are named after the nearest spot any player
  stood, so a few can be one area off.
- CS2 records molotovs and incendiaries as the same projectile, so they share one type.
- Player colors are the in-game teammate colors read from the demo. Both teams use the same five
  colors, so the avatar fill tells the teams apart (dark for the first team, light for the second).
- Player photos: drop `viewer/players/<name in lowercase>.png` (or .jpg/.webp). Players without a file show their initials.
  These always win; "Set photo" in the player card is only offered for players without a file.
