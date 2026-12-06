# MapStage

The map stage: a sage-grey gradient with the radar drawn in greyscale, and a layer on top for the glass controls.

**Consumer provides:** `src` (the radar image for the map), `height`, optional `mapInset` (CSS inset that places the radar, so the glass widgets can sit beside it rather than on top of it), and the overlay as children, positioned absolutely: player dots, `GameIcon chip` markers, `Segmented surface="stage"` at the top, `Glass` stat widgets in the corners, `PlaybackBar` along the bottom.

- Ground: `stage-light` → `surface-stage` → `stage-deep`. The radar gets `map-filter`, `map-blend`, `map-opacity` and `map-shadow`, so it reads as grey relief on the sage, like the floating model in the reference.
- White text and green marks sit on smoked glass or a chip; on the bare stage, text is black (`ink-on-stage-bare`).
- Colour on the stage is reserved for meaning: CT blue and T orange dots, `util-*` chips, `accent-stage` for the live round and kills. The map itself stays grey.
- Corners `radius-xl`; below the stage the dark band (`surface-page`, dark theme) holds filter pills and match cards.
