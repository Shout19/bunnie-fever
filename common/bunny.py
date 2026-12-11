#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""The built-in pixel bunny. Drawn from scratch with a few ellipses on a tiny
canvas, so it can be recolored, posed and animated without any image files.

    ./common/bunny.py            shows all poses in common/bunny-sheet.png
"""
import math
from PIL import Image, ImageChops, ImageDraw

BLUE = dict(ink="#1531a6", fur="#ffffff", shade="#c9d7ff", ear="#1531a6", cheek="#ffb3d6", eye="#1531a6", star="#ffe98a")
PINK = dict(ink="#1d2440", fur="#ffffff", shade="#dfe3f4", ear="#ff9ac8", cheek="#ff9ac8", eye="#1d2440", star="#ffe163")


class Canvas:
    """Cel shading on a pixel grid: every part gets a one pixel outline."""

    def __init__(self, w, h, colors):
        self.size, self.c = (w, h), colors
        self.im = Image.new("RGBA", self.size, (0, 0, 0, 0))

    def mask(self):
        m = Image.new("1", self.size)
        return m, ImageDraw.Draw(m)

    def paint(self, mask, color):
        self.im.paste(Image.new("RGBA", self.size, self.c.get(color, color)), (0, 0), mask)

    def part(self, shapes, fill="fur", shade=None, outline=True):
        """shapes: list of ("e", cx, cy, rx, ry, degrees) or ("p", points)"""
        m, d = self.mask()
        for s in shapes:
            d.polygon(ellipse(*s[1:]) if s[0] == "e" else s[1], fill=1)
        if outline:
            grown = Image.new("L", self.size)
            src = m.convert("L")
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                grown = ImageChops.lighter(grown, shift(src, dx, dy))
            self.paint(grown.convert("1"), "ink")
        self.paint(m, fill)
        if shade:                                    # shadow: the part minus itself, moved
            moved = shift(m.convert("L"), *shade)
            self.paint(ImageChops.subtract(m.convert("L"), moved).convert("1"), "shade")

    def dots(self, points, color):
        for x, y in points:
            x, y = round(x), round(y)
            if 0 <= x < self.size[0] and 0 <= y < self.size[1]:
                self.im.putpixel((x, y), hex_rgba(self.c.get(color, color)))


def shift(im, dx, dy):
    out = Image.new(im.mode, im.size)
    out.paste(im, (dx, dy))
    return out


def hex_rgba(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def ellipse(cx, cy, rx, ry, deg=0):
    a, pts = math.radians(deg), []
    for i in range(48):
        t = 2 * math.pi * (i + .5) / 48
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return pts


def star(cx, cy, r, deg=0):
    return [(cx + (r if i % 2 == 0 else r * .5) * math.sin(math.radians(deg + i * 36)),
             cy - (r if i % 2 == 0 else r * .5) * math.cos(math.radians(deg + i * 36))) for i in range(10)]


def face(c, x, y, blink=False, happy=False):
    """x, y: center between the eyes"""
    for ex in (x - 8, x + 5):
        if blink:
            c.dots([(ex, y + 1), (ex + 1, y + 2), (ex + 2, y + 2), (ex + 3, y + 1)], "eye")
        elif happy:
            c.dots([(ex, y + 2), (ex + 1, y + 1), (ex + 2, y + 1), (ex + 3, y + 2)], "eye")
        else:
            c.dots([(ex + i, y + j) for i in range(4) for j in range(-2, 4) if not (i in (0, 3) and j in (-2, 3))], "eye")
            c.dots([(ex + 1, y - 1), (ex + 2, y - 1), (ex + 1, y)], "#ffffff")
    c.dots([(x - 10 + i, y + 5) for i in range(3)] + [(x + 8 + i, y + 5) for i in range(3)], "cheek")
    c.dots([(x - 1, y + 4), (x, y + 4)], "cheek")
    c.dots([(x - 3, y + 6), (x - 2, y + 7), (x - 1, y + 6), (x, y + 6), (x + 1, y + 7), (x + 2, y + 6)], "eye")


def stand(t=0., colors=BLUE, wand=True):
    """Standing bunny that waves a star wand. t runs from 0 to 1 and loops."""
    c, w = Canvas(68, 80, colors), 2 * math.pi * t
    bob, sway = round(.5 + .6 * math.sin(2 * w)), math.sin(w)
    y = bob
    c.part([("e", 46, 61, 4, 4)])                                                    # tail
    c.part([("e", 23, 75, 7, 4)], shade=(0, -2)); c.part([("e", 40, 75, 7, 4)], shade=(0, -2))
    c.part([("e", 23, 19 + y, 5, 16, -8 + 4 * sway)], shade=(-2, 0))                 # ear, up
    c.part([("e", 23, 20 + y, 2, 11, -8 + 4 * sway)], "ear", outline=False)
    fold = 5 * math.sin(w + 1)
    c.part([("e", 40, 18 + y, 5, 12, 14)], shade=(-2, 0))                            # ear, folded
    c.part([("e", 49, 13 + y, 10, 5, 28 + fold)], shade=(0, -2))
    c.part([("e", 50, 13.5 + y, 6, 2, 28 + fold)], "ear", outline=False)
    c.part([("e", 31.5, 62 + y / 2, 13, 13)], shade=(-3, -2))                        # body
    wave = 13 * math.sin(3 * w)
    if wand:
        c.part([("e", 48, 56 + y, 7, 4, -38 + wave * .5)])                           # arm with wand
        hx, hy = 54, 51 + y
        a = math.radians(20 + wave)
        tip = (hx + 15 * math.sin(a), hy - 15 * math.cos(a))
        d = ImageDraw.Draw(c.im); d.line([(hx, hy), tip], fill=hex_rgba(c.c["ink"]), width=2)
        c.part([("p", star(min(tip[0], 59), tip[1], 6.5, 20 + wave))], "star")
    c.part([("e", 17, 60 + y, 4, 6, 24)])                                            # other arm
    c.part([("e", 31, 39 + y, 17, 14)], shade=(-2, -3))                              # head
    face(c, 30, 40 + y, blink=.46 < t < .52, happy=.72 < t < .95)
    return c.im


def listen(t=0., colors=BLUE):
    """Sits with headphones and holds an album. The lock screen puts the cover of
    the current song on top, at ALBUM (center x, center y, size, degrees)."""
    c, w = Canvas(68, 80, colors), 2 * math.pi * t
    nod = math.sin(2 * w)
    y = round(.5 + .6 * nod)
    c.part([("e", 48, 66, 4, 4)])                                                    # tail
    c.part([("e", 23, 19 + y, 5, 16, -10 + 3 * nod)], shade=(-2, 0))                 # ears
    c.part([("e", 23, 20 + y, 2, 11, -10 + 3 * nod)], "ear", outline=False)
    c.part([("e", 40, 19 + y, 5, 16, 12 + 3 * nod)], shade=(-2, 0))
    c.part([("e", 40, 20 + y, 2, 11, 12 + 3 * nod)], "ear", outline=False)
    c.part([("e", 31.5, 64, 15, 12)], shade=(-3, -2))                                # body
    c.part([("e", 31, 39 + y, 17, 14)], shade=(-2, -3))                              # head
    band = [(31 + 18 * math.cos(a), 39 + y - 16 * math.sin(a)) for a in (math.pi * i / 24 for i in range(25))]
    d = ImageDraw.Draw(c.im)
    d.line(band, fill=hex_rgba(c.c["ink"]), width=4); d.line(band, fill=hex_rgba(c.c["star"]), width=2)
    for x in (13, 49):
        c.part([("e", x, 40 + y, 3, 6)], "star")                                     # headphones
    face(c, 30, 40 + y, happy=t < .8, blink=.88 < t < .94)
    tap = 12 * max(0, math.sin(4 * w))
    c.part([("e", 15, 75, 7, 4, -8)], shade=(0, -2)); c.part([("e", 48, 75, 7, 4, 8 - tap)], shade=(0, -2))
    c.part([("e", 17, 62, 6, 4, 24)]); c.part([("e", 46, 62, 6, 4, -24)])            # arms, the album covers the paws
    return c.im


ALBUM = (31.5, 66, 23, -5)


def rest(t=0., colors=BLUE):
    """Bunny lying on its belly and kicking its feet."""
    c, w = Canvas(84, 46, colors), 2 * math.pi * t
    k1, k2 = 4 * math.sin(2 * w), 4 * math.sin(2 * w + 2.4)
    c.part([("e", 72 + k2 * .5, 21 + k2 * .3, 4, 11, 22 + k2 * 4)], shade=(-1, 0))    # feet in the air
    c.part([("e", 63 + k1 * .5, 20 + k1 * .3, 4, 11, 12 + k1 * 4)], shade=(-1, 0))
    c.part([("e", 79, 31, 3.5, 3.5)])                                                # tail
    c.part([("e", 56, 34, 23, 9.5, -3)], shade=(0, -3))                              # body
    ear = 3 * math.sin(w)
    c.part([("e", 38, 13, 13, 4.5, -24 + ear)], shade=(0, -2))                       # ears, to the back
    c.part([("e", 39, 13, 8, 1.8, -24 + ear)], "ear", outline=False)
    c.part([("e", 27, 12, 5, 11, 14 + ear)], shade=(-2, 0))
    c.part([("e", 27, 12, 2, 7, 14 + ear)], "ear", outline=False)
    c.part([("e", 24, 28, 17, 13)], shade=(-2, -3))                                  # head
    face(c, 22, 28, blink=.3 < t < .36, happy=.6 < t < .85)
    c.part([("e", 14, 42, 6, 2.6)]); c.part([("e", 35, 42, 6, 2.6)])                 # paws
    return c.im


def hop(colors=PINK):
    """Small runner for the GRUB progress bar, 21 pixels high."""
    c = Canvas(24, 21, colors)
    c.part([("e", 3.5, 13, 2, 2)])
    c.part([("e", 9.5, 14.5, 6, 4)], shade=(0, -2))
    c.part([("e", 6, 18.4, 3.4, 1)]); c.part([("e", 14.5, 18.4, 2.4, 1)])
    c.part([("e", 9.5, 5.5, 5, 1.5, 24)]); c.part([("e", 12.5, 4.5, 4.4, 1.5, 48)])
    c.part([("e", 16.5, 10, 4.6, 4)])
    c.dots([(18, 9), (18, 10)], "eye"); c.dots([(19, 12), (20, 12)], "cheek")
    return c.im


def tiny(pattern, colors, scale=1):
    """Pixel art from text, one character per pixel."""
    rows = pattern.strip("\n").split("\n")
    im = Image.new("RGBA", (max(map(len, rows)), len(rows)))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in colors:
                im.putpixel((x, y), hex_rgba(colors[ch]))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


HEART = tiny("""
.KKK.KKK.
KLLLKLLLK
KLWLLLLLK
KLLLLLLMK
.KLLLLMK.
..KLLMK..
...KMK...
....K....""", dict(K="#d6337f", L="#ffb3d4", M="#ff7fb5", W="#ffffff"))
CARROT = tiny("""
.......K.K..
......KGKGK.
.....KKGGGK.
....KOOKGGGK
...KOOOOKKK.
..KOWOOOK...
..KOOOOK....
.KOOODK.....
.KOODK......
KOODK.......
KDKK........
.K..........""", dict(K="#7a3414", O="#ff9a3d", D="#e87420", W="#ffd09a", G="#5cc46a"))
COOKIE = tiny("""
...KKKKK...
..KCCCCCK..
.KCCBCCCCK.
KCLCCCCBCCK
KCCCCBCCCCK
KCBCCCCCCDK
KCCCCCBCCDK
KCCBCCCCDDK
.KCCCCBCDK.
..KDDDDDK..
...KKKKK...""", dict(K="#6b3d1e", C="#e3a867", L="#f7d3a2", D="#c58544", B="#6b3d1e"))


def crop(im):
    return im.crop(im.getbbox())


if __name__ == "__main__":
    import pathlib
    poses = [stand(i / 8) for i in range(8)] + [rest(i / 8) for i in range(8)] + [listen(i / 8) for i in range(8)] + [stand(0, PINK), hop(), HEART, CARROT, COOKIE]
    sheet = Image.new("RGBA", (8 * 88, 4 * 84), "#2448cf")
    for i, p in enumerate(poses):
        sheet.alpha_composite(p, (i % 8 * 88 + 2, i // 8 * 84 + 2))
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(pathlib.Path(__file__).with_name("bunny-sheet.png"))
