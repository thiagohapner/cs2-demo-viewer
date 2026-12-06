# MapStage

The map stage: the stage gradient with the radar drawn in greyscale, and a layer on top for the glass controls. In the viewer this is the full-screen Radar Bleed scene; the box here is the same treatment at card size.

**Consumer provides:** `src` (the radar image for the map), `height`, optional `mapInset` (CSS inset that places the radar, so the glass widgets can sit beside it rather than on top of it), and the overlay as children, positioned absolutely: paths, player dots, `GameIcon chip` markers, the `MapTitle`, `Segmented surface="stage"` at the top, `Glass` stat widgets in the corners, `PlaybackBar` along the bottom.

- Ground: `stage-light` → `surface-stage` → `stage-deep`. Light theme: pale sage. Dark theme: near-black slate, which the page below continues without a seam. The radar bleed and vignette use the same three tokens, so they follow the theme.
- The radar gets `map-filter`, `map-blend`, `map-opacity` and `map-shadow`; in dark theme `bundle.css` swaps in the `-dark` variants, so the radar reads as dark, low-contrast relief and the data on top is the brightest thing on screen.
- **Colour only where it matters.** The map stays grey. Colour is for the selected player's path (`path-focus`, 2.5px), other players' paths (`path-ct` / `path-t`, half strength, 1.5px), CT/T dots at full strength, `util-*` chips, kills and deaths. A bombsite may get a neutral `site-tint` with its letter in `ink-on-stage-bare`.
- Text on the bare stage is `ink-on-stage-bare` (black in light, near-white in dark); white text and green marks otherwise sit on smoked glass or a chip.
- Corners `radius-xl` when shown as a box.
