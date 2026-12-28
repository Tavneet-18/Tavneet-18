"""Draw Momentum: one cell of light for every day of the last year, falling towards the singularity.

  GITHUB_TOKEN=... python scripts/generate_activity.py          fetch, draw, update README
  python scripts/generate_activity.py --data saved.json         draw from a saved response
  python scripts/generate_activity.py --save saved.json         also keep the response

Writes assets/activity/momentum.svg, momentum-still.svg and the text between the ACTIVITY
markers in README.md. If GitHub cannot be reached, or its answer does not add up, it stops with
an error and leaves the previous files alone. It never guesses a number.
"""
import argparse
import base64
import datetime as dt
import json
import math
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
LOGIN = os.environ.get("PROFILE_LOGIN", "Tavneet-18")
OUT = ROOT / "assets" / "activity"

QUERY = """query($login:String!){user(login:$login){
 contributionsCollection{
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}
  commitContributionsByRepository(maxRepositories:25){repository{nameWithOwner url isPrivate}
   contributions(first:1,orderBy:{field:OCCURRED_AT,direction:DESC}){nodes{occurredAt}}}}
}}"""

W, H, CX, CY, DROP = 1280, 900, 640, 468, 48  # centre of the spiral; DROP moves the background plate down to meet it
TURNS, R_OUT, R_IN, SQUASH, START = 2.55, 530, 262, .575, .105   # spiral, in pixels and turns
LEVEL = {"FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
WARM, SILVER, GOLD = "#F5F1E8", "#C9D1E0", "#DCA85A"
# top, left and right face of a cell, by level
SKIN = [("#16234F", "#0B1230", "#0E1840"), ("#FF681E", "#8F2A0C", "#C2410F"), ("#FF8A3C", "#A93410", "#E5561A"),
        ("#FFB469", "#C9480F", "#FF7326"), ("#FFE3B5", "#E8661C", "#FF9A48")]
SEAM_IN, SEAM_OUT = .86 * W, .14 * W          # must match SEAM in studio/draw.js


def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-readme"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code < 500:                  # a refused token will not improve by asking again
                sys.exit(f"GitHub refused the request ({e.code}). Nothing was changed.")
            why = e
        except OSError as e:
            why = e
        time.sleep(3 * (attempt + 1))
    sys.exit(f"GitHub could not be reached ({why}). Nothing was changed.")


def check(data):
    if data.get("errors") or not (data.get("data") or {}).get("user"):
        sys.exit(f"GitHub returned no usable data: {data.get('errors')}")
    cc = data["data"]["user"]["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = sorted((d for w in cal["weeks"] for d in w["contributionDays"]), key=lambda d: d["date"])
    if len(days) < 360 or sum(d["contributionCount"] for d in days) != cal["totalContributions"]:
        sys.exit("The contribution calendar is incomplete, so nothing was changed.")
    return cc, days, cal["totalContributions"]


class Type:
    """Turns words into outlines, so the picture needs no font to be installed."""

    def __init__(self, name):
        self.f = TTFont(ROOT / "assets" / "fonts" / name)
        self.g, self.c, self.u = self.f.getGlyphSet(), self.f.getBestCmap(), self.f["head"].unitsPerEm

    def width(self, s, size):
        return sum(self.g[self.c[ord(ch)]].width for ch in s) * size / self.u

    def put(self, s, x, y, size, fill, anchor="start"):
        k, w = size / self.u, self.width(s, size)
        x -= w if anchor == "end" else w / 2 if anchor == "middle" else 0
        pen = SVGPathPen(self.g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for ch in s:
            glyph = self.g[self.c[ord(ch)]]
            glyph.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += glyph.width * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def place(u):
    """u = 0 is today, on the outer rim. u = 1 is a year ago, at the edge of the hole."""
    r = R_OUT * (R_IN / R_OUT) ** u
    a = (START + TURNS * (1 - (1 - u) ** 1.12)) * math.tau
    return CX + math.cos(a) * r, CY + 24 * (1 - u) + math.sin(a) * r * SQUASH, r / R_OUT


def cell(x, y, k, level):
    s = (8.6 if level else 11) * k ** .8 + 1.2
    h = (3 if not level else 24 + 17 * level) * k
    t, l, r = SKIN[level]
    q = s * .56
    top = f"M{x:.1f} {y-h-q:.1f}l{s:.1f} {q:.1f}l{-s:.1f} {q:.1f}l{-s:.1f} {-q:.1f}z"
    left = f"M{x-s:.1f} {y-h:.1f}l{s:.1f} {q:.1f}v{h:.1f}l{-s:.1f} {-q:.1f}z"
    right = f"M{x+s:.1f} {y-h:.1f}l{-s:.1f} {q:.1f}v{h:.1f}l{s:.1f} {-q:.1f}z"
    edge = "" if level else ' stroke="#3C5BC4" stroke-opacity=".75" stroke-width=".9"'
    return f'<path fill="{l}" d="{left}"/><path fill="{r}" d="{right}"/><path fill="{t}"{edge} d="{top}"/>', h


def braid(points, seed, move):
    """The same twisted orange and blue stream that crosses the rendered images."""
    p = [points[0], *points, points[-1]]
    line = []
    for i in range(len(points) - 1):
        a, b, c, d = p[i:i + 4]
        for j in range(24):
            f = j / 24
            line.append([.5 * (2 * b[q] + (c[q] - a[q]) * f + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * f * f + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * f ** 3) for q in (0, 1)])
    line.append(points[-1])
    rnd, out = random.Random(seed), []
    core = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in line)
    out.append(f'<path d="{core}" stroke="#2A5CFF" stroke-width="40" opacity=".10" filter="url(#s)"/><path d="{core}" stroke="#FF5A14" stroke-width="20" opacity=".22" filter="url(#s)"/>')
    for n in range(14):
        hot, rad, d = n % 2, rnd.uniform(6, 13), []
        ph = (0 if hot else math.pi) + rnd.uniform(-.7, .7)
        for i, (x, y) in enumerate(line):
            a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            m = math.hypot(dx, dy) or 1
            o = math.sin(ph + i / len(line) * math.tau * 2.2) * rad
            d.append(f"{x - dy / m * o:.1f} {y + dx / m * o:.1f}")
        col = rnd.choice(["#FF681E", "#FF8A3C", "#E93418"] if hot else ["#287BFF", "#1F5BFF", "#64D8FF"])
        path = "M" + "L".join(d)
        out.append(f'<path d="{path}" stroke="{col}" stroke-width="{rnd.uniform(1, 2.2):.1f}" opacity="{rnd.uniform(.55, .95):.2f}"/>')
        if move and n < 8:
            out.append(f'<path class="p" style="animation-delay:-{rnd.uniform(0, 6):.1f}s" d="{path}" stroke="{"#FFD9B0" if hot else "#C4EEFF"}" stroke-width="2.6" stroke-dasharray="7 393"/>')
    return f'<g fill="none">{"".join(out)}</g>'


def draw(days, total, move):
    big, mono = Type("Archivo-Display.ttf"), Type("IBMPlexMono-Medium.ttf")
    n, cells, lights, months, year = len(days), [], [], [], []
    for i, d in enumerate(days):
        u = (n - 1 - i) / (n - 1)
        x, y, k = place(u)
        lv = LEVEL.get(d["contributionLevel"], 0) if d["contributionCount"] else 0
        art, h = cell(x, y, k, lv)
        date = dt.date.fromisoformat(d["date"])
        tip = f"<title>{d['contributionCount']} on {date.day} {date:%b %Y}</title>"
        delay = f' style="animation-delay:-{i % 9 * .7:.1f}s"' if lv and move else ""
        cells.append((y, f'<g{" class=" + chr(34) + "l" + chr(34) + delay if lv else ""}>{tip}{art}</g>'))
        if lv:
            lights.append(f'<ellipse cx="{x:.0f}" cy="{y - h * .4:.0f}" rx="{46 * k:.0f}" ry="{h * .7 + 26:.0f}" fill="url(#g)"/>'
                          f'<rect x="{x - 1.5:.1f}" y="{y - h - 120 * k:.0f}" width="3" height="{120 * k:.0f}" fill="url(#b)"/>')
        if date.day == 1:
            months.append((u, date, x, y, k))
    cells.sort(key=lambda c: c[0])
    marks, tall = [], [place((n - 1 - i) / (n - 1)) for i, d in enumerate(days) if d["contributionCount"]]
    for u, date, x, y, k in months:           # name the months on the outer turn, where there is room
        if u < .43:
            dx, dy = x - CX, (y - CY) / SQUASH
            m = math.hypot(dx, dy)
            out = 92 if any(abs(x - q[0]) < 40 and -30 < q[1] - y < 130 for q in tall) else 44    # step clear of a tower
            tx, ty = x + dx / m * out, y + dy / m * 34 + 9
            marks.append(f'<path d="M{x + dx / m * 13:.0f} {y + dy / m * 11:.0f}L{x + dx / m * 24:.0f} {y + dy / m * 19:.0f}" stroke="{SILVER}" stroke-width="1.6"/>'
                         + mono.put(f"{date:%b}", min(max(tx, 36), W - 36), ty, 25, SILVER, "middle"))
    plate = base64.b64encode((ROOT / "assets" / "activity" / "well.webp").read_bytes()).decode()
    active = sum(d["contributionCount"] > 0 for d in days)
    label = f"{total} public contributions on {active} days in the last 12 months"
    tx, ty, _ = place(0)
    spiral = "M" + "L".join("{:.0f} {:.0f}".format(*place(i / 200)[:2]) for i in range(201))
    motes = "".join(f'<circle r="{2.2 + i % 3 * .8}" fill="{("#64D8FF", "#FF9A48", "#C9D1E0")[i % 3]}" opacity=".9"><animateMotion dur="26s" begin="-{i * 2.6:.1f}s" repeatCount="indefinite" path="{spiral}"/></circle>' for i in range(10)) if move else ""
    css = "<style>.l{animation:l 5s ease-in-out infinite}@keyframes l{50%{opacity:.72}}.p{animation:p 6s linear infinite}@keyframes p{from{stroke-dashoffset:400}to{stroke-dashoffset:0}}@media (prefers-reduced-motion:reduce){.l,.p{animation:none}}</style>" if move else ""
    s = str(total)
    legend = ""
    for i in range(5):
        legend += f'<g transform="translate({72 + i * 34} {H - 78}) scale({1 if not i else .5})">{cell(0, 0, 1.0, i)[0]}</g>'
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{label}. One cell per day, today on the outer rim, a year ago at the edge of the black hole.</title>{css}',
        '<defs><radialGradient id="g"><stop stop-color="#FF681E" stop-opacity=".75"/><stop offset="1" stop-color="#FF681E" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="b" x2="0" y2="1"><stop stop-color="#FFB469" stop-opacity="0"/><stop offset="1" stop-color="#FFE3B5"/></linearGradient>'
        '<filter id="s" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter></defs>',
        f'<rect width="{W}" height="{H}" fill="#030305"/><image y="{DROP}" width="{W}" height="{H}" href="data:image/webp;base64,{plate}"/>',
        braid([(SEAM_IN, -40), (SEAM_IN - 6, 26), (1010, 60), (1100, 128), (1236, 190), (1262, 420), (1246, 690), (1130, 840), (860, 872), (480, 876), (240, 868), (SEAM_OUT, 940)], 4, move),
        f'<g>{"".join(marks)}</g>', "".join(lights), "".join(c for _, c in cells), motes,
        big.put("MOMENTUM", 56, 104, 92, WARM), mono.put("Today", tx + 30, ty + 40, 25, WARM, "middle"), big.put(s, 58, 160, 46, "#FF681E"),
        mono.put(f"public contribution{'' if total == 1 else 's'}", 58 + big.width(s, 46) + 14, 158, 24, SILVER),
        mono.put("one cell = one day", 58, H - 140, 24, SILVER), legend,
        mono.put("none to most", 58 + 5 * 34 + 14, H - 74, 24, SILVER), "</svg>"]
    return "".join(parts), active


def recent(cc, limit=4):
    rows = []
    for r in cc["commitContributionsByRepository"]:
        repo, nodes = r["repository"], r["contributions"]["nodes"]
        if repo["isPrivate"] or not nodes or repo["nameWithOwner"].lower() == f"{LOGIN}/{LOGIN}".lower():
            continue
        rows.append((nodes[0]["occurredAt"], repo))
    rows.sort(key=lambda r: r[0], reverse=True)
    out = []
    for when, repo in rows[:limit]:
        t = dt.datetime.fromisoformat(when.replace("Z", "+00:00"))
        out.append(f"[{repo['nameWithOwner'].split('/')[1]}]({repo['url']}) ({t.day} {t:%b %Y})")
    return out


def update_readme(total, active, repos):
    p = ROOT / "README.md"
    s = p.read_text(encoding="utf-8")
    block = f"{total} public contributions on {active} days in the last 12 months." + (f" Latest public commits: {', '.join(repos)}." if repos else "")
    new, n = re.subn(r"(<!-- ACTIVITY:START[^>]*-->\n).*?(\n<!-- ACTIVITY:END -->)", lambda m: m[1] + block + m[2], s, flags=re.S)
    if n != 1:
        sys.exit("README.md needs exactly one ACTIVITY:START / ACTIVITY:END pair.")
    p.write_text(new, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data")
    ap.add_argument("--save")
    a = ap.parse_args()
    raw = json.loads(Path(a.data).read_text(encoding="utf-8")) if a.data else fetch(os.environ.get("GITHUB_TOKEN") or sys.exit("Set GITHUB_TOKEN first."))
    cc, days, total = check(raw)
    if a.save:
        Path(a.save).write_text(json.dumps(raw), encoding="utf-8")
    (moving, active), (still, _) = draw(days, total, True), draw(days, total, False)
    update_readme(total, active, recent(cc))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "momentum.svg").write_text(moving, encoding="utf-8", newline="\n")
    (OUT / "momentum-still.svg").write_text(still, encoding="utf-8", newline="\n")
    print(f"{total} contributions on {active} days, {len(days)} cells drawn")
