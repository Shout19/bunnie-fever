#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow", "numpy"]
# ///
"""Builds the GRUB theme into grub/build/. Changes nothing on your system.

    ./build.py [--size 2560x1440] [--scheme blue] [--album] [--greeting TEXT]

--size    resolution of your monitor
--scheme  blue ("Get Up"), red ("Ditto") or black ("Supernatural")
--album   adds the third bunny that holds an album cover
Same scene as the login and lock screen. The countdown is a music player, a
bunny head runs along its bar. ./homepage.py builds the other boot menu.
"""
import argparse, math, pathlib, re, shutil, subprocess, sys
from xml.sax.saxutils import escape
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import fever
from fever import embed
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--size", default="2560x1440", help="resolution of your monitor")
ap.add_argument("--scheme", default="blue", help="blue, red or black")
ap.add_argument("--album", action="store_true", help="add the bunny with the album cover")
ap.add_argument("--greeting", default="일어나, 버니", help='default is Korean for "Get up, bunny"')
a = ap.parse_args()
SW_, SH_ = map(int, a.size.lower().split("x"))
C = fever.use(a.scheme)
FILL, ACCENT, LINE = C["figure"]
MKFONT = next((p for p in ("grub-mkfont", "grub2-mkfont") if shutil.which(p)), None)
fever.need("rsvg-convert", "fc-list", MKFONT or "grub-mkfont")

# ── Everything below is drawn for 2560x1440, then scaled and centered ────────
W, H = 2560, 1440
S = min(SW_ / W, SH_ / H)
OX, OY = (SW_ - W * S) / 2, (SH_ - H * S) / 2
sc = lambda v: max(1, round(v * S))
px = lambda v: round(OX + v * S)
py = lambda v: round(OY + v * S)

OUT = HERE / "build"
shutil.rmtree(OUT, ignore_errors=True)
(OUT / "icons").mkdir(parents=True)


def lexend(style):
    """The font file of one weight, for example Lexend-Medium.ttf."""
    files = subprocess.run(["fc-list", ":family=Lexend", "file"], capture_output=True, text=True).stdout.split("\n")
    files = [f.strip().rstrip(":") for f in files]
    for f in files:
        if re.fullmatch(rf"Lexend-{style}\.(ttf|otf)", pathlib.Path(f).name):
            return f
    sys.exit(f"Lexend-{style}.ttf is missing, please install the Lexend fonts (see README)")


# ── Measures ─────────────────────────────────────────────────────────────────
KX, KY, KW, KH = 943, 566, 675, 308                    # menu panel, like the login box
PX, PY, PW, PH = 943, 1070, 675, 170                   # music player
ROW, ROUND, GAP = 60, 14, 10                           # menu row: height, corner, space between
LEFT, RIGHT = 16, 60                                   # width of the outer tiles
MX, MY, MW = KX + 19, KY + 19, KW - 2 * 19
BX, BW, BY, HEAD = PX + 172, PW - 20 - 172, PY + 108, 40   # countdown bar, bunny head
TX, TY, TW, TH, TR = 240, 150, W - 480, H - 300, 28    # console (C) and editor (E)
FINDER = (820, 22, 1740, 250)                          # camcorder viewfinder of "Ditto"
STARS = list(fever.STAR_PLACES)
if a.scheme == "blue":
    STARS[2] = ("star2", 175, 395, 190, 14)            # makes room for the trails
if a.album:
    STARS[1] = ("star2", 2415, 1115, 210, -20)
SPARKLES = [(930, 330, 26), (2400, 830, 34), (1130, 1330, 20), (300, 560, 18)]
KEYS = [("updown", "select"), ("enter", "boot"), ("E", "edit"), ("C", "console"), ("Esc", "back")]


# ── Drawing helpers ──────────────────────────────────────────────────────────
def T(x, middle, t, size, fill="#fff", weight=400, anchor="start", opacity=1, spacing=0, font="Lexend"):
    return (f'<text x="{x}" y="{middle + .375 * size:.2f}" font-family="{font}" font-weight="{weight}" font-size="{size}" '
            f'letter-spacing="{spacing}" fill="{fill}" fill-opacity="{opacity}" text-anchor="{anchor}">{escape(t)}</text>')


def panel(x, y, w, h, r, fill, sw=2):
    """Rectangle with a soft white border on the inside."""
    return (f'<rect x="{x + sw / 2}" y="{y + sw / 2}" width="{w - sw}" height="{h - sw}" rx="{r - sw / 2}" '
            f'fill="{fill}" stroke="#fff" stroke-opacity=".4" stroke-width="{sw}"/>')


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def stack(layers):
    """Layers (color, alpha 0..1) from bottom to top, as one image."""
    h, w = layers[0][1].shape
    color, alpha = np.zeros((h, w, 3)), np.zeros((h, w))
    for c, al in layers:
        color = c * al[..., None] + color * (1 - al[..., None])
        alpha = al + alpha * (1 - al)
    color = color / np.maximum(alpha, 1e-6)[..., None]
    return Image.fromarray(np.dstack([np.clip(color, 0, 255), alpha * 255]).round().astype(np.uint8), "RGBA")


def sticker(mask, colors, glow=.45, dots=None):
    """A shape as sticker: glow, edge in the line color, white border, then the filling.
    colors: vertical gradient. dots: mask of halftone dots instead of the gradient."""
    arr = lambda im: np.asarray(im, float) / 255
    thick = mask.filter(ImageFilter.MaxFilter(9 if dots else 11)).filter(ImageFilter.GaussianBlur(.6))
    A, D = arr(mask), arr(thick)
    h, w = A.shape
    plain = lambda c: np.broadcast_to(rgb(c), (h, w, 3))
    layers = [(plain("#ffffff"), arr(thick.filter(ImageFilter.GaussianBlur(14))) * glow),
              (plain(LINE), np.roll(np.roll(D, 7, 0), 5, 1) * ((1 - D) if dots else 1))]
    if dots:
        layers += [(plain(LINE), A * .35), (plain("#ffffff"), np.clip(D - A, 0, 1)), (plain("#ffffff"), arr(dots))]
    else:
        y = np.linspace(0, 1, h)
        g = np.stack([np.interp(y, [t for t, _ in colors], [rgb(c)[k] for _, c in colors]) for k in range(3)], -1)
        layers += [(plain("#ffffff"), D), (np.broadcast_to(g[:, None], (h, w, 3)), A)]
    return stack(layers)


CHROME = {"blue": [(0, "#ffffff"), (.42, "#dfe9ff"), (.5, "#9fb8ff"), (.53, "#c9b8ff"), (.75, "#ffd3f1"), (1, "#ffffff")],
          "black": [(0, "#4a4a52"), (.45, "#26262b"), (1, "#0e0e10")]}
CHROME = CHROME.get(a.scheme, CHROME["blue"])


def lettering(t, size, pad=30, scale=1):
    """Text as mask with an empty border."""
    f = ImageFont.truetype(lexend("ExtraBold"), size * scale)
    x0, y0, x1, y1 = f.getbbox(t)
    p = pad * scale
    m = Image.new("L", (math.ceil((x1 - x0 + 2 * p) / scale) * scale, math.ceil((y1 - y0 + 2 * p) / scale) * scale))
    ImageDraw.Draw(m).text((p - x0, p - y0), t, font=f, fill=255)
    return m


def place(im, cx, cy):
    """Image in its own size on whole pixels, so it stays sharp."""
    x, y = round(cx - im.width / 2), round(cy - im.height / 2)
    return embed(im, x + im.width / 2, y + im.height / 2, w=im.width)


# ── Title "Get Up": chrome lettering, pixel girls fly past with their trails ─
# slot, color of the trail, x, y, pixel size, length of the trail in pixels of the art
GIRLS = [("girl-blue", "#6cbcff", 330, 48, 3, 120), ("girl-orange", "#feb76f", 575, 92, 3, 115),
         ("girl-purple", "#fe86fb", 835, 28, 3, 110), ("girl-pink", "#fea7bd", 1500, 86, 3, 120),
         ("girl-green", "#60e191", 1765, 22, 3, 110)]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def trail(color, length, height, seed):
    """Band of pixels with a dithered, ragged end and a few sparkles."""
    rng = np.random.default_rng(seed)
    f, out = rgb(color), np.zeros((height, length, 4))
    for r0 in range(0, height, 2):
        end = int(rng.integers(0, 14)) + (abs(r0 - height / 2) > height / 3) * int(rng.integers(4, 12))
        for r in range(r0, min(r0 + 2, height)):
            for x in range(end, length):
                t = (x - end) / max(1, length * .45)
                if t < 1 and BAYER[r % 4, x % 4] > t:
                    continue
                out[r, x, :3] = f + (255 - f) * .45 if r == 0 else f * .82 if r == height - 1 else f
                out[r, x, 3] = 255
    for _ in range(3):
        cx, cy = int(rng.integers(length * .3, length - 8)), int(rng.integers(2, height - 2))
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
            if 0 <= cy + dy < height and 0 <= cx + dx < length and out[cy + dy, cx + dx, 3]:
                out[cy + dy, cx + dx, :3] = 255
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def title_getup():
    trails = girls = ""
    for i, (slot, color, x, y, g, length) in enumerate(GIRLS):
        im = fever.still(slot)
        if not im:
            continue
        band = trail(color, length, round(im.height * .42) // 2 * 2, 7 + i)
        ty = y + round(im.height * .5) * g - band.height * g // 2
        tx = x + round(im.width * .45) * g - length * g
        band, im = fever.pixels(band, g), fever.pixels(im, g)
        trails += embed(band, tx + band.width / 2, ty + band.height / 2, w=band.width)
        girls += f'<ellipse cx="{x + im.width * .5}" cy="{y + im.height + 6}" rx="{im.width * .3}" ry="5" fill="#000" fill-opacity=".12"/>'
        girls += embed(im, x + im.width / 2, y + im.height / 2, w=im.width)
    logo, pad = fever.still("getup"), 24
    if logo:
        w = round(logo.width * 250 / logo.height)
        mask = Image.new("L", (w + 2 * pad, 250 + 2 * pad))
        mask.paste(logo.getchannel("A").resize((w, 250), Image.LANCZOS), (pad, pad))
    else:
        mask = lettering("Get Up", 150)
    return trails + girls + place(sticker(mask, CHROME), W / 2, 127)      # all trails under all girls


# ── Title "Ditto": halftone lettering in the viewfinder of a camcorder ───────
def title_ditto():
    l, t, r, b = FINDER
    o = ""
    for x, y, dx, dy in ((l, t, 1, 1), (r, t, -1, 1), (l, b, 1, -1), (r, b, -1, -1)):
        o += (f'<path d="M{x},{y + dy * 46} V{y} H{x + dx * 46}" fill="none" stroke="#fff" stroke-width="5" '
              'stroke-linecap="round" stroke-linejoin="round" stroke-opacity=".95"/>')
    o += f'<circle cx="{l + 44}" cy="{t + 40}" r="11" fill="#ff2a48" stroke="#fff" stroke-width="3"/>'
    o += T(l + 66, t + 40, "REC", 24, weight=600, spacing=2)             # the counter on the right is a label in theme.txt
    o += T(l + 30, b - 30, "DEC. 19 2022", 20, weight=500, spacing=2, opacity=.92)
    o += T(W / 2, b - 30, "NewJeans", 24, C["soft"], anchor="middle", spacing=1)
    x, y = r - 79, b - 41                                                # battery
    o += f'<rect x="{x}" y="{y}" width="44" height="22" rx="4" fill="none" stroke="#fff" stroke-width="3"/><rect x="{x + 45}" y="{y + 7}" width="4" height="8" rx="1.5" fill="#fff"/>'
    o += "".join(f'<rect x="{x + 6 + i * 12}" y="{y + 5}" width="8" height="12" rx="1.5" fill="#fff"/>' for i in range(3))
    # dots get smaller from top to bottom, drawn three times as big for smooth edges
    m = lettering("Ditto", 150, scale=3)
    yy, xx = np.mgrid[0:m.height, 0:m.width].astype(float)
    p = 27
    cx, cy = (np.floor(xx / p) + .5) * p, (np.floor(yy / p) + .5) * p
    part = np.clip((cy - 90) / (m.height - 180), 0, 1)
    rad = p * np.where(part < .38, .75, .75 - (part - .38) / .62 * .52)
    dots = Image.fromarray(np.minimum(((xx - cx) ** 2 + (yy - cy) ** 2 <= rad ** 2) * 255, np.asarray(m)).astype(np.uint8))
    small = lambda im: im.resize((m.width // 3, m.height // 3), Image.LANCZOS)
    return o + place(sticker(small(m), None, .3, small(dots)), W / 2, 118)


def snow():
    rng = np.random.default_rng(19)
    o = ""
    for _ in range(230):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.choice([1.4, 2, 2.6, 3.4], p=[.4, .3, .2, .1])
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" fill-opacity="{rng.uniform(.18, .55):.2f}"/>'
    return o


# ── Title "Supernatural": the logo in black with a white outline ─────────────
def title_supernatural():
    found = fever._files("supernatural")
    if found and found[0].suffix == ".svg":
        s = found[0].read_text()
        x0, y0, bw, bh = map(float, re.search(r'viewBox="([^"]+)"', s).group(1).split())
        paths = re.findall(r"<path [^>]*/>", s)
        outline = [p for p in paths if 'fill="#040302"' in p]
        letters = [p for p in paths if p not in outline]
        if not outline or not letters:
            sys.exit(f"{found[0]} is built differently than the file from Wikimedia Commons")
        paint = lambda ps, f: "".join(re.sub(r'fill="[^"]+"', f'fill="{f}"', p) for p in ps)
        grad = lambda id, stops: (f'<linearGradient id="{id}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y0 + bh}">'
                                  + "".join(f'<stop offset="{t}" stop-color="{c}" stop-opacity="{q}"/>' for t, c, q in stops) + "</linearGradient>")
        f = 640 / bw
        o = ("<defs>" + grad("lb", [(t, c, 1) for t, c in CHROME]) + grad("lg", [(0, "#fff", .55), (.32, "#fff", .12), (.5, "#fff", 0)])
             + '<filter id="ls" x="-5%" y="-20%" width="110%" height="150%"><feGaussianBlur in="SourceAlpha" stdDeviation="5"/><feOffset dy="6"/>'
               '<feComponentTransfer><feFuncA type="linear" slope=".55"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
        o += (f'<g transform="translate({W / 2 - 320} {104 - bh * f / 2:.2f}) scale({f:.5f}) translate({-x0} {-y0})"><g filter="url(#ls)">'
              + paint(letters, "url(#lb)") + paint(letters, "url(#lg)") + paint(outline, "#f2f2f4") + "</g></g>")
    else:
        logo = fever.still("supernatural")
        o = embed(logo, W / 2, 104, w=640) if logo else place(sticker(lettering("NewJeans", 130), CHROME), W / 2, 104)
    return o + T(W / 2, 210, "Supernatural", 30, C["soft"], anchor="middle", spacing=3)


# ── Bunnies ──────────────────────────────────────────────────────────────────
def bunny(slot):
    """Returns the drawing and (center x, baseline). Of the lying bunny it takes the frame in the
    middle, where all letters are there. Another one: still = NUMBER in art.toml."""
    ims, _, (x, y, w, h) = fever.figure(slot)
    n = fever.settings(slot, still=len(ims) // 2 if slot == "rest" and fever.has(slot) else 0)["still"]
    return embed(ims[min(n, len(ims) - 1)], x + w / 2, y + h / 2, h=h), (x + w / 2, y + h)


def bunny_head(k=HEAD):
    """Bunny head for the countdown, in the colors of the scheme."""
    e = lambda x, y, rx, ry, f, q=1: f'<ellipse cx="{k * x}" cy="{k * y}" rx="{k * rx}" ry="{k * ry}" fill="{f}" fill-opacity="{q}"/>'
    ear = lambda x, y, w, h, turn, at, f: f'<rect x="{k * x}" y="{k * y}" width="{k * w}" height="{k * h}" rx="{k * w / 2}" transform="rotate({turn} {k * at} {k * .4})" fill="{f}"/>'
    return (e(.5, .9, .3, .06, "#000", .22) + f'<g stroke="{LINE}" stroke-width="1.9" stroke-linejoin="round">'
            + ear(.27, .04, .17, .46, -14, .355, FILL) + ear(.56, .04, .17, .46, 14, .645, FILL) + e(.5, .6, .34, .28, FILL) + "</g>"
            + ear(.315, .1, .07, .3, -14, .355, ACCENT) + ear(.615, .1, .07, .3, 14, .645, ACCENT)
            + e(.38, .58, .042, .042, LINE) + e(.62, .58, .042, .042, LINE) + e(.5, .665, .035, .025, "#ff8fb3")
            + e(.29, .68, .055, .035, "#ff8fb3", .7) + e(.71, .68, .055, .035, "#ff8fb3", .7))


# ── Background ───────────────────────────────────────────────────────────────
def player():
    """Music player like on the lock screen. Its bar stays when a key stops the countdown."""
    x, y = PX + 20, PY + 20
    o = panel(PX, PY, PW, PH, 23, C["box"])
    o += f'<clipPath id="tile"><rect x="{x}" y="{y}" width="130" height="130" rx="16"/></clipPath><rect x="{x}" y="{y}" width="130" height="130" rx="16" fill="{C["inner"]}"/>'
    o += f'<g clip-path="url(#tile)">{embed(fever.star("star3"), PX + 85, PY + 85, w=168, rotate=12)}{fever.sparkle(PX + 44, PY + 136, 9, .8)}{fever.sparkle(PX + 132, PY + 40, 6, .7)}</g>'
    o += panel(x, y, 130, 130, 16, "none")
    o += T(PX + 172, PY + 37, "Default entry", 24, weight=600) + T(PX + 172, PY + 66.6, "Press any key to stop", 17, C["soft"])
    for i, h in enumerate((14, 26, 19, 10)):
        o += f'<rect x="{PX + PW - 54 + i * 9}" y="{PY + 58 - h}" width="5" height="{h}" rx="2.5" fill="#fff" fill-opacity=".9"/>'
    return o + f'<rect x="{BX}" y="{BY}" width="{BW}" height="8" rx="4" fill="#fff" fill-opacity=".2"/>'


SIGNS = {"updown": "M-7,6 V-6 M-11,-2 L-7,-6 L-3,-2 M7,-6 V6 M3,2 L7,6 L11,2",       # Lexend has no such signs
         "enter": "M8,-7 V1 Q8,3 6,3 H-8 M-4,-1 L-8,3 L-4,7"}


def keys():
    width = lambda t, style, size: ImageFont.truetype(lexend(style), size).getlength(t)
    parts = [(k, what, 58 if k in SIGNS else max(42, width(k, "Medium", 16) + 26), width(what, "Regular", 15)) for k, what in KEYS]
    x, y, o = W - 22 - sum(kw + 10 + tw for *_, kw, tw in parts) - 28 * (len(parts) - 1), 1375, ""
    for k, what, kw, tw in parts:
        o += panel(x, y, kw, 42, 12, C["inner"])
        if k in SIGNS:
            o += f'<path transform="translate({x + kw / 2} {y + 21})" d="{SIGNS[k]}" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        else:
            o += T(x + kw / 2, y + 21, k, 16, weight=500, anchor="middle")
        o += T(x + kw + 10, y + 21, what, 15, C["soft"], opacity=.9)
        x += kw + 10 + tw + 28
    return o


# The scene fills the whole monitor, everything else is centered on it
cover = max(SW_ / W, SH_ / H)
back = fever.svg(math.ceil(W * cover), math.ceil(H * cover), fever.scene((-9999, -9999, 1)), f"0 0 {W} {H}")
l, t = (back.width - SW_) // 2, (back.height - SH_) // 2
back = back.crop((l, t, l + SW_, t + SH_))

stand, (sx, sy) = bunny("stand")
if fever.has("stand"):
    p = fever.settings("stand", **fever.PLACES["stand"]); sx, sy = p["center"], p["baseline"]
o = (f'<radialGradient id="sh"><stop offset="0" stop-color="{C["shade"]}" stop-opacity="{C["shade_opacity"]}"/><stop offset="1" stop-color="{C["shade"]}" stop-opacity="0"/></radialGradient>'
     f'<ellipse cx="{sx - 10}" cy="{sy - 6}" rx="300" ry="34" fill="url(#sh)"/>')
o += "".join(embed(fever.star(n), x, y, w=g, rotate=d) for n, x, y, g, d in STARS)
o += snow() if a.scheme == "red" else ""
o += "".join(fever.sparkle(x, y, r, .9) for x, y, r in SPARKLES)
o += stand + bunny("rest")[0]
o += {"red": title_ditto, "black": title_supernatural}.get(a.scheme, title_getup)()
o += panel(KX, KY, KW, KH, 23, C["box"])
o += f'<text x="{W / 2}" y="990" text-anchor="middle" font-family="Noto Sans CJK KR" font-weight="500" font-size="30" letter-spacing="3" fill="#fff" fill-opacity=".85">{escape(a.greeting)}</text>'
o += player() + keys() + T(42, 1397, "bunnie-fever", 16, C["soft"], opacity=.75)
if a.album:
    o += bunny("cover")[0]
    cx, cy, g, deg = fever.album()
    art = fever.still("album")
    inside = (embed(art.resize((round(2 * g),) * 2, Image.LANCZOS), cx, cy, w=g) if art else
              f'<rect x="{cx - g / 2}" y="{cy - g / 2}" width="{g}" height="{g}" fill="{C["inner"]}"/>' + embed(fever.star("star3"), cx, cy, w=g * 1.2))
    edge = LINE if fever.has("cover") else "#ffffff"
    o += (f'<clipPath id="cv"><rect x="{cx - g / 2}" y="{cy - g / 2}" width="{g}" height="{g}" rx="14"/></clipPath><g transform="rotate({deg} {cx} {cy})">'
          f'<g clip-path="url(#cv)">{inside}</g><rect x="{cx - g / 2 + 3}" y="{cy - g / 2 + 3}" width="{g - 6}" height="{g - 6}" rx="11" fill="none" stroke="{edge}" stroke-width="6"/></g>')
front = fever.svg(SW_, SH_, o, f"{-OX / S:.3f} {-OY / S:.3f} {SW_ / S:.3f} {SH_ / S:.3f}")
back.alpha_composite(front)
back.convert("RGB").save(OUT / "background.jpg", quality=94, subsampling=0, progressive=False)   # GRUB cannot read progressive JPEGs


# ── Tiles: drawn as a whole, then cut into nine parts ────────────────────────
def nine(name, w, h, body, left, right, top, bottom):
    im = fever.svg(sc(w), sc(h), body, f"0 0 {w} {h}")
    xs, ys = (0, sc(left), im.width - sc(right), im.width), (0, sc(top), im.height - sc(bottom), im.height)
    for r, y in enumerate(("n", "", "s")):
        for c, x in enumerate(("w", "", "e")):
            part = im.crop((xs[c], ys[r], xs[c + 1], ys[r + 1]))
            if c == 1:
                part = part.crop((0, 0, 1, part.height))        # GRUB stretches the middle
            part.save(OUT / f"{name}_{(y + x) or 'c'}.png")
    return ys[2] - ys[1]


nine("item", MW, ROW, panel(0, 0, MW, ROW, ROUND, C["inner"]), LEFT, RIGHT, ROUND, ROUND)
m, y = MW - 30, ROW / 2
inner = nine("select", MW, ROW, f'<rect width="{MW}" height="{ROW}" rx="{ROUND}" fill="#fff"/><rect x="{m - 20}" y="{y - 20}" width="40" height="40" rx="12" fill="{C["dark"]}"/>'
             f'<path d="M{m - 8},{y} H{m + 8} M{m + 2},{y - 6} L{m + 8},{y} L{m + 2},{y + 6}" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
             LEFT, RIGHT, ROUND, ROUND)
nine("console", 3 * TR, 3 * TR, panel(0, 0, 3 * TR, 3 * TR, 23, C["box"]), TR, TR, TR, TR)

# ── Countdown: a white bar with the bunny head at its end ────────────────────
for n, w in (("w", 4), ("c", 1), ("e", HEAD)):
    size = (sc(w), sc(HEAD))
    line = f'<rect y="{HEAD / 2 - 4}" width="{dict(w=8, c=w, e=HEAD / 2)[n]}" height="8" rx="{4 if n == "w" else 0}" fill="#fff"/>'
    fever.svg(*size, "", f"0 0 {w} {HEAD}").save(OUT / f"bar_{n}.png")
    fever.svg(*size, line + (bunny_head() if n == "e" else ""), f"0 0 {w} {HEAD}").save(OUT / f"run_{n}.png")

# ── Icons: white circle, sign in the color of the scheme ─────────────────────
d = C["dark"]
pen = f'fill="none" stroke="{d}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
squares = lambda *at: "".join(f'<rect x="{x}" y="{y}" width="7.3" height="7.3" rx="1.2" fill="{d}"/>' for x, y in at)
MOTIFS = {
    "arch": f'<path transform="translate(3.24 4.89) scale(.5238)" fill="{d}" d="M32,9 C29,17 24,29 12,51 C18,47 23,45 27,44 C26,36 29,32 32,32 C35,32 38,36 37,44 C41,45 46,47 52,51 C40,29 35,17 32,9 Z"/>',
    "gnu-linux os": f'<path {pen} d="M13 14.5 L18.5 20 L13 25.5 M21 25.5 H27.5"/>',
    "advanced": f'<path {pen} d="M12 15 H28 M12 20 H28 M12 25 H28"/><g fill="#fff" stroke="{d}" stroke-width="2"><circle cx="16.5" cy="15" r="2.6"/><circle cx="24" cy="20" r="2.6"/><circle cx="18.5" cy="25" r="2.6"/></g>',
    "uefi": f'<g {pen}><rect x="13.5" y="13.5" width="13" height="13" rx="2.5"/><rect x="17.5" y="17.5" width="5" height="5" rx="1"/><path d="M17 10.5 V13.5 M23 10.5 V13.5 M17 26.5 V29.5 M23 26.5 V29.5 M10.5 17 H13.5 M10.5 23 H13.5 M26.5 17 H29.5 M26.5 23 H29.5"/></g>',
    "windows": squares((12, 12), (20.7, 12), (12, 20.7), (20.7, 20.7)),
}
for names, motif in MOTIFS.items():
    im = fever.svg(sc(40), sc(40), f'<circle cx="20" cy="20" r="18" fill="#fff"/><circle cx="20" cy="20" r="17.4" fill="none" stroke="{d}" stroke-opacity=".18" stroke-width="1.2"/>{motif}', "0 0 40 40")
    for n in names.split():
        im.save(OUT / f"icons/{n}.png")


# ── Fonts ────────────────────────────────────────────────────────────────────
def font(file, style, size):
    """Converts a font for GRUB and returns the name that GRUB knows it by."""
    out = OUT / f"{file}.pf2"
    subprocess.run([MKFONT, "-s", str(size), "-r", "0x20-0x7e,0xa0-0x17f,0x2013-0x2026,0x2190-0x2193", "-n", "Lexend", "-o", str(out), lexend(style)], check=True)
    return out.read_bytes().split(b"NAME", 1)[1][4:].split(b"\0", 1)[0].decode()


BIG = font("big", "Medium", max(16, round(24 * S)))
SMALL = font("small", "Regular", max(12, round(18 * S)))


def label(x, y, w, align, name, color, text):
    return f'''+ label {{
    id = "__timeout__"
    left = {px(x)}
    top = {py(y)}
    width = {sc(w)}
    align = "{align}"
    font = "{name}"
    color = "{color}"
    text = "{text}"
}}

'''


counter = label(FINDER[2] - 270, FINDER[1] + 24, 240, "right", BIG, "#ffffff", "0:00:%02d") if a.scheme == "red" else ""
step = sc(ROW + GAP) - inner                              # GRUB counts the space between the inner tiles
(OUT / "theme.txt").write_text(f'''# bunnie-fever for GRUB at {SW_}x{SH_}, {a.scheme}, written by build.py
title-text: ""
desktop-image: "background.jpg"
desktop-color: "{C["base"]}"
terminal-font: "Unifont Regular 16"
terminal-box: "console_*.png"
terminal-left: "{px(TX)}"
terminal-top: "{py(TY)}"
terminal-width: "{sc(TW)}"
terminal-height: "{sc(TH)}"
terminal-border: "0"

+ boot_menu {{
    left = {px(MX)}
    top = {py(MY)}
    width = {sc(MW) + 2}
    height = {4 * (inner + step) - step + 2 * sc(ROUND) + 4}
    item_font = "{BIG}"
    item_color = "#ffffff"
    selected_item_color = "{C["dark"]}"
    item_height = {inner}
    item_spacing = {step}
    item_padding = 0
    icon_width = {sc(40)}
    icon_height = {sc(40)}
    item_icon_space = {sc(16)}
    item_pixmap_style = "item_*.png"
    selected_item_pixmap_style = "select_*.png"
    scrollbar = false
}}

{counter}{label(BX, PY + 124, 240, "left", SMALL, C["soft"], "Autostart")}{label(BX + BW - 240, PY + 124, 240, "right", SMALL, C["soft"], "-0:%02d")}+ progress_bar {{
    id = "__timeout__"
    left = {px(BX)}
    top = {py(BY + 4 - HEAD / 2)}
    width = {sc(BW)}
    height = {sc(HEAD)}
    bar_style = "bar_*.png"
    highlight_style = "run_*.png"
    highlight_overlay = true
    text = ""
}}
''')
kb = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file()) // 1024
print(f"Built grub/build/ in {a.scheme} for {SW_}x{SH_} ({kb} KB). Look at it with ./preview.sh, then run sudo ./install.sh")
