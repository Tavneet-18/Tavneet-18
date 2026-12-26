# Design system

One building, seen from the roof down to the horizon. [The original poster](reference.webp) sets the look.

## Colour

| Name | Hex | Used for |
| --- | --- | --- |
| Cobalt | `#001168` | The void. Sampled from the artwork, and the only colour allowed at an image edge |
| Midnight | `#061343` | Deep shadow |
| Ultramarine | `#12368A` | Screens, blueprints |
| Vermilion | `#FF570A` | Sun, cable, icons |
| Illuminated orange | `#FF8A24` | Lamp glow, wire solids |
| Warm ivory | `#FFF0CE` | Lettering, the electric signal |
| Architectural cream | `#DCC6A6` | Concrete |
| Shadow black | `#080E20` | Ink, lettering on concrete |

Cobalt is a little deeper than the brief's `#071D66` because that is what the poster really contains.

## Type

- **Inter Tight, ExtraBold**: the name, project names and the closing line. It is the closest open licence match to the poster's Helvetica style.
- **IBM Plex Mono, Medium**: the small line under the name and the month labels.
- Everything meant to be read at length is native GitHub text.

Both fonts are under the SIL Open Font License, included in `assets/fonts`. Lettering in artwork is at least 40 px on the 1536 px canvas, about 9 px on a phone.

## Canvas and seams

- Every floor is 1536 × 1024 and shown at full width.
- The top and bottom edges are flat cobalt, crossed by only two things:
  - **the spine**, a concrete pylon 112 px wide, always centred on x = 768 behind the rooms
  - **the cable**, at the x positions listed in `SEAMS` in `scripts/scenes.py`
- Rooms alternate left and right, and the name sits in the empty side.

## The cable

Dark sheath 12 px, vermilion 9 px, light core 4.4 px, hot line 1.6 px, a soft halo and a contact shadow. It starts in the server bay of the hero and thins out into the sun on the last floor.

## Motion

- The signature is a short ivory pulse running along the cable every few seconds.
- Everything else is quiet: lamps breathe, stars twinkle, solids turn, the radar sweeps. Nothing flashes.
- Loops last 4 to 14 seconds and have no visible restart. The wire solids turn exactly 72°, their own symmetry, so the last frame is the first.
- Each image loops on its own. The floors are aligned, not synchronised.
