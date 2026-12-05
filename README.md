# Evidence Board Documentary Skill

An open-source Agent Skill and Python/FFmpeg rendering pipeline for producing **9:16 vertical Shorts** (`1080x1920`) and **16:9 landscape documentaries** (`1920x1080`) in code—complete with continuous evidence-board camera work, subject-matched color accents, mathematically anchored annotations, custom vintage 2D silent-film inserts, synthesized SFX/music beds, and ready-to-post YouTube upload packaging.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Demo

Made entirely with this skill: a 34-second 9:16 Short about the 1968 "300 Million Yen" robbery (Fuchu, Tokyo).

![Preview](docs/preview.gif)

| Year card | Evidence card | Vintage insert | Archival photo | End title |
|---|---|---|---|---|
| ![](docs/01-year-card.jpg) | ![](docs/02-evidence-card.jpg) | ![](docs/03-vintage-insert.jpg) | ![](docs/04-archival-photo.jpg) | ![](docs/05-end-title.jpg) |

Full preview video: [`docs/preview.mp4`](docs/preview.mp4)

## Features

- **Continuous Evidence-Board Engine (`board_engine.py`):** Smooth eased camera pans, drifts, log-space zooms, shallow 3D pinned archival cards, mono tape labels, connecting strings with pushpins, wobble circles, stamps with camera shake & RGB split, rolling year cards, thesis overlays, and glitch end titles.
- **Zero-Drift Precision Geometry:** Uses `card_anchor()`, `make_paper_tracked()`, `text_underline_world()`, and `text_circle_world()` so underlines, circles, and strings lock onto rotated text baselines and card borders without manual coordinate guesswork.
- **Subject-Matched Color Accents:** Tailors the board surface and single accent color to every topic (e.g., Signal Amber-Gold `#e59a1a` for roadside mysteries, Geiger Phosphor Green `#4ade80` for electronics/radiation cases, Deep Oxblood Crimson `#c82828` for 1912 farmhouse mysteries, or Road-Flare Signal Orange `#ff5a1f` for urban heists).
- **Custom Vintage 2D Silent-Film Inserts (`vintage_engine.py`):** Boiling ink lines animated on twos (12 fps) switching to 30 fps for impact flashes, schematic maps, double-bordered intertitle cards, film grain, vertical scratches, dust, gate weave, and iris wipes.
- **Zero-Download Synthesized Audio (`sound_bed.py` + `mix_and_mux.sh`):** Generates dark drones, pulses, whooshes, typewriter clicks, pencil scratches, stamp thuds, projector clatter, and engine beds directly in NumPy, sidechain-ducked under your voiceover and normalized to **-14 LUFS**.
- **Built-In YouTube Upload Packaging:** Automatically delivers a clickable title (+ backups), description with hashtags, copy-paste tags, pinned comment, realistic non-AI-looking archival thumbnail, and real historical internet sources alongside every video.

## Repository Structure

```text
evidence-board-documentary/
├── SKILL.md                   # Agent Skill manifest & 4-stage workflow
├── README.md                  # Documentation & quick start
├── LICENSE                    # MIT License
├── .gitignore                 # Ignores rendered videos & temp QC files
├── references/
│   ├── style-guide.md         # Visual grammar, surfaces, accent palettes & thumbnail rules
│   └── engine-guide.md        # Coordinate system, precision anchoring API & 9:16/16:9 notes
└── scripts/
    ├── board_engine.py        # 9:16 / 16:9 evidence-board renderer (worked example)
    ├── vintage_engine.py      # 2D silent-film insert renderer (worked example)
    ├── align_timing.py        # FFmpeg silence-detect + syllable beat aligner
    ├── sound_bed.py           # Pure-NumPy documentary drone & SFX synthesizer
    ├── splice.sh              # Frame-accurate FFmpeg insert splicer
    └── mix_and_mux.sh         # Sidechain ducking + -14 LUFS loudnorm + CRF 24 H.264/AAC
```

## Prerequisites

- **Python 3.9+** with `numpy`, `opencv-python`, and `Pillow`
- **FFmpeg** (with `libx264` and `aac`)
- **Fonts** (Linux default packages `fonts-liberation2` and `fonts-crosextra-caladea`, or `DejaVu` fallbacks included automatically)

```bash
pip install -r requirements.txt
```

## Installation (Agent Skills)

### Option 1: Upload to Gemini / Claude / Agent Skills UI
Download the repository (or `.zip` release) and upload the `evidence-board-documentary/` folder containing `SKILL.md` to your agent's Skills Manager.

### Option 2: Clone into your local skills directory
```bash
git clone https://github.com/sketchwares/evidence-board-documentary.git
```

Then activate it in chat with prompts like:
- *"Use the evidence-board-documentary skill to make a 9:16 short about the 300 Million Yen Robbery"*
- *"Turn this voiceover MP3 into a 9:16 evidence-board documentary and match the color accent to the subject"*

> **Note:** `board_engine.py` and `vintage_engine.py` are worked examples (the 1968 robbery story). To make a new video, edit the story data (card text, timings, map coordinates, accent color) at the top of each script, or let your AI agent do it by following `SKILL.md`.

## Quick Start (Standalone CLI)

1. **Align voiceover timing:**
   ```bash
   python3 scripts/align_timing.py voiceover.mp3 sentences.txt
   ```
2. **Render contact-sheet QC stills before full render:**
   ```bash
   python3 scripts/board_engine.py stills 1.0,4.0,11.5,24.8,31.2
   python3 scripts/vintage_engine.py stills 14.2,17.8,20.4
   ```
3. **Render full board & vintage insert, then synthesize & mix audio:**
   ```bash
   python3 scripts/board_engine.py full 0 381 board_p1.mp4
   python3 scripts/vintage_engine.py full
   python3 scripts/board_engine.py full 648 1020 board_p2.mp4
   python3 scripts/sound_bed.py cues.json bed.wav
   bash scripts/mix_and_mux.sh combined_master.mp4 voiceover.mp3 bed.wav final_documentary.mp4
   ```

## License

Released under the [MIT License](LICENSE). Free to use, modify, and distribute for personal or commercial video projects.
