#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["opencv-python-headless", "numpy", "scipy", "pillow"]
# ///
"""Cuts a drawn figure out of a short clip with a plain pink background and
repaints it in the colors of the theme.

    ./tools/cutout_clip.py clip.mp4 rest         writes art/rest/0001.png and so on

Meant for cartoons with black outlines on one even color. Repeated frames get
dropped. Needs ffmpeg.

    --crop X,Y,W,H   only this part of the video
    --letters X      small colored things left of X (in the crop) stay colored
    --from, --to     seconds
    --fps 12         speed on the lock screen
"""
import argparse, os, pathlib, shutil, subprocess, sys, tempfile
from multiprocessing import Pool
import cv2
import numpy as np
from scipy import ndimage as nd

F = 4                                                   # works at four times the size, then shrinks
WHITE = np.array([255, 255, 255.]); LINE = np.array([0x15, 0x31, 0xa6], float); ACCENT = np.array([0xa9, 0xc2, 0xff], float)


def largest(mask):
    lab, n = nd.label(mask)
    size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0
    return lab == size.argmax()


def cut(job):
    im, letters = job                                   # RGB
    h, w = im.shape[:2]
    a = cv2.GaussianBlur(cv2.resize(im.astype(np.float32), (w * F, h * F), interpolation=cv2.INTER_CUBIC), (0, 0), .5 * F)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    hi, lo = a.max(-1), a.min(-1)
    line = hi < 122
    pink = (r - g > 60) & (b - g > 25) & (r >= b - 5) & ~line
    # background: pink areas that touch the border, or bigger ones with the same color
    lab, n = nd.label(pink); size = np.bincount(lab.ravel(), minlength=n + 1)
    rim = np.zeros(n + 1, bool); rim[np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])] = True
    back = np.median(a[:40 * F:7, ::7].reshape(-1, 3), 0)
    off = np.bincount(lab.ravel(), np.abs(a - back).max(-1).ravel(), n + 1) / np.maximum(size, 1)
    ok = rim | ((size > 60 * F * F) & (off < 22)); ok[0] = False
    body = largest(nd.binary_opening(~ok[lab], iterations=2))
    hole, n = nd.label(~body); k = np.bincount(hole.ravel(), minlength=n + 1) < 12 * F * F; k[0] = False; body |= k[hole]
    body = largest(body & (~nd.binary_dilation(~body, iterations=round(1.4 * F)) | line))
    # colored things become the accent color
    col = nd.binary_opening((hi - lo > 55) & ~line & ~pink & body, iterations=F)
    lab, n = nd.label(col); k = np.bincount(lab.ravel(), minlength=n + 1) > 150 * F * F; k[0] = False
    col = nd.binary_dilation(k[lab], iterations=F) & body
    inner = nd.binary_erosion(col | (line & nd.binary_closing(col, iterations=3 * F)), iterations=2 * F)
    line = line | (inner & (hi < 172))
    c = np.where(col[..., None], ACCENT, WHITE); c = np.where((line & body)[..., None], LINE, c)
    A = body.astype(np.float32)
    P = cv2.resize((c * A[..., None]).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    A = cv2.resize(A, (w, h), interpolation=cv2.INTER_AREA)
    if letters:                                         # loose colored shapes, softly separated from the pink
        o = im.astype(np.float32); bg = np.median(o[:40].reshape(-1, 3), 0)
        d = np.abs(cv2.GaussianBlur(o, (0, 0), .7) - bg).max(-1)
        s = ((d - 14) / 34).clip(0, 1); s[cv2.dilate((A > .02).astype(np.uint8), np.ones((9, 9))) > 0] = 0; s[:, letters:] = 0
        lab, n = nd.label(s > 0); size = np.bincount(lab.ravel(), minlength=n + 1)
        k = (size > 14) & (np.array(nd.maximum(s, lab, range(n + 1))) > .6); k[0] = False; s = s * k[lab]
        q = (bg + (o - bg) / np.maximum(s, .25)[..., None]).clip(0, 255)
        dark = (q.max(-1) < 150) | ((q[..., 0] > q[..., 2] + 6) & (q[..., 0] > q[..., 1] + 45) & (q[..., 1] < 150))
        q = np.where(dark[..., None], LINE, q + (255 - q) * .28)
        P += q * s[..., None] * (1 - A)[..., None]; A = A + s * (1 - A)
    return np.dstack([P / np.maximum(A, 1e-4)[..., None], A * 255]).clip(0, 255).round().astype(np.uint8)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip"); ap.add_argument("slot"); ap.add_argument("--crop"); ap.add_argument("--letters", type=int, default=0)
    ap.add_argument("--from", dest="start", default="0"); ap.add_argument("--to", dest="end"); ap.add_argument("--fps", type=float, default=12)
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is missing")
    with tempfile.TemporaryDirectory() as tmp:
        crop = ["-vf", "crop={2}:{3}:{0}:{1}".format(*a.crop.split(","))] if a.crop else []
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", a.start, *(["-to", a.end] if a.end else []), "-i", a.clip, *crop, f"{tmp}/%05d.png"], check=True)
        ims = [cv2.imread(str(p))[..., ::-1] for p in sorted(pathlib.Path(tmp).glob("*.png"))]
    use = [ims[0]] + [b for x, b in zip(ims, ims[1:]) if np.abs(b.astype(np.float32) - x).mean() > .6]
    with Pool() as pool:
        res = pool.map(cut, [(i, a.letters) for i in use])
    alpha = np.max([r[..., 3] for r in res], 0); ys, xs = np.where(alpha > 6)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    out = pathlib.Path(os.environ.get("BUNNIE_ART", pathlib.Path(__file__).resolve().parent.parent / "art")) / a.slot
    shutil.rmtree(out, ignore_errors=True); out.mkdir()
    for i, r in enumerate(res):
        cv2.imwrite(str(out / f"{i + 1:04}.png"), cv2.cvtColor(r[y0:y1, x0:x1], cv2.COLOR_RGBA2BGRA))
    (out / "art.toml").write_text(f"fps = {a.fps:g}\n")
    print(f"art/{a.slot}/: {len(res)} frames of {len(ims)}, {x1 - x0}x{y1 - y0}")
