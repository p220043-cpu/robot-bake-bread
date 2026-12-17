#!/usr/bin/env python3
"""A friendly little robot proudly baking a lopsided loaf.
Pure Pillow, procedural, deterministic, no network, no external assets.
Writes /output/entry.png (1024x1024), falling back to ./entry.png.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops

SS = 3                      # supersampling for clean anti-aliased edges
W = 1024
S = W * SS
rng = random.Random(20261217)

def x(v): return v * SS
def box(a, b, c, d): return [x(a), x(b), x(c), x(d)]
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def vgrad(w, h, top, bottom, mid=None):
    img = Image.new("RGB", (1, h))
    px = img.load()
    for j in range(h):
        t = j / max(h - 1, 1)
        if mid and t < 0.5:
            c = lerp(top, mid, t * 2)
        elif mid:
            c = lerp(mid, bottom, (t - 0.5) * 2)
        else:
            c = lerp(top, bottom, t)
        px[0, j] = c
    return img.resize((w, h))

def hgrad(w, h, left, right, mid=None):
    img = Image.new("RGB", (w, 1))
    px = img.load()
    for i in range(w):
        t = i / max(w - 1, 1)
        if mid and t < 0.5:
            c = lerp(left, mid, t * 2)
        elif mid:
            c = lerp(mid, right, (t - 0.5) * 2)
        else:
            c = lerp(left, right, t)
        px[i, 0] = c
    return img.resize((w, h))

def rrect_mask(a, b, c, d, r):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle(box(a, b, c, d), radius=x(r), fill=255)
    return m

def ellipse_mask(a, b, c, d):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse(box(a, b, c, d), fill=255)
    return m

def poly_mask(pts):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).polygon([(x(p[0]), x(p[1])) for p in pts], fill=255)
    return m

def soft_shadow(base, mask, blur, alpha, dx=0, dy=0):
    sh = Image.new("RGBA", (S, S), (60, 30, 10, 0))
    sh.putalpha(mask.point(lambda v: int(v * alpha / 255)))
    sh = sh.filter(ImageFilter.GaussianBlur(x(blur)))
    base.alpha_composite(sh, (int(x(dx)), int(x(dy))))

def glow(base, cx, cy, r, color, alpha):
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=color + (alpha,))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(x(r * 0.55))))

def paste_masked(base, layer, mask):
    """Alpha-composite layer only where mask allows (never paste raw RGBA)."""
    a = ImageChops.multiply(layer.split()[3], mask)
    layer.putalpha(a)
    base.alpha_composite(layer)

# ---------------------------------------------------------------- canvas
img = vgrad(S, S, (250, 231, 199), (243, 205, 160), (252, 238, 214)).convert("RGBA")
d = ImageDraw.Draw(img, "RGBA")

# wall tiles, very subtle
for gx in range(0, 1025, 86):
    d.line([x(gx), 0, x(gx), x(760)], fill=(214, 182, 140, 70), width=x(2))
for gy in range(0, 761, 86):
    d.line([0, x(gy), S, x(gy)], fill=(214, 182, 140, 70), width=x(2))

# warm sunlight wash from upper left
glow(img, 190, 170, 430, (255, 214, 140), 120)
d = ImageDraw.Draw(img, "RGBA")

# ------------------------------------------------------------- background
bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
b = ImageDraw.Draw(bg, "RGBA")

# window with morning sky
b.rounded_rectangle(box(56, 66, 322, 330), radius=x(22), fill=(122, 82, 52, 255))
sky = vgrad(int(x(322 - 74)), int(x(330 - 84)), (168, 216, 240), (224, 242, 248)).convert("RGBA")
win_mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(win_mask).rounded_rectangle(box(74, 84, 304, 312), radius=x(14), fill=255)
sky_full = Image.new("RGBA", (S, S), (0, 0, 0, 0))
sky_full.paste(sky, (int(x(74)), int(x(84))))
paste_masked(bg, sky_full, win_mask)
b = ImageDraw.Draw(bg, "RGBA")
glow(bg, 150, 150, 62, (255, 224, 130), 200)
b = ImageDraw.Draw(bg, "RGBA")
b.ellipse(box(112, 112, 188, 188), fill=(255, 209, 84, 255))
for ang in range(0, 360, 45):
    r1, r2 = 48, 66
    cx, cy = 150, 150
    b.line([x(cx + r1 * math.cos(math.radians(ang))), x(cy + r1 * math.sin(math.radians(ang))),
            x(cx + r2 * math.cos(math.radians(ang))), x(cy + r2 * math.sin(math.radians(ang)))],
           fill=(255, 190, 70, 255), width=x(7))
for (cx, cy, rx, ry) in [(235, 250, 58, 20), (268, 238, 40, 16), (120, 272, 44, 15)]:
    b.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=(255, 255, 255, 235))
b.line([x(189), x(84), x(189), x(312)], fill=(122, 82, 52, 255), width=x(12))
b.line([x(74), x(198), x(304), x(198)], fill=(122, 82, 52, 255), width=x(12))
# light rays
for off in range(0, 260, 64):
    b.polygon([(x(90 + off), x(320)), (x(150 + off), x(320)),
               (x(430 + off), x(760)), (x(330 + off), x(760))],
              fill=(255, 226, 160, 26))

# shelf with jars (right)
b.rounded_rectangle(box(716, 252, 972, 272), radius=x(6), fill=(146, 98, 60, 255))
b.rectangle(box(716, 268, 972, 276), fill=(110, 70, 40, 160))
jar_cols = [(226, 110, 92), (96, 178, 150), (238, 184, 84)]
for i, col in enumerate(jar_cols):
    jx = 734 + i * 82
    b.rounded_rectangle(box(jx, 168, jx + 62, 252), radius=x(12), fill=col + (255,))
    b.rounded_rectangle(box(jx + 6, 150, jx + 56, 172), radius=x(6), fill=(96, 62, 40, 255))
    b.rounded_rectangle(box(jx + 13, 192, jx + 49, 230), radius=x(8), fill=(255, 250, 238, 205))
    b.ellipse(box(jx + 24, 202, jx + 38, 216), fill=col + (255,))
# hanging utensils
for ux in (806, 884):
    b.line([x(ux), x(286), x(ux), x(340)], fill=(120, 116, 124, 255), width=x(6))
    b.ellipse(box(ux - 17, 338, ux + 17, 386), outline=(120, 116, 124, 255), width=x(7))
b.line([x(944), x(286), x(944), x(392)], fill=(120, 116, 124, 255), width=x(7))

# flour sack (left) and mixing bowl (right), on the counter line
b.rounded_rectangle(box(84, 586, 238, 724), radius=x(26), fill=(238, 226, 196, 255))
b.polygon([(x(108), x(592)), (x(214), x(592)), (x(196), x(548)), (x(126), x(548))],
          fill=(250, 244, 228, 255))
b.ellipse(box(128, 624, 194, 690), outline=(178, 138, 84, 255), width=x(6))
b.ellipse(box(146, 642, 176, 672), outline=(178, 138, 84, 255), width=x(5))
b.rounded_rectangle(box(84, 586, 238, 724), radius=x(26), outline=(196, 168, 122, 255), width=x(4))

b.pieslice(box(742, 472, 958, 724), start=0, end=180, fill=(84, 140, 186, 255))
b.ellipse(box(742, 548, 958, 604), fill=(250, 246, 238, 255))
b.ellipse(box(742, 548, 958, 604), outline=(62, 106, 148, 255), width=x(6))
b.line([x(884), x(506), x(918), x(578)], fill=(150, 98, 56, 255), width=x(14))
b.rounded_rectangle(box(756, 742, 944, 772), radius=x(15), fill=(216, 178, 128, 255))
b.rounded_rectangle(box(724, 750, 756, 764), radius=x(7), fill=(178, 138, 92, 255))
b.rounded_rectangle(box(944, 750, 976, 764), radius=x(7), fill=(178, 138, 92, 255))

img.alpha_composite(bg.filter(ImageFilter.GaussianBlur(x(1.1))))
d = ImageDraw.Draw(img, "RGBA")

# ---------------------------------------------------------------- counter
counter = vgrad(S, int(x(1024 - 716)), (196, 138, 88), (150, 96, 56), (178, 120, 74)).convert("RGBA")
cmask = Image.new("L", (S, S), 0)
ImageDraw.Draw(cmask).rectangle([0, x(716), S, S], fill=255)
cfull = Image.new("RGBA", (S, S), (0, 0, 0, 0))
cfull.paste(counter, (0, int(x(716))))
paste_masked(img, cfull, cmask)
d = ImageDraw.Draw(img, "RGBA")
d.rectangle([0, x(716), S, x(728)], fill=(226, 172, 116, 255))
for gx in range(60, 1024, 150):
    d.line([x(gx), x(728), x(gx - 70), S], fill=(120, 76, 42, 110), width=x(4))
for _ in range(26):  # wood grain flecks
    gx, gy = rng.uniform(0, 1024), rng.uniform(736, 1010)
    ln = rng.uniform(24, 90)
    d.line([x(gx), x(gy), x(gx + ln), x(gy + rng.uniform(-4, 4))],
           fill=(128, 82, 46, rng.randint(22, 48)), width=x(2))

# robot ground shadow
soft_shadow(img, ellipse_mask(330, 918, 700, 982), 16, 120)
d = ImageDraw.Draw(img, "RGBA")

# ------------------------------------------------------------------ robot
METAL_L, METAL_M, METAL_R = (196, 224, 238), (226, 242, 250), (150, 190, 214)
OUTLINE = (74, 104, 128, 255)

def metal(a, b_, c, dd, r, outline_w=5):
    m = rrect_mask(a, b_, c, dd, r)
    grad = hgrad(S, S, METAL_L, METAL_R, METAL_M).convert("RGBA")
    paste_masked(img, grad, m)
    dd2 = ImageDraw.Draw(img, "RGBA")
    dd2.rounded_rectangle(box(a, b_, c, dd), radius=x(r), outline=OUTLINE, width=x(outline_w))
    sheen = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sheen).ellipse(box(a + 14, b_ + 8, a + (c - a) * 0.62, b_ + (dd - b_) * 0.4),
                                   fill=(255, 255, 255, 66))
    paste_masked(img, sheen.filter(ImageFilter.GaussianBlur(x(14))), m)
    return ImageDraw.Draw(img, "RGBA")

# legs and feet
for lx in (430, 552):
    d = metal(lx, 846, lx + 44, 922, 12, 4)
for fx in (402, 526):
    d.rounded_rectangle(box(fx, 914, fx + 100, 950), radius=x(18), fill=(232, 106, 84, 255),
                        outline=(168, 66, 50, 255), width=x(5))
    d.rounded_rectangle(box(fx + 10, 920, fx + 58, 934), radius=x(7), fill=(255, 170, 150, 160))

# arms raised to the tray (segmented, behind body sides)
def arm(side):
    global d
    sx = 356 if side < 0 else 668
    hx = 252 if side < 0 else 772
    ex = (sx + hx) / 2 + side * 26
    pts = [(sx, 600), (ex, 452), (hx, 322)]
    for i in range(len(pts) - 1):
        d.line([x(pts[i][0]), x(pts[i][1]), x(pts[i + 1][0]), x(pts[i + 1][1])],
               fill=(140, 180, 204, 255), width=x(46))
        d.line([x(pts[i][0]) - x(9), x(pts[i][1]), x(pts[i + 1][0]) - x(9), x(pts[i + 1][1])],
               fill=(214, 236, 248, 200), width=x(12))
    for (jx, jy) in pts[1:]:
        d.ellipse(box(jx - 30, jy - 30, jx + 30, jy + 30), fill=(238, 120, 92, 255),
                  outline=(168, 66, 50, 255), width=x(5))
        d.ellipse(box(jx - 18, jy - 20, jx + 2, jy - 2), fill=(255, 186, 164, 200))
    d.ellipse(box(hx - 36, 288, hx + 36, 356), fill=(244, 186, 84, 255),
              outline=(186, 132, 44, 255), width=x(5))
    for k in range(-1, 2):
        d.line([x(hx + k * 16), x(300), x(hx + k * 16), x(330)],
               fill=(186, 132, 44, 220), width=x(6))
    d.ellipse(box(hx - 26, 294, hx - 4, 316), fill=(255, 226, 160, 190))

arm(-1); arm(1)
d = ImageDraw.Draw(img, "RGBA")

# body
soft_shadow(img, rrect_mask(344, 552, 680, 872, 54), 14, 70, dy=10)
d = metal(344, 552, 680, 872, 54)
# chest gauge
d.ellipse(box(468, 578, 556, 652), fill=(252, 250, 244, 255), outline=OUTLINE, width=x(5))
for ang in range(-210, 31, 40):
    gx = 512 + 32 * math.cos(math.radians(ang)); gy = 618 + 26 * math.sin(math.radians(ang))
    d.ellipse(box(gx - 3, gy - 3, gx + 3, gy + 3), fill=(120, 130, 140, 255))
d.line([x(512), x(618), x(538), x(596)], fill=(226, 84, 64, 255), width=x(7))
d.ellipse(box(503, 609, 521, 627), fill=(70, 84, 98, 255))
for (rx, ry) in [(368, 580), (656, 580), (368, 844), (656, 844)]:
    d.ellipse(box(rx - 7, ry - 7, rx + 7, ry + 7), fill=(150, 190, 214, 255),
              outline=OUTLINE, width=x(3))

# apron
apron = [(392, 668), (632, 668), (656, 848), (368, 848)]
soft_shadow(img, poly_mask(apron), 8, 60, dy=6)
d = ImageDraw.Draw(img, "RGBA")
d.polygon([(x(p[0]), x(p[1])) for p in apron], fill=(253, 248, 238, 255))
d.line([(x(apron[0][0]), x(apron[0][1])), (x(apron[3][0]), x(apron[3][1])),
        (x(apron[2][0]), x(apron[2][1])), (x(apron[1][0]), x(apron[1][1]))],
       fill=(206, 188, 160, 255), width=x(4))
d.rectangle(box(388, 668, 636, 706), fill=(238, 110, 96, 255))
d.rectangle(box(388, 668, 636, 680), fill=(255, 160, 144, 200))
hx, hy, hs = 512, 756, 30
heart = []
for t in range(0, 360, 4):
    a = math.radians(t)
    px = 16 * math.sin(a) ** 3
    py = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
    heart.append((hx + px * hs / 16, hy - py * hs / 16))
d.polygon([(x(p[0]), x(p[1])) for p in heart], fill=(238, 96, 110, 255))
d.ellipse(box(hx - 20, hy - 24, hx - 4, hy - 12), fill=(255, 170, 180, 200))
d.rounded_rectangle(box(452, 792, 572, 846), radius=x(12), outline=(206, 188, 160, 255), width=x(4))
for sx in range(462, 566, 16):
    d.line([x(sx), x(800), x(sx + 8), x(800)], fill=(206, 188, 160, 255), width=x(3))

# neck + ear dials
d.rounded_rectangle(box(482, 524, 542, 560), radius=x(8), fill=(150, 190, 214, 255),
                    outline=OUTLINE, width=x(4))
for ex in (318, 674):
    d.rounded_rectangle(box(ex, 424, ex + 34, 492), radius=x(14), fill=(244, 186, 84, 255),
                        outline=(186, 132, 44, 255), width=x(5))
    d.ellipse(box(ex + 8, 446, ex + 26, 470), fill=(255, 226, 160, 255))

# head
soft_shadow(img, rrect_mask(352, 336, 672, 540, 64), 14, 70, dy=10)
d = metal(352, 336, 672, 540, 64)

# face: big glossy eyes looking up at the bread
for ex in (446, 578):
    d.ellipse(box(ex - 44, 398, ex + 44, 486), fill=(255, 255, 255, 255),
              outline=(90, 120, 142, 255), width=x(4))
    iris = vgrad(int(x(62)), int(x(72)), (70, 110, 150), (24, 40, 66)).convert("RGBA")
    im = ellipse_mask(ex - 31, 406, ex + 31, 478)
    ifull = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ifull.paste(iris, (int(x(ex - 31)), int(x(406))))
    paste_masked(img, ifull, im)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(ex - 17, 414, ex + 17, 462), fill=(16, 26, 42, 255))
    d.ellipse(box(ex - 20, 410, ex - 2, 430), fill=(255, 255, 255, 255))
    d.ellipse(box(ex + 8, 446, ex + 20, 460), fill=(255, 255, 255, 220))
    d.arc(box(ex - 46, 372, ex + 46, 420), start=200, end=340, fill=(74, 104, 128, 255), width=x(9))
for bx in (404, 620):
    bl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(bl).ellipse(box(bx - 34, 462, bx + 34, 498), fill=(248, 150, 140, 150))
    img.alpha_composite(bl.filter(ImageFilter.GaussianBlur(x(7))))
d = ImageDraw.Draw(img, "RGBA")
d.pieslice(box(462, 462, 562, 540), start=8, end=172, fill=(120, 52, 48, 255))
d.pieslice(box(484, 496, 540, 540), start=0, end=180, fill=(240, 128, 132, 255))
d.arc(box(462, 462, 562, 540), start=8, end=172, fill=(120, 52, 48, 255), width=x(5))

# ------------------------------------------------------------------- tray
soft_shadow(img, ellipse_mask(216, 296, 808, 344), 10, 90, dy=8)
d = ImageDraw.Draw(img, "RGBA")
tray = hgrad(S, S, (168, 182, 196), (120, 136, 152), (226, 236, 244)).convert("RGBA")
paste_masked(img, tray, ellipse_mask(216, 292, 808, 340))
d = ImageDraw.Draw(img, "RGBA")
d.ellipse(box(216, 292, 808, 340), outline=(96, 112, 128, 255), width=x(5))
d.ellipse(box(252, 300, 772, 330), outline=(255, 255, 255, 120), width=x(4))

# ------------------------------------------------------------------ bread
loaf = [(268, 306), (270, 232), (298, 160), (360, 110), (448, 88), (532, 96),
        (596, 130), (648, 186), (706, 232), (744, 272), (752, 306)]
soft_shadow(img, poly_mask(loaf), 12, 80, dy=8)
crust = vgrad(S, S, (232, 164, 92), (168, 102, 52), (214, 140, 74)).convert("RGBA")
paste_masked(img, crust, poly_mask(loaf))
d = ImageDraw.Draw(img, "RGBA")
shade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
sd = ImageDraw.Draw(shade)
sd.ellipse(box(250, 240, 770, 330), fill=(120, 66, 30, 110))
sd.ellipse(box(330, 96, 580, 210), fill=(255, 206, 138, 120))
paste_masked(img, shade.filter(ImageFilter.GaussianBlur(x(22))), poly_mask(loaf))
d = ImageDraw.Draw(img, "RGBA")
d.line([(x(p[0]), x(p[1])) for p in loaf] + [(x(268), x(306))],
       fill=(146, 88, 44, 255), width=x(5), joint="curve")
for (sx, sy, ln, ang) in [(344, 186, 112, -22), (458, 152, 120, -18), (562, 182, 96, -14)]:
    ex2 = sx + ln * math.cos(math.radians(ang)); ey2 = sy + ln * math.sin(math.radians(ang))
    mx, my = (sx + ex2) / 2, (sy + ey2) / 2
    nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
    for wid, col, off in [(19, (150, 92, 46, 190), 6), (14, (250, 226, 182, 255), 0)]:
        pts = [(sx, sy + off), (mx + nx * wid / 2, my + off + ny * wid / 2),
               (ex2, ey2 + off), (mx - nx * wid / 2, my + off - ny * wid / 2)]
        d.polygon([(x(q[0]), x(q[1])) for q in pts], fill=col)
lm = poly_mask(loaf)
spk = Image.new("RGBA", (S, S), (0, 0, 0, 0))
sp = ImageDraw.Draw(spk)
for _ in range(420):
    px_, py_ = rng.uniform(268, 752), rng.uniform(96, 306)
    r = rng.uniform(1.2, 3.6)
    col = rng.choice([(146, 88, 44), (255, 214, 156), (190, 124, 64)])
    sp.ellipse(box(px_ - r, py_ - r, px_ + r, py_ + r), fill=col + (rng.randint(34, 84),))
for _ in range(14):
    px_, py_ = rng.uniform(300, 720), rng.uniform(120, 290)
    r = rng.uniform(6, 15)
    sp.ellipse(box(px_ - r, py_ - r * 0.5, px_ + r, py_ + r * 0.5), fill=(255, 250, 240, 34))
paste_masked(img, spk.filter(ImageFilter.GaussianBlur(x(1.2))), lm)
d = ImageDraw.Draw(img, "RGBA")
d.ellipse(box(676, 238, 716, 278), fill=(150, 92, 48, 255), outline=(116, 66, 34, 255), width=x(4))
d.ellipse(box(686, 246, 700, 258), fill=(196, 138, 82, 255))

# steam curls
steam = Image.new("RGBA", (S, S), (0, 0, 0, 0))
std = ImageDraw.Draw(steam)
for sx in (392, 512, 624):
    for t in range(0, 101, 7):
        cx = sx + 15 * math.sin(t / 100 * math.pi * 1.7)
        cy = 76 - t * 0.56
        r = 7 + t * 0.13
        std.ellipse(box(cx - r, cy - r * 0.72, cx + r, cy + r * 0.72),
                    fill=(255, 255, 255, int(150 - t * 0.9)))
img.alpha_composite(steam.filter(ImageFilter.GaussianBlur(x(4))))
d = ImageDraw.Draw(img, "RGBA")

# ------------------------------------------------------------ flour in air
flour = Image.new("RGBA", (S, S), (0, 0, 0, 0))
fd = ImageDraw.Draw(flour)
for _ in range(300):
    px_, py_ = rng.uniform(0, 1024), rng.uniform(0, 1024)
    if rng.random() < 0.55:
        px_ = rng.gauss(512, 230); py_ = rng.gauss(500, 280)
    r = rng.uniform(1.4, 4.6)
    fd.ellipse(box(px_ - r, py_ - r, px_ + r, py_ + r),
               fill=(255, 252, 246, rng.randint(44, 128)))
for _ in range(110):
    px_ = rng.gauss(512, 150); py_ = rng.choice([rng.gauss(420, 70), rng.gauss(740, 90)])
    r = rng.uniform(2, 6)
    fd.ellipse(box(px_ - r, py_ - r * 0.6, px_ + r, py_ + r * 0.6),
               fill=(255, 252, 246, rng.randint(90, 200)))
img.alpha_composite(flour)
bokeh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(bokeh)
for _ in range(16):
    px_, py_ = rng.uniform(0, 1024), rng.uniform(0, 1024)
    r = rng.uniform(9, 22)
    bd.ellipse(box(px_ - r, py_ - r, px_ + r, py_ + r), fill=(255, 252, 246, 52))
img.alpha_composite(bokeh.filter(ImageFilter.GaussianBlur(x(6))))

# ------------------------------------------------------------ grade/vignette
img = img.convert("RGB")
img = ImageEnhance.Color(img).enhance(1.07)
img = ImageEnhance.Contrast(img).enhance(1.03)
vig = Image.new("L", (S, S), 0)
ImageDraw.Draw(vig).ellipse(box(-190, -190, 1214, 1214), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(x(150)))
dark = ImageEnhance.Brightness(img).enhance(0.82)
img = Image.composite(img, dark, vig)
img = img.resize((W, W), Image.LANCZOS)

out = "/output/entry.png"
try:
    os.makedirs("/output", exist_ok=True)
    img.save(out, "PNG", optimize=True)
except OSError:
    img.save("entry.png", "PNG", optimize=True)
