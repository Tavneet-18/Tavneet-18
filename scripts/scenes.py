"""The composition: what is written, where the cable runs and what is alive on each floor.

Coordinates are pixels on the 1536 x 1024 plates (see `build_scenes.py --grid`).
SEAMS holds the x position where the cable leaves one floor and enters the next.
A cable path must start and end on its seams, vertically, or the line will break.
"""
import kit
from kit import AMBER, IVORY, INK, VERMILION, globe_lines, icosahedron, lamp, leds, motes, ping, radar, scanline, stars

SEAMS = dict(hero=240, introduction=1230, keepr=230, devlore=1230, safesphere=230, openoffice=1010,
             tools=610, engine=1100, activity=300, laboratory=430)
S = SEAMS


def name(t, x, y, anchor="start", size=96):
    return dict(text=t, x=x, y=y, size=size, anchor=anchor)


def rack(x0, y0, x1, y1, cols, rows, skip=3):
    return [(round(x0 + (x1 - x0) * c / max(1, cols - 1)), round(y0 + (y1 - y0) * r / max(1, rows - 1)))
            for r in range(rows) for c in range(cols) if (r * 7 + c * 5) % skip == 0]


def ribbon(x, y, s, fill, delay, rot=0):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path class="drift" style="animation-delay:-{delay}s" '
            f'd="M0 0C10 14 4 34 16 50 24 62 40 64 50 78L56 62 74 66C62 50 46 50 38 36 28 22 34 8 22-4Z" '
            f'fill="{fill}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/></g>')


def link(d, delay=0, dur=6, w=3.4, c=IVORY):
    """A message moving along a fixed route."""
    return (f'<path d="{d}" fill="none" stroke="{AMBER}" stroke-width="{w*.5}" stroke-opacity=".5"/>'
            f'<path class="flow" d="{d}" pathLength="100" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-dasharray="7 93" style="animation-duration:{dur}s;animation-delay:-{delay}s"/>')


PINS = [(1145, 443), (1232, 434), (1306, 434), (1165, 497), (1229, 491), (1318, 515)]
DESKS = [(691, 590), (799, 497), (1144, 497), (1267, 590), (800, 668), (1150, 660)]
CONSTELLATION = [(70, 520), (120, 455), (190, 478), (238, 420), (300, 452), (262, 540), (176, 580)]

# The façade is drawn by generate_activity.py; only its cable lives here.
ACTIVITY_CABLE = (f"M{S['engine']} 0C{S['engine']} 60 1180 96 1290 104 1440 116 1502 200 1502 330 1502 560 1502 640 1500 760 "
                  f"1496 880 1380 884 1200 884 900 884 700 884 520 890 380 896 {S['activity']} 930 {S['activity']} 1024")

SCENES = {
    "hero": dict(
        out="hero/workshop-hero",
        alt="Tavneet Singh. Mathematics and Computing. A floating concrete workshop in front of a large orange sun, joined by one glowing orange cable.",
        text=[dict(text="Tavneet", x=46, y=214, size=158), dict(text="Singh.", x=46, y=352, size=158),
              dict(text="MATHEMATICS", x=54, y=440, size=40, font="mono", track=5, weight=500),
              dict(text="× COMPUTING", x=54, y=490, size=40, font="mono", track=5, weight=500)],
        cable=f"M1262 640C1250 700 1210 716 1160 706 1080 690 1100 606 1010 600 910 594 880 636 780 632 "
              f"690 628 640 622 560 652 450 694 500 800 420 838 330 880 {S['hero']} 890 {S['hero']} 1024",
        solid=lambda live: icosahedron(222, 586, 56, stroke=AMBER, width=2.4, node=4.6, animate=live),
        ambient=[stars([(20, 30, 660, 95), (560, 110, 680, 200), (30, 500, 130, 700)], 18, 2),
                 lamp(945, 668, 95, 1), lamp(1149, 372, 60, 3), lamp(1373, 395, 62, 5, 8), lamp(549, 542, 48, 2),
                 leds(rack(1186, 600, 1206, 690, 3, 9) + rack(1226, 602, 1262, 690, 4, 9) + rack(1290, 602, 1338, 688, 4, 9), r=2),
                 scanline((1178, 374, 58, 36), 0), scanline((1244, 377, 50, 32), 3)]),
    "introduction": dict(
        out="sections/introduction",
        alt="Inside the workshop: a long desk with open notebooks, two monitors, a small geared prototype, product sketches on the wall and a tiny model shop.",
        cable=f"M{S['hero']} 0C{S['hero']} 110 260 214 380 232 520 254 640 206 800 202 1010 197 1180 215 1290 290 "
              f"1400 370 1372 500 1384 610 1396 720 1300 760 1262 810 1214 876 {S['introduction']} 940 {S['introduction']} 1024",
        ambient=[stars([(20, 30, 200, 240), (900, 20, 1250, 130), (40, 880, 1100, 1000)], 14, 4),
                 lamp(833, 325, 130), lamp(1190, 448, 85, 3), scanline((790, 478, 122, 62), 1), scanline((934, 478, 124, 62), 4),
                 motes(700, 330, 1300, 560, 12)]),
    "keepr": dict(
        out="projects/keepr", alt="Keepr, the knowledge library: tall shelves, ladders, archive drawers and floating bookmarks around a reading desk.",
        text=[name("Keepr", 1150, 470)],
        cable=f"M{S['introduction']} 0C{S['introduction']} 130 1180 236 1060 284 960 324 1030 420 1032 520 "
              f"1034 660 960 742 850 762 690 790 640 872 500 872 340 872 {S['keepr']} 880 {S['keepr']} 1024",
        ambient=[stars([(1130, 60, 1500, 330), (1130, 560, 1500, 960)], 18, 6),
                 lamp(487, 287, 105, 2), lamp(635, 285, 150), lamp(903, 405, 75, 4), lamp(612, 570, 100, 1),
                 ribbon(420, 330, .55, IVORY, 1, 20), ribbon(690, 520, .5, VERMILION, 4, -30), ribbon(735, 330, .45, IVORY, 6, 60),
                 ribbon(330, 500, .5, VERMILION, 3, 10), motes(260, 330, 940, 640, 18)]),
    "devlore": dict(
        out="projects/devlore", alt="Devlore, the discovery observatory: a brass telescope, a world map with orange markers, an event calendar and a globe.",
        text=[name("Devlore", 44, 330)],
        cable=f"M{S['keepr']} 0C{S['keepr']} 120 330 150 440 158 550 166 570 262 680 276 790 288 880 256 1000 262 1180 270 1340 330 1408 450 "
              f"1460 560 1440 640 1424 720 1396 850 {S['devlore']} 850 {S['devlore']} 1024",
        ambient=[stars([(30, 40, 200, 230), (300, 30, 640, 120), (30, 640, 320, 960)], 16, 8),
                 f'<path d="M{" L".join(f"{x} {y}" for x, y in CONSTELLATION)} L190 478" fill="none" stroke="{IVORY}" stroke-opacity=".3" stroke-width="1.6"/>',
                 link("M" + " L".join(f"{x} {y}" for x, y in CONSTELLATION), 0, 9, 3),
                 "".join(f'<circle class="twinkle" cx="{x}" cy="{y}" r="{5 if i % 2 else 3.6}" fill="{IVORY}" style="animation-delay:-{i*.9}s"/>' for i, (x, y) in enumerate(CONSTELLATION)),
                 "".join(ping(x, y, 22, i) for i, (x, y) in enumerate(PINS)),
                 link("M1145 443Q1190 395 1232 434", 0), link("M1232 434Q1270 398 1306 434", 1.5), link("M1165 497Q1200 460 1229 491", 3), link("M1229 491Q1276 470 1318 515", 4.5),
                 ping(963, 631, 24, 1), ping(1091, 623, 24, 4), lamp(937, 350, 95),
                 globe_lines(1349, 586, 47, 12, opacity=.5)]),
    "safesphere": dict(
        out="projects/safesphere", alt="SafeSphere, the emergency command centre: a glowing orange globe above a circular control desk, radar, radios and topographic screens.",
        text=[name("SafeSphere", 1008, 452)],
        cable=f"M{S['devlore']} 0C{S['devlore']} 170 1110 240 1000 306 900 366 958 470 962 560 966 670 900 722 790 750 "
              f"640 788 620 858 480 858 330 858 {S['safesphere']} 890 {S['safesphere']} 1024",
        ambient=[stars([(960, 40, 1180, 200), (1280, 40, 1500, 330), (1100, 560, 1500, 960)], 18, 10),
                 lamp(571, 523, 210, 0, 8), globe_lines(571, 523, 100, 14, opacity=.42), radar(335, 520, 44),
                 "".join(ping(x, y, 24, i * 1.5) for i, (x, y) in enumerate([(258, 505), (435, 505), (715, 505), (877, 508)])),
                 ping(777, 58, 46, 0), ping(777, 58, 46, 3),
                 leds([(750, 512), (762, 512), (774, 530), (800, 500), (812, 540), (826, 512), (790, 548)], r=2.4)]),
    "open-office": dict(
        out="projects/open-office", alt="Open Office, the intelligence lab: six workstations wired to one central desk beneath a rotating network of glowing nodes.",
        text=[name("Open Office", 40, 180, size=92)],
        cable=f"M{S['safesphere']} 0C{S['safesphere']} 50 300 70 430 70 640 70 690 180 610 276 520 390 484 460 490 580 "
              f"496 690 640 752 800 772 940 790 {S['openoffice']} 850 {S['openoffice']} 1024",
        solid=lambda live: lamp(978, 330, 200, 0, 8) * live + icosahedron(978, 330, 112, dur=12, stroke="#FF9A3C", width=5.6, node=9, animate=live, signals=6),
        ambient=[stars([(30, 260, 260, 560), (460, 20, 690, 80), (30, 640, 240, 960)], 16, 12),
                 "".join(link(f"M970 575Q{(970+x)/2} {(575+y)/2+10} {x} {y}", i * 1.1, 6.5) for i, (x, y) in enumerate(DESKS)),
                 leds(rack(556, 372, 580, 488, 4, 10) + rack(606, 356, 640, 470, 5, 10), r=2)]),
    "tools": dict(
        out="sections/tools", alt="The tool workshop: a craftsman's bench with six lit compartments holding compasses, drawing pens, gears, index drawers, a glowing polyhedron and hand tools.",
        cable=f"M{S['openoffice']} 0C{S['openoffice']} 110 980 196 1090 246 1270 326 1392 430 1402 600 1410 730 1330 806 1200 816 "
              f"1000 832 960 906 820 906 690 906 {S['tools']} 930 {S['tools']} 1024",
        ambient=[stars([(400, 20, 680, 130), (20, 20, 190, 130), (40, 960, 560, 1010)], 12, 14),
                 lamp(282, 382, 95), lamp(1308, 397, 95, 3), lamp(776, 523, 130, 1, 8)]
                + [lamp(x, y, 70, i, 9) for i, (x, y) in enumerate([(493, 285), (776, 285), (1077, 285), (493, 455), (1077, 455)])]
                + [motes(500, 480, 1100, 680, 12)]),
    "engine-room": dict(
        out="sections/engine-room", alt="The engine room: server racks, copper cooling pipes, a switchboard and a turbine beneath the workshop.",
        cable=f"M{S['tools']} 0C{S['tools']} 110 556 170 532 250 500 350 505 420 505 540 505 690 520 772 700 774 "
              f"900 778 {S['engine']} 820 {S['engine']} 1024",
        ambient=[stars([(20, 20, 300, 130), (1100, 20, 1500, 80)], 10, 16),
                 leds(rack(130, 500, 196, 720, 5, 14) + rack(226, 510, 262, 700, 4, 13) + rack(292, 520, 318, 680, 3, 12) + rack(340, 540, 356, 660, 2, 10), r=2.4),
                 "".join(lamp(x, y, r, i) for i, (x, y, r) in enumerate([(277, 470, 80), (366, 503, 60), (415, 385, 65), (766, 440, 95), (1262, 385, 60), (947, 650, 70)])),
                 scanline((669, 618, 62, 44), 0), scanline((746, 618, 68, 44), 2.5), scanline((826, 618, 74, 44), 5),
                 '<g transform="translate(1138 623)"><g class="turn">' + "".join(f'<path d="M0 -12V-58" transform="rotate({a})" stroke="#FFD9A0" stroke-width="3" stroke-opacity="{.15+.5*(i%4==0)}"/>' for i, a in enumerate(range(0, 360, 30))) + '</g></g>',
                 link("M640 405V520", 0, 5, 5, "#FFD9A0"), link("M585 520V690", 2, 5, 5, "#FFD9A0")]),
    # still only: this becomes the plate that generate_activity.py draws its windows on
    "activity-base": dict(out="plates/activity", still_only=True, alt="", cable=ACTIVITY_CABLE),
    "laboratory": dict(
        out="sections/laboratory", alt="The experimentation lab, still under construction: scaffolding, a crane, blueprints, a half-built wooden dome and a robotic arm.",
        cable=f"M{S['activity']} 0C{S['activity']} 150 262 270 340 346 400 404 520 326 640 326 770 326 850 330 900 372 960 420 1050 352 1140 356 "
              f"1270 362 1296 480 1296 590 1296 730 1180 752 1060 758 900 768 760 752 640 762 500 776 {S['laboratory']} 860 {S['laboratory']} 1024",
        solid=lambda live: icosahedron(128, 130, 64, stroke=AMBER, width=2.4, node=4.8, animate=live),
        ambient=[stars([(20, 20, 60, 220), (200, 20, 280, 220), (1380, 20, 1500, 100), (20, 760, 160, 980)], 12, 18),
                 "".join(lamp(x, y, 75, i, 9) for i, (x, y) in enumerate([(598, 400), (737, 400), (952, 415), (348, 540), (629, 585), (797, 232)])),
                 "".join(ping(x, y, 18, i * 1.2) for i, (x, y) in enumerate([(977, 485), (1051, 446), (1051, 489), (998, 528), (1149, 454)])),
                 motes(560, 480, 1180, 680, 12)]),
    "closing": dict(
        out="sections/closing", alt="The future is built, not waited for. The workshop dissolves into cobalt while a staircase and the orange cable run out towards a setting sun.",
        text=[dict(text="THE FUTURE IS BUILT,", x=62, y=744, size=106, track=-1), dict(text="NOT WAITED FOR.", x=62, y=856, size=106, track=-1)],
        cable=[f"M{S['laboratory']} 0C{S['laboratory']} 110 398 170 402 260 406 340 436 380 436 470 436 610 -70 540 -70 770 -70 930 120 956 330 956 "
               "620 956 800 930 1060 948 1300 964 1500 930 1500 800"],
        taper=dict(d=[(1500, 800), (1500, 690), (1300, 690), (1300, 610), (1300, 560), (1418, 560), (1419, 514)], w0=12, w1=1.2),
        ambient=[stars([(640, 60, 1480, 380), (520, 540, 1180, 620)], 22, 20), lamp(278, 332, 85), lamp(1419, 513, 150, 2, 9)]),
}
