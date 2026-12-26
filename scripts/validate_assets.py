"""Check the README before publishing: paths, weights, seams, alt text and (with --links) URLs."""
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from scenes import ACTIVITY_CABLE, SCENES

ROOT = Path(__file__).resolve().parent.parent
LIMIT_KB = {".svg": 700, ".webp": 450, ".gif": 2500, ".png": 2500}
PAGE_MB = 7
md = (ROOT / "README.md").read_text(encoding="utf-8")
bad, notes = [], []

local = {u for u in re.findall(r'(?:src|srcset|href)="([^"]+)"', md) + re.findall(r"\]\(([^)\s]+)\)", md) if not u.startswith("http")}
for u in sorted(local):
    f = ROOT / u
    if not f.is_file():
        bad.append(f"missing file: {u}")
        continue
    kb = f.stat().st_size / 1024
    if kb > LIMIT_KB.get(f.suffix, 500):
        bad.append(f"too heavy: {u} is {kb:.0f} KB")
    if f.suffix == ".svg":
        ET.parse(f)
        t = f.read_text(encoding="utf-8")
        if re.search(r"<script|<foreignObject|\bon\w+=|href=\"(?!data:|#)", t):
            bad.append(f"{u} uses something GitHub blocks inside images")
    else:
        with Image.open(f) as im:
            im.verify()

weight = sum((ROOT / u).stat().st_size for u in set(re.findall(r'<img src="([^"]+)"', md)) if (ROOT / u).is_file()) / 1048576
if weight > PAGE_MB:
    bad.append(f"the page loads {weight:.1f} MB, limit {PAGE_MB}")

for tag in re.findall(r"<img [^>]*>", md):
    if "alt=" not in tag:
        bad.append(f"no alt text: {tag[:70]}")
for tag in ("<script", "<style", "<iframe", " style=", " class="):
    if tag in md:
        bad.append(f"GitHub strips {tag.strip()}")

if re.search(r"^<a [^>]*><picture>", md, re.M):
    bad.append("a line starting with <a><picture> is split apart by GitHub: wrap it in a <div>")

# the cable must leave each floor exactly where the next one picks it up
order = ["hero", "introduction", "keepr", "devlore", "safesphere", "open-office", "tools", "engine-room", None, "laboratory", "closing"]
paths = [ACTIVITY_CABLE if n is None else SCENES[n]["cable"] for n in order]
paths = [p if isinstance(p, str) else p[0] for p in paths]
for a, b, x, y in zip(paths, paths[1:], order, order[1:]):
    end, start = re.findall(r"[\d.]+", a)[-2:], re.findall(r"[\d.]+", b)[:2]
    if end[0] != start[0] or end[1] != "1024" or start[1] != "0":
        bad.append(f"cable broken between {x or 'activity'} and {y or 'activity'}: {end} -> {start}")
used = [u for u in re.findall(r'<img src="([^"]+)"', md) if "icons" not in u]
if len(used) != len(order):
    bad.append(f"README shows {len(used)} floors, expected {len(order)}")

if "--links" in sys.argv:
    for u in sorted(set(re.findall(r'https?://[^\s")<>]+', md))):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15)
            notes.append(f"{r.status} {u}")
        except Exception as e:
            bad.append(f"link failed: {u} ({e})")

print("\n".join(notes))
print(f"{len(local)} local files, page weight {weight:.1f} MB, {len(paths)-1} cable seams")
if bad:
    sys.exit("PROBLEMS\n" + "\n".join(bad))
print("All checks passed")
