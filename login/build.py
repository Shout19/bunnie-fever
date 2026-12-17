#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Builds the login screen into login/build/. Changes nothing on your system.

    ./build.py [--height 1440] [--scheme blue] [--greeting TEXT]

--height  height of your monitor in pixels. Only changes the size of the
          login box, so that the bunny still lies on top of it.
--scheme  blue, red or black
"""
import argparse, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import fever

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("--height", type=int, default=1440)
a.add_argument("--scheme", default="blue", help="blue, red or black")
a.add_argument("--greeting", default="어서 와, 버니", help='default is Korean for "Welcome, bunny"')
a = a.parse_args()
c = fever.use(a.scheme)
fever.need("rsvg-convert")
W, H = 2560, 1440

# The login box is 246.4 units high and centered. The greeter does not scale
# below 1, so on small monitors the box is bigger and the bunny moves up with it.
scale = max(1, 1.25 * a.height / H)
lift = 566 - (H / 2 - 246.4 / 2 * scale * H / a.height)

art = ""
for slot in ("stand", "rest"):
    ims, _, (x, y, w, h) = fever.figure(slot)
    if slot == "rest":
        y -= lift
    art += fever.embed(ims[0], x + w / 2, y + h / 2, h=h)
    if slot == "stand":
        shadow = (x + w / 2 - 10, y + h, 300)
        if fever.has(slot):
            p = fever.settings(slot, **fever.PLACES[slot]); shadow = (p["center"] - 10, p["baseline"], 300)

text = a.greeting.replace("&", "&amp;").replace("<", "&lt;")
body = (fever.scene(shadow)
        + "".join(fever.embed(fever.star(n), x, y, w=g, rotate=d) for n, x, y, g, d in fever.STAR_PLACES)
        + "".join(fever.sparkle(x, y, r, .9) for x, y, r in fever.SPARKLES) + art
        + f'<text x="{W / 2}" y="990" text-anchor="middle" font-family="Noto Sans CJK KR" font-weight="500" '
          f'font-size="30" letter-spacing="3" fill="#fff" opacity=".85">{text}</text>')
out = HERE / "build"
out.mkdir(exist_ok=True)
fever.flat(fever.svg(W, H, body), out / "bunnie-login.jpg")
conf = (HERE / "greeter.toml.in").read_text().replace("@SCALE@", f"{scale:.4g}")
for key in ("base", "box", "inner", "soft", "error", "dark", "deep", "secondary", "tertiary", "shade"):
    conf = conf.replace(f"@{key.upper()}@", c[key])
(out / "greeter.toml").write_text(conf)
print(f"Built login/build/ in {a.scheme}. Look at it with ./preview.sh, then run sudo ./install.sh")
