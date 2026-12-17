#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow", "numpy"]
# ///
"""Paints your figures in art/ in another color scheme.

    ./tools/recolor.py red                 all figures, writes art/red/
    ./tools/recolor.py black stand rest    only these

The build scripts take art/red/stand before art/stand when you build with
--scheme red. So your blue figures stay as they are and you can switch back
and forth.

The figures from cutout.py and cutout_clip.py have three colors: fill (white),
accent (light blue, like the phone) and lines (dark blue). Every pixel is a mix
of those, also at the soft edges. The tool finds that mix for every pixel and
mixes the same amounts from the new colors, so edges stay smooth. Pixels that
are no such mix, like the colorful letters next to the lying bunny, keep their
brightness and get a new hue: warm pinks for red, grays for black.

    --from COLOR,COLOR,COLOR   fill, accent and lines of your figures, if they
                               are not in the blue of this repository
"""
import argparse, os, pathlib, re, shutil, sys
import numpy as np
from PIL import Image, ImageSequence

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "common"))
from fever import SCHEMES                                  # noqa: E402  (needs no build tools)

ART = pathlib.Path(os.environ.get("BUNNIE_ART", ROOT / "art"))
SLOTS = ("stand", "rest", "cover")


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def candy(px, scheme):
    """New hue for colorful pastel pixels, brightness stays. Red: yellow turns
    coral, pink turns rose, blue turns a cool pink. Black: gray."""
    x = px / 255
    hi, lo = x.max(-1), x.min(-1)
    d = np.maximum(hi - lo, 1e-9)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.where(hi == r, ((g - b) / d) % 6, np.where(hi == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(hi > 0, (hi - lo) / np.maximum(hi, 1e-9), 0)
    if scheme == "blue":
        return px
    h2 = (352 + 14 * np.cos(np.radians(h - 45))) % 360        # 45° (yellow) to 6°, 320° (pink) to 353°, 210° (blue) to 338°
    s2 = np.clip(s * 1.25, 0, 1) if scheme == "red" else np.zeros_like(s)
    k = lambda n: (n + h2 / 60) % 6
    f = lambda n: hi - hi * s2 * np.clip(np.minimum(k(n), 4 - k(n)), 0, 1)
    return np.stack([f(5), f(3), f(1)], -1) * 255


def recolor(im, old, new, scheme):
    a = np.asarray(im.convert("RGBA")).astype(float)
    w, f, l = map(rgb, old)
    B = np.stack([f - w, l - w], 1)                            # 3 x 2
    share = np.clip((a[..., :3] - w) @ np.linalg.pinv(B).T, 0, 1)
    total = share.sum(-1, keepdims=True)
    share = np.where(total > 1, share / np.maximum(total, 1e-9), share)
    rest = np.abs(w + share @ B.T - a[..., :3]).max(-1)        # how far the pixel is from such a mix
    w2, f2, l2 = map(rgb, new)
    color = w2 + share @ np.stack([f2 - w2, l2 - w2], 1).T
    colorful = np.clip((rest - 12) / 28, 0, 1)[..., None]      # 0 = a mix of the three, 1 = something else
    if colorful.any():
        color = color * (1 - colorful) + candy(a[..., :3], scheme) * colorful
    out = np.concatenate([np.clip(np.rint(color), 0, 255), a[..., 3:]], -1).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def image(src, dst, old, new, scheme):
    frames = [recolor(f, old, new, scheme) for f in ImageSequence.Iterator(Image.open(src))]
    if len(frames) > 1:                                        # animated GIF or WebP
        info = Image.open(src).info
        frames[0].save(dst, save_all=True, append_images=frames[1:], duration=info.get("duration", 80), loop=0, disposal=2)
    else:
        frames[0].save(dst, optimize=True)


def svg(src, dst, old, new):
    s = src.read_text()
    for o, n in zip(old, new):
        s = re.sub(re.escape(o), n, s, flags=re.I)
    dst.write_text(s)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scheme", choices=[s for s in SCHEMES if s != "blue"])
    ap.add_argument("slots", nargs="*", default=SLOTS, help="default: " + " ".join(SLOTS))
    ap.add_argument("--from", dest="old", help="fill,accent,lines of your figures")
    a = ap.parse_args()
    old = tuple(a.old.split(",")) if a.old else SCHEMES["blue"]["figure"]
    new = SCHEMES[a.scheme]["figure"]
    target = ART / a.scheme
    done = 0
    for slot in a.slots:
        folder = ART / slot
        if folder.is_dir():
            out = target / slot
            shutil.rmtree(out, ignore_errors=True)
            out.mkdir(parents=True)
            files = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".png", ".webp"))
            for p in files:
                image(p, out / p.name, old, new, a.scheme)
            for extra in folder.glob("*.toml"):                # fps and positions stay the same
                shutil.copy(extra, out)
            print(f"art/{a.scheme}/{slot}/: {len(files)} frames")
            done += 1
        for ext in (".svg", ".png", ".webp", ".gif"):
            p = ART / (slot + ext)
            if p.exists():
                target.mkdir(parents=True, exist_ok=True)
                (svg if ext == ".svg" else lambda s, d, o, n: image(s, d, o, n, a.scheme))(p, target / p.name, old, new)
                print(f"art/{a.scheme}/{p.name}")
                done += 1
    if not done:
        sys.exit(f"Nothing found in {ART} for: {' '.join(a.slots)}")
    print(f"Now build with --scheme {a.scheme}")


if __name__ == "__main__":
    main()
