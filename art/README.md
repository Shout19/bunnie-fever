# Your own figures

Put your images into this folder, run the build scripts again, done. Git ignores everything in here except this guide, so your images stay on your computer.

Without any images you get the pixel bunny. You can also replace only some of the figures.

## Names

| Name | Where you see it | Notes |
| --- | --- | --- |
| `stand` | Login and lock screen, left | About 800 px high on a 1440p screen. Can be animated |
| `rest` | Login and lock screen, on the password panel | About 290 px high. Can be animated |
| `cast-1` to `cast-5` | Boot menu, around the heart | Top left, top right, middle, bottom left, bottom right |
| `mascot` | Boot menu, small figure in front and profile picture | |
| `mascot-head` | Boot menu, on the selected entry | Optional, otherwise the upper part of `mascot` |
| `logo` | Boot menu, above the window | Replaces the Y2K BUNNY lettering |
| `runner` | Boot menu, runs along the countdown | Drawn 63 px high |

Each of them is one file, for example `stand.svg`, `stand.png`, `stand.webp` or an animated `stand.gif`. The background has to be transparent.

For a longer animation, use a folder with numbered frames of the same size: `rest/0001.png`, `rest/0002.png` and so on. If both exist, the folder wins. The boot menu and the login screen cannot play animations, they show the first frame.

To move or resize something, copy `art.example.toml` to `art.toml` and change the numbers. Your images can also live somewhere else, the scripts look at the variable `Y2K_ART`:

```bash
export Y2K_ART=~/Pictures/y2k-art
```

## The look from the screenshots

I do not share the bunnies and characters from my screenshots, because they belong to NewJeans' label and Cartoon Network. What you find here is everything around them: positions, sizes, timing and the tools that turned the originals into these animations.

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

Please keep the results for yourself and do not upload them.
