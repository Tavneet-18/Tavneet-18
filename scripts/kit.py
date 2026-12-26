"""Shared drawing kit for The Impossible Workshop: palette, cable, lights, 3D wireframes.

Everything returns plain SVG strings on a 1536-wide canvas, so the same parts are
used for the still images and for the animated ones.
"""
import math

W = 1536
BG = "#001168"        # sampled from the artwork; every seam uses exactly this
MIDNIGHT = "#061343"
ULTRA = "#12368A"
VERMILION = "#FF570A"
AMBER = "#FF8A24"
IVORY = "#FFF0CE"
CREAM = "#DCC6A6"
INK = "#080E20"

DEFS = f"""
<radialGradient id="glow"><stop offset="0" stop-color="#FFD9A0" stop-opacity=".85"/>
<stop offset=".35" stop-color="{AMBER}" stop-opacity=".38"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
<linearGradient id="beam"><stop offset="0" stop-color="{IVORY}" stop-opacity=".55"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient>
"""

CSS = """
@keyframes run{from{stroke-dashoffset:90}to{stroke-dashoffset:-1000}}
@keyframes breathe{0%,100%{opacity:.25}50%{opacity:.95}}
@keyframes twinkle{0%,100%{opacity:.25}50%{opacity:1}}
@keyframes led{0%,100%{opacity:.1}45%,60%{opacity:1}}
@keyframes ping{0%{transform:scale(.3);opacity:0}15%{opacity:.9}80%,100%{transform:scale(1);opacity:0}}
@keyframes drift{0%,100%{transform:translate(0,0) rotate(0)}50%{transform:translate(6px,-16px) rotate(7deg)}}
@keyframes rise{0%{transform:translateY(0);opacity:0}25%{opacity:.8}100%{transform:translateY(-90px);opacity:0}}
@keyframes turn{to{transform:rotate(360deg)}}
@keyframes scan{0%{transform:translateY(0);opacity:0}15%,80%{opacity:.5}100%{transform:translateY(var(--h));opacity:0}}
@keyframes flow{to{stroke-dashoffset:-100}}
.run{animation:run 8s linear infinite}.breathe{animation:breathe 7s ease-in-out infinite}
.twinkle{animation:twinkle 6s ease-in-out infinite}.led{animation:led 4s ease-in-out infinite}
.ping{animation:ping 6s ease-out infinite;transform-box:fill-box;transform-origin:center}
.drift{animation:drift 9s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.rise{animation:rise 9s linear infinite}.turn{animation:turn 12s linear infinite}
.scan{animation:scan 8s ease-in-out infinite}.flow{animation:flow 6s linear infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def _rng(seed):
    """Tiny deterministic generator, so rebuilding never reshuffles the sky."""
    x = seed * 7919 + 17
    while True:
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        yield x / 0x7FFFFFFF


# ---------------------------------------------------------------- the cable
def cable_still(d, mask=""):
    """The physical cable: contact shadow, halo, dark sheath, orange tube, hot core."""
    def p(c, w, o=1, extra=""):
        return (f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-opacity="{o}" '
                f'stroke-linecap="butt" stroke-linejoin="round" {extra}/>')
    return (f'<g {mask}>'
            + p(INK, 10, .55, 'transform="translate(5 9)" filter="url(#soft)"')
            + p(VERMILION, 34, .42, 'filter="url(#halo)"')
            + p("#7A1E08", 12) + p(VERMILION, 9) + p("#FF9A4A", 4.4) + p("#FFE2B0", 1.6, .9)
            + '</g>')


def cable_signal(d, mask="", dur=8, delays=(0, -4)):
    """The electricity: a short bright dash that enters at one seam and leaves at the next."""
    out = []
    for dl in delays:
        for c, w, o in ((AMBER, 30, .16), ("#FFB45E", 17, .35), (IVORY, 7, 1)):
            out.append(f'<path class="run" d="{d}" pathLength="1000" fill="none" stroke="{c}" stroke-width="{w}" '
                       f'stroke-opacity="{o}" stroke-linecap="round" stroke-dasharray="46 2000" '
                       f'style="animation-duration:{dur}s;animation-delay:{dl}s"/>')
    return f'<g {mask}>{"".join(out)}</g>'


def cable_taper(pts, w0, w1, live=False):
    """A cable running away from us: two joined cubics whose width shrinks with distance."""
    line = []
    for k in range(0, len(pts) - 1, 3):
        a, b, c, e = pts[k:k + 4]
        for i in range(41):
            t = i / 40
            u = 1 - t
            line.append(tuple(u**3 * a[n] + 3*u*u*t * b[n] + 3*u*t*t * c[n] + t**3 * e[n] for n in (0, 1)))
    N = len(line)

    def band(scale):
        left, right = [], []
        for i, (x, y) in enumerate(line):
            (x0, y0), (x1, y1) = line[max(0, i - 2)], line[min(N - 1, i + 2)]
            l = math.hypot(x1 - x0, y1 - y0) or 1
            r = (w0 + (w1 - w0) * (i / (N - 1)) ** .7) / 2 * scale
            nx, ny = -(y1 - y0) / l * r, (x1 - x0) / l * r
            left.append(f"{x+nx:.1f} {y+ny:.1f}")
            right.append(f"{x-nx:.1f} {y-ny:.1f}")
        return "M" + "L".join(left + right[::-1]) + "Z"
    if live:
        d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in line[::4])
        return (f'<path class="run" d="{d}" pathLength="1000" fill="none" stroke="{IVORY}" stroke-width="3" stroke-linecap="round" '
                f'stroke-dasharray="60 2000" style="animation-delay:0s"/>')
    return (f'<path d="{band(3.2)}" fill="{VERMILION}" opacity=".42" filter="url(#halo)"/><path d="{band(1)}" fill="#7A1E08"/>'
            f'<path d="{band(.76)}" fill="{VERMILION}"/><path d="{band(.36)}" fill="#FF9A4A"/><path d="{band(.14)}" fill="#FFE2B0"/>')


# ------------------------------------------------------------ ambient parts
def stars(boxes, n=16, seed=1, animate=True):
    r, out = _rng(seed), []
    for i in range(n):
        x0, y0, x1, y1 = boxes[i % len(boxes)]
        x, y = x0 + next(r) * (x1 - x0), y0 + next(r) * (y1 - y0)
        s = 1.4 + next(r) * 2.2
        a = f'class="twinkle" style="animation-delay:-{next(r)*6:.1f}s"' if animate else 'opacity=".7"'
        if i % 5 == 0:
            k = s * 3.2
            out.append(f'<path {a} fill="{IVORY}" d="M{x:.0f} {y-k:.0f}l{k*.22:.1f} {k*.78:.1f} {k*.78:.1f} {k*.22:.1f}'
                       f'-{k*.78:.1f} {k*.22:.1f}-{k*.22:.1f} {k*.78:.1f}-{k*.22:.1f}-{k*.78:.1f}-{k*.78:.1f}-{k*.22:.1f} {k*.78:.1f}-{k*.22:.1f}z"/>')
        else:
            out.append(f'<circle {a} cx="{x:.0f}" cy="{y:.0f}" r="{s:.1f}" fill="{IVORY}"/>')
    return "".join(out)


def lamp(x, y, r, delay=0, dur=7):
    return (f'<circle class="breathe" cx="{x}" cy="{y}" r="{r}" fill="url(#glow)" '
            f'style="animation-delay:-{delay}s;animation-duration:{dur}s"/>')


def leds(points, color=IVORY, r=3, seed=3):
    g = _rng(seed)
    return "".join(f'<circle class="led" cx="{x}" cy="{y}" r="{r}" fill="{color if i % 3 else AMBER}" '
                   f'style="animation-delay:-{next(g)*6:.1f}s;animation-duration:{3.5+next(g)*3:.1f}s"/>'
                   for i, (x, y) in enumerate(points))


def ping(x, y, r=26, delay=0, color=AMBER):
    return (f'<circle class="ping" cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{color}" stroke-width="3" '
            f'style="animation-delay:-{delay}s"/>')


def motes(x0, y0, x1, y1, n=14, seed=5):
    g = _rng(seed)
    return "".join(f'<circle class="rise" cx="{x0+next(g)*(x1-x0):.0f}" cy="{y0+next(g)*(y1-y0):.0f}" '
                   f'r="{1.3+next(g)*1.8:.1f}" fill="#FFD79A" style="animation-delay:-{next(g)*9:.1f}s"/>' for _ in range(n))


def scanline(quad, delay=0):
    """A soft line of light passing down a monitor. quad = (x, y, w, h)."""
    x, y, w, h = quad
    return (f'<rect class="scan" x="{x}" y="{y}" width="{w}" height="{max(3, h*.09):.0f}" fill="#9DB8FF" '
            f'style="--h:{h*.9:.0f}px;animation-delay:-{delay}s"/>')


# --------------------------------------------------------- 3D wire geometry
PHI = (1 + 5 ** .5) / 2
ICO = [(0, s1, s2 * PHI) for s1 in (1, -1) for s2 in (1, -1)] + \
      [(s1, s2 * PHI, 0) for s1 in (1, -1) for s2 in (1, -1)] + \
      [(s2 * PHI, 0, s1) for s1 in (1, -1) for s2 in (1, -1)]


def _edges(v):
    m = min(math.dist(v[0], q) for q in v[1:])
    return [(i, j) for i in range(len(v)) for j in range(i + 1, len(v)) if abs(math.dist(v[i], v[j]) - m) < 1e-6]


def icosahedron(cx, cy, r, dur=12, frames=12, stroke=AMBER, width=2.6, node=5.5, animate=True, signals=0, sy=1.0):
    """Rotates one fifth of a turn per loop. The solid has five-fold symmetry about that
    axis, so the end pose equals the first pose and the loop has no seam."""
    # put a vertex on the vertical axis
    ax = ICO[0]
    n = math.dist(ax, (0, 0, 0))
    t = math.atan2(ax[1], ax[2])
    pts = [(x, y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)) for x, y, z in ICO]
    pts = [(x / n, z / n, y / n) for x, y, z in pts]
    tilt = math.radians(16)
    fr = []
    for f in range(frames + 1):
        a = math.radians(72) * f / frames
        row = []
        for x, y, z in pts:
            X, Z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
            Y, Z = y * math.cos(tilt) - Z * math.sin(tilt), y * math.sin(tilt) + Z * math.cos(tilt)
            k = 1 / (1 - .16 * Z)
            row.append((cx + X * r * k, cy - Y * r * k * sy, Z))
        fr.append(row)
    seq = fr if animate else fr[:1]

    def an(attr, vals, fmt="{:.1f}"):
        if not animate:
            return ""
        return f'<animate attributeName="{attr}" dur="{dur}s" repeatCount="indefinite" values="{";".join(fmt.format(v) for v in vals)}"/>'
    out = []
    for i, j in _edges(ICO):
        a, b = fr[0][i], fr[0][j]
        depth = lambda q: .5 + .25 * (q[i][2] + q[j][2]) + .12
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{stroke}" stroke-width="{width}" '
                   f'stroke-linecap="round" stroke-opacity="{depth(fr[0]):.2f}">'
                   + an("x1", [q[i][0] for q in seq]) + an("y1", [q[i][1] for q in seq])
                   + an("x2", [q[j][0] for q in seq]) + an("y2", [q[j][1] for q in seq])
                   + an("stroke-opacity", [depth(q) for q in seq], "{:.2f}") + '</line>')
    for i in range(12):
        x, y, z = fr[0][i]
        size = lambda q: node * (1 + .35 * q[i][2])
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size(fr[0]):.1f}" fill="{IVORY}">'
                   + an("cx", [q[i][0] for q in seq]) + an("cy", [q[i][1] for q in seq]) + an("r", [size(q) for q in seq]) + '</circle>')
    if animate and signals:      # messages hopping from node to node
        for k, (i, j) in enumerate(_edges(ICO)[::30 // signals][:signals]):
            m = frames
            xs, ys = [], []
            for f, q in enumerate(seq):
                u = f / m
                xs.append(q[i][0] + (q[j][0] - q[i][0]) * u)
                ys.append(q[i][1] + (q[j][1] - q[i][1]) * u)
            o = [0] + [1] * (m - 1) + [0]
            out.append(f'<circle r="{node*.9:.1f}" fill="#FFF">' + an("cx", xs) + an("cy", ys) + an("opacity", o, "{}") + '</circle>')
    return f'<g>{"".join(out)}</g>'


def globe_lines(cx, cy, r, dur=10, animate=True, color="#FFE9BE", n=6, opacity=.55):
    """Meridians sweeping across a sphere, for a slowly turning globe."""
    out, F = [], 24
    for k in range(n):
        vals = [r * math.sin(-math.pi / 2 + math.pi * (k + f / F) / n) for f in range(F + 1)]
        def cub(x):
            q = x * 4 / 3
            return f"M{cx:.1f} {cy-r:.1f}C{cx+q:.1f} {cy-r*.55:.1f} {cx+q:.1f} {cy+r*.55:.1f} {cx:.1f} {cy+r:.1f}"
        a = (f'<animate attributeName="d" dur="{dur/n*2:.1f}s" repeatCount="indefinite" values="{";".join(cub(v) for v in vals)}"/>' if animate else "")
        out.append(f'<path d="{cub(vals[0])}" fill="none" stroke="{color}" stroke-width="2" stroke-opacity="{opacity}">{a}</path>')
    return "".join(out)


def radar(cx, cy, r, sy=1.0, dur=8):
    a = math.radians(38)
    return (f'<g transform="translate({cx} {cy}) scale(1 {sy})"><g class="turn" style="animation-duration:{dur}s">'
            f'<path d="M0 0L{r} 0A{r} {r} 0 0 0 {r*math.cos(a):.1f} {-r*math.sin(a):.1f}Z" fill="{AMBER}" fill-opacity=".4"/>'
            f'<path d="M0 0L{r} 0" stroke="{IVORY}" stroke-width="2.5"/></g></g>')
