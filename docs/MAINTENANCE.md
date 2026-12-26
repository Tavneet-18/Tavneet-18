# Maintenance

## Change words

Edit `README.md`. "Currently exploring" is a plain list under the `EXPLORING` comment. Leave the two `ACTIVITY` comments in place, because a script writes between them.

## Change a floor

1. Edit its entry in `scripts/scenes.py`: lettering, cable path, lights.
2. Run `python scripts/build_scenes.py keepr`. Add `--grid` to get `grid-keepr.png` with coordinates.
3. Run `python scripts/validate_assets.py`. It fails if the cable no longer meets the next floor.

You need Python with Pillow, and Chrome. The clean artwork is in `assets/plates`.

## Add a project

Generate a 1536 × 1024 illustration with the shared style in [ASSET_PROMPTS.md](ASSET_PROMPTS.md), save it as `assets/plates/<name>.webp` with flat `#001168` edges, add a scene, then copy one of the README blocks. Add the name to `order` in `scripts/validate_assets.py`.

## The engine room

`.github/workflows/update-activity.yml` runs every Monday, or when you press **Run workflow**. It uses the repository's own token, reads public data only, and commits only when the picture changes. If GitHub's answer is missing or incomplete it stops and leaves the last picture alone.

By hand, in PowerShell:

```powershell
$env:GITHUB_TOKEN = gh auth token; python scripts/generate_activity.py
```

Contribution days follow the time zone GitHub uses for the token, so a late evening commit can land one day apart between a local run and the scheduled one.

## How the images work on GitHub

- Each floor is an SVG with the painting embedded inside it and light drawn on top. That is why ten moving floors weigh about 4 MB.
- `prefers-reduced-motion` visitors get the still `.webp`.
- Firefox gets the still too, and a GIF for the hero, through the `min--moz-device-pixel-ratio` query. GitHub serves SVGs with a strict security header, and Firefox could not be tested here. If the SVGs turn out fine in Firefox, delete that query from the README.
- Put a linked picture inside a `<div>`. GitHub breaks it apart otherwise.
- `workshop-hero.gif` is a separate export. Remake it if you change the hero.

## Things left out on purpose

LinkedIn, email, X and a personal website could not be verified, so they are not linked. Add them to the last line of the README. When Keepr, Open Office or SafeSphere get a public repository or demo, add the link and change the status line.
