"""Turn rendered frames into the looping WebP files the README uses, plus a still of each.

  python scripts/encode_assets.py <frames folder> [scene ...]      needs ffmpeg and Pillow
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CONF = json.loads((ROOT / "studio" / "scenes.json").read_text(encoding="utf-8"))
# scene: (output, quality, position of the still in the loop)
OUT = {
    "hero": ("hero/singularity", 40, 0), "hero-mobile": ("hero/singularity-mobile", 32, 0),
    "intro": ("sections/signal-origin", 38, .5), "keepr": ("projects/keepr", 38, .3), "devlore": ("projects/devlore", 38, .3),
    "safesphere": ("projects/safesphere", 38, .1), "open-office": ("projects/open-office", 38, .5),
    "core": ("sections/computational-core", 38, .3), "value": ("sections/value-engine", 42, .68),
    "frontier": ("sections/frontier", 38, .1), "closing": ("sections/closing", 32, .1),
    "well": ("activity/well", 86, None), "avatar-singularity": ("avatar/singularity", None, None),
    "avatar-core": ("avatar/computational-core", None, None), "avatar-horizon": ("avatar/event-horizon", None, None),
}


def run(name, frames):
    out, q, still = OUT[name]
    dst, src, c = ROOT / "assets" / out, frames / name, CONF[name]
    files = sorted(src.glob("*.png"))
    if len(files) != c["frames"]:
        return f"SKIPPED {name}: {len(files)} of {c['frames']} frames"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if still is None:
        img = Image.open(files[0]).convert("RGB")
        img.save(dst.with_suffix(".webp" if q else ".png"), **({"quality": q, "method": 6} if q else {"optimize": True}))
        return name
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(c["fps"]), "-i", str(src / "%04d.png"), "-c:v", "libwebp_anim",
                    "-vf", f"scale={min(c['W'], 1120)}:-2:flags=lanczos", "-pix_fmt", "yuv420p", "-quality", str(q), "-compression_level", "4", "-loop", "0", str(dst.with_suffix(".webp"))], check=True)
    Image.open(files[int(still * len(files))]).convert("RGB").save(f"{dst}-still.webp", quality=84, method=6)
    return f"{name}: {dst.with_suffix('.webp').stat().st_size / 1048576:.2f} MB"


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        for line in pool.map(lambda n: run(n, Path(sys.argv[1])), sys.argv[2:] or OUT):
            print(line)
