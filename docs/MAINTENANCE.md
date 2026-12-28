# Maintenance

## Change words
- Project text, tools and links: edit `README.md`.
- Labels inside the core and frontier pictures: edit `studio/copy.json`, then render those scenes again. Keep six frontier labels and six core layers. Update the matching README text too.

## Render a picture again
Needs Node, Chrome, Python with Pillow and fontTools, ffmpeg, and `npm install --no-save puppeteer-core`.

```
node studio/render.mjs core --still 0.3 --out frames        # one test frame
node studio/render.mjs core --out frames                    # all frames; add --force to replace old ones
python scripts/encode_assets.py frames core
python scripts/validate_profile.py --links
```

Leave `frames/` out of git. If Chrome is somewhere unusual, set `CHROME` to its path.

## Momentum
`.github/workflows/update-activity.yml` redraws it every Monday and can be started by hand under Actions. It uses the token GitHub gives every workflow, reads public contributions only, and commits only when something changed. If GitHub's answer is missing or does not add up, the job fails and the old picture stays.

To test locally: `GITHUB_TOKEN=... python scripts/generate_activity.py`

## Avatars
Three options in `assets/avatar`. GitHub has no file-based avatar, so upload one under Settings → Public profile.
