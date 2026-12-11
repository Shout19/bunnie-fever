#!/bin/sh
# Installs the login screen for noctalia-greeter.       sudo ./install.sh
# Back to what you had before:                          sudo ./uninstall.sh
#
# Only two files in the folder of the greeter change. greetd, PAM and your
# running session stay untouched. You see it after the next logout.
#   Y2K_USER    user shown first      (default: whoever called sudo)
#   Y2K_LAYOUT  keyboard layout       (default: the one of your system)
set -eu
cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" -eq 0 ] || { echo "Please run this with sudo" >&2; exit 1; }
fail() { echo "ERROR: $1" >&2; exit 1; }
Z="${NOCTALIA_GREETER_STATE_DIR:-/var/lib/noctalia-greeter}"
[ -d "$Z" ] || fail "$Z does not exist. Install and set up noctalia-greeter first."
[ -s build/y2k-login.jpg ] && [ -s build/greeter.toml ] || fail "run ./build.py first, without sudo"

user="${Y2K_USER:-${SUDO_USER:-}}"
[ -n "$user" ] && id "$user" >/dev/null 2>&1 || fail "unknown user, set it like this: sudo Y2K_USER=name ./install.sh"
# Keyboard layout: the wrong one means you cannot type your password
layout="${Y2K_LAYOUT:-}"
[ -n "$layout" ] || [ ! -f "$Z/greeter.toml" ] || layout=$(sed -n '/^\[keyboard\]/,/^\[[^k]/s/^layout *= *"\([^"]*\)".*/\1/p' "$Z/greeter.toml" | head -1)
[ -n "$layout" ] || layout=$(localectl status 2>/dev/null | sed -n 's/.*X11 Layout: *//p')
[ -n "$layout" ] && [ "$layout" != "(unset)" ] || layout=us

new=$(mktemp "$Z/.greeter.toml.XXXXXX"); trap 'rm -f "$new"' EXIT
sed -e "s#@STATE@#$Z#; s#@USER@#$user#; s#@LAYOUT@#$layout#" build/greeter.toml > "$new"
# Noctalia's sync can store one wallpaper per monitor, and those win. So every
# monitor it knows needs its own entry.
for f in "$Z/sync.toml" "$Z/greeter.toml"; do [ -f "$f" ] && cat "$f"; done 2>/dev/null \
    | sed -n 's/^\[appearance\.wallpapers\.\(.*\)\] *$/\1/p' | sort -u | while read -r m; do
        printf '\n[appearance.wallpapers.%s]\npath = "%s/y2k-login.jpg"\nfill_mode = "crop"\nfill_color = "#2448cf"\n' "$m" "$Z"
    done >> "$new"
! grep -q '@[A-Z]*@' "$new" || fail "placeholders left in greeter.toml"

# Backup only the first time, so that it keeps what you had before
if [ ! -e "$Z/greeter.toml.before-y2k" ] && [ ! -e "$Z/no-config.before-y2k" ]; then
    if [ -e "$Z/greeter.toml" ]; then cp -p "$Z/greeter.toml" "$Z/greeter.toml.before-y2k"
    else : > "$Z/no-config.before-y2k"; fi
fi
install -m 644 build/y2k-login.jpg "$Z/y2k-login.jpg"
chmod 644 "$new"; mv -f "$new" "$Z/greeter.toml"; trap - EXIT
echo "Done. User: $user, keyboard: $layout. You see it after the next logout."
