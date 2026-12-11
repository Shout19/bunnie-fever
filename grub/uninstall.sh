#!/bin/sh
# Brings back the boot menu you had before the theme.   sudo ./uninstall.sh
#
# Creates a fresh grub.cfg without the theme, so kernels that were added in the
# meantime stay in the menu.
#   --restore-backup   put the saved grub.cfg back instead, exactly as it was
set -eu
[ "$(id -u)" -eq 0 ] || { echo "Please run this with sudo" >&2; exit 1; }
fail() { echo "ERROR: $1" >&2; exit 1; }
if [ -s /boot/grub/grub.cfg ]; then G=/boot/grub; else G=/boot/grub2; fi
CFG=$G/grub.cfg; CONF=/etc/default/grub
tool() { command -v "grub-$1" || command -v "grub2-$1" || fail "grub-$1 is missing"; }
[ -s "$CFG.before-y2k" ] && [ -s "$CONF.before-y2k" ] || fail "no backup found, nothing changed"

if [ "${1:-}" = --restore-backup ]; then
    "$(tool script-check)" "$CFG.before-y2k" || fail "the backup has syntax errors, nothing changed"
    cp -p "$CFG.before-y2k" "$CFG.y2k-new"
else
    old=$(sed -n 's/^GRUB_THEME=//p' "$CONF.before-y2k" | head -1)
    cp -p "$CONF" "$CONF.y2k-tmp"
    trap '[ ! -e "$CONF.y2k-tmp" ] || mv -f "$CONF.y2k-tmp" "$CONF"; rm -f "$CFG.y2k-new"' EXIT
    if [ -n "$old" ]; then sed -i "s,^GRUB_THEME=.*,GRUB_THEME=$old," "$CONF"; else sed -i '/^GRUB_THEME=.*y2k-bunny/d' "$CONF"; fi
    "$(tool mkconfig)" -o "$CFG.y2k-new" || fail "grub-mkconfig failed, nothing changed"
    "$(tool script-check)" "$CFG.y2k-new" || fail "the new grub.cfg has syntax errors, nothing changed"
    grep -Eq '^[[:blank:]]*(menuentry|submenu) ' "$CFG.y2k-new" || fail "the new menu has no entries, nothing changed"
fi
sync; mv -f "$CFG.y2k-new" "$CFG"
if [ "${1:-}" = --restore-backup ]; then cp -p "$CONF.before-y2k" "$CONF"; else rm -f "$CONF.y2k-tmp"; fi
rm -rf /usr/share/grub/themes/y2k-bunny /boot/grub2/themes/y2k-bunny
rm -f "$CFG.before-y2k" "$CONF.before-y2k"; sync
echo "Done. Your old boot menu is back."
