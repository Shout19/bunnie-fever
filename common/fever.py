"""Shared helpers: drawing with SVG, finding your own images in art/."""
import base64, io, os, pathlib, subprocess, sys, tomllib
from PIL import Image, ImageSequence
import bunny

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = pathlib.Path(os.environ.get("BUNNIE_ART", ROOT / "art"))
STARS = ROOT / "common/stars"

# The bundled fonts work without installing them
_conf = ROOT / "common/fonts/.fonts.conf"
_conf.write_text(f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                 f'<include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>{_conf.parent}</dir></fontconfig>')
os.environ["FONTCONFIG_FILE"] = str(_conf)


def need(*programs):
    from shutil import which
    missing = [p for p in programs if not which(p)]
    if missing:
        sys.exit("Please install first: " + ", ".join(missing))


# ── SVG ──────────────────────────────────────────────────────────────────────
def svg(width, height, body, viewbox=None):
    """Renders an SVG body to an RGBA image."""
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
         f'width="{width}" height="{height}" viewBox="{viewbox or f"0 0 {width} {height}"}">{body}</svg>')
    out = subprocess.run(["rsvg-convert", "--unlimited"], input=s.encode(), capture_output=True)
    if out.returncode:
        sys.exit("rsvg-convert failed: " + out.stderr.decode()[-400:])
    return Image.open(io.BytesIO(out.stdout)).convert("RGBA")


_cache = {}


def embed(im, cx, cy, h=None, w=None, rotate=0, extra=""):
    """An image as SVG element, centered on cx, cy, with height h or width w."""
    if not isinstance(im, Image.Image):
        im = Image.open(im).convert("RGBA")
    f = h / im.height if h else w / im.width
    tw, th = im.width * f, im.height * f
    key = (im.tobytes(), im.size)
    if key not in _cache:
        b = io.BytesIO()
        im.save(b, "PNG")
        _cache[key] = base64.b64encode(b.getvalue()).decode()
    return (f'<image xlink:href="data:image/png;base64,{_cache[key]}" x="{cx - tw / 2:.2f}" y="{cy - th / 2:.2f}" '
            f'width="{tw:.2f}" height="{th:.2f}" transform="rotate({rotate} {cx} {cy})" {extra}/>')


def pixels(im, scale):
    """Enlarges pixel art without blurring it."""
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def gradient(id, *stops, x2=0, y2=1):
    return (f'<linearGradient id="{id}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>")


def sparkle(x, y, r, o=1, glow=""):
    k = r * .09
    s = (f'<path opacity="{o}" fill="#fff" d="M{x},{y - r} Q{x + k},{y - k} {x + r},{y} Q{x + k},{y + k} {x},{y + r} '
         f'Q{x - k},{y + k} {x - r},{y} Q{x - k},{y - k} {x},{y - r} Z"/>')
    return s + (f'<circle cx="{x}" cy="{y}" r="{r * .42}" fill="url(#{glow})" opacity="{o}"/>' if glow else "")


# ── Your own images ──────────────────────────────────────────────────────────
def _files(slot):
    for base in ([ART / SCHEME] if SCHEME != "blue" else []) + [ART]:
        found = _files_in(base, slot)
        if found:
            return found
    return []


def _files_in(base, slot):
    folder = base / slot
    if folder.is_dir():
        return sorted(p for p in folder.iterdir() if p.suffix.lower() in (".png", ".webp"))
    for ext in (".svg", ".png", ".webp", ".gif"):
        if (base / (slot + ext)).exists():
            return [base / (slot + ext)]
    return []


def has(slot):
    return bool(_files(slot))


def _open(p):
    if p.suffix == ".svg":
        out = subprocess.run(["rsvg-convert", "--unlimited", "-h", "1600", str(p)], capture_output=True, check=True).stdout
        return [Image.open(io.BytesIO(out)).convert("RGBA")]
    return [f.convert("RGBA") for f in ImageSequence.Iterator(Image.open(p))]


def still(slot):
    """First frame of art/<slot>, without empty borders. None if there is no such image."""
    if not has(slot):
        return None
    im = _open(_files(slot)[0])[0]
    return im.crop(im.getbbox())


def frames(slot):
    """All frames of art/<slot>, uncropped: one file (also animated) or a folder of images."""
    return [f for p in _files(slot) for f in _open(p)]


def settings(slot, **defaults):
    """Position and speed. Order: defaults, art.toml next to the frames, art/art.toml."""
    found = _files(slot)
    folder = found[0].parent if found and found[0].parent.name == slot else ART / slot
    for f, pick in ((folder / "art.toml", lambda d: d), (ART / "art.toml", lambda d: d.get(slot, {}))):
        if f.exists():
            defaults.update(pick(tomllib.loads(f.read_text())))
    return defaults


# ── Bunnies of the login and lock screen, coordinates for 2560x1440 ──────────
# center and baseline: where the feet are. height: of the visible figure.
PLACES = {
    "stand": dict(center=520, baseline=1262, height=800, fps=20),
    "rest": dict(center=1330, baseline=573, height=286, fps=12),
    "cover": dict(center=2006, baseline=1371, height=626, fps=18, album=[1816, 1133, 196, -17]),
}
BUILTIN = {                       # pixel bunny: whole pixel sizes keep it sharp
    "stand": (bunny.stand, dict(center=500, baseline=1262, scale=10), 40),
    "rest": (bunny.rest, dict(center=1300, baseline=568, scale=6), 40),
    "cover": (bunny.listen, dict(center=2060, baseline=1300, scale=8), 40),
}


def figure(slot):
    """Returns (frames, fps, (x, y, width, height)) of the canvas on the 2560x1440 stage."""
    if has(slot):
        ims, p = frames(slot), settings(slot, **PLACES[slot])
        box = p.get("ref") or ims[0].getbbox()         # the figure inside the canvas
        f = p["height"] / (box[3] - box[1])
        x, y = p["center"] - (box[0] + box[2]) / 2 * f, p["baseline"] - box[3] * f
    else:
        draw, p, n = BUILTIN[slot]
        ims, f, p = [draw(i / n) for i in range(n)], p["scale"], dict(p, fps=12)
        box = ims[0].getbbox()
        x, y = p["center"] - ims[0].width / 2 * f, p["baseline"] - box[3] * f
    w, h = round(ims[0].width * f), round(ims[0].height * f)
    how = Image.LANCZOS if has(slot) else Image.NEAREST
    return [i if i.size == (w, h) else _resize(i, (w, h), how) for i in ims], p["fps"], (round(x), round(y), w, h)


def album():
    """Where the album cover goes: center x, center y, size, degrees on the stage."""
    if has("cover"):
        return settings("cover", **PLACES["cover"])["album"]
    _, _, (x, y, _, _) = figure("cover")
    s, (ax, ay, size, deg) = BUILTIN["cover"][1]["scale"], bunny.ALBUM
    return [round(x + ax * s), round(y + ay * s), size * s, deg]


def _resize(im, size, how):
    """Scales with premultiplied alpha, otherwise bright figures get dark edges."""
    return im.convert("RGBa").resize(size, how).convert("RGBA") if how != Image.NEAREST else im.resize(size, how)


# ── Color schemes ────────────────────────────────────────────────────────────
# blue like the bunny of "New Jeans", red like the one of "Ditto" (white with red
# lines), black like the one of "OMG" (dark with white lines). Red is the blue
# palette turned to the hue of Ditto, with the same steps.
SCHEMES = {
    "blue": dict(
        gradient=("#3a63ea", "#2448cf", "#1a37b4"), shade="#0b1c70", shade_opacity=".5",
        base="#2448cf", box="#1f3fc4", inner="#1c39b5", soft="#d5e0ff", error="#ffb3cf",
        dark="#1d3cbd", deep="#14298a", secondary="#bcd0ff", tertiary="#ffc4e1",
        # colors of the figures: fill, accent (like the phone), lines
        figure=("#ffffff", "#a9c2ff", "#1531a6"), stars=""),
    "red": dict(
        gradient=("#dc374f", "#c3223a", "#a9182e"), shade="#690a19", shade_opacity=".5",
        base="#c3223a", box="#b81d34", inner="#aa1a30", soft="#ffd5dc", error="#ffe3a3",
        dark="#b21b32", deep="#821323", secondary="#ffbcc7", tertiary="#ffd9a8",
        figure=("#ffffff", "#ffa9b6", "#9c1428"), stars="red-"),
    "black": dict(
        gradient=("#2b2b2f", "#161618", "#0b0b0c"), shade="#000000", shade_opacity=".6",
        base="#161618", box="#1d1d20", inner="#18181a", soft="#d4d4da", error="#ffb3b3",
        dark="#161618", deep="#161618", secondary="#cfcfd6", tertiary="#e6e6ea",
        figure=("#29292d", "#8d8d94", "#f2f2f4"), stars="black-"),
}
SCHEME = "blue"


def use(scheme):
    """Picks the color scheme for everything that follows. Images in art/<scheme>/ win over art/."""
    global SCHEME
    if scheme not in SCHEMES:
        sys.exit(f"Unknown color scheme {scheme!r}, use one of: " + ", ".join(SCHEMES))
    SCHEME = scheme
    return SCHEMES[scheme]


def colors():
    return SCHEMES[SCHEME]


def star(name):
    """Chrome star in the colors of the scheme, name is star2 or star3."""
    return STARS / f"{colors()['stars']}{name}.png"


# ── Scene behind login and lock screen ───────────────────────────────────────
STAR_PLACES = [("star3", 2270, 300, 600, 10), ("star2", 1990, 1110, 320, -20), ("star2", 200, 250, 230, 14), ("star3", 1850, 660, 110, -30)]
SPARKLES = [(930, 330, 26), (2400, 830, 34), (1130, 1230, 20), (300, 560, 18)]


def scene(shadow):
    """Gradient, dot pattern and the shadow under the standing figure."""
    cx, cy, r = shadow
    c = colors()
    top, middle, bottom = c["gradient"]
    return f'''<defs>
<linearGradient id="g" x1="0" y1="0" x2=".25" y2="1"><stop offset="0" stop-color="{top}"/><stop offset=".55" stop-color="{middle}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
<pattern id="p" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="6" cy="6" r="2.5" fill="#fff"/></pattern>
<radialGradient id="m1" gradientUnits="userSpaceOnUse" cx="430" cy="1180" r="1150"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<radialGradient id="m2" gradientUnits="userSpaceOnUse" cx="2330" cy="240" r="950"><stop offset="0" stop-color="#fff" stop-opacity=".26"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="m"><rect width="2560" height="1440" fill="url(#m1)"/><rect width="2560" height="1440" fill="url(#m2)"/></mask>
<radialGradient id="s"><stop offset="0" stop-color="{c["shade"]}" stop-opacity="{c["shade_opacity"]}"/><stop offset="1" stop-color="{c["shade"]}" stop-opacity="0"/></radialGradient>
</defs>
<rect width="2560" height="1440" fill="url(#g)"/><rect width="2560" height="1440" fill="url(#p)" mask="url(#m)"/>
<ellipse cx="{cx}" cy="{cy - 6}" rx="{r}" ry="34" fill="url(#s)"/>'''


def flat(im, path, background=None):
    """Saves a JPEG without alpha channel."""
    out = Image.new("RGB", im.size, background or colors()["base"])
    out.paste(im, (0, 0), im)
    out.save(path, quality=94, subsampling=0)
