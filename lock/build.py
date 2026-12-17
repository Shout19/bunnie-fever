#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Builds the images of the lock screen into lock/build/. Changes nothing on your system.

    ./build.py [--scheme blue]      blue, red or black
"""
import argparse, json, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import fever
from PIL import Image

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("--scheme", default="blue", help="blue, red or black")
a = a.parse_args()
c = fever.use(a.scheme)
fever.need("rsvg-convert")
out = HERE / "build"
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(HERE / "qml", out)
img = out / "images"
img.mkdir()


def sheet(slot):
    """One big image with all frames. QML shows one cell after the other."""
    ims, fps, (x, y, w, h) = fever.figure(slot)
    boxes = [i.getbbox() for i in ims if i.getbbox()]           # cut off what is empty in every frame
    box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    box = (box[0] - 2, box[1] - 2, box[2] + 2, box[3] + 2)      # empty border, so that neighbors do not shine through
    ims = [i.crop(box) for i in ims]
    x, y, w, h = x + box[0], y + box[1], box[2] - box[0], box[3] - box[1]
    cols = min(len(ims), 8192 // w)                             # larger textures fail on some GPUs
    rows = -(-len(ims) // cols)
    if rows * h > 16384:
        sys.exit(f"{slot}: {len(ims)} frames are too many for one image, use fewer")
    s = Image.new("RGBA", (cols * w, rows * h))
    for i, im in enumerate(ims):
        s.paste(im, (i % cols * w, i // cols * h))
    s.save(img / f"{slot}.png", compress_level=6)
    ims[0].save(img / f"{slot}-first.png")
    print(f"  {slot}: {len(ims)} frames, {w}x{h}, {fps} fps" + ("" if fever.has(slot) else "  (built-in pixel bunny)"))
    sheets[slot] = dict(x=x, y=y, width=w, height=h, columns=cols, rows=rows, frames=len(ims), fps=fps, pixel=not fever.has(slot))
    if slot == "cover":
        ax, ay, size, deg = fever.album()
        return (f'    AlbumBunny {{ x: {x}; y: {y}; width: {w}; height: {h}; columns: {cols}; frames: {len(ims)}; fps: {fps}; '
                f'albumX: {ax - x}; albumY: {ay - y}; albumSize: {size}; albumTurn: {deg}; info: figures.info; visible: figures.showAlbum }}\n'), 0, 0
    return f'    Flipbook {{ x: {x}; y: {y}; width: {w}; height: {h}; name: "{slot}"; columns: {cols}; frames: {len(ims)}; fps: {fps} }}\n', x + w / 2, y + h


sheets = {}
stand, cx, base = sheet("stand")
rest, _, _ = sheet("rest")
cover, _, _ = sheet("cover")
if fever.has("stand"):
    p = fever.settings("stand", **fever.PLACES["stand"])
    cx, base = p["center"], p["baseline"]
(out / "Figures.qml").write_text("import QtQuick\n\n// Written by build.py\nItem {\n    id: figures\n    property QtObject info\n    property bool showAlbum: false\n" + stand + rest + cover + "}\n")
fever.flat(fever.svg(2560, 1440, fever.scene((cx - 10, base, 300))), img / "background.jpg")
for n in ("star2", "star3"):
    shutil.copy(fever.star(n), img / f"{n}.png")
(out / "Scheme.qml").write_text("import QtQuick\n\n// Written by build.py for --scheme " + a.scheme + ", colors from SCHEMES in common/fever.py\nQtObject {\n"
    + "".join(f'    readonly property color {k}: "{v}"\n' for k, v in dict(base=c["base"], box=c["box"], inner=c["inner"], soft=c["soft"],
              error=c["error"], dark=c["dark"], figureLine=c["figure"][2]).items()) + "}\n")
(out / "sheets.json").write_text(json.dumps(dict(scheme=a.scheme, **sheets), indent=1))     # for spotify/build.py
print(f"Built lock/build/ in {a.scheme}. Look at it with ./preview.sh, then run ./install.sh")
