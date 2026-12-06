# Radar Bleed

**Radar Bleed** is how the replay screen's background works: the map fills the whole screen, and its own colours bleed out from the centre to the edges. The UI floats on top.

This is a fixed rule. The design system in `design/system/` decides every colour, and this page only names the role each colour plays (the token names below). The design system can change colours, type, cards, buttons and panels. It must keep everything on this page working the same way. Prototype: `viewer/layout-preview.html` (look for `RADAR BLEED` in the code).

## The rule in one line

The map is the background. It is never a box on a page.

## What it is made of (back to front)

1. **Stage base.** The design system's stage colour fills the whole screen (`surface-stage`, with its `stage-light` → `stage-deep` gradient). The prototype used near-black.
2. **Dot grid.** A faint 1px dot grid (22px spacing, the stage's text colour at about 7%) on the base, for a technical feel. It fades out at the edges with the vignette.
3. **Bleed.** A heavily blurred copy of the current map's radar image, drawn about 2.8× the size of the map and centred on it, at about 85% opacity. It goes through the same treatment as the sharp radar (`map-filter`, so greyscale if the system makes the radar greyscale). Every map bleeds its own shapes and tones. Never use a separate picture or a fixed colour here.
4. **Vignette.** A radial fade from clear around the map to almost solid stage edge colour (`stage-deep`, about 94%) at the screen edges, centred on the map area.
5. **The radar.** The real, sharp map, centred in the free space between the team cards, with a soft drop shadow.
6. **Bottom fade.** The last ~90px of the scene fade into the page colour (`surface-page`), so the scene runs into the dashboard below without a line.

## How it behaves

- **It moves with the map.** When you pan or zoom, the bleed moves and scales with the radar, as if it were one surface.
- **The map has a protected area.** At its starting size the radar sits fully between the team cards, below the top controls and above the playback bar. Panning and zooming can slide it under the cards.
- **The UI floats.** Header, title, score, team cards, layer toggles, legend, zoom and playback sit on top as translucent cards that blur what is behind them. Their look follows the design system. That they float does not change.
- **Scrolling stays free.** A normal mouse scroll scrolls the page. Zoom is pinch, Ctrl/⌘ + scroll, or the +/− buttons. A short hint says so.
- **The dashboard continues below** with no hard edge between it and the scene. Its cards follow the design system (solid `surface-raised`).

## Screen sizes

| Width | Layout |
|---|---|
| Desktop (over 1180px) | The scene fills the screen. Team A floats on the left, team B on the right, and the map sits between them. |
| Tablet (761–1180px) | The scene fills the screen with the map centred across the full width. The two teams sit side by side below it. |
| Phone (760px and under) | One column. The map is a square with its own bleed and grid, and the controls stack under it. |

## Fixed vs. open to the design system

| Fixed (Radar Bleed) | Open (design system) |
|---|---|
| Full-screen scene, map as background | Every colour: stage, page, cards, glass |
| Bleed made from the map's own radar, blurred and enlarged | Card style: glass, blur strength, corners, borders |
| Vignette to the edges, bottom fade into the page | Typography, buttons, pills, tables |
| Bleed moves with pan and zoom | Panel content and the order of the dashboard |
| UI floats on top; map centred between the teams | Icon colours (the icon shapes stay) |
| Mouse scroll scrolls; pinch, Ctrl + scroll or buttons zoom | |
