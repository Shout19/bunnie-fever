#!/bin/sh
# Installs the GRUB theme.                        sudo ./install.sh
# Back to what you had before:                    sudo ./uninstall.sh
#
#   --check          does everything except switching over, nothing stays changed
#   --allow-changes  accept that the boot commands differ, see below
#   --keep-names     do not shorten the names of the menu entries
#
# Only three things change: the theme folder, the line GRUB_THEME in
# /etc/default/grub and grub.cfg. The boot loader itself, your kernels and
# other systems stay untouched. The new grub.cfg is written next to the old one
# and only replaces it if it contains exactly the same boot commands.
set -eu
HERE=$(dirname "$(readlink -f "$0")"); cd "$HERE"
check='' allow='' names=1
for a in "$@"; do case $a in
    --check) check=1 ;; --allow-changes) allow=1 ;; --keep-names) names='' ;;
    *) sed -n '2,13s/^# \{0,1\}//p' "$0"; exit 1 ;;
esac; done
[ "$(id -u)" -eq 0 ] || { echo "Please run this with sudo" >&2; exit 1; }

# Arch and Debian say grub, Fedora and openSUSE say grub2
if [ -s /boot/grub/grub.cfg ]; then G=/boot/grub; elif [ -s /boot/grub2/grub.cfg ]; then G=/boot/grub2
else echo "ERROR: no grub.cfg in /boot/grub or /boot/grub2. Is /boot mounted?" >&2; exit 1; fi
tool() { command -v "grub-$1" || command -v "grub2-$1" || { echo "ERROR: grub-$1 is missing" >&2; exit 1; }; }
MKCONFIG=$(tool mkconfig); SCRIPTCHECK=$(tool script-check)
CFG=$G/grub.cfg
NEW=$G/grub.cfg.bunnie-new
CONF=/etc/default/grub
THEMES=/usr/share/grub/themes; [ -d "$THEMES" ] || [ ! -d /boot/grub2/themes ] || THEMES=/boot/grub2/themes
DEST=$THEMES/bunnie-fever

switched=
cleanup() {                   # runs at every exit, also after Ctrl+C
    [ -n "$switched" ] && return
    [ -e "$CONF.bunnie-tmp" ] && mv -f "$CONF.bunnie-tmp" "$CONF"
    rm -f "$NEW" "$NEW.new"
    rm -rf "$DEST.new"
    if [ -e "$DEST.old" ]; then rm -rf "$DEST"; mv "$DEST.old" "$DEST"; elif [ -z "${had_theme-1}" ]; then rm -rf "$DEST"; fi
    [ -n "$check" ] && [ -n "${passed:-}" ] || echo "STOPPED. Your boot menu stays as it was." >&2
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
fail() { echo "ERROR: $1" >&2; exit 1; }

# ── Check first, without changing anything ──
for f in theme.txt background.jpg big.pf2 small.pf2 item_c.png select_c.png bar_c.png run_c.png icons/gnu-linux.png; do
    [ -s "build/$f" ] || fail "build/$f is missing, run ./build.py first (without sudo)"
done
[ -f "$CONF" ] || fail "$CONF does not exist"
for p in "$G"/*/gfxmenu.mod; do
    [ -e "$p" ] || { echo "Hint: no GRUB modules in $G, so they cannot be checked"; break; }
    for m in gfxterm png jpeg; do [ -s "${p%/*}/$m.mod" ] || fail "GRUB module $m is missing in ${p%/*}"; done
done
! grep -Eq '^GRUB_TERMINAL(_OUTPUT)?=.*console' "$CONF" || fail "$CONF sets GRUB_TERMINAL to console, themes need gfxterm. Put a # in front of that line."
size=$(sed -n '1s/.* at \([0-9]*x[0-9]*\).*/\1/p' build/theme.txt)
grep -Eq "^GRUB_GFXMODE=\"?$size" "$CONF" || echo "Hint: the theme is made for $size. If the menu looks cut off, set GRUB_GFXMODE=$size,auto in $CONF and run this again."
free() { df -Pk "$1" | awk 'NR==2{print $4}'; }
[ "$(free "$G")" -gt 4096 ] || fail "not enough space on the boot partition"
mkdir -p "$THEMES"
[ "$(free "$THEMES")" -gt 10240 ] || fail "not enough space for the theme"

# ── Theme and setting ──
cp -p "$CONF" "$CONF.bunnie-tmp"
had_theme=; [ ! -e "$DEST" ] || had_theme=1
rm -rf "$DEST.new" "$DEST.old"; mkdir "$DEST.new"; cp -r build/. "$DEST.new/"; rm -f "$DEST.new"/*.log
chown -R 0:0 "$DEST.new"; chmod -R u=rwX,go=rX "$DEST.new"
[ -z "$had_theme" ] || mv "$DEST" "$DEST.old"
mv "$DEST.new" "$DEST"
if grep -q '^GRUB_THEME=' "$CONF"; then sed -i "s,^GRUB_THEME=.*,GRUB_THEME=\"$DEST/theme.txt\"," "$CONF"
else printf '\nGRUB_THEME="%s/theme.txt"\n' "$DEST" >> "$CONF"; fi

# ── Write the new grub.cfg and check it ──
"$MKCONFIG" -o "$NEW" || fail "grub-mkconfig failed"
[ -z "$names" ] || ./polish.sh "$NEW"
"$SCRIPTCHECK" "$NEW" || fail "the new grub.cfg has syntax errors"
grep -q 'bunnie-fever/theme.txt' "$NEW" || fail "the theme did not make it into grub.cfg"
commands() { sed -nE '/^[[:blank:]]*(menuentry|submenu) /,/^}/{s/^[[:blank:]]+//; /^(linux|initrd|chainloader|search|set root|fwsetup|configfile|multiboot|module)/p}' "$1"; }
entries() { grep -E "^[[:blank:]]*(menuentry|submenu) " "$1" | sed -E "s/^[[:blank:]]*(menuentry|submenu) +['\"]([^'\"]*)['\"].*/  \2/"; }
if [ -n "$(commands "$CFG")" ] && [ -z "$(commands "$NEW")" ]; then fail "the new menu has no boot entries"; fi
if [ "$(commands "$CFG")" != "$(commands "$NEW")" ]; then
    echo "--- boot commands now"; commands "$CFG"; echo "--- boot commands new"; commands "$NEW"
    [ -n "$allow" ] || fail "the boot commands would change. That is normal if a kernel or another
       system was added since your last grub-mkconfig. Compare both lists above. If the
       new one looks right, run this again with --allow-changes."
fi

if [ -n "$check" ]; then
    passed=1; echo; echo "Check passed, nothing was changed. The menu would show:"; entries "$NEW"; exit 0
fi

# ── Only now switch over. Backup only the first time, so that it keeps what you had before ──
[ -e "$CONF.before-bunnie-fever" ] || cp -p "$CONF.bunnie-tmp" "$CONF.before-bunnie-fever"
[ -e "$CFG.before-bunnie-fever" ]  || cp -p "$CFG" "$CFG.before-bunnie-fever"
[ -s "$CONF.before-bunnie-fever" ] && [ -s "$CFG.before-bunnie-fever" ] || fail "the backup is empty"
sync
mv -f "$NEW" "$CFG"
switched=1; rm -rf "$DEST.old"; rm -f "$CONF.bunnie-tmp"; sync
echo; echo "Done. Entries in the new menu:"; entries "$CFG"
