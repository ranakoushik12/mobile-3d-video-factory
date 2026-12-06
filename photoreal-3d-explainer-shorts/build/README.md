# Three.js rebuild of the timing-attack short

A deterministic, frame-addressable reconstruction of `How-Tiny-Delays-SnapYT.App.mp4`.
No build step, no npm install — vendor `three.module.js` is included.

## Run

Open `index.html` in a desktop/mobile Chrome browser. The stage is forced to 9:16.
Use **Play**, scrub the slider, or jump to an exact frame:

```
index.html?t=14.7          # open at 14.7 s
seek(14.7)                 # from the devtools console
getState()                 # { t, playing }
```

## Record the full video

Click **● Record**. The app seeks to 0, plays the whole 43.48 s timeline with the
original VO/music track, and downloads `timing_attack.webm`. Convert it:

```bash
./render.sh timing_attack.webm timing_attack.mp4
```

## Source of truth

- `src/timeline.js` — 26 shots and 48 word-timed caption phrases decoded from the mp4.
- `src/geometry.js` — procedural models: 5×7 extruded blue alphabet, metal scanner
  gate, glossy conveyor, login UI textures, code monitors, hooded hacker, hamster,
  office figure.
- `src/main.js` — scene assembly, camera keyframes, state changes, playback, recorder.
- See `../REFERENCE_DECONSTRUCTION.md` for the measured shot list and audio spec.

## Notes

- This is a stylised procedural rebuild, not photoreal asset-for-asset. To push it
  closer to the reference, swap the procedural gate/figures for PBR GLBs (the
  existing repo's `src/assets_manager.py` already downloads CC0 humans).
- The original AAC is copied as `audio.m4a` so the VO timings match the reference.
