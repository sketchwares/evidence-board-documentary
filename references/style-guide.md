# Visual Style Guide

## 1. Core Grammar
- **One continuous camera** across a single large world canvas (`WW x WH`). Smooth eased pans, drifts, zooms (in log space), and subtle tilts; no hard cuts.
- **Shallow 3D evidence cards**: rotated +/-2 to 6 degrees, soft drop shadow, warm cream paper border (`RGB 234, 227, 210`).
- **One subject-matched accent color**: used strictly for circles, underlines, connecting strings, pins, dashed routes, stamps, key labels, and the end title.
- **Audio-synced marks**: circles and underlines draw on in 8-15 frames synced to spoken trigger words with hand-drawn wobble.
- **Two typefaces**: bold monospace (`LiberationMono-Bold` or `FreeMonoBold`) for labels and typed records; bold serif (`Caladea-Bold` or `DejaVuSerif-Bold`) for years, stamps, intertitles, and titles.
- **Film texture**: subtle grain, soft vignette, and gentle RGB split + camera shake on stamp slams.

## 2. Surfaces & Subject-Matched Accent Palettes
| Theme / Subject | Board Surface (BGR) | Subject-Matched Accent (RGB / Hex) | Visual Inspiration |
|---|---|---|---|
| Rural Mail / Roadside Mystery | Chalk Case Board `(28, 34, 26)` | Signal Amber-Gold `(229, 154, 26)` `#e59a1a` | School bus, warning signs, manila envelopes |
| Electronics / Radiation / Lab | Lead-Slate Dossier `(34, 30, 28)` | Geiger Phosphor Green `(74, 222, 128)` `#4ade80` | Oscilloscopes, sheet lead, hilltop signals |
| Historic Farmhouse / Period Case | Walnut-Charcoal `(24, 28, 34)` | Deep Oxblood Crimson `(200, 40, 40)` `#c82828` | Wax seals, railroad timetables, lantern night |
| Urban Heist / Rainy City | Tokyo Indigo-Slate `(38, 28, 22)` | Road-Flare Signal Orange `(255, 90, 31)` `#ff5a1f` | Road flares, police beacons, bank hanko ink |
| Geopolitics / Maritime / Espionage | Dark Teal Map Board `(42, 40, 22)` | Editorial Red `(208, 49, 45)` `#d0312d` | War-room maps, cables, diplomatic dossiers |

## 3. Beat Recipes
- `YEAR_CARD`: Dimmed frame, subtle accent glow flash, rolling serif year between horizontal rules.
- `REVEAL_PHOTO`: Back-out scale settle with slight vertical slide and slow camera push.
- `DOC_FOCUS`: Glide to tracked paper card; exact underline or wobble circle draws on the key line.
- `NAME_TAG`: Dark tape mono label types on at 22-24 chars/s with accent leader line to a card border pin.
- `CONNECT`: Eased accent string with slight gravity sag and pushpins at both endpoints.
- `STAMP`: Overshoot slam with camera shake and subtle RGB channel split (1-2 per short).
- `VINTAGE 2D INSERT`: Iris in -> sepia schematic map -> side-view boiling-ink scene on twos (12 fps, 30 fps for impact flash) -> double-bordered intertitle card -> iris out.
- `NETWORK_REVEAL` & `TITLE_GLITCH`: Full-board pull-out with returning tags, final stamp, and horizontal-slice glitch end title fading to black.

## 4. Non-AI Archival Thumbnail Rules
- Use flat overhead copy-stand desk lighting (no dramatic 3D rim lights or glossy HDR skin).
- Center on a weathered primary paper artifact (notebook page, newspaper clipping, police case sheet, or letter) with one bold hand-drawn grease-pencil circle in the subject's accent color.
- Tuck 1-2 grainy black-and-white archival stills or period tickets beneath the centerpiece with a dull brass thumbtack.
- Place two short, high-contrast headline lines in the lower third (off-white + subject accent color).
