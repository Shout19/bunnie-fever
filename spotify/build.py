#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Builds the Spotify theme into spotify/build/. Changes nothing on your system.

    ../lock/build.py --scheme red      first, Spotify takes everything from there
    ./build.py

The theme uses the images of the lock screen: background, stars and both
bunnies, also your own figures from art/. So build the lock screen first, with
the color scheme you want. The images end up inside user.css, Spotify loads no
files from outside.
"""
import argparse, base64, io, json, pathlib, re, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import fever
from PIL import Image

argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
LOCK = HERE.parent / "lock/build"
if not (LOCK / "sheets.json").exists():
    sys.exit("Build the lock screen first: ../lock/build.py --scheme blue (or red, black)")
sheets = json.loads((LOCK / "sheets.json").read_text())
scheme = sheets.pop("scheme")
c = fever.use(scheme)
MAX_WIDTH = {"stand": 480, "rest": 340}           # of one frame, Spotify shows them small


def webp(im):
    b = io.BytesIO()
    im.save(b, "WEBP", quality=80, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def rgba(hex_color, alpha):
    return f"rgba({int(hex_color[1:3], 16)}, {int(hex_color[3:5], 16)}, {int(hex_color[5:7], 16)}, {alpha})"


images = {"background": webp(Image.open(LOCK / "images/background.jpg").convert("RGB")),
          "star2": webp(Image.open(LOCK / "images/star2.png")), "star3": webp(Image.open(LOCK / "images/star3.png"))}

# ── Bunnies: one sheet each, one keyframe per frame ──────────────────────────
css = ""
for slot in ("stand", "rest"):
    s = sheets[slot]
    w, h, cols, rows, n = s["width"], s["height"], s["columns"], s["rows"], s["frames"]
    im = Image.open(LOCK / f"images/{slot}.png")
    f = 1 if s["pixel"] else min(1, MAX_WIDTH[slot] / w)
    if f < 1:
        im = im.resize((cols * round(w * f), rows * round(h * f)), Image.LANCZOS)
    images[slot] = webp(im)
    pos = lambda i: f"{i % cols / max(cols - 1, 1) * 100:.4g}% {i // cols / max(rows - 1, 1) * 100:.4g}%"
    css += (f".bf-{slot} {{\n\taspect-ratio: {w} / {h};\n\tbackground-image: url(\"{{{{image:{slot}}}}}\");\n"
            f"\tbackground-size: {cols * 100}% {rows * 100}%;\n\tbackground-position: {pos(0)};\n"
            + ("\timage-rendering: pixelated;\n" if s["pixel"] else "")
            + f"\tanimation: bf-{slot}-frames {n / s['fps']:.4g}s step-end infinite;\n}}\n"
            f"@keyframes bf-{slot}-frames {{\n"
            + "".join(f"\t{i / n * 100:.4g}% {{ background-position: {pos(i)}; }}\n" for i in range(n)) + "}\n")

# ── Stage of the Full App Display, same places as on the lock screen ─────────
stage = ""
for cls, (name, x, y, g, d), t in zip("abcd", fever.STAR_PLACES, (9, 7, 6, 5)):
    stage += (f".bf-stage .bf-{cls} {{ background-image: url(\"{{{{image:{name}}}}}\"); width: {g}px; height: {g}px; "
              f"left: {x - g / 2:g}px; top: {y - g / 2:g}px; --bf-turn: {d}deg; animation-duration: {t}s; }}\n")
for i, ((x, y, r), t) in enumerate(zip(fever.SPARKLES, (1.9, 2.6, 2.2, 1.6)), 1):
    stage += f".bf-stage .bf-s{i} {{ width: {2 * r}px; height: {2 * r}px; left: {x - r}px; top: {y - r}px; animation-duration: {t}s; }}\n"
for slot in ("stand", "rest"):
    s = sheets[slot]
    stage += f".bf-stage .bf-{slot} {{ width: {s['width']}px; left: {s['x']}px; top: {s['y']}px; }}\n"

colors = {"base": c["base"], "box": rgba(c["box"], .74), "box-dense": rgba(c["inner"], .92),
          "soft": c["soft"], "dark": c["dark"], "card": c["box"]}
out = (HERE / "user.css").read_text().replace("{{sheets}}", css.rstrip()).replace("{{stage}}", stage.rstrip())
out = re.sub(r"\{\{color:([a-z-]+)\}\}", lambda m: colors[m.group(1)], out)
out = re.sub(r"\{\{image:([a-z0-9-]+)\}\}", lambda m: images[m.group(1)], out)
build = HERE / "build"
shutil.rmtree(build, ignore_errors=True)
build.mkdir()
(build / "user.css").write_text(out)
shutil.copy(HERE / "theme.js", build)
shutil.copy(HERE / "color.ini", build)
(build / "scheme").write_text(scheme.capitalize() + "\n")
print(f"Built spotify/build/ in {scheme} ({len(out) // 1024} KB). Install it with ./install.sh")
