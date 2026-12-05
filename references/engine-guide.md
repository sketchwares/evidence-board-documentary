# Engine Technical Guide

## board_engine.py
- **Aspect Ratio Toggle**: Set `ASPECT = "9:16"` (`1080x1920`, `WW=4200, WH=5200`) for Shorts/Reels/TikTok, or `ASPECT = "16:9"` (`1920x1080`, `WW=5000, WH=4100`) for landscape documentaries.
- **Coordinate System**: World space is `WW x WH`. Camera keyframes `K = [(t, cx, cy, zoom, rot), ...]` interpolate with cubic ease and log-space zoom.
- **Map Calibration**: Always draw a numbered coordinate grid (`map_grid.jpg`) over your map image first, inspect it visually, and define `MAP = lambda x, y: (MAP_X0 + x * MAP_S, MAP_Y0 + y * MAP_S)`.
- **Precision Geometry Helpers (Zero Drift)**:
  - `card_anchor(cd, u, v)`: Returns exact rotated world `(x, y)` on card `cd` where `u, v` are normalized offsets in `[-0.5, +0.5]` across the visible card body (excluding shadow padding).
  - `make_paper_tracked(lines, wworld, hworld)`: Renders a ruled paper card and returns `(bgra_img, meta)` containing exact pixel bounding boxes for each line.
  - `text_underline_world(cd, meta, line_idx, y_pad=8)`: Returns exact rotated world endpoints `(A, B)` hugging the baseline of `line_idx`.
  - `text_circle_world(cd, meta, line_idx, pad_x=20, pad_y=14)`: Returns exact `(center, rx, ry)` framing `line_idx`.
- **Modes**:
  - `python3 board_engine.py stills 1.0,4.5,12.0` -> renders `stills.mp4` (1 frame per timestamp).
  - `python3 board_engine.py full START_FRAME END_FRAME out.mp4` -> renders `[START_FRAME, END_FRAME)`.
- **Color Space**: OpenCV frames are **BGR**; PIL drawing uses **RGB**. `ACCENT` is specified in RGB; background tints are in BGR.

## vintage_engine.py
- Configure `F0, F1` (exact frame range matching the splice window in `board_engine.py`), `S2` (side-view scene start), `FLASH_T` (30 fps impact flash), and `S3` (intertitle card start).
- Update `accent_mask()` inside `film()` so your chosen subject accent color passes through intact while the rest of the frame is sepia-graded.
- Modes: `python3 vintage_engine.py stills t1,t2,...` for QC stills; `python3 vintage_engine.py full` for `vintage.mp4`.

## Parallel Rendering & Audio Mixing
- Split board rendering around the vintage insert (`0..F0` and `F1..TOTAL_FRAMES`) across available CPU cores.
- Concatenate exact frame-aligned segments with FFmpeg concat demuxer (`-c copy`) or `scripts/splice.sh`.
- Synthesize `bed.wav` with `python3 scripts/sound_bed.py cues.json bed.wav`.
- Mix and loudness-normalize to -14 LUFS with `bash scripts/mix_and_mux.sh combined_master.mp4 voiceover.mp3 bed.wav output.mp4`.
