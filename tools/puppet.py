#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow", "numpy", "scipy"]
# ///
"""Makes a still figure move: it breathes, sways a little and can shake its arms.

    ./tools/puppet.py stand                      reads art/stand.svg or .png
    ./tools/puppet.py stand --joints joints.toml with joints, see art/README.md
    ./tools/puppet.py stand --show               saves a picture with a grid to find the joints

Writes art/<slot>/0001.png and so on. Delete that folder to go back to the still.
"""
import argparse, math, pathlib, shutil, sys, tomllib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "common"))
import numpy as np
import fever
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("slot"); ap.add_argument("--joints", type=pathlib.Path); ap.add_argument("--show", action="store_true")
ap.add_argument("--frames", type=int, default=48); ap.add_argument("--fps", type=float, default=20)
ap.add_argument("--sway", type=float, default=.8, help="degrees"); ap.add_argument("--breathe", type=float, default=.008, help="share of the height")
a = ap.parse_args()

files = [fever.ART / (a.slot + e) for e in (".svg", ".png", ".webp") if (fever.ART / (a.slot + e)).exists()]
if not files:
    sys.exit(f"art/{a.slot}.svg or .png is missing")
src = fever._open(files[0])[0]
src = src.crop(src.getbbox())
H = 1000                                                # all joints are given for this height
src = src.resize((round(src.width * H / src.height), H), Image.LANCZOS)
P = 90                                                  # room for movement
W, T = src.width + 2 * P, H + 2 * P

if a.show:
    im = Image.new("RGBA", src.size, "#3a63ea"); im.alpha_composite(src); d = ImageDraw.Draw(im)
    for v in range(0, 1500, 50):
        c = (255, 60, 120, 255) if v % 100 == 0 else (255, 60, 120, 90)
        d.line([(v, 0), (v, H)], fill=c); d.line([(0, v), (src.width, v)], fill=c)
        if v % 100 == 0:
            d.text((v + 3, 2), str(v), fill="#ffe163"); d.text((3, v + 2), str(v), fill="#ffe163")
    im.save("joints.png"); print("joints.png written"); sys.exit()

S = 2                                                   # work at double size, it stays sharper
big = Image.new("RGBa", (W * S, T * S))
big.paste(src.resize((src.width * S, H * S), Image.LANCZOS).convert("RGBa"), (P * S, P * S))
big = np.asarray(big).astype(np.float32)
parts = tomllib.loads(a.joints.read_text()).get("part", []) if a.joints else []
yy, xx = np.mgrid[0:T, 0:W].astype(np.float32)


def smooth(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


# Cut the moving parts out of the body, each becomes its own layer
layers, body = [], np.ones(big.shape[:2], bool)
for part in parts:
    poly = Image.new("1", (W * S, T * S))
    ImageDraw.Draw(poly).polygon([((x + P) * S, (y + P) * S) for x, y in part["area"]], fill=1)
    m = np.asarray(poly)
    body &= ~m
    layers.append((big * nd.binary_dilation(m, iterations=2 * S)[..., None], part["joint"]))      # overlap hides the seam
layers.insert(0, (big * body[..., None], []))


def bend(x, y, j, t):
    """Where the pixel at x, y was before the joint turned."""
    g = math.radians(j["angle"]) * math.sin(j.get("speed", 3) * t + j.get("phase", 0)) * (.7 + .3 * math.cos(t))
    dx, dy = x - j["pivot"][0] - P, y - j["pivot"][1] - P
    if "toward" in j:                                   # only the side that points to this spot turns
        vx, vy = j["toward"][0] - j["pivot"][0], j["toward"][1] - j["pivot"][1]
        g = g * smooth((dx * vx + dy * vy) / math.hypot(vx, vy) / j.get("soft", 60))
    else:
        g = g * smooth(np.hypot(dx, dy) / j.get("soft", 60))
    return x - dx + dx * np.cos(g) + dy * np.sin(g), y - dy - dx * np.sin(g) + dy * np.cos(g)


out = fever.ART / a.slot
shutil.rmtree(out, ignore_errors=True); out.mkdir()
base_x, base_y = W / 2, P + H                           # it stands here, the feet do not move
for i in range(a.frames):
    t = 2 * math.pi * i / a.frames
    ang = math.radians(a.sway) * math.sin(t) * np.clip((base_y - yy) / H, 0, 1)                    # more sway at the top
    x0 = base_x + (xx - base_x) * np.cos(ang) + (yy - base_y) * np.sin(ang)
    y0 = base_y - (xx - base_x) * np.sin(ang) + (yy - base_y) * np.cos(ang)
    y0 = base_y + (y0 - base_y) / (1 + a.breathe * math.sin(2 * t))
    fr = np.zeros_like(big)
    for pic, joints in layers:
        x, y = x0, y0
        for j in joints:                                # from the body outwards: shoulder, then hand
            x, y = bend(x, y, j, t)
        cx, cy = [nd.zoom(c, S, order=1, grid_mode=True, mode="nearest") * S for c in (x, y)]
        top = np.stack([nd.map_coordinates(pic[..., c], [cy, cx], order=1) for c in range(4)], -1)
        fr = top + fr * (1 - top[..., 3:] / 255)
    im = Image.fromarray(fr.clip(0, 255).astype(np.uint8), "RGBa").convert("RGBA").resize((W, T), Image.LANCZOS)
    im.save(out / f"{i + 1:04}.png", compress_level=3)
(out / "art.toml").write_text(f"fps = {a.fps:g}\nref = [{P}, {P}, {P + src.width}, {P + H}]      # the figure inside the frame\n")
print(f"art/{a.slot}/: {a.frames} frames, {len(parts)} moving parts")
