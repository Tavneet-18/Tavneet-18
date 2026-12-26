"""Light the windows of the Engine Room from real, public GitHub activity.

  GITHUB_TOKEN=... python scripts/generate_activity.py          fetch, draw, update README
  python scripts/generate_activity.py --data saved.json         draw from a saved response
  python scripts/generate_activity.py --save saved.json         also keep the response

Writes assets/generated/activity.webp and activity.svg, and the list between the
ACTIVITY markers in README.md. If GitHub cannot be reached or the answer is incomplete it
stops with an error and leaves the previous files alone. It never guesses a number.
"""
import argparse
import base64
import datetime as dt
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import kit
from scenes import ACTIVITY_CABLE

ROOT = Path(__file__).resolve().parent.parent
LOGIN = os.environ.get("PROFILE_LOGIN", "Tavneet-18")
OUT = ROOT / "assets" / "generated"

QUERY = """query($login:String!){user(login:$login){
 contributionsCollection{
  contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel}}}
  commitContributionsByRepository(maxRepositories:25){repository{nameWithOwner url isPrivate}
   contributions(first:1,orderBy:{field:OCCURRED_AT,direction:DESC}){totalCount nodes{occurredAt}}}
  pullRequestContributions(first:10,orderBy:{direction:DESC}){nodes{occurredAt pullRequest{title url repository{isPrivate nameWithOwner}}}}
 }
 repositories(first:100,privacy:PUBLIC,isFork:false,ownerAffiliations:OWNER){nodes{name
  languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
}}"""

# wall geometry, in pixels on the façade plate
LEFT, TOP, PITCH_X, PITCH_Y, WIN_W, WIN_H = 112, 404, 24.8, 40, 17, 31
LIT = {"FIRST_QUARTILE": "#B4430A", "SECOND_QUARTILE": "#F0600F", "THIRD_QUARTILE": "#FF9A35", "FOURTH_QUARTILE": "#FFDFA0"}
LANG_COLORS = ["#FF570A", "#2F5BD0", "#CF9440"]
INK = "#0B1020"


def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-readme"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code < 500:                      # a refused token will not improve by asking again
                sys.exit(f"GitHub refused the request ({e.code}). Nothing was changed.")
            why = e
        except OSError as e:
            why = e
        time.sleep(3 * (attempt + 1))
    sys.exit(f"GitHub could not be reached ({why}). Nothing was changed.")


def check(data):
    if data.get("errors") or not (data.get("data") or {}).get("user"):
        sys.exit(f"GitHub returned no usable data: {data.get('errors')}")
    user = data["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    if len(days) < 360 or sum(d["contributionCount"] for d in days) != cal["totalContributions"]:
        sys.exit("The contribution calendar is incomplete, so nothing was changed.")
    return user


def languages(user):
    """Share of code by bytes across public, non-fork repositories: top two plus the rest."""
    tot = {}
    for r in user["repositories"]["nodes"]:
        if r["name"].lower() == LOGIN.lower():     # this profile itself is not a project
            continue
        for e in r["languages"]["edges"]:
            tot[e["node"]["name"]] = tot.get(e["node"]["name"], 0) + e["size"]
    whole = sum(tot.values())
    if not whole:
        return []
    top = sorted(tot.items(), key=lambda kv: -kv[1])
    rows = [(n, v / whole) for n, v in top[:2]]
    if len(top) > 2:
        rows.append(("Other", 1 - sum(s for _, s in rows)))
    return rows


def font(name, size, weight=None):
    f = ImageFont.truetype(str(ROOT / "assets" / "fonts" / name), size)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def window(d, x, y, fill):
    x1, y1 = x + WIN_W, y + WIN_H
    def arch(p, c):
        d.pieslice((x - p, y - p, x1 + p, y + WIN_W + p), 180, 360, fill=c)
        d.rectangle((x - p, y + WIN_W / 2, x1 + p, y1 + p), fill=c)
    arch(2.4, "#4A4238")
    arch(0, fill)
    d.rectangle((x - 3.6, y1 + 1.5, x1 + 3.6, y1 + 4.6), fill="#F3E4C8")       # sill
    d.line((x + WIN_W / 2, y + 1, x + WIN_W / 2, y1), fill="#4A4238", width=2)
    d.line((x, y + WIN_H * .52, x1, y + WIN_H * .52), fill="#4A4238", width=2)


def draw(user):
    S = 2                                     # supersample the ink work
    plate = Image.open(ROOT / "assets" / "plates" / "activity.webp").convert("RGB")
    W, H = plate.size
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"][-53:]
    total = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    glow = Image.new("RGBA", (W, H), (255, 138, 36, 0))
    gd = ImageDraw.Draw(glow)
    big = Image.new("RGBA", (W * S, H * S))
    d = ImageDraw.Draw(big)

    class Scaled:                             # draw in plate pixels, land in supersampled ones
        def __getattr__(self, m):
            def call(box, *a, **k):
                if "width" in k:
                    k["width"] *= S
                return getattr(d, m)([v * S for v in box], *a, **k)
            return call
    sd, lit, months, last = Scaled(), [], [], None
    for c, wk in enumerate(weeks):
        first = dt.date.fromisoformat(wk["contributionDays"][0]["date"])
        if first.month != last:
            months.append((c, first))
            last = first.month
        for day in wk["contributionDays"]:
            x, y = LEFT + c * PITCH_X, TOP + day["weekday"] * PITCH_Y
            on = day["contributionCount"] > 0
            window(sd, x, y, LIT.get(day["contributionLevel"], LIT["FIRST_QUARTILE"]) if on else "#0A1C5C")
            if on:
                lit.append((x + WIN_W / 2, y + WIN_H / 2))
                gd.ellipse((x - 26, y - 20, x + WIN_W + 26, y + WIN_H + 20), fill=(255, 120, 20, 205))

    def put(x, y, s, f, fill=INK, anchor="ls"):
        d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)
    num = font("InterTight.ttf", 168 * S, 800)
    put(LEFT - 8, 326, str(total), num)
    nx = LEFT + d.textlength(str(total), font=num) / S + 18
    lab = font("InterTight.ttf", 54 * S, 750)
    put(nx, 262, "public contribution" + ("" if total == 1 else "s"), lab)
    put(nx, 322, "in the last 12 months", lab)
    mono = font("IBMPlexMono-Medium.ttf", 40 * S)
    prev = -9
    for c, day in months:
        if c - prev >= 8 and c < 50:
            put(LEFT + c * PITCH_X, 386, day.strftime("%b"), mono)
            prev = c
    rows, x, y0, y1 = languages(user), LEFT, 722, 758
    span = 52 * PITCH_X + WIN_W
    if rows:
        sd.rounded_rectangle((LEFT - 9, y0 - 9, LEFT + span + 9, y1 + 9), 12 * S, fill=INK)
        cx = LEFT
        for (n, share), col in zip(rows, LANG_COLORS):
            w = span * share
            sd.rounded_rectangle((x, y0, x + w - 4, y1), 5 * S, fill=col)
            sd.rectangle((x + 4, y0 + 6, x + w - 8, y0 + 10), fill="#FFF0CE")
            pct = f"{share*100:.0f}%" if share >= .01 else "<1%"
            f = font("InterTight.ttf", 44 * S, 700)
            sd.rounded_rectangle((cx, 790, cx + 30, 820), 5 * S, fill=col)
            put(cx + 42, 820, f"{n} {pct}", f)
            cx += 42 + d.textlength(f"{n} {pct}", font=f) / S + 52
            x += w
        tail = "of public code"
        light = font("InterTight.ttf", 44 * S, 500)
        if cx - 36 + d.textlength(tail, font=light) / S < LEFT + span:
            put(LEFT + span, 820, tail, light, anchor="rs")
    ink = big.resize((W, H), Image.LANCZOS)
    img = Image.alpha_composite(plate.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(11)))
    return Image.alpha_composite(img, ink).convert("RGB"), lit, total, rows


def write(img, lit, total, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / "activity.webp", quality=82, method=6)
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=82, method=6)
    W, H = img.size
    title = f"{total} public contributions in the last 12 months, drawn as lit windows. Public code by language: " + \
            ", ".join(f"{n} {s*100:.0f}%" for n, s in rows)
    lights = "".join(kit.lamp(round(x), round(y), 30, i % 7) for i, (x, y) in enumerate(lit))
    (OUT / "activity.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{title}</title>'
        f'<style>{re.sub(chr(10), "", kit.CSS)}</style><defs>{kit.DEFS.strip()}</defs>'
        f'<image width="{W}" height="{H}" href="data:image/webp;base64,{base64.b64encode(buf.getvalue()).decode()}"/>'
        f'{lights}{kit.cable_signal(ACTIVITY_CABLE)}</svg>', encoding="utf-8")


def recent(user, limit=4):
    cc, rows = user["contributionsCollection"], []
    for r in cc["commitContributionsByRepository"]:
        repo, c = r["repository"], r["contributions"]
        if repo["isPrivate"] or not c["nodes"] or repo["nameWithOwner"].lower() == f"{LOGIN}/{LOGIN}".lower():
            continue
        rows.append((c["nodes"][0]["occurredAt"], f"**[{repo['nameWithOwner'].split('/')[1]}]({repo['url']})**: activity on"))
    for n in cc["pullRequestContributions"]["nodes"]:
        pr = n["pullRequest"]
        if not pr["repository"]["isPrivate"]:
            safe = re.sub(r"([\[\]<>`*_|@#])", r"\\\1", pr["title"])      # titles are other people's text
            rows.append((n["occurredAt"], f"**[{safe}]({pr['url']})** in {pr['repository']['nameWithOwner']}: pull request opened"))
    rows.sort(reverse=True)
    out = []
    for when, text in rows[:limit]:
        t = dt.datetime.fromisoformat(when.replace("Z", "+00:00"))
        verb = text.replace(": activity on", f", last public commits {t.day} {t:%b %Y}")
        out.append(f"- {verb if verb != text else f'{text}, {t.day} {t:%b %Y}'}")
    return "\n".join(out)


def update_readme(block):
    p = ROOT / "README.md"
    s = p.read_text(encoding="utf-8")
    new, n = re.subn(r"(<!-- ACTIVITY:START[^>]*-->\n).*?(\n<!-- ACTIVITY:END -->)", lambda m: m[1] + block + m[2], s, flags=re.S)
    if n != 1:
        sys.exit("README.md needs exactly one ACTIVITY:START / ACTIVITY:END pair.")
    p.write_text(new, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data")
    ap.add_argument("--save")
    a = ap.parse_args()
    if a.data:
        raw = json.loads(Path(a.data).read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GITHUB_TOKEN") or sys.exit("Set GITHUB_TOKEN first.")
        raw = fetch(token)
    user = check(raw)
    if a.save:
        Path(a.save).write_text(json.dumps(raw), encoding="utf-8")
    picture = draw(user)
    if (block := recent(user)):
        update_readme(block)
    write(*picture)
    print(f"{picture[2]} contributions, {len(picture[1])} lit windows, languages: {picture[3]}")
