#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Builds the images of the lock screen into lock/build/. Changes nothing on your system."""
import pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import y2k
from PIL import Image

y2k.need("rsvg-convert")
out = HERE / "build"
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(HERE / "qml", out)
img = out / "images"
img.mkdir()


def sheet(slot):
    """One big image with all frames. QML shows one cell after the other."""
    ims, fps, (x, y, w, h) = y2k.figure(slot)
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
    print(f"  {slot}: {len(ims)} frames, {w}x{h}, {fps} fps" + ("" if y2k.has(slot) else "  (built-in pixel bunny)"))
    if slot == "cover":
        ax, ay, size, deg = y2k.album()
        return (f'    AlbumBunny {{ x: {x}; y: {y}; width: {w}; height: {h}; columns: {cols}; frames: {len(ims)}; fps: {fps}; '
                f'albumX: {ax - x}; albumY: {ay - y}; albumSize: {size}; albumTurn: {deg}; info: figures.info; visible: figures.showAlbum }}\n'), 0, 0
    return f'    Flipbook {{ x: {x}; y: {y}; width: {w}; height: {h}; name: "{slot}"; columns: {cols}; frames: {len(ims)}; fps: {fps} }}\n', x + w / 2, y + h


stand, cx, base = sheet("stand")
rest, _, _ = sheet("rest")
cover, _, _ = sheet("cover")
if y2k.has("stand"):
    p = y2k.settings("stand", **y2k.PLACES["stand"])
    cx, base = p["center"], p["baseline"]
(out / "Figures.qml").write_text("import QtQuick\n\n// Written by build.py\nItem {\n    id: figures\n    property QtObject info\n    property bool showAlbum: false\n" + stand + rest + cover + "}\n")
y2k.flat(y2k.svg(2560, 1440, y2k.blue_scene((cx - 10, base, 300))), img / "background.jpg")
for n in ("star2", "star3"):
    shutil.copy(y2k.STARS / f"{n}.png", img)
print("Built lock/build/. Look at it with ./preview.sh, then run ./install.sh")
