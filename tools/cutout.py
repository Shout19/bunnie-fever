#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow", "numpy", "scipy"]
# ///
"""Turns a line drawing on a white background into a clean vector figure.

    ./tools/cutout.py drawing.jpg stand          writes art/stand.svg

Everything inside the outline becomes white, all lines get one color. Works
best with closed outlines. Needs potrace.

    --gap 4          closes gaps in the outline up to this width (bigger = more)
    --dark 150       how dark a pixel must be to count as line (0 to 255)
    --line COLOR     color of the lines, default #1531a6
    --fill COLOR     color of the figure, default #ffffff
"""
import argparse, os, pathlib, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as nd

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("image"); ap.add_argument("slot")
ap.add_argument("--gap", type=int, default=4); ap.add_argument("--dark", type=int, default=150)
ap.add_argument("--line", default="#1531a6"); ap.add_argument("--fill", default="#ffffff")
a = ap.parse_args()

im = Image.open(a.image).convert("RGBA")
im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("RGB")
f = max(1, round(3600 / max(im.size)))
im = ImageOps.expand(im.resize((im.width * f, im.height * f), Image.LANCZOS), 30, "white")
line = nd.gaussian_filter(np.asarray(im).astype(float).min(axis=2), 1.6 * f) < a.dark      # dark or strongly colored
closed = nd.binary_closing(np.pad(line, 40), iterations=a.gap)
parts, _ = nd.label(~closed)
body = parts != parts[0, 0]                               # everything you cannot reach from the border
lab, n = nd.label(body)
if not n:
    sys.exit("No outline found, try a higher --dark or --gap")
body = (lab == 1 + int(np.argmax(nd.sum(body, lab, range(1, n + 1)))))[40:-40, 40:-40]
ys, xs = np.where(body)
box = (max(0, xs.min() - 20), max(0, ys.min() - 20), xs.max() + 20, ys.max() + 20)

layers, head = "", ""
with tempfile.TemporaryDirectory() as tmp:
    for name, mask, color in (("body", body, a.fill), ("lines", line & body, a.line)):
        p = pathlib.Path(tmp) / f"{name}.pbm"
        Image.fromarray(~mask).crop(box).convert("1").save(p)
        subprocess.run(["potrace", "-s", "-t", "20", "-a", "1.2", "-O", "0.4", str(p), "-o", str(p.with_suffix(".svg"))], check=True)
        s = p.with_suffix(".svg").read_text()
        head = re.search(r'viewBox="[^"]+"', s).group(0)
        layers += re.search(r"<g .*</g>", s, re.S).group(0).replace('fill="#000000"', f'fill="{color}"') + "\n"
out = pathlib.Path(os.environ.get("BUNNIE_ART", pathlib.Path(__file__).resolve().parent.parent / "art")) / f"{a.slot}.svg"
out.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" {head}>\n{layers}</svg>\n')
share = body.mean()
print(f"{out.name}: figure covers {share:.0%} of the image" + ("  <- the outline probably has a gap, try a higher --gap" if share < .05 else ""))
