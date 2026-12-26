"""Build every illustrated floor of the README from its clean plate.

  python scripts/build_scenes.py            build everything
  python scripts/build_scenes.py keepr      build one floor
  python scripts/build_scenes.py --grid x   draw a coordinate grid, for placing things

For each scene in scripts/scenes.py this writes
  <out>.webp   the still image (used for reduced motion and as a fallback)
  <out>.svg    the same picture with the light, signal and ambient loops on top

Needs Pillow and a local Chrome, Edge or Chromium (set CHROME to choose one).
"""
import base64
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import kit
from scenes import SCENES

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
QUALITY = 80


def browser():
    names = [os.environ.get("CHROME"), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("msedge")]
    for n in names:
        if n and Path(n).exists():
            return n
    sys.exit("No Chrome, Edge or Chromium found. Set the CHROME environment variable.")


def shoot(svg, w, h):
    """Rasterise an SVG string with the bundled fonts, exactly w x h pixels."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        page, png = Path(t, "p.html"), Path(t, "p.png")
        f = (ASSETS / "fonts").as_uri()
        page.write_text(
            f"<style>@font-face{{font-family:Tight;src:url({f}/InterTight.ttf);font-weight:100 900}}"
            f"@font-face{{font-family:Plex;src:url({f}/IBMPlexMono-Medium.ttf)}}"
            f"*{{margin:0}}body{{background:{kit.BG}}}svg{{display:block}}</style>{svg}", encoding="utf-8")
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--allow-file-access-from-files", f"--user-data-dir={t}/u", "--virtual-time-budget=3000",
                        f"--window-size={w},{h+200}", f"--screenshot={png}", page.as_uri()],
                       check=True, capture_output=True, timeout=90)
        return Image.open(png).convert("RGB").crop((0, 0, w, h)).copy()


def text(t):
    fam = {"tight": "Tight", "mono": "Plex"}[t.get("font", "tight")]
    return (f'<text x="{t["x"]}" y="{t["y"]}" font-family="{fam}" font-weight="{t.get("weight", 800)}" '
            f'font-size="{t["size"]}" letter-spacing="{t.get("track", -t["size"]*.035)}" '
            f'text-anchor="{t.get("anchor", "start")}" fill="{t.get("fill", kit.IVORY)}">{t["text"]}</text>')


def mask_defs(s, h):
    """Areas where architecture stands in front of the cable."""
    if not s.get("hide"):
        return "", ""
    polys = "".join(f'<polygon points="{p}" fill="#000"/>' for p in s["hide"])
    return (f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{kit.W}" height="{h}">'
            f'<rect width="{kit.W}" height="{h}" fill="#fff"/>{polys}</mask>', 'mask="url(#m)"')


def minify(svg):
    return re.sub(r">\s+<", "><", re.sub(r"\s*\n\s*", "", svg))


def build(name, grid=False):
    s = SCENES[name]
    plate = ASSETS / "plates" / f"{s.get('plate', name)}.webp"
    w, h = Image.open(plate).size
    mdef, mask = mask_defs(s, h)
    cables = [s["cable"]] if isinstance(s.get("cable"), str) else s.get("cable", [])
    still = "".join(kit.cable_still(c, mask) for c in cables)
    tail = s.get("taper")
    if tail:
        still += kit.cable_taper(tail["d"], tail["w0"], tail["w1"])
    rules = ""
    if grid:
        rules = "".join(f'<path d="M{x} 0V{h}" stroke="#0ff" stroke-opacity=".5"/><text x="{x+2}" y="16" fill="#0ff" font-size="17">{x}</text>' for x in range(0, w, 100))
        rules += "".join(f'<path d="M0 {y}H{w}" stroke="#0ff" stroke-opacity=".5"/><text x="2" y="{y-3}" fill="#ff0" font-size="17">{y}</text>' for y in range(0, h, 100))
    base = shoot(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><defs>{kit.DEFS}{mdef}'
                 '<filter id="halo" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="11"/></filter>'
                 '<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4"/></filter></defs>'
                 f'<image width="{w}" height="{h}" href="{plate.as_uri()}"/>{still}'
                 f'{"".join(text(t) for t in s.get("text", []))}{rules}</svg>', w, h)
    if grid:
        base.save(ROOT / f"grid-{name}.png")
        return f"{name}: grid"
    out = ASSETS / s["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    # the still also carries anything that only exists as vector art (rotating solids)
    if s.get("solid"):
        buf = io.BytesIO()
        base.save(buf, "PNG")
        b64 = base64.b64encode(buf.getvalue()).decode()
        shot = shoot(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">'
                     f'<image width="{w}" height="{h}" href="data:image/png;base64,{b64}"/>{s["solid"](False)}</svg>', w, h)
    else:
        shot = base
    shot.save(out.with_suffix(".webp"), quality=90 if s.get("still_only") else QUALITY, method=6)
    if s.get("still_only"):
        return f"{name}: plate only"
    buf = io.BytesIO()
    base.save(buf, "WEBP", quality=QUALITY, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode()
    signals = "".join(kit.cable_signal(c, mask, s.get("dur", 8)) for c in cables)
    if tail:
        signals += kit.cable_taper(tail["d"], tail["w0"], tail["w1"], live=True)
    css = kit.CSS
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
           f'<title>{s["alt"]}</title><style>{css}</style><defs>{kit.DEFS}{mdef}</defs>'
           f'<image width="{w}" height="{h}" href="data:image/webp;base64,{b64}"/>'
           f'{s["solid"](True) if s.get("solid") else ""}{"".join(s.get("ambient", []))}{signals}</svg>')
    out.with_suffix(".svg").write_text(minify(svg), encoding="utf-8")
    return f"{name}: webp {out.with_suffix('.webp').stat().st_size//1024} KB, svg {out.with_suffix('.svg').stat().st_size//1024} KB"


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")] or list(SCENES)
    with ThreadPoolExecutor(4) as ex:
        for line in ex.map(lambda n: build(n, "--grid" in sys.argv), args):
            print(line)
