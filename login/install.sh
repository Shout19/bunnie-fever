#!/bin/sh
# Installs the login screen for noctalia-greeter.       sudo ./install.sh
# Back to what you had before:                          sudo ./uninstall.sh
#
# Only two files in the folder of the greeter change. greetd, PAM and your
# running session stay untouched. You see it after the next logout.
#   BUNNIE_USER    user shown first      (default: whoever called sudo)
#   BUNNIE_LAYOUT  keyboard layout       (default: the one of your system)
set -eu
cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" -eq 0 ] || { echo "Please run this with sudo" >&2; exit 1; }
fail() { echo "ERROR: $1" >&2; exit 1; }
Z="${NOCTALIA_GREETER_STATE_DIR:-/var/lib/noctalia-greeter}"
[ -d "$Z" ] || fail "$Z does not exist. Install and set up noctalia-greeter first."
[ -s build/bunnie-login.jpg ] && [ -s build/greeter.toml ] || fail "run ./build.py first, without sudo"

user="${BUNNIE_USER:-${SUDO_USER:-}}"
[ -n "$user" ] && id "$user" >/dev/null 2>&1 || fail "unknown user, set it like this: sudo BUNNIE_USER=name ./install.sh"
# Keyboard layout: the wrong one means you cannot type your password
layout="${BUNNIE_LAYOUT:-}"
[ -n "$layout" ] || [ ! -f "$Z/greeter.toml" ] || layout=$(sed -n '/^\[keyboard\]/,/^\[[^k]/s/^layout *= *"\([^"]*\)".*/\1/p' "$Z/greeter.toml" | head -1)
[ -n "$layout" ] || layout=$(localectl status 2>/dev/null | sed -n 's/.*X11 Layout: *//p')
[ -n "$layout" ] && [ "$layout" != "(unset)" ] || layout=us

new=$(mktemp "$Z/.greeter.toml.XXXXXX"); trap 'rm -f "$new"' EXIT
sed -e "s#@STATE@#$Z#; s#@USER@#$user#; s#@LAYOUT@#$layout#" build/greeter.toml > "$new"
fill=$(sed -n 's/^fill_color *= *"\(#[0-9a-f]*\)".*/\1/p' build/greeter.toml | head -1)
# Noctalia's sync can store one wallpaper per monitor, and those win. So every
# monitor it knows needs its own entry.
for f in "$Z/sync.toml" "$Z/greeter.toml"; do [ -f "$f" ] && cat "$f"; done 2>/dev/null \
    | sed -n 's/^\[appearance\.wallpapers\.\(.*\)\] *$/\1/p' | sort -u | while read -r m; do
        printf '\n[appearance.wallpapers.%s]\npath = "%s/bunnie-login.jpg"\nfill_mode = "crop"\nfill_color = "%s"\n' "$m" "$Z" "${fill:-#2448cf}"
    done >> "$new"
! grep -q '@[A-Z]*@' "$new" || fail "placeholders left in greeter.toml"

# Backup only the first time, so that it keeps what you had before
if [ ! -e "$Z/greeter.toml.before-bunnie-fever" ] && [ ! -e "$Z/no-config.before-bunnie-fever" ]; then
    if [ -e "$Z/greeter.toml" ]; then cp -p "$Z/greeter.toml" "$Z/greeter.toml.before-bunnie-fever"
    else : > "$Z/no-config.before-bunnie-fever"; fi
fi
install -m 644 build/bunnie-login.jpg "$Z/bunnie-login.jpg"
chmod 644 "$new"; mv -f "$new" "$Z/greeter.toml"; trap - EXIT
echo "Done. User: $user, keyboard: $layout. You see it after the next logout."
