# Animation system

GitHub runs no scripts in a README and pictures cannot react to scrolling or to each other. Each picture is its own seamless loop; the stream positions and shared light make them read as one place.

## How the pictures are made

Nothing here is stock art or AI-generated imagery. `studio/` is a small renderer that runs in headless Chrome and writes PNG frames.

| Part | What it does |
|:--|:--|
| `shaders/singularity.glsl` | Integrates each ray along its path around a non-rotating (Schwarzschild) black hole, then finds where it meets the disk of 480 parts |
| `shaders/artifact.glsl` | Traces glass, chrome and circuitry for the four projects and the core, with refraction and slight dispersion |
| `shaders/{keepr,devlore,safesphere,open-office,core,avatar-core}.glsl` | One object each |
| `draw.js` | The stream, the drawn scenes (intro, value, frontier, closing) and all lettering |
| `studio.js` | Samples, motion blur, bloom and tone |

SafeSphere's globe uses NASA elevation and city-light maps, which are in the public domain.

## Why the loops have no seam

- Every moving value depends on time `t` from 0 to 1 and returns to its start: whole turns, sines, or a whole number of steps.
- Disk rings turn by a whole number of parts per loop, faster near the hole. Parts repeat at that same interval, so the last frame meets the first.

## Loops

Lengths and frame rates are in `studio/scenes.json`. The hero lasts 8 seconds, the value engine 9, the phone hero 7, everything else 6. Momentum is an SVG with CSS and SMIL motion.

Visitors who ask for reduced motion get a still version of every picture.
