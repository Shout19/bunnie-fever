#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow", "scipy", "opencv-python-headless"]
# ///
"""Cuts the five pixel girls out of the album cover of "Get Up" for the blue boot menu.

    ./tools/pixel_girls.py cover.jpg       writes art/girl-blue.png and four more

The cover is pixel art that was enlarged and saved as JPEG. The tool measures the
pixel grid (a bit less than 6 px in the 1400x1400 version) and takes the median
color of each cell, which gives clean pixels again. Then it finds each girl by
her black outline, GrabCut adds the hair, and the sky is removed at the edges.
It only fits this one cover, with 1400x1400 pixels.
"""
import os, pathlib, sys
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ART = pathlib.Path(os.environ.get("BUNNIE_ART", pathlib.Path(__file__).resolve().parent.parent / "art"))
N8 = np.ones((3, 3), bool)
# where to look, in cells (x0, y0, x1, y1). The names are the colors of the trails
BOX = {"blue": (40, 15, 105, 88), "green": (160, 45, 233, 110), "pink": (68, 76, 152, 142),
       "orange": (15, 128, 92, 200), "purple": (128, 136, 208, 208)}
# lines of the background that touch a girl, in cells of her box
REMOVE = {"green": [(55, 0, 61, 14), (62, 26, 73, 32)], "orange": [(64, 27, 77, 34)],
          "purple": [(70, 47, 80, 50)], "pink": [(80, 14, 84, 28)]}


def cells(img):
    """One color per pixel of the original pixel art."""
    light = img.mean(axis=2)

    def grid(axis):
        g = np.abs(np.diff(light, axis=axis)).sum(axis=1 - axis)
        pos, best = np.arange(len(g)) + .5, (0, 0, 0)
        for p in np.arange(5.95, 6.05, .0005):
            z = (g * np.exp(-2j * np.pi * pos / p)).sum()
            best = max(best, (abs(z), p, (np.angle(z) / (2 * np.pi) * p) % p))
        return best[1:]

    (py, oy), (px, ox) = grid(0), grid(1)
    out = np.zeros((int((img.shape[0] - oy) // py), int((img.shape[1] - ox) // px), 3))
    cut = lambda start, p: slice(round(start + 1.5), round(start + p - 1.5))
    for j in range(out.shape[0]):
        for i in range(out.shape[1]):
            out[j, i] = np.median(img[cut(oy + j * py, py), cut(ox + i * px, px)].reshape(-1, 3), axis=0)
    return out


def biggest(m):
    lab, n = nd.label(m, structure=N8)
    return lab == (np.argmax(nd.sum(m, lab, range(1, n + 1))) + 1) if n else m


def body(dark, times):
    closed = nd.binary_closing(np.pad(dark, 5), structure=N8, iterations=times)[5:-5, 5:-5]
    return biggest(nd.binary_fill_holes(closed))


def girl(name, c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    sky = ((b > r + 15) & (c.mean(-1) > 120)) | ((g > r + 30) & (b > r + 30))
    dark = c.max(-1) < 75
    tight, wide = body(dark, 1), body(dark, 3)
    gc = np.full(dark.shape, cv2.GC_PR_BGD, np.uint8)
    gc[wide & ~sky] = cv2.GC_PR_FGD
    gc[nd.binary_erosion(tight, N8)] = cv2.GC_FGD
    gc[sky & ~tight] = cv2.GC_BGD
    k = 4
    big = lambda im: cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)
    mask = big(gc)
    cv2.setRNGSeed(1)
    cv2.grabCut(cv2.cvtColor(big(c.astype(np.uint8)), cv2.COLOR_RGB2BGR), mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
    mask = np.isin(mask, (cv2.GC_FGD, cv2.GC_PR_FGD)).reshape(dark.shape[0], k, dark.shape[1], k)
    m = nd.binary_fill_holes(biggest(mask.mean(axis=(1, 3)) > .5))
    for x0, y0, x1, y1 in REMOVE.get(name, []):
        m[y0:y1, x0:x1] &= (r > b + 40)[y0:y1, x0:x1] if name == "green" else False
    while (edge := m & ~nd.binary_erosion(m, structure=N8, border_value=0) & sky).any():
        m &= ~edge
    return biggest(m)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    img = np.asarray(Image.open(sys.argv[1]).convert("RGB"), dtype=float)
    if img.shape[:2] != (1400, 1400):
        sys.exit(f"The cover has to be 1400x1400 pixels, yours is {img.shape[1]}x{img.shape[0]}")
    art = cells(img)
    ART.mkdir(exist_ok=True)
    for name, (x0, y0, x1, y1) in BOX.items():
        c = art[y0:y1, x0:x1]
        im = Image.fromarray(np.dstack([np.clip(c, 0, 255), girl(name, c) * 255.0]).astype(np.uint8), "RGBA")
        im.crop(im.getchannel("A").getbbox()).save(ART / f"girl-{name}.png")
        print(f"art/girl-{name}.png")
