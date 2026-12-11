#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Builds the login screen into login/build/. Changes nothing on your system.

    ./build.py [--height 1440] [--greeting TEXT]

--height  height of your monitor in pixels. Only changes the size of the
          login box, so that the bunny still lies on top of it.
"""
import argparse, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import y2k

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("--height", type=int, default=1440)
a.add_argument("--greeting", default="어서 와, 버니", help='default is Korean for "Welcome, bunny"')
a = a.parse_args()
y2k.need("rsvg-convert")
W, H = 2560, 1440

# The login box is 246.4 units high and centered. The greeter does not scale
# below 1, so on small monitors the box is bigger and the bunny moves up with it.
scale = max(1, 1.25 * a.height / H)
lift = 566 - (H / 2 - 246.4 / 2 * scale * H / a.height)

art = ""
for slot in ("stand", "rest"):
    ims, _, (x, y, w, h) = y2k.figure(slot)
    if slot == "rest":
        y -= lift
    art += y2k.embed(ims[0], x + w / 2, y + h / 2, h=h)
    if slot == "stand":
        shadow = (x + w / 2 - 10, y + h, 300)
        if y2k.has(slot):
            p = y2k.settings(slot, **y2k.PLACES[slot]); shadow = (p["center"] - 10, p["baseline"], 300)

text = a.greeting.replace("&", "&amp;").replace("<", "&lt;")
body = (y2k.blue_scene(shadow)
        + "".join(y2k.embed(y2k.STARS / f"{n}.png", x, y, w=g, rotate=d) for n, x, y, g, d in y2k.STAR_PLACES)
        + "".join(y2k.sparkle(x, y, r, .9) for x, y, r in y2k.SPARKLES) + art
        + f'<text x="{W / 2}" y="990" text-anchor="middle" font-family="Noto Sans CJK KR" font-weight="500" '
          f'font-size="30" letter-spacing="3" fill="#fff" opacity=".85">{text}</text>')
out = HERE / "build"
out.mkdir(exist_ok=True)
y2k.flat(y2k.svg(W, H, body), out / "y2k-login.jpg")
conf = (HERE / "greeter.toml.in").read_text().replace("@SCALE@", f"{scale:.4g}")
(out / "greeter.toml").write_text(conf)
print("Built login/build/. Look at it with ./preview.sh, then run sudo ./install.sh")
