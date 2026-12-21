# Your own figures

Put your images into this folder, run the build scripts again, done. Git ignores everything in here except this guide, so your images stay on your computer.

Without any images you get the pixel bunny. You can also replace only some of the figures.

## Names

| Name | Where you see it | Notes |
| --- | --- | --- |
| `stand` | All screens, left | About 800 px high on a 1440p screen. Can be animated |
| `rest` | All screens, on the password panel or the menu | About 290 px high. Can be animated |
| `cover` | Lock screen with `bunnie-lock album` and boot menu with `--album`, on the right | About 630 px high, holds the album cover. Can be animated |
| `getup` | Blue boot menu, title | Only the shape counts, the script paints it |
| `girl-blue`, `girl-orange`, `girl-purple`, `girl-pink`, `girl-green` | Blue boot menu, beside the title | Pixel art, one image pixel per pixel. Drawn three times as big |
| `supernatural` | Black boot menu, title | The SVG from Wikimedia Commons gets black letters, a PNG is used as it is |
| `album` | Boot menu with `--album` | Square album cover |
| `cast-1` to `cast-5` | Second boot menu, around the heart | Top left, top right, middle, bottom left, bottom right |
| `mascot` | Second boot menu, small figure in front and profile picture | |
| `mascot-head` | Second boot menu, on the selected entry | Optional, otherwise the upper part of `mascot` |
| `logo` | Second boot menu, above the window | Replaces the BUNNIE FEVER lettering |
| `runner` | Second boot menu, runs along the countdown | Drawn 63 px high |

Each of them is one file, for example `stand.svg`, `stand.png`, `stand.webp` or an animated `stand.gif`. The background has to be transparent.

For a longer animation, use a folder with numbered frames of the same size: `rest/0001.png`, `rest/0002.png` and so on. If both exist, the folder wins. The boot menu and the login screen cannot play animations, they show the first frame. For `rest`, the boot menu takes the frame in the middle, pick another one with `still = 40` under `[rest]` in `art.toml`.

To move or resize something, copy `art.example.toml` to `art.toml` and change the numbers. Your images can also live somewhere else, the scripts look at the variable `BUNNIE_ART`:

```bash
export BUNNIE_ART=~/Pictures/bunnie-art
```

## The tools in detail

Where to find the characters from my screenshots and how to name them is in the main guide under [Get the real bunnies](../README.md#get-the-real-bunnies). This part explains the tools, so that you can use them for other figures too.

### Standing bunny

You need a drawing of it with clear outlines on a white background.

```bash
./tools/cutout.py drawing.jpg stand
./tools/puppet.py stand --joints art/joints.example.toml
```

The first command turns the drawing into a clean vector figure in the colors of the theme. The second one makes it breathe, sway and shake its arms. It takes about two minutes.

The joints in `joints.example.toml` fit the pose from my screenshots. For another drawing, leave out `--joints` (it still breathes and sways) or find your own:

```bash
./tools/puppet.py stand --show
```

This saves `joints.png`, your figure with a grid. Read the coordinates from it. Each `[[part]]` has an `area`, the outline of the part that moves, and one or more joints:

| Setting | Meaning |
| --- | --- |
| `pivot` | The point it turns around, like the shoulder |
| `angle` | How far it turns, in degrees |
| `toward` | Optional. Only the side that points to this spot turns |
| `soft` | How gently the movement starts around the pivot, in pixels |
| `speed` | Swings per loop, default 3. Whole numbers only |
| `phase` | Shifts the movement, so that both arms are not in sync |

### Lying bunny with the phone

It comes from [this video on the official NewJeans account](https://www.tiktok.com/@newjeans_official/video/7701733882646875398). With a 720x900 clip of it:

```bash
./tools/cutout_clip.py clip.mp4 rest --crop 0,200,720,480 --letters 330
```

The tool removes the pink background, drops repeated frames and repaints everything in blue. Other cartoon clips work too, as long as they have dark outlines and an even pink background.

### Pixel girls

They are on the album cover of "Get Up", get the version with 1400x1400 pixels. [Get the real bunnies](../README.md#get-the-real-bunnies) has the link.

```bash
./tools/pixel_girls.py cover.jpg
```

The cover is pixel art that was enlarged and saved as JPEG. The tool measures the pixel grid, takes one clean color per pixel and cuts out all five. It only fits this one cover.

### Bunny with the album cover

This one is fan art by starrydynasty on DeviantArt. I know it from [this Steam wallpaper](https://steamcommunity.com/sharedfiles/filedetails/?id=2990598821) by loonatic. I redrew it by hand from the small preview image there, so there is no script for it. I found no permission to pass it on, so please ask the artist if you want to use it.

With a drawing of your own, save it as `cover.png` or use `cutout.py` and `puppet.py` like above. Then tell the lock screen where the album goes, in `art.toml`:

```toml
[cover]
album = [1816, 1133, 196, -17]      # center x, center y, size, degrees
```

## Other colors

All screens and Spotify can be red or black too, see [Colors](../README.md#colors). Your figures do not change with them. To paint them in the new color:

```bash
./tools/recolor.py red                 # all figures
./tools/recolor.py black stand rest    # only these
```

The tool writes copies to `art/red/` or `art/black/`, your originals stay as they are. When you build with `--scheme red`, every figure in `art/red/` wins over the one in `art/`. Figures that are only in `art/` are used as they are.

| Scheme | Fill | Accent | Lines | Like the bunny of |
| --- | --- | --- | --- | --- |
| `blue` | `#ffffff` | `#a9c2ff` | `#1531a6` | "New Jeans" |
| `red` | `#ffffff` | `#ffa9b6` | `#9c1428` | "Ditto", white with red lines |
| `black` | `#29292d` | `#8d8d94` | `#f2f2f4` | "OMG", dark with white lines |

How it works: the figures from `cutout.py` and `cutout_clip.py` have three colors, fill, accent (like the phone) and lines. Every pixel is a mix of them, also at the soft edges. The tool finds that mix for each pixel and mixes the same amounts from the new colors, so the edges stay smooth. Pixels that are no such mix, like the colorful letters next to the lying bunny, keep their brightness and get a new hue: warm pinks for red, grays for black.

Your figures are in other colors than the blue of this repository? Tell the tool which ones:

```bash
./tools/recolor.py red --from "#ffffff,#a9c2ff,#1531a6"     # fill, accent, lines
```

In an SVG like `stand.svg` the tool only swaps the three colors. It does both, the SVG and the animated frames in `stand/`.

Please keep the results for yourself and do not upload them.
