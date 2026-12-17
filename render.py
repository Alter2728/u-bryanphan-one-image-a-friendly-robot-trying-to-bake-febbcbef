"""Render the entry picture with PIL (supersampled flat illustration).

Scene: a tiny earnest kitchen robot, dusted in flour and wearing a
tilted chef hat, proudly hoists a hilariously lopsided sourdough loaf
-- one side ballooned huge, the other drooping to a sad little tip.
Run: python3 render.py  ->  entry.png (1024x1024)
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample
W = 1024 * S
OUT = Path(__file__).resolve().parent / "entry.png"

CREAM = (252, 240, 214)
WALL = (250, 226, 185)
WALL2 = (244, 205, 155)
TEAL = (38, 122, 125)
TEAL_D = (24, 84, 92)
MINT = (168, 220, 205)
MINT_D = (110, 180, 168)
CORAL = (238, 108, 82)
GOLD = (233, 164, 76)
CRUST = (196, 116, 44)
CRUST_D = (150, 80, 30)
CRUMB = (250, 222, 168)
INK = (52, 40, 34)
WHITE = (255, 252, 244)
PINK = (248, 168, 150)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def smooth_poly(pts, closed=True, samples=14):
    """Catmull-Rom spline through pts -> dense polygon."""
    p = list(pts)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    if closed:
        out.append(out[0])
    return [(sc(x), sc(y)) for x, y in out]


def thick_line(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=int(sc(width)),
           joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def blob(d, cx, cy, rx, ry, fill, wobble=0.12, seed=1, rot=0):
    rnd = random.Random(seed)
    pts = []
    for i in range(10):
        a = 2 * math.pi * i / 10 + rot
        f = 1 + rnd.uniform(-wobble, wobble)
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    d.polygon(smooth_poly(pts), fill=fill)


def main():
    img = Image.new("RGB", (W, W), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    # --- kitchen backdrop: warm wall, big arch window, shelf ---
    for y in range(1024):
        t = y / 1024
        c = tuple(int(WALL[i] + (WALL2[i] - WALL[i]) * t) for i in range(3))
        d.line([(0, sc(y)), (W, sc(y))], fill=c)
    # arch
    d.rounded_rectangle(box(120, 70, 904, 900), radius=sc(392), fill=(255, 246, 224))
    d.rounded_rectangle(box(150, 100, 874, 880), radius=sc(362), fill=(253, 236, 199))
    # sun disc behind loaf (halo for the hero)
    d.ellipse(box(300, 90, 820, 610), fill=(250, 214, 140, 160))
    # bunting
    for i, col in enumerate([CORAL, TEAL, GOLD, CORAL, TEAL, GOLD, CORAL]):
        x = 210 + i * 100
        y = 128 + 26 * math.sin(i / 6 * math.pi)
        d.polygon([(sc(x), sc(y)), (sc(x + 62), sc(y + 6)), (sc(x + 30), sc(y + 58))],
                  fill=col)
    thick_line(d, [(205, 126), (512, 168), (825, 126)], INK, 4)
    # shelf with jars (left, quiet)
    d.rounded_rectangle(box(168, 430, 330, 448), radius=sc(8), fill=TEAL_D)
    for jx, jc, jh in [(186, CORAL, 64), (238, TEAL, 84), (292, GOLD, 56)]:
        d.rounded_rectangle(box(jx, 430 - jh, jx + 38, 430), radius=sc(9), fill=jc)
        d.rounded_rectangle(box(jx + 4, 430 - jh - 12, jx + 34, 430 - jh + 2),
                            radius=sc(6), fill=INK)

    # --- counter ---
    d.rectangle(box(0, 838, 1024, 1024), fill=(176, 106, 62))
    d.rectangle(box(0, 838, 1024, 862), fill=(205, 138, 84))
    for x in range(60, 1024, 150):
        d.line([(sc(x), sc(880)), (sc(x - 26), sc(1024))], fill=(150, 88, 50),
               width=int(sc(5)))
    # flour spill on counter
    blob(d, 500, 892, 210, 26, (255, 250, 236, 220), seed=7)
    blob(d, 760, 928, 120, 20, (255, 250, 236, 170), seed=8)

    # --- the lopsided loaf (hero, held high right) ---
    # shadow
    blob(d, 590, 470, 300, 60, (120, 70, 30, 60), seed=3)
    loaf = [(306, 400), (306, 296), (372, 196), (486, 140), (612, 146),
            (716, 196), (796, 272), (856, 372), (892, 470), (868, 512),
            (806, 470), (724, 438), (640, 472), (520, 492), (404, 478),
            (332, 446)]
    # droopy sad tip on the right is built into the silhouette above;
    # ballooned left dome vs pinched right side sells the joke.
    d.polygon(smooth_poly(loaf), fill=CRUST)
    inner = [(x + (560 - x) * 0.09, y + (320 - y) * 0.11 - 8) for x, y in loaf]
    d.polygon(smooth_poly(inner), fill=GOLD)
    # pale scored slashes, marching downhill as the loaf sags
    for i, (sx, sy, ln) in enumerate([(396, 248, 110), (528, 222, 96),
                                      (648, 252, 74), (744, 318, 52)]):
        thick_line(d, [(sx, sy), (sx + ln * 0.72, sy + ln * 0.42)], CRUMB, 17 - i * 2)
        thick_line(d, [(sx, sy), (sx + ln * 0.72, sy + ln * 0.42)],
                   (255, 240, 200), 7)
    # flour dusting on crust
    rnd = random.Random(11)
    for _ in range(46):
        x = rnd.uniform(360, 840)
        y = rnd.uniform(190, 420)
        r = rnd.uniform(3, 11)
        d.ellipse(box(x - r, y - r * 0.6, x + r, y + r * 0.6),
                  fill=(255, 250, 238, rnd.randint(90, 200)))
    # steam curls (two, heart-ish)
    for cx, cy, flip in [(470, 118, 1), (700, 104, -1)]:
        pts = [(cx + flip * 26 * math.sin(t / 9), cy - t * 4.4) for t in range(0, 22)]
        thick_line(d, pts, (255, 255, 255, 190), 11)

    # --- robot arms up to the loaf (behind body, in front of loaf base) ---
    thick_line(d, [(402, 640), (372, 520), (398, 452)], TEAL_D, 44)
    thick_line(d, [(622, 640), (724, 556), (796, 486)], TEAL_D, 44)
    # mitten hands gripping the crust
    for hx, hy in [(392, 452), (800, 490)]:
        d.ellipse(box(hx - 40, hy - 34, hx + 40, hy + 34), fill=MINT)
        d.ellipse(box(hx - 40, hy - 34, hx + 40, hy + 34), outline=TEAL_D,
                  width=int(sc(6)))
        for fx in (-20, 0, 20):
            thick_line(d, [(hx + fx, hy - 26), (hx + fx, hy - 6)], TEAL_D, 5)

    # --- robot body ---
    # legs / feet on counter
    for fx in (448, 576):
        d.rounded_rectangle(box(fx - 52, 812, fx + 52, 856), radius=sc(22), fill=CORAL)
        d.rounded_rectangle(box(fx - 52, 812, fx + 52, 832), radius=sc(10),
                            fill=(250, 140, 112))
    thick_line(d, [(462, 760), (458, 820)], TEAL_D, 36)
    thick_line(d, [(562, 760), (566, 820)], TEAL_D, 36)
    # torso
    d.rounded_rectangle(box(392, 612, 632, 792), radius=sc(72), fill=MINT)
    d.rounded_rectangle(box(392, 612, 632, 792), radius=sc(72), outline=TEAL_D,
                        width=int(sc(7)))
    # apron
    apron = [(446, 640), (578, 640), (606, 786), (418, 786)]
    d.polygon(smooth_poly(apron, samples=8), fill=WHITE)
    thick_line(d, [(446, 640), (512, 606), (578, 640)], CORAL, 12)  # neck strap
    d.rounded_rectangle(box(472, 716, 552, 772), radius=sc(14), outline=CORAL,
                        width=int(sc(6)))
    # heart on apron pocket
    d.ellipse(box(492, 726, 514, 748), fill=CORAL)
    d.ellipse(box(510, 726, 532, 748), fill=CORAL)
    d.polygon([(sc(494), sc(740)), (sc(530), sc(740)), (sc(512), sc(766))], fill=CORAL)
    # chest light
    d.ellipse(box(496, 618, 528, 650), fill=GOLD, outline=TEAL_D, width=int(sc(5)))

    # --- robot head ---
    # ears / side dials
    for ex in (356, 668):
        d.ellipse(box(ex - 30, 516, ex + 30, 576), fill=CORAL, outline=TEAL_D,
                  width=int(sc(6)))
        d.ellipse(box(ex - 12, 534, ex + 12, 558), fill=GOLD)
    d.rounded_rectangle(box(368, 438, 656, 640), radius=sc(92), fill=(240, 248, 242))
    d.rounded_rectangle(box(368, 438, 656, 640), radius=sc(92), outline=TEAL_D,
                        width=int(sc(7)))
    # face screen
    d.rounded_rectangle(box(404, 472, 620, 612), radius=sc(70), fill=TEAL_D)
    # proud eyes looking UP at the loaf, happy arcs + pupils high
    for ex in (466, 558):
        d.ellipse(box(ex - 34, 496, ex + 34, 568), fill=WHITE)
        d.ellipse(box(ex - 15, 500, ex + 15, 540), fill=INK)
        d.ellipse(box(ex - 5, 506, ex + 7, 518), fill=WHITE)
    # raised brows
    thick_line(d, [(434, 488), (466, 476), (498, 488)], MINT, 9)
    thick_line(d, [(526, 488), (558, 476), (590, 488)], MINT, 9)
    # open proud grin
    d.pieslice(box(478, 540, 546, 606), start=15, end=165, fill=(255, 214, 170))
    thick_line(d, [(480, 566), (512, 580), (544, 566)], WHITE, 8)
    # cheeks
    for cx in (430, 594):
        d.ellipse(box(cx - 26, 556, cx + 26, 586), fill=(248, 150, 130, 200))
    # flour dust on head: white cap smear + speckles
    blob(d, 452, 452, 74, 30, (255, 252, 244, 235), seed=21)
    blob(d, 600, 470, 48, 22, (255, 252, 244, 220), seed=22)
    blob(d, 512, 630, 60, 16, (255, 252, 244, 180), seed=23)
    rnd = random.Random(31)
    for _ in range(60):
        x = rnd.uniform(380, 650)
        y = rnd.uniform(445, 635)
        r = rnd.uniform(2, 7)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 252, 244, 170))
    # flour on apron + arms
    for _ in range(36):
        x = rnd.uniform(420, 610)
        y = rnd.uniform(650, 785)
        r = rnd.uniform(2, 8)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 252, 244, 200))

    # --- tilted chef hat perched on antenna ---
    thick_line(d, [(512, 438), (512, 402)], TEAL_D, 12)
    d.ellipse(box(496, 380, 528, 412), fill=CORAL, outline=TEAL_D, width=int(sc(5)))
    hat = Image.new("RGBA", (int(sc(300)), int(sc(220))), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    for hx, hy, hr in [(80, 120, 58), (150, 88, 72), (222, 120, 58)]:
        hd.ellipse([sc(hx - hr), sc(hy - hr), sc(hx + hr), sc(hy + hr)], fill=WHITE)
    hd.rounded_rectangle([sc(52), sc(128), sc(248), sc(196)], radius=sc(24), fill=WHITE)
    hd.rounded_rectangle([sc(52), sc(168), sc(248), sc(196)], radius=sc(14),
                         fill=(238, 232, 216))
    hat = hat.resize((int(hat.width*0.72), int(hat.height*0.72)), Image.LANCZOS)
    hat = hat.rotate(-18, resample=Image.BICUBIC, expand=True)
    img.paste(hat, (int(sc(452)) - hat.width // 2, int(sc(292))), hat)
    d = ImageDraw.Draw(img, "RGBA")

    # --- props: rolling pin + wheat + flour sack ---
    pin = Image.new("RGBA", (int(sc(300)), int(sc(90))), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pin)
    pd.rounded_rectangle([sc(60), sc(22), sc(240), sc(68)], radius=sc(23),
                         fill=(222, 170, 110))
    for px in (18, 240):
        pd.rounded_rectangle([sc(px), sc(34), sc(px + 44), sc(56)], radius=sc(11),
                             fill=CRUST_D)
    pin = pin.rotate(14, resample=Image.BICUBIC, expand=True)
    img.paste(pin, (int(sc(96)), int(sc(856))), pin)
    d = ImageDraw.Draw(img, "RGBA")
    # little flour sack left of robot
    sack = [(238, 856), (246, 772), (286, 742), (330, 772), (338, 856)]
    d.polygon(smooth_poly(sack, samples=8), fill=(244, 232, 204))
    d.polygon(smooth_poly(sack, samples=8), outline=(196, 168, 120))
    blob(d, 288, 748, 34, 16, WHITE, seed=61)
    d.ellipse(box(262, 792, 314, 836), outline=CORAL, width=int(sc(6)))
    blob(d, 288, 810, 12, 10, CORAL, wobble=0.05, seed=62)

    # sparkles of pride around loaf
    for sx, sy, sr in [(300, 210, 20), (900, 250, 16), (858, 520, 14), (262, 470, 13)]:
        d.polygon([(sc(sx), sc(sy - sr)), (sc(sx + sr * 0.32), sc(sy - sr * 0.32)),
                   (sc(sx + sr), sc(sy)), (sc(sx + sr * 0.32), sc(sy + sr * 0.32)),
                   (sc(sx), sc(sy + sr)), (sc(sx - sr * 0.32), sc(sy + sr * 0.32)),
                   (sc(sx - sr), sc(sy)), (sc(sx - sr * 0.32), sc(sy - sr * 0.32))],
                  fill=GOLD)

    img = img.resize((1024, 1024), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    img.save(OUT, optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
