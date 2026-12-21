#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Builds the second GRUB theme into grub/build/. Changes nothing on your system.

    ./homepage.py [--size 2560x1440]

preview.sh and install.sh take what you built last, this one or build.py.
The theme looks like a "mini homepage" from the early 2000s: window with ring
binding, gel buttons, chrome stars and a bunny that runs along the countdown.
"""
import argparse, math, pathlib, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import bunny, fever
from fever import embed, gradient, pixels
from PIL import Image, ImageChops
import random

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--size", default="2560x1440", help="resolution of your monitor")
SW_, SH_ = map(int, ap.parse_args().size.lower().split("x"))
MKFONT = next((p for p in ("grub-mkfont", "grub2-mkfont") if shutil.which(p)), None)
fever.need("rsvg-convert", MKFONT or "grub-mkfont")

# ── Everything below is drawn for 2560x1440, then scaled and centered ────────
W, H = 2560, 1440
S = min(SW_ / W, SH_ / H)
OX, OY = (SW_ - W * S) / 2, (SH_ - H * S) / 2
sc = lambda v: round(v * S)

OUT = HERE / "build"
shutil.rmtree(OUT, ignore_errors=True)
(OUT / "icons").mkdir(parents=True)
BLUE, BLUE_L, INK, PINK = "#3f7fb5", "#8bb9da", "#1d2440", "#ff4f9a"


def T(x, y, t, size, fill=INK, anchor="start", bold=False, font="Galmuri11", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{"bold" if bold else "normal"}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{t}</text>')


def R(x, y, w, h, r, fill, stroke="none", sw=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def heart(cx, cy, s):
    return (f"M{cx},{cy+s*.98} C{cx-s*.45},{cy+s*.62} {cx-s*1.08},{cy+s*.2} {cx-s*1.05},{cy-s*.38} C{cx-s*1.02},{cy-s*.95} {cx-s*.28},{cy-s*1.08} {cx},{cy-s*.5} "
            f"C{cx+s*.28},{cy-s*1.08} {cx+s*1.02},{cy-s*.95} {cx+s*1.05},{cy-s*.38} C{cx+s*1.08},{cy+s*.2} {cx+s*.45},{cy+s*.62} {cx},{cy+s*.98} Z")


# ── Measures ─────────────────────────────────────────────────────────────────
FX, FY, FW, FH = 76, 366, 1200, 886                      # window
SX, SY, SW, SH = FX + 34, FY + 70, 272, FH - 104         # left page
MXs, MWs = SX + SW + 26, FW - 34 - 272 - 26 - 34         # right page
ITEM, GAP, TOP, BOTTOM, LEFT, RIGHT = 94, 40, 40, 14, 158, 74
MX, MY, MW = MXs + 16, SY + 62, MWs - 32
MH = TOP + 4 * ITEM + 3 * GAP + BOTTOM + 4
PY = SY + SH - 142                                       # music player
BX, BW, BH, BY = MXs + 36, MWs - 72 - 96, 69, PY + 46    # progress bar, the bunny runs on it
CX = 1930                                                # middle of the hearts

# ── Layer 1: airbrush sky with film grain, fills the whole monitor ───────────
sky = ('<defs><filter id="w" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="95"/></filter>'
       + gradient("h", (0, "#8fd0f2"), (.45, "#e9f4fb"), (1, "#7fc6f0"), x2=.3) + '</defs>'
       f'<rect width="{W}" height="{H}" fill="url(#h)"/><g filter="url(#w)">')
for x, y, rx, ry, f, d in ((300,180,520,120,"#ffffff",-12),(120,620,420,130,"#ffb3d6",-18),(900,60,460,90,"#ffc4e0",-8),(1330,420,330,360,"#ffffff",0),(1350,900,420,120,"#ffb0d4",-20),
                           (1930,600,640,520,"#ffffff",0),(2480,260,300,120,"#ffb3d6",-25),(2500,760,260,200,"#8ecdf5",0),(2420,1180,420,130,"#ffb8da",-15),(700,1340,760,110,"#ffffff",-4),(200,1250,380,120,"#7cc2ef",10),(1700,1320,420,110,"#9ad3f6",-8)):
    sky += f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" transform="rotate({d} {x} {y})"/>'
cover = max(SW_ / W, SH_ / H)
sky = fever.svg(math.ceil(W * cover), math.ceil(H * cover), sky + "</g>", f"0 0 {W} {H}").convert("RGB")
l, t = (sky.width - SW_) // 2, (sky.height - SH_) // 2
sky = sky.crop((l, t, l + SW_, t + SH_))
rnd = random.Random(7)
noise = Image.merge("RGB", [Image.frombytes("L", (SW_, SH_), rnd.randbytes(SW_ * SH_)) for _ in range(3)]).point(lambda v: 118 + v * 20 // 255)
sky = ImageChops.add(sky, noise, offset=-128)

# ── Layer 2: everything else ─────────────────────────────────────────────────
o = "<defs>" + gradient("chrome", (0, "#ffffff"), (.45, "#d8eeff"), (.52, "#7cc5fa"), (1, "#2f8fe6")) \
  + gradient("chromep", (0, "#ffffff"), (.45, "#ffe0ef"), (.52, "#ff9ac8"), (1, "#ff5fa8")) \
  + gradient("hp", (0, "#ffffff"), (.45, "#ffc4e0"), (1, "#ff5fa8"), x2=1, y2=0) + gradient("hg", (0, "#ffffff"), (.45, "#fff2b8"), (1, "#ffe163"), x2=1, y2=0) + gradient("hb", (0, "#ffffff"), (.4, "#b9ecf7"), (1, "#12a9dc"), x2=1, y2=0) \
  + gradient("tab", (0, "#7fd0e6"), (.5, "#3fa9cf"), (.51, "#2c95bf"), (1, "#54bcdc")) + gradient("key", (0, "#ffffff"), (1, "#c9d3e2")) + '''
<radialGradient id="glow"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<pattern id="check" width="28" height="28" patternUnits="userSpaceOnUse"><rect width="28" height="28" fill="#9cc7e4"/><rect width="14" height="14" fill="#a9d1ea"/><rect x="14" y="14" width="14" height="14" fill="#a9d1ea"/></pattern>
<pattern id="pcheck" width="32" height="32" patternUnits="userSpaceOnUse"><rect width="32" height="32" fill="#ffd3e6"/><rect width="16" height="16" fill="#ffb6d6"/><rect x="16" y="16" width="16" height="16" fill="#ffb6d6"/></pattern>
<filter id="halo" x="-30%" y="-30%" width="160%" height="160%"><feMorphology in="SourceAlpha" operator="dilate" radius="5" result="d"/><feGaussianBlur in="d" stdDeviation="13" result="u"/><feComponentTransfer in="u" result="u2"><feFuncA type="linear" slope="1.7"/></feComponentTransfer>
<feFlood flood-color="#fff"/><feComposite in2="u2" operator="in" result="g"/><feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="logo" x="-20%" y="-20%" width="140%" height="140%"><feMorphology in="SourceAlpha" operator="dilate" radius="6" result="d"/><feFlood flood-color="#fff"/><feComposite in2="d" operator="in" result="w"/><feGaussianBlur in="d" stdDeviation="12" result="u"/><feOffset in="u" dy="8" result="v"/><feFlood flood-color="#3f8fd0" flood-opacity=".75"/><feComposite in2="v" operator="in" result="s"/><feMerge><feMergeNode in="s"/><feMergeNode in="w"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="shadow" x="-10%" y="-10%" width="125%" height="125%"><feGaussianBlur in="SourceAlpha" stdDeviation="14" result="u"/><feOffset in="u" dx="8" dy="16" result="v"/><feFlood flood-color="#2b5d8c" flood-opacity=".42"/><feComposite in2="v" operator="in" result="s"/><feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>'''
for s, g in ((640, "hp"), (480, "hg"), (325, "hb")):
    o += f'<path d="{heart(CX, 590, s)}" fill="url(#{g})" stroke="#1b1b22" stroke-width="3.5" opacity=".93"/>'

# Chrome stars, glass hearts, pearls. They move over when you bring your own figures.
CAST = ["cast-1", "cast-2", "cast-3", "cast-4", "cast-5"]
own_cast = any(map(fever.has, CAST))
deco = [("star1",1335,215,330,0),("star2",2470,650,400,10),("star3",1375,1150,430,-8),("star2",40,235,330,-20),("star1",2505,1275,330,30),("heart1",1385,610,190,0),("heart2",2490,205,260,0),("heart2",2440,1010,170,10),("heart1",1160,70,170,-12),
        ("pearl",1250,120,60,0),("pearl",1660,1120,66,0),("pearl",2215,95,54,0),("pearl",2255,1130,48,0),("pearl",30,460,66,0),("pearl",1700,75,42,0)]
if not own_cast:
    deco += [("star1",2290,330,400,16),("heart1",1545,800,250,-14),("heart2",2300,850,270,12),("pearl",1760,150,70,0),("pearl",2110,190,52,0),("pearl",1470,560,56,0),("pearl",2370,590,60,0)]
for n, x, y, g, d in deco:
    o += embed(fever.STARS / f"{n}.png", x, y, w=g, rotate=d)

# Big Korean lettering: 토끼 means bunny
word, spacing = "토끼", 10
for sw, c in ((40, "#fff"), (24, INK)):
    o += T(CX, 1362, word, 270, c, "middle", font="Black Han Sans", extra=f'stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" letter-spacing="{spacing}"')
o += T(CX, 1362, word, 270, "url(#chrome)", "middle", font="Black Han Sans", extra=f'stroke="#fff" stroke-width="5" letter-spacing="{spacing}"')

# Figures: yours from art/, otherwise the pixel bunny
SPOTS = {"cast-1": (1585, 290, 500), "cast-2": (2275, 290, 480), "cast-3": (CX + 4, 545, 530), "cast-4": (1582, 868, 490), "cast-5": (2290, 855, 490)}
for slot, (x, y, h) in SPOTS.items():
    im = fever.still(slot)
    if im:
        p = fever.settings(slot, x=x, y=y, height=h)
        o += f'<g filter="url(#halo)">{embed(im, p["x"], p["y"], h=p["height"])}</g>'
mascot = fever.still("mascot")
portrait = mascot or pixels(bunny.crop(bunny.stand(.8, bunny.PINK)), 8)
if mascot:
    p = fever.settings("mascot", x=CX + 6, y=990, height=350)
    o += f'<g filter="url(#halo)">{embed(mascot, p["x"], p["y"], h=p["height"])}</g>'
elif not own_cast:
    im = pixels(bunny.crop(bunny.stand(.05, bunny.PINK)), 10)
    o += f'<g filter="url(#halo)">{embed(im, CX + 14, 690, h=im.height)}</g>'

# Speech bubble
bx, by = 2150, 1122
o += f'<path d="M{bx+26},{by} H{bx+372} V{by+104} H{bx+26} V{by+62} L{bx-18},{by+42} L{bx+26},{by+34} Z" fill="#fff" stroke="{INK}" stroke-width="5" stroke-linejoin="miter"/>'
o += T(bx+48, by+44, "지금 부팅 중이야!", 30, PINK, bold=True) + T(bx+48, by+84, "조금만 기다려 줘 ♥", 28)
for x, y, r, q in ((1300,70,40,1),(1905,150,52,1),(2400,430,38,1),(1325,880,48,1),(1690,640,34,.9),(2530,900,44,1),(20,900,44,1),(660,40,34,.9),(1225,300,40,1),(1400,1345,36,1),(2250,1340,40,1),(60,1300,40,1)):
    o += fever.sparkle(x, y, r, q, "glow")

# Logo
logo = fever.still("logo")
if logo:
    p = fever.settings("logo", x=FX + FW / 2 - 30, y=190, height=318)
    o += f'<g filter="url(#logo)">{embed(logo, p["x"], p["y"], h=p["height"])}</g>'
else:
    lx = FX + FW / 2 - 20
    line = lambda y, t, size, fill: "".join(T(lx, y, t, size, c, "middle", font="Black Han Sans", extra=f'stroke="{k}" stroke-width="{w}" stroke-linejoin="round" letter-spacing="8"')
                                            for c, k, w in ((INK, INK, 16), (f"url(#{fill})", "#fff", 4)))
    o += f'<g filter="url(#logo)">{line(172, "BUNNIE", 170, "chromep")}{line(318, "FEVER", 170, "chrome")}</g>'

# Tabs on the right, then the window
for i, (t, on) in enumerate((("홈", 1), ("사진첩", 0), ("다이어리", 0), ("방명록", 0))):
    y = SY + 26 + i * 74
    o += R(FX+FW-30, y, 138, 62, 12, "#ffffff" if on else "url(#tab)", BLUE, 4) + T(FX+FW+54, y+40, t, 24, BLUE if on else "#fff", "middle", True)
o += f'<g filter="url(#shadow)">{R(FX, FY, FW, FH, 26, "url(#check)", BLUE, 5)}</g>'
o += R(FX+13, FY+13, FW-26, FH-26, 18, "none", "#fff", 3, 'stroke-dasharray="12 9"')
o += R(SX, SY, SW, SH, 16, "#fff", BLUE_L, 4) + R(MXs, SY, MWs, SH, 16, "#fff", BLUE_L, 4)
o += T(SX+8, SY-20, "TODAY", 22, "#fff", bold=True) + T(SX+92, SY-20, "77", 22, "#ffe163", bold=True) + T(SX+SW-4, SY-20, "TOTAL 2000", 22, "#fff", "end")
o += T(MXs+12, SY-19, "토끼의 부팅홈피 ♥", 32, "#fff", bold=True, extra=f'stroke="{BLUE}" stroke-width="7" paint-order="stroke" stroke-linejoin="round"')
o += T(MXs+MWs-10, SY-20, "http://bunnie-fever.boot", 21, "#fff", "end")
for y in (SY+70, SY+118, SY+SH-160, SY+SH-112):          # ring binding
    o += R(SX+SW-17, y, 60, 17, 8, "url(#key)", "#6f8daa", 3)
# left page
x0 = SX + 18
o += T(x0, SY+38, "TODAY IS…", 22, BLUE, bold=True) + T(SX+SW-18, SY+38, "♥ 설렘", 22, PINK, "end", True)
o += R(x0, SY+54, SW-36, 236, 4, "url(#pcheck)", BLUE_L, 4)
o += embed(portrait, SX+SW/2 + (0 if mascot else 8), SY+174, h=214)
o += T(x0, SY+334, "안녕, 버니!", 28, INK, bold=True)
o += T(x0, SY+372, "오늘도 부팅", 22, "#55617f") + T(x0, SY+402, "파이팅~! ㅋㅋ", 22, "#55617f")
dots = lambda x, y, w: f'<path d="M{x},{y} h{w}" stroke="{BLUE_L}" stroke-width="3" stroke-dasharray="3 7"/>'
o += dots(x0, SY+428, SW-36)
o += T(x0, SY+468, "LIFE", 22, BLUE, bold=True)
for i in range(3):
    o += embed(pixels(bunny.HEART, 5), SX+120+i*54, SY+460, w=45)
o += T(x0, SY+522, "당근", 22, BLUE, bold=True) + embed(pixels(bunny.CARROT, 4), SX+118, SY+512, h=48) + T(SX+152, SY+522, "x 99", 22, INK, bold=True)
o += T(x0, SY+576, "쿠키", 22, BLUE, bold=True) + embed(pixels(bunny.COOKIE, 4), SX+116, SY+568, h=44) + T(SX+152, SY+576, "x 2", 22, INK, bold=True)
o += dots(x0, SY+606, SW-36)
o += T(x0, SY+644, "일촌", 22, BLUE, bold=True) + T(x0+56, SY+644, "별이 달이", 21) + T(x0+56, SY+674, "구름 하늘", 21) + T(x0+56, SY+704, "콩이", 21)
o += R(x0, SY+SH-58, SW-36, 40, 4, "#eef6fc", BLUE_L, 3) + T(x0+12, SY+SH-30, "토끼 파도타기", 20) + f'<path d="M{SX+SW-46},{SY+SH-44} h18 l-9,12 z" fill="{BLUE}"/>'
# right page
o += T(MXs+22, SY+44, "어떤 걸로 시작할까?", 30, PINK, bold=True) + T(MXs+MWs-22, SY+42, "부팅 메뉴", 22, BLUE, "end", True) + dots(MXs+20, SY+62, MWs-40)
o += R(MXs+16, PY, MWs-32, 126, 10, "#eef6fc", BLUE_L, 3)
o += T(MXs+36, PY+40, "♬ BGM", 24, PINK, bold=True) + T(MXs+140, PY+40, "토끼 - Carrot Groove", 24)
o += R(BX+3, BY+38, BW-6, 28, 5, "#fff", "#6f8daa", 4)
kx = MXs + MWs - 104
o += R(kx, PY+78, 34, 34, 5, "url(#key)", "#6f8daa", 3) + R(kx+42, PY+78, 34, 34, 5, "url(#key)", "#6f8daa", 3)
o += f'<path d="M{kx+12},{PY+86} v18 l14,-9 z M{kx+52},{PY+87} h5 v16 h-5 z M{kx+61},{PY+87} h5 v16 h-5 z" fill="{INK}"/>'
# keys
x = FX + 14
for key, what, kw in (("Enter", "boot", 104), ("E", "edit", 50), ("C", "console", 50)):
    o += R(x, FY+FH+34, kw, 50, 7, "#8fa0b8", "#4a5a75", 4) + R(x+3, FY+FH+33, kw-6, 42, 6, "url(#key)") + T(x+kw/2, FY+FH+64, key, 26, INK, "middle", True)
    o += T(x+kw+14, FY+FH+66, what, 27, INK, bold=True, extra='stroke="#fff" stroke-width="7" paint-order="stroke" stroke-linejoin="round"')
    x += kw + 52 + len(what) * 18
# ticker, sticks to the lower edge and is as wide as the monitor
low = (SH_ - OY) / S - 44
ticker = "★ 어서 오세요 ★ 토끼 ♥ 버니 ★ BUNNIE FEVER ★ 토끼가 시스템을 깨우는 중 "
o += f'<rect x="{-OX/S:.1f}" y="{low}" width="{SW_/S:.1f}" height="46" fill="{INK}"/><rect x="{-OX/S:.1f}" y="{low}" width="{SW_/S:.1f}" height="4" fill="{PINK}"/>'
o += T(18 - OX/S, low + 32, ticker * 6, 24, "#9be7ff", bold=True)
front = fever.svg(SW_, SH_, o, f"{-OX/S:.3f} {-OY/S:.3f} {SW_/S:.3f} {SH_/S:.3f}")
sky.paste(front, (0, 0), front)
sky.save(OUT / "background.jpg", quality=90, subsampling=0, progressive=False)      # GRUB cannot read progressive JPEGs

# ── Gel buttons in nine parts ────────────────────────────────────────────────
def scaled(w, h, body, x, y):
    return fever.svg(max(1, sc(w)), max(1, sc(h)), body, f"{x} {y} {w} {h}")


if mascot:
    head = fever.still("mascot-head") or mascot.crop((0, 0, mascot.width, round(mascot.height * .62)))
else:
    head = pixels(bunny.crop(bunny.crop(bunny.stand(.8, bunny.PINK, wand=False)).crop((0, 0, 99, 49))), 8)


def button(name, on):
    w, y, h = LEFT + 8 + RIGHT, TOP - 4, ITEM + 8
    g = gradient("v", (0, "#ffb3d6"), (.48, "#ff6db0"), (.5, "#ff3d91"), (1, "#ff86c0")) if on else gradient("v", (0, "#ffffff"), (.48, "#eaf5fd"), (.5, "#d3e9f8"), (1, "#f1f9ff"))
    s = f"<defs>{g}</defs>" + R(4, y+6, w-8, h, 22, "#b3286a" if on else "#8fb4cf") + R(4, y, w-8, h, 22, "url(#v)", "#c22a73" if on else BLUE_L, 4)
    s += R(11, y+6, w-22, h*.38, 14, "#fff", extra=f'opacity="{.42 if on else .75}"')
    if on:
        s += embed(head, 82, TOP + ITEM - 54, **({"w": 148} if head.width / head.height > 1.2 else {"h": 124}))
        m, c = TOP + ITEM / 2, w - 42
        s += f'<path d="M{c-11},{m-17} L{c+16},{m} L{c-11},{m+17} Z" fill="#fff" stroke="#b3286a" stroke-width="4" stroke-linejoin="round"/>'
    else:
        s += embed(pixels(bunny.HEART, 5), 79, TOP + ITEM / 2 + 1, w=45, extra='opacity=".85"')
    for yn, yy, hh in (("n", 0, TOP), ("", TOP, ITEM), ("s", TOP + ITEM, BOTTOM)):
        for xn, xx, ww in (("w", 0, LEFT), ("", LEFT, 8), ("e", LEFT + 8, RIGHT)):
            scaled(ww, hh, s, xx, yy).save(OUT / f"{name}_{(yn + xn) or 'c'}.png")


button("item", False)
button("select", True)

# ── Countdown: the bunny runs along with it ──────────────────────────────────
runner = fever.still("runner") or pixels(bunny.hop(), 3)
for name, on in (("bar", 0), ("run", 1)):
    end = 72                       # same width for both, otherwise the bunny gets cut off at the end
    for n, w in (("w", 8), ("c", 8), ("e", end)):
        s = f'<rect width="{w}" height="{BH}" fill="none"/>'
        if on:
            s = f"<defs>{gradient('s', (0, '#ffa6cf'), (.5, '#ff6db0'), (.51, '#ff3d91'), (1, '#ff7fbb'))}</defs>"
            s += f'<rect x="{7 if n == "w" else 0}" y="42" width="{36 if n == "e" else w}" height="20" fill="url(#s)"/>'
            if n == "e":
                s += embed(runner, 36, 31.5, h=63)
        scaled(w, BH, s, 0, 0).save(OUT / f"{name}_{n}.png")

# ── Icons ────────────────────────────────────────────────────────────────────
def icon(names, top, bottom, motif):
    body = (f"<defs>{gradient('i', (0, top), (1, bottom))}</defs>" + R(3, 3, 58, 58, 14, "url(#i)", "#fff", 3) + R(3, 3, 58, 58, 14, "none", "#0003", 1) + motif
            + '<path d="M8,30 V17 Q8,8 17,8 H47 Q56,8 56,17 V24 Q32,24 8,30 Z" fill="#fff" opacity=".38"/>')
    for n in names:
        scaled(64, 64, body, 0, 0).save(OUT / f"icons/{n}.png")


burst = " ".join(f"{32+(19 if i%2==0 else 8.5)*math.sin(i*math.pi/5):.1f},{34-(19 if i%2==0 else 8.5)*math.cos(i*math.pi/5):.1f}" for i in range(10))
teeth = "".join(f'<rect x="27" y="10" width="10" height="13" rx="2" transform="rotate({a} 32 32)"/>' for a in range(0, 360, 45))
icon(("arch",), "#62c4ff", "#1173c9", '<path d="M32,9 C29,17 24,29 12,51 C18,47 23,45 27,44 C26,36 29,32 32,32 C35,32 38,36 37,44 C41,45 46,47 52,51 C40,29 35,17 32,9 Z" fill="#fff"/>')
icon(("windows",), "#8be06e", "#2f9a3c", '<g fill="#fff" transform="skewY(-5) translate(0 3)"><rect x="14" y="16" width="16" height="14" rx="1.5"/><rect x="33" y="16" width="17" height="14" rx="1.5"/><rect x="14" y="33" width="16" height="14" rx="1.5"/><rect x="33" y="33" width="17" height="14" rx="1.5"/></g>')
icon(("gnu-linux", "os"), "#ff9ad0", "#e0408f", '<path d="M17,23 L29,33 L17,43" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><path d="M33,44 h15" stroke="#fff" stroke-width="6" stroke-linecap="round"/>')
icon(("advanced",), "#d9a8ff", "#8347d6", f'<polygon points="{burst}" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>')
icon(("uefi",), "#ffd76a", "#f08a1c", f'<g fill="#fff">{teeth}<circle cx="32" cy="32" r="15"/></g><circle cx="32" cy="32" r="6.5" fill="#f5a02e"/>')

# ── Fonts: the pixel font is only sharp in multiples of 12 ───────────────────
size = lambda v: max(24, 12 * round(v * S / 12))
BIG, SMALL = size(36), size(24)
for file, px, name in (("Galmuri11-Bold", BIG, "big"), ("Galmuri11", SMALL, "small")):
    subprocess.run([MKFONT, "-s", str(px), "-r", "0x20-0x7e,0xa0-0x17f,0x2013-0x2026", "-n", "Galmuri11", "-o", str(OUT / f"{name}.pf2"),
                    str(fever.ROOT / f"common/fonts/{file}.ttf")], check=True)

px = lambda v: round(OX + v * S)
py = lambda v: round(OY + v * S)
(OUT / "theme.txt").write_text(f'''# bunnie-fever for GRUB at {SW_}x{SH_}, written by homepage.py
title-text: ""
desktop-image: "background.jpg"
desktop-color: "#bfe3f7"
terminal-left: "0"
terminal-top: "0"
terminal-width: "100%"
terminal-height: "100%"
terminal-border: "0"

+ boot_menu {{
    left = {px(MX)}
    top = {py(MY)}
    width = {sc(MW)}
    height = {sc(MH)}
    item_font = "Galmuri11 Bold {BIG}"
    item_color = "{INK}"
    selected_item_color = "#ffffff"
    item_height = {sc(ITEM)}
    item_spacing = {sc(GAP)}
    item_padding = 0
    icon_width = {sc(64)}
    icon_height = {sc(64)}
    item_icon_space = {sc(20)}
    item_pixmap_style = "item_*.png"
    selected_item_pixmap_style = "select_*.png"
    scrollbar = false
}}

+ label {{
    id = "__timeout__"
    left = {px(MXs + MWs - 36 - 260)}
    top = {py(PY + 11)}
    width = {sc(260)}
    align = "right"
    font = "Galmuri11 Regular {SMALL}"
    color = "{INK}"
    text = "Boots in %d s"
}}

+ progress_bar {{
    id = "__timeout__"
    left = {px(BX)}
    top = {py(BY)}
    width = {sc(BW)}
    height = {sc(BH)}
    bar_style = "bar_*.png"
    highlight_style = "run_*.png"
    highlight_overlay = true
    text = ""
}}
''')
kb = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file()) // 1024
print(f"Built grub/build/ for {SW_}x{SH_} ({kb} KB). Look at it with ./preview.sh, then run sudo ./install.sh")
