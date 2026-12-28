"""Check the README before publishing: paths, weights, stream seams, alt text and (with --links) URLs."""
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FILE_MB, PAGE_MB = 4.5, 24
md = (ROOT / "README.md").read_text(encoding="utf-8")
bad, notes = [], []

local = {u for u in re.findall(r'(?:src|srcset|href)="([^"]+)"', md) + re.findall(r"\]\(([^)\s]+)\)", md) if not u.startswith("http")}
for u in sorted(local):
    f = ROOT / u
    if not f.is_file():
        bad.append(f"missing file: {u}")
        continue
    if f.stat().st_size > FILE_MB * 1048576:
        bad.append(f"too heavy: {u} is {f.stat().st_size / 1048576:.1f} MB")
    if f.suffix == ".svg":
        ET.parse(f)
        if re.search(r"<script|<foreignObject|\bon\w+=|href=\"(?!data:|#)", f.read_text(encoding="utf-8")):
            bad.append(f"{u} uses something GitHub blocks inside images")
        continue
    with Image.open(f) as im:
        moving = getattr(im, "n_frames", 1) > 1
        if moving == u.endswith("-still.webp"):
            bad.append(f"{u} should {'not ' if moving else ''}be animated")
        if moving and im.info.get("loop") != 0:
            bad.append(f"{u} does not loop forever")

imgs = re.findall(r"<img [^>]*>", md)
page = sum((ROOT / u).stat().st_size for u in set(re.findall(r'<img src="([^"]+)"', md)) if (ROOT / u).is_file()) / 1048576
if page > PAGE_MB:
    bad.append(f"the page loads {page:.1f} MB, limit {PAGE_MB}")
bad += [f"no alt text: {t[:70]}" for t in imgs if not re.search(r'alt="[^"]{20,}"', t)]
if md.count("prefers-reduced-motion") < len(imgs):
    bad.append("an animated picture has no still version for reduced motion")
bad += [f"GitHub strips {t.strip()}" for t in ("<script", "<style", "<iframe", " style=", " class=") if t in md]
if re.search(r"^<a [^>]*>\s*<picture>", md, re.M) and not re.search(r"<div>\n<a ", md):
    bad.append("a linked picture must sit inside a <div>, or GitHub splits it apart")

# the activity picture must take over the stream exactly where the rendered scenes leave it
seam = dict(re.findall(r"(\w+):(\.\d+)", re.search(r"SEAM=\{([^}]+)\}", (ROOT / "studio/draw.js").read_text(encoding="utf-8"))[1]))
own = re.search(r"SEAM_IN, SEAM_OUT = (\.\d+) \* W, (\.\d+) \* W", (ROOT / "scripts/generate_activity.py").read_text(encoding="utf-8")).groups()
if own != (seam["momentum"], seam["frontier"]):
    bad.append(f"stream seams differ: {own} against {seam['momentum'], seam['frontier']}")
if len(json.loads((ROOT / "studio/copy.json").read_text(encoding="utf-8"))["frontier"]) != 6:
    bad.append("studio/copy.json needs exactly six frontier labels")

if "--links" in sys.argv:
    for u in sorted(set(re.findall(r'https?://[^\s")<>]+', md))):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15)
            notes.append(f"{r.status} {u}")
        except Exception as e:
            bad.append(f"link failed: {u} ({e})")

print("\n".join(notes))
print(f"{len(local)} local files, {len(imgs)} pictures, page weight {page:.1f} MB")
if bad:
    sys.exit("PROBLEMS\n" + "\n".join(bad))
print("All checks passed")
