---
name: evidence-board-documentary
description: End-to-end documentary video pipeline in Python and FFmpeg for 9:16 Shorts and 16:9 long-form videos. Features continuous evidence-board camera work, subject-matched color accents, mathematically anchored annotations, custom vintage 2D silent-film inserts, synthesized SFX/sound beds, and complete YouTube upload packaging (clickable title, description with hashtags, tags, pinned comment, realistic archival thumbnail, and verified web sources). Use when the user asks to make a documentary video, true crime short, unsolved mystery video, historical explainer, evidence-board animation, or turn a voiceover MP3 into a documentary.
---

# Evidence Board Documentary

Guided, code-driven documentary pipeline supporting both **9:16 vertical (1080x1920)** and **16:9 horizontal (1920x1080)** 30fps MP4 production, paired with subject-matched color accents, vintage 2D silent-film inserts, synthesized audio, and ready-to-post YouTube upload packaging.

## Bundled Files

Scripts and references live in `scripts/` and `references/`:

- `scripts/board_engine.py`: Continuous-camera evidence-board renderer with precision geometry helpers (`card_anchor`, `make_paper_tracked`, `text_underline_world`, `text_circle_world`), pinned archival cards, mono tape tags, connecting strings, wobble circles, stamps, year card, thesis overlay, glitch end title, grain, and vignette.
- `scripts/vintage_engine.py`: Vintage 2D silent-film insert renderer on twos (12 fps boiling ink lines, 30 fps impact flash) with schematic map, animated side-view scene, double-bordered intertitle card, film grain, scratches, flicker, gate weave, and iris wipes.
- `scripts/align_timing.py`: Aligns script sentence timestamps to voiceover audio using FFmpeg `silencedetect` and syllable weighting when Whisper is unavailable.
- `scripts/sound_bed.py`: Synthesizes dark drone, pulse, whooshes, typewriter clicks, marker scratches, stamp thuds, impact hits, projector clatter, and ambient engine beds from `cues.json` with zero external downloads.
- `scripts/splice.sh`: Replaces a frame range of the board video with the vintage 2D insert.
- `scripts/mix_and_mux.sh`: Sidechain-ducks the synthesized sound bed under the voiceover, normalizes loudness to -14 LUFS, and outputs a shareable H.264/AAC MP4 (CRF 24).
- `references/style-guide.md`: Visual grammar, surface presets, subject-matched accent palettes, and vintage 2D rules.
- `references/engine-guide.md`: Coordinate system, precision anchoring API, and 9:16 vs 16:9 configuration notes.

Read `references/style-guide.md` before planning shots and `references/engine-guide.md` before editing either engine.

## Guided 4-Stage Workflow

Follow these stages in order unless the user already supplies a voiceover file (in which case jump directly to Stage 4):

### Stage 1: Topic Discovery

1. Offer curated documentary story options across the user's preferred category (recent news, historical events, unsolved true crime mysteries, or UAP/UFO incidents), verifying factual claims via web search.
2. Ask the user to pick a story (or provide their own) and confirm target aspect ratio (`9:16` or `16:9`) and duration (`30-45 seconds`, `60 seconds`, or `3-20 minutes`).

### Stage 2: Subject-Matched Visual Plan & Copy-Paste Voiceover Script

1. Research and verify the chronological timeline, names, dates, locations, and turning points.
2. Choose a **surface** and **single subject-matched accent color** from `references/style-guide.md` so each episode has a distinct visual identity (for example: Signal Amber-Gold `#e59a1a` for roadside/school-bus mysteries, Geiger Phosphor Green `#4ade80` for radiation/electronics cases, Deep Oxblood Crimson `#c82828` for historic farmhouse mysteries, or Road-Flare Signal Orange `#ff5a1f` for urban heists).
3. Calculate word count at ~140 words per minute (roughly 75-95 words for 30-40s, 140 words for 60s, 420 words for 3 min).
4. Deliver two sections clearly:

- **Story Details & Beat Plan**: Verified timeline, key figures, subject-matched palette, and planned evidence-board + vintage 2D insert beats.
- **Clean Copy-Paste Voiceover Script**: Continuous narration inside a clean blockquote with zero timestamps, zero beat markers, and zero inline tags.

5. Ask the user to upload their voiceover MP3 or WAV (plus any archival photos they want pinned onto the board).

### Stage 3: Precision Rendering & Visual QC

Once the user provides the voiceover audio:

1. **Exact Audio Alignment**: Measure audio duration with `ffprobe` and align beat timestamps using Whisper (if installed) or `scripts/align_timing.py`.
2. **Cohesive Archival Assets**: Use user-supplied photos where provided and generate period-authentic archival maps, evidence flat-lays, and location stills (applying consistent silver-gelatin documentary grading; never scrape real people's faces for board renders).
3. **Zero-Drift Geometry (Mandatory)**:

- Draw a numbered coordinate grid (`map_grid.jpg`) over the map image and inspect it visually to record exact `(x, y)` coordinates for every city or landmark before editing `board_engine.py`.
- Compute string endpoints and pins strictly with `card_anchor(cd, u, v)` (`u, v` in `[-0.5, +0.5]`) so strings attach to card borders rather than crossing faces or text.
- Build typed documents with `make_paper_tracked()` and compute exact rotated highlights with `text_underline_world()` and `text_circle_world()`.
- Guard mono tags against screen-edge clamping collisions when anchors move off-screen.

4. **Contact-Sheet Visual QC**: Render key beat stills (`python3 board_engine.py stills t1,t2,...` and `python3 vintage_engine.py stills t1,t2,...`), tile them into labeled contact sheets, and inspect every frame visually. Fix any alignment, overlap, or visual issue before starting the full render.
5. **Parallel Render, Splice & Audio Mix**: Split board rendering across CPU cores around the vintage insert frame range, concatenate segments, synthesize `bed.wav` via `sound_bed.py` from a beat-synced `cues.json`, and mix/mux to -14 LUFS H.264/AAC (CRF 24) via `mix_and_mux.sh`.
6. **Final Frame QC**: Pull a final QC sheet covering vintage insert boundaries and fixed frames before delivering the MP4.

### Stage 4: Complete Upload Package (Always Include With Every Video)

Alongside every rendered video, automatically deliver a ready-to-post upload package:

1. **Clickable Title**: One primary high-CTR title plus 1-2 backup hooks.
2. **Description with Hashtags**: Concise, hook-driven summary and relevant hashtags.
3. **YouTube Tags**: Copy-paste comma-separated tags.
4. **Pinned Comment**: Debate or theory-prompting comment to drive retention and replies.
5. **Realistic Non-AI Thumbnail & Real Archival Sources**:

- Generate a raw, archival-style thumbnail matching the video's aspect ratio (`9:16` or `16:9`) and subject-matched accent color, avoiding glossy AI aesthetics (use flat copy-stand desk lighting, aged paper/newsprint texture, grease-pencil circles, and stark documentary typography).
- Retrieve and cite real historical photos and verified web sources from the internet for authentic reference.

## Core Rules

- Maintain one continuous camera with no hard cuts, except iris wipes into and out of the vintage 2D insert and the glitch transition into the end title.
- Use the chosen subject-matched accent color strictly for meaning: circles, underlines, strings, pins, route paths, stamps, key labels, and the end title.
- Keep all historical crime depictions non-graphic: rely on silhouettes, architectural stills, typed records, flashes, smoke, and intertitles.
- Encode final shareable deliverables at CRF 24 (`yuv420p`, `+faststart`) so film grain does not inflate file size.
