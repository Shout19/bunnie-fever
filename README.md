# bunnie-fever

Boot menu, login screen, lock screen and a Spotify theme for Linux in one Y2K look: chrome stars, glossy hearts, pixel fonts and a bunny that waits for you on every screen. In blue, red or black. Inspired by NewJeans and Korean homepages from the 2000s.

[![The desktop fades into a blue lock screen with two animated bunnies, floating chrome stars and the current song](assets/lock.webp)](assets/lock.mp4)

That is the lock screen on my desktop. Click it for the [full video](assets/lock.mp4) in 1080p.

There is a second version with a third bunny that dances to your music and holds the cover of the current song:

![Lock screen with a third bunny on the right that lies on its back and holds an album cover](assets/lock-album.jpg)

<sub>Third bunny: fan art by **starrydynasty** on DeviantArt, found through [this Wallpaper Engine wallpaper](https://steamcommunity.com/sharedfiles/filedetails/?id=2990598821) by loonatic on Steam. Redrawn and animated for my own desktop.</sub>

![Login screen in the same blue with both bunnies and the password box in the middle](assets/login.jpg)

![Boot menu in blue with the Get Up lettering, five pixel girls with colorful trails, both bunnies and a music player as countdown](assets/grub.jpg)

The boot menu starts your default entry when the bunny head reaches the end of the music player. There is also a [second design](#second-design) that looks like an old Korean homepage.

The rest of my desktop is in [chromakaze](https://github.com/Shout19/chromakaze).

### Three colors

Blue like the bunny of "New Jeans", red like the one of "Ditto" (white with red lines) and black like the one of "OMG" (dark with white lines). Every part comes in all three. The boot menu also changes its title: "Get Up" in blue, "Ditto" in the viewfinder of a camcorder in red and "Supernatural" in black.

| | Blue | Red | Black |
| --- | --- | --- | --- |
| Boot menu | ![Blue boot menu with the Get Up lettering](assets/grub.jpg) | ![Red boot menu with Ditto in halftone dots, a REC sign and light snow](assets/grub-red.jpg) | ![Black boot menu with the NewJeans logo of Supernatural in black](assets/grub-black.jpg) |
| Lock screen | ![Blue lock screen](assets/lock-blue.jpg) | ![Red lock screen with white bunnies with red lines and pink chrome stars](assets/lock-red.jpg) | ![Black lock screen with dark bunnies with white lines and silver chrome stars](assets/lock-black.jpg) |
| Login screen | ![Blue login screen](assets/login.jpg) | ![Red login screen](assets/login-red.jpg) | ![Black login screen](assets/login-black.jpg) |
| Spotify, full screen | ![Spotify in blue with the bunnies on the stage of the lock screen](assets/spotify-blue.jpg) | ![Spotify in red](assets/spotify-red.jpg) | ![Spotify in black](assets/spotify-black.jpg) |

How to pick a color: [Colors](#colors). The Spotify theme is under [Spotify](#spotify).

> **Fan project.** Not affiliated with or endorsed by ADOR, HYBE or Cartoon Network. The characters, logos and covers in these screenshots belong to their respective owners and artists and are not included in this repository. You get them yourself, [Get the real bunnies](#get-the-real-bunnies) says where each one comes from.

## What you get

Out of the box, a pixel bunny made for this repository takes their place. It breathes, blinks and waves a star wand:

| Boot menu | Login screen | Lock screen |
| --- | --- | --- |
| ![Boot menu with a standing and a lying pixel bunny and Get Up in plain lettering](assets/default-grub.jpg) | ![Login screen with a standing and a lying pixel bunny](assets/default-login.jpg) | ![Lock screen with the same pixel bunnies and a music panel](assets/default-lock.jpg) |

The version with the album cover comes with its own bunny too:

![Lock screen with three pixel bunnies, the right one wears yellow headphones and holds the album cover](assets/default-lock-album.jpg)

Want the bunnies from my screenshots instead? See [Get the real bunnies](#get-the-real-bunnies). Or let [your AI agent](#let-your-ai-agent-do-it) install everything and find them for you.

| Part | Runs on | What it does |
| --- | --- | --- |
| [`grub/`](grub) | GRUB | Boot menu with a music player as countdown, built for your resolution |
| [`login/`](login) | [greetd](https://sr.ht/~kennylevinsen/greetd/) with [noctalia-greeter](https://github.com/noctalia-dev/noctalia-greeter) | Same scene as the lock screen, as a still image |
| [`lock/`](lock) | [Hyprland](https://hypr.land) with [Quickshell](https://quickshell.org) | Animated bunnies, music controls, smooth fade in and out |
| [`spotify/`](spotify) | Spotify with [Spicetify](https://spicetify.app) | The lock screen look in Spotify, the bunnies dance while music plays |

The parts do not need each other. Take what you like. Only Spotify takes its images from the lock screen, so you build that one first, but you do not have to install it.

## Let your AI agent do it

Do you use a coding agent like Claude Code, Codex or Gemini CLI? Paste this prompt. It installs everything and gets the real assets for you:

```text
Install https://github.com/Shout19/bunnie-fever on this computer for me, with the
real bunnies instead of the pixel bunny.

1. Clone the repository and read README.md, art/README.md and lock/README.md
   completely before you change anything.
2. Check my system: distro, boot loader, monitor resolution, keyboard layout,
   Hyprland version, whether greetd with noctalia-greeter already works and whether
   Spicetify is set up. Tell me which parts (boot menu, login screen, lock screen,
   Spotify) fit. Skip the others, do not replace my boot loader or my login manager.
   Ask me which color I want: blue, red or black.
3. Get the original figures as described under "Get the real bunnies". Use the links
   there first. If something is missing, search the web for it and prefer official
   NewJeans sources. Show me what you found and where it is from before you use it.
   Leave out the bunny with the album cover, unless I tell you that the artist agreed.
4. Save the files in art/ with exactly the names from the table. Cut out backgrounds
   if needed. If my clip is not 720x900, adjust --crop and --letters. If my drawing
   has another pose, find new joints with ./tools/puppet.py stand --show.
   For the blue boot menu, cut the pixel girls out with ./tools/pixel_girls.py.
   For red or black, run ./tools/recolor.py with that color afterwards.
5. Run the build scripts with my resolution and color and the preview scripts, look at the
   screenshots yourself and fix what looks wrong. Then show them to me.
6. Wait for my OK before you install. Back up every config file before you edit it.
   For everything with sudo, give me the commands so that I can run them myself,
   and start the boot menu with sudo ./install.sh --check.
7. Add the lines for the lock screen to my Hyprland config. Do not lock my screen to
   test it and never try passwords. Explain "If you get stuck" from lock/README.md
   to me first, then I test it myself.
8. At the end, tell me what you changed and how I undo it.

The figures are only for my own computer. Do not upload or commit them anywhere.
```

The prompt tells the agent to ask before it installs something. Still, read the commands before you run them, especially the ones with `sudo`.

## Requirements

Tested on Arch Linux with GRUB 2.16, noctalia-greeter 1.7.2, Hyprland 0.57.2 (Lua config) and Quickshell 0.3.2. The GRUB part also looks for the file names Fedora and openSUSE use, but I have not tested it there.

The build scripts are written in Python. [uv](https://docs.astral.sh/uv/) runs them and downloads the Python packages they need, nothing gets installed into your system Python.

```bash
sudo pacman -S --needed git uv librsvg noto-fonts-cjk
yay -S --needed ttf-lexend-fonts-git
```

| For | Also needed |
| --- | --- |
| Boot menu preview | `qemu-desktop` `edk2-ovmf` `imagemagick`, for screenshots `socat` |
| Login screen | `greetd` `noctalia-greeter`, already set up and working |
| Lock screen | `quickshell` `grim` `jq` |
| Your own figures | `potrace` `ffmpeg` |
| Spotify | [Spicetify](https://spicetify.app), already set up and working |

```bash
git clone https://github.com/Shout19/bunnie-fever.git
cd bunnie-fever
```

Every part works the same way: `build.py` creates the images, `preview.sh` shows the result without changing anything, `install.sh` installs it and `uninstall.sh` brings back what you had before.

## Boot menu

```bash
cd grub
./build.py --size 2560x1440     # the resolution of your monitor, add --scheme red or black
./preview.sh                    # opens the real GRUB in a virtual machine
sudo ./install.sh --check       # tests everything, changes nothing
sudo ./install.sh
```

A broken boot menu is no fun, so the installer is careful. It writes the new `grub.cfg` next to the old one and only swaps them if the syntax is valid and the boot commands are exactly the same as before. Otherwise it stops and your menu stays as it was. Your old files are kept as `grub.cfg.before-bunnie-fever` and `/etc/default/grub.before-bunnie-fever`.

If the boot commands differ, for example because you installed another kernel, the installer shows both versions. Add `--allow-changes` if the new one looks right.

It also shortens the names in the menu, like `Arch Linux (advanced)` instead of `Advanced options for Arch Linux`. Use `--keep-names` to keep the original ones. If you run `grub-mkconfig` yourself later, the long names come back. `sudo ./install.sh` fixes that.

The Korean line under the menu means "Get up, bunny". Change it with `./build.py --greeting "Hello"`. With `--album` a third bunny joins and holds an album cover, best with `--scheme black`.

To change the color later, build again with another `--scheme` and run `sudo ./install.sh`.

Back to your old menu: `sudo ./uninstall.sh`

### Second design

![Boot menu that looks like an old Korean homepage, with five cartoon characters around a big heart](assets/grub-homepage.jpg)

This was the first boot menu of this repository, a Korean homepage from the 2000s. It only comes in these colors. Build it with `./homepage.py --size 2560x1440` instead of `./build.py`, everything else stays the same. `preview.sh` and `install.sh` always take the one you built last.

## Login screen

This part is a configuration for noctalia-greeter, it does not set up greetd for you. Your greeter should already work before you start.

```bash
cd login
./build.py --height 1440        # the height of your monitor
./preview.sh                    # saves a screenshot as build/preview.png
sudo ./install.sh
```

The installer keeps your keyboard layout and prints it at the end. Check it, a wrong layout means that you cannot type your password. If it is wrong, set it with `sudo BUNNIE_LAYOUT=de ./install.sh`.

The greeting is Korean for "Welcome, bunny". Change it with `./build.py --greeting "Hello"`.

Back to your old login screen: `sudo ./uninstall.sh`

## Lock screen

```bash
cd lock
./build.py
./preview.sh                    # opens it in a window, without locking
./install.sh                    # without sudo
```

Then add this to your `~/.config/hypr/hyprland.lua`:

```lua
hl.config({ misc = { allow_session_lock_restore = true } })
hl.layer_rule({ name = "bunnie-lock-fade", match = { namespace = "bunnie-lock-fade" }, no_anim = true })
hl.bind("SUPER + L", hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/bunnie-lock"))
```

For the version with the album cover, use `bunnie-lock album` instead of `bunnie-lock`, or put it on a second key. `./preview.sh album` shows it.

Please read [If you get stuck](lock/README.md#if-you-get-stuck) before you lock for the first time. It takes one minute and explains how to get back in if something goes wrong. The same page covers the settings and how the password is handled.

To lock automatically, use `bunnie-lock` as the lock command of your idle daemon, for example `lock_cmd` in hypridle.

Remove it: `./uninstall.sh`, then delete the lines from your Hyprland config.

## Spotify

The Spotify theme uses the images of the lock screen: background, stars and both bunnies. So build the lock screen first, in the color you want. You do not have to install it.

```bash
./lock/build.py --scheme blue   # or red, black
cd spotify
./build.py
./install.sh                    # Spotify restarts once
```

> **The bunnies are not included.** Out of the box you get the pixel bunny in Spotify too. The bunnies in my screenshots come from [Get the real bunnies](#get-the-real-bunnies), you have to get them yourself.

The colors of Spotify itself are in [`spotify/color.ini`](spotify/color.ini), one section per color scheme. `install.sh` picks the one you built with:

```ini
[Blue]
text               = ffffff
subtext            = d5e0ff
main               = 2448cf
sidebar            = 1f3fc4
player             = 1c39b5
button             = ffffff
notification-error = ffb3cf

[Red]
text               = ffffff
subtext            = ffd5dc
main               = c3223a
sidebar            = b81d34
player             = aa1a30
button             = ffffff
notification-error = ffe3a3

[Black]
text               = ffffff
subtext            = d4d4da
main               = 161618
sidebar            = 1d1d20
player             = 18181a
button             = ffffff
notification-error = ffb3b3
```

This is a short version, the file has all fields. Afterwards your Spicetify config has these lines:

```ini
current_theme          = bunnie-fever
color_scheme           = Red
inject_css             = 1
inject_theme_js        = 1
replace_colors         = 1
```

With the [Full App Display](https://spicetify.app/docs/customization/extensions#full-app-display) extension of Spicetify, the full screen view becomes the stage of the lock screen with both bunnies and the song in the middle. Turn it on with `spicetify config extensions fullAppDisplay.js`, then `spicetify apply`.

To change the color, build the lock screen again with another `--scheme`, then `./build.py` and `./install.sh` here.

Back to your old theme: `./uninstall.sh`. It writes back the five lines from above as they were before the first install.

## Colors

Boot menu, login screen, lock screen and Spotify come in `blue`, `red` and `black`. Build them with `--scheme`:

```bash
./grub/build.py --size 2560x1440 --scheme red
./login/build.py --height 1440 --scheme red
./lock/build.py --scheme red
./spotify/build.py              # takes the color of the lock screen
```

Then install them as described above. Each part can have its own color. The pixel bunny keeps its colors in every scheme.

Your own figures from `art/` stay as they are. To paint them in the new color, run this once:

```bash
./tools/recolor.py red          # or black
```

It writes copies to `art/red/` (or `art/black/`), the build scripts take them before the ones in `art/`. So you can switch between the colors at any time. More on it in the [guide in `art/`](art/README.md#other-colors).

All colors are in `SCHEMES` in `common/fever.py`. A new scheme there works in every part. For Spotify, it also needs a section with its name in `spotify/color.ini`.

## Get the real bunnies

The original characters, logos and covers are not part of this repository, so you get them from the source and save them in the `art/` folder. Use exactly these file names, the build scripts look for them.

**Bunnies**, for all parts:

| Figure | Where it comes from | Save it as |
| --- | --- | --- |
| Lying bunny with the phone | [Video on the official NewJeans TikTok](https://www.tiktok.com/@newjeans_official/video/7701733882646875398) | `clip.mp4` in the main folder, step 1 turns it into `art/rest/` |
| Standing bunny with two rattles | I only know it from a GIF that fans share and could not find the official post. You need a drawing with clear lines on white | `drawing.jpg` in the main folder, step 2 turns it into `art/stand/` |
| Bunny with the album cover | Fan art by starrydynasty on DeviantArt, seen in [this Steam wallpaper](https://steamcommunity.com/sharedfiles/filedetails/?id=2990598821). Please ask the artist first | `art/cover.png` |

**Boot menu**, `build.py`:

| Image | Where it comes from | Save it as |
| --- | --- | --- |
| "Get Up" lettering (blue) | Logo of the EP by ADOR, [PNG in the NewJeans Wiki](https://newjeans.fandom.com/wiki/File:Get_Up_Logo.png) | `art/getup.png` |
| Five pixel girls (blue) | Cut out of the album cover of "Get Up" by ADOR, a collaboration with The Powerpuff Girls. [Cover with 1400x1400 pixels in the NewJeans Wiki](https://newjeans.fandom.com/wiki/File:Get_Up_Cover.jpg), also on [Apple Music](https://music.apple.com/us/album/newjeans-2nd-ep-get-up/1695951888) | `cover.jpg` in the main folder, step 3 turns it into `art/girl-….png` |
| "Ditto" title (red) | Nothing to get. The script writes it in Lexend, with halftone dots like on the [cover of the single](https://music.apple.com/us/album/ditto-single/1657231957) | |
| NewJeans logo of "Supernatural" (black) | Logo by NewJeans and ADOR, [SVG on Wikimedia Commons](https://commons.wikimedia.org/wiki/File:NewJeans_logo_-_Supernatural.svg), originally from [newjeans.jp](https://www.newjeans.jp/). The script paints it black | `art/supernatural.svg` |
| Album cover for `--album` | Any square cover. Mine is ["Supernatural" on Apple Music](https://music.apple.com/us/album/supernatural-single/1750576829) | `art/album.png` |

Stars, sparkles, icons and the bunny head on the countdown are made for this repository, you already have them.

**Second design of the boot menu**, `homepage.py`:

| Image | Where it comes from | Save it as |
| --- | --- | --- |
| The five members as cartoon characters | [Official music video of "New Jeans"](https://www.youtube.com/watch?v=kcelgrGY1h8) by HYBE LABELS | `art/cast-1.png` to `art/cast-5.png` |
| Small cartoon bunny | The same collaboration with The Powerpuff Girls | `art/mascot.png` |
| NewJeans logo | The official artwork of the EP "Get Up" | `art/logo.png` |

You do not need all of them. Every figure that is missing stays a pixel bunny or is left out, a missing logo becomes plain lettering.

Run everything from the main folder of this repository:

```bash
# 1. Lying bunny: cuts it out of the clip and paints it blue
./tools/cutout_clip.py clip.mp4 rest --crop 0,200,720,480 --letters 330

# 2. Standing bunny: turns the drawing into a clean figure and makes it move
./tools/cutout.py drawing.jpg stand
./tools/puppet.py stand --joints art/joints.example.toml

# 3. Pixel girls for the blue boot menu: cuts them out of the album cover
./tools/pixel_girls.py cover.jpg

# 4. Only for red or black: paint the bunnies in that color
./tools/recolor.py red

# 5. Build the screens again, with --scheme red or black if you like
./grub/build.py --size 2560x1440
./login/build.py --height 1440
./lock/build.py
./spotify/build.py
```

The numbers in step 1 fit a clip with 720x900 pixels. The images for the second design of the boot menu need a transparent background, which you can make with GIMP or a similar program.

Afterwards the folder looks like this:

```text
art/
├── rest/0001.png ...      from step 1
├── stand/0001.png ...     from step 2
├── stand.svg              from step 2
├── girl-blue.png ...      from step 3, five files
├── getup.png
├── supernatural.svg
├── album.png
├── cast-1.png             top left, from here on only for homepage.py
├── cast-2.png             top right
├── cast-3.png             middle
├── cast-4.png             bottom left
├── cast-5.png             bottom right
├── mascot.png
├── logo.png
├── cover.png              bunny with the album cover
└── red/ black/            from step 4, the same figures in other colors
```

Look at the result with `preview.sh` and install it as described above. Git ignores these images, so you cannot upload them by accident. Please keep them for yourself.

Figures of your own work the same way. The [guide in `art/`](art/README.md) lists all names, sizes and positions.

## Structure

```text
bunnie-fever
├── art/               your own figures go here, with a guide
├── common/
│   ├── bunny.py       the pixel bunny
│   ├── fever.py       drawing helpers, color schemes, positions of the figures
│   ├── nested.sh      hidden test session for screenshots
│   ├── stars/         chrome stars, hearts and pearls, rendered in Blender
│   └── fonts/         pixel font and Korean display font
├── grub/              boot menu, build.py and homepage.py for the second design
├── login/             login screen
├── lock/              lock screen
├── spotify/           Spotify theme for Spicetify
└── tools/             turn a drawing, a clip or a cover into figures, recolor them
```

## Change it

| I want to | Where |
| --- | --- |
| Use my own figures | [`art/README.md`](art/README.md) |
| Move or resize a figure | `art/art.toml`, see [`art/art.example.toml`](art/art.example.toml) |
| Pick another color | [Colors](#colors) |
| Change the colors | `SCHEMES` in `common/fever.py`, for Spotify also `spotify/color.ini` |
| Change colors of the second boot menu | The color names at the top of `grub/homepage.py` |
| Change texts on the lock screen | `lock/qml/LockView.qml` |
| Change the Spotify theme | `spotify/user.css` and `spotify/theme.js` |
| Hide the music panel | `showMusic` in `lock/qml/LockView.qml` |

Run `build.py` and `install.sh` of that part again afterwards.

## Credits

- [NewJeans](https://www.youtube.com/@NewJeans_official) for the inspiration, and ADOR for the official bunnies, logos and covers in my screenshots
- [The Powerpuff Girls](https://www.cartoonnetwork.com) by Cartoon Network, the style of the five girls comes from their collaboration with NewJeans
- The [NewJeans Wiki](https://newjeans.fandom.com) and [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:NewJeans_logo_-_Supernatural.svg), where I found the logos and the cover
- starrydynasty on DeviantArt for the bunny with the album cover in my screenshot, and loonatic for the [Steam wallpaper](https://steamcommunity.com/sharedfiles/filedetails/?id=2990598821) that gave me the idea
- [Quickshell](https://quickshell.org), [Hyprland](https://github.com/hyprwm/Hyprland), [noctalia-greeter](https://github.com/noctalia-dev/noctalia-greeter) and [Spicetify](https://spicetify.app), which do the hard part
- [Galmuri](https://github.com/quiple/galmuri) by quiple and [Black Han Sans](https://fonts.google.com/specimen/Black+Han+Sans) by Zess Type for the Korean lettering
- [Tabler Icons](https://tabler.io/icons) for the icons on the lock screen
- [Lexend](https://www.lexend.com) for everything else you read

## License

[MIT](LICENSE) for the code, the pixel bunny and the Blender renderings. The fonts keep their own licenses, the texts are next to them: Galmuri and Black Han Sans under the SIL Open Font License, Tabler Icons under MIT. Characters, logos, song and cover art in the screenshots are not covered by it.
