# Lock screen

Built with [Quickshell](https://quickshell.org). It uses the lock protocol of the compositor (`ext-session-lock-v1`), the same one hyprlock and swaylock use. The compositor hides your desktop, the lock screen only draws on top.

## If you get stuck

Read this **before** you lock for the first time.

If the lock screen crashes, your screen stays locked. That is on purpose, nobody should get in by crashing it. `bunnie-lock` starts it again, up to two times, then hyprlock or swaylock takes over. If you still see nothing you can type into:

1. Press `Ctrl + Alt + F3` and log in with your name and password.
2. Run these two commands. They start the lock screen again in your graphical session:

```bash
export XDG_RUNTIME_DIR=/run/user/$(id -u)
hyprctl --instance 0 dispatch 'hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/bunnie-lock")'
```

3. Go back with `Ctrl + Alt + F1` (or `F2`) and unlock.

This needs `allow_session_lock_restore = true` from the [install step](../README.md#lock-screen). If nothing helps, `loginctl terminate-user $USER` ends the session. Unsaved work is lost then.

Install hyprlock or swaylock next to it as a fallback. Without one, bunnie-lock shows a warning if it cannot lock.

## Try it safely

```bash
./preview.sh
```

This opens the lock screen as a normal window. It does not lock and does not check a password.

Wrong passwords count as failed logins. On many systems, three of them block your account for ten minutes.

## Two versions

| Command | What you see |
| --- | --- |
| `bunnie-lock` | Two bunnies, the album cover is in the music panel |
| `bunnie-lock album` | A third bunny holds the album cover and dances while music is playing |

## Settings

Set these as environment variables, for example in the keybind:

| Variable | Meaning | Default |
| --- | --- | --- |
| `BUNNIE_LOCK_PAM` | File in `/etc/pam.d` that checks the password | `hyprlock`, `swaylock` or `login`, the first one that exists |
| `BUNNIE_LOCK_FALLBACK` | Command that locks if this one fails | hyprlock, swaylock, Noctalia |
| `BUNNIE_LOCK_AVATAR` | Profile picture | The one of AccountsService, then `~/.face` |

Greeting, date format and button texts are in `qml/LockView.qml`. Run `./build.py` and `./install.sh` after a change.

## What it does with your data

- The password goes to PAM and nowhere else. It is not logged or stored.
- For the fade, `bunnie-lock` takes one screenshot of your desktop. It stays in memory (`$XDG_RUNTIME_DIR`), only your user can read it, and it is deleted right after locking.
- The music panel shows the title and the cover of the current song to anyone in front of the screen. To hide it, set `showMusic` to `false` in `qml/LockView.qml`.
