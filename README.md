# y2k-bunny

Boot menu, login screen and lock screen for Linux in one Y2K look: chrome stars, glossy hearts, pixel fonts and a bunny that waits for you on every screen. Inspired by NewJeans and Korean homepages from the 2000s.

[![The desktop fades into a blue lock screen with two animated bunnies, floating chrome stars and the current song](assets/lock.webp)](assets/lock.mp4)

That is the lock screen on my desktop. Click it for the [full video](assets/lock.mp4) in 1080p.

There is a second version with a third bunny that dances to your music and holds the cover of the current song:

![Lock screen with a third bunny on the right that lies on its back and holds an album cover](assets/lock-album.jpg)

<sub>Third bunny: fan art by **starrydynasty** on DeviantArt, found through [this Wallpaper Engine wallpaper](https://steamcommunity.com/sharedfiles/filedetails/?id=2990598821) by loonatic on Steam. Redrawn and animated for my own desktop.</sub>

![Login screen in the same blue with both bunnies and the password box in the middle](assets/login.jpg)

![Boot menu that looks like an old Korean homepage, with five cartoon characters around a big heart](assets/grub.jpg)

The rest of my desktop is in [chromakaze](https://github.com/Shout19/chromakaze).

> **Fan project.** Not affiliated with or endorsed by ADOR, HYBE or Cartoon Network. The characters in these four pictures belong to their respective owners and artists and are not included in this repository.

## What you get

Out of the box, a pixel bunny made for this repository takes their place. It breathes, blinks and waves a star wand:

| Boot menu | Login screen | Lock screen |
| --- | --- | --- |
| ![Boot menu with a pink pixel bunny in front of a heart](assets/default-grub.jpg) | ![Login screen with a standing and a lying pixel bunny](assets/default-login.jpg) | ![Lock screen with the same pixel bunnies and a music panel](assets/default-lock.jpg) |

The version with the album cover comes with its own bunny too:

![Lock screen with three pixel bunnies, the right one wears yellow headphones and holds the album cover](assets/default-lock-album.jpg)

You can use your own figures, for all screens or only for some of them. The [guide in `art/`](art/README.md) explains it, with the exact positions and the tools behind my version.

| Part | Runs on | What it does |
| --- | --- | --- |
| [`grub/`](grub) | GRUB | Boot menu with a countdown bunny, built for your resolution |
| [`login/`](login) | [greetd](https://sr.ht/~kennylevinsen/greetd/) with [noctalia-greeter](https://github.com/noctalia-dev/noctalia-greeter) | Same scene as the lock screen, as a still image |
| [`lock/`](lock) | [Hyprland](https://hypr.land) with [Quickshell](https://quickshell.org) | Animated bunnies, music controls, smooth fade in and out |

The three parts do not need each other. Take what you like.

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

```bash
git clone https://github.com/Shout19/y2k-bunny.git
cd y2k-bunny
```

Every part works the same way: `build.py` creates the images, `preview.sh` shows the result without changing anything, `install.sh` installs it and `uninstall.sh` brings back what you had before.

## Boot menu

```bash
cd grub
./build.py --size 2560x1440     # the resolution of your monitor
./preview.sh                    # opens the real GRUB in a virtual machine
sudo ./install.sh --check       # tests everything, changes nothing
sudo ./install.sh
```

A broken boot menu is no fun, so the installer is careful. It writes the new `grub.cfg` next to the old one and only swaps them if the syntax is valid and the boot commands are exactly the same as before. Otherwise it stops and your menu stays as it was. Your old files are kept as `grub.cfg.before-y2k` and `/etc/default/grub.before-y2k`.

If the boot commands differ, for example because you installed another kernel, the installer shows both versions. Add `--allow-changes` if the new one looks right.

It also shortens the names in the menu, like `Arch Linux (advanced)` instead of `Advanced options for Arch Linux`. Use `--keep-names` to keep the original ones. If you run `grub-mkconfig` yourself later, the long names come back. `sudo ./install.sh` fixes that.

Back to your old menu: `sudo ./uninstall.sh`

## Login screen

This part is a configuration for noctalia-greeter, it does not set up greetd for you. Your greeter should already work before you start.

```bash
cd login
./build.py --height 1440        # the height of your monitor
./preview.sh                    # saves a screenshot as build/preview.png
sudo ./install.sh
```

The installer keeps your keyboard layout and prints it at the end. Check it, a wrong layout means that you cannot type your password. If it is wrong, set it with `sudo Y2K_LAYOUT=de ./install.sh`.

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
hl.layer_rule({ name = "y2k-lock-fade", match = { namespace = "y2k-lock-fade" }, no_anim = true })
hl.bind("SUPER + L", hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/y2k-lock"))
```

For the version with the album cover, use `y2k-lock album` instead of `y2k-lock`, or put it on a second key. `./preview.sh album` shows it.

Please read [If you get stuck](lock/README.md#if-you-get-stuck) before you lock for the first time. It takes one minute and explains how to get back in if something goes wrong. The same page covers the settings and how the password is handled.

To lock automatically, use `y2k-lock` as the lock command of your idle daemon, for example `lock_cmd` in hypridle.

Remove it: `./uninstall.sh`, then delete the lines from your Hyprland config.

## Structure

```text
y2k-bunny
├── art/               your own figures go here, with a guide
├── common/
│   ├── bunny.py       the pixel bunny
│   ├── y2k.py         drawing helpers, positions of the figures
│   ├── nested.sh      hidden test session for screenshots
│   ├── stars/         chrome stars, hearts and pearls, rendered in Blender
│   └── fonts/         pixel font and Korean display font
├── grub/              boot menu
├── login/             login screen
├── lock/              lock screen
└── tools/             turn a drawing or a clip into an animated figure
```

## Change it

| I want to | Where |
| --- | --- |
| Use my own figures | [`art/README.md`](art/README.md) |
| Move or resize a figure | `art/art.toml`, see [`art/art.example.toml`](art/art.example.toml) |
| Change the blue background | `blue_scene` in `common/y2k.py` |
| Change colors of the boot menu | The color names at the top of `grub/build.py` |
| Change texts on the lock screen | `lock/qml/LockView.qml` |
| Hide the music panel | `showMusic` in `lock/qml/LockView.qml` |

Run `build.py` and `install.sh` of that part again afterwards.

## Credits

- [NewJeans](https://www.youtube.com/@NewJeans_official) for the inspiration
- starrydynasty on DeviantArt for the bunny with the album cover in my screenshot, and loonatic for the [Steam wallpaper](https://steamcommunity.com/sharedfiles/filedetails/?id=2990598821) that gave me the idea
- [Quickshell](https://quickshell.org), [Hyprland](https://github.com/hyprwm/Hyprland) and [noctalia-greeter](https://github.com/noctalia-dev/noctalia-greeter), which do the hard part
- [Galmuri](https://github.com/quiple/galmuri) by quiple and [Black Han Sans](https://fonts.google.com/specimen/Black+Han+Sans) by Zess Type for the Korean lettering
- [Tabler Icons](https://tabler.io/icons) for the icons on the lock screen
- [Lexend](https://www.lexend.com) for everything else you read

## License

[MIT](LICENSE) for the code, the pixel bunny and the Blender renderings. The fonts keep their own licenses, the texts are next to them: Galmuri and Black Han Sans under the SIL Open Font License, Tabler Icons under MIT. Characters, logos, song and cover art in the screenshots are not covered by it.
