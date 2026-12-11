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
[ -s "$CFG.before-bunnie-fever" ] && [ -s "$CONF.before-bunnie-fever" ] || fail "no backup found, nothing changed"

if [ "${1:-}" = --restore-backup ]; then
    "$(tool script-check)" "$CFG.before-bunnie-fever" || fail "the backup has syntax errors, nothing changed"
    cp -p "$CFG.before-bunnie-fever" "$CFG.bunnie-new"
else
    old=$(sed -n 's/^GRUB_THEME=//p' "$CONF.before-bunnie-fever" | head -1)
    cp -p "$CONF" "$CONF.bunnie-tmp"
    trap '[ ! -e "$CONF.bunnie-tmp" ] || mv -f "$CONF.bunnie-tmp" "$CONF"; rm -f "$CFG.bunnie-new"' EXIT
    if [ -n "$old" ]; then sed -i "s,^GRUB_THEME=.*,GRUB_THEME=$old," "$CONF"; else sed -i '/^GRUB_THEME=.*bunnie-fever/d' "$CONF"; fi
    "$(tool mkconfig)" -o "$CFG.bunnie-new" || fail "grub-mkconfig failed, nothing changed"
    "$(tool script-check)" "$CFG.bunnie-new" || fail "the new grub.cfg has syntax errors, nothing changed"
    grep -Eq '^[[:blank:]]*(menuentry|submenu) ' "$CFG.bunnie-new" || fail "the new menu has no entries, nothing changed"
fi
sync; mv -f "$CFG.bunnie-new" "$CFG"
if [ "${1:-}" = --restore-backup ]; then cp -p "$CONF.before-bunnie-fever" "$CONF"; else rm -f "$CONF.bunnie-tmp"; fi
rm -rf /usr/share/grub/themes/bunnie-fever /boot/grub2/themes/bunnie-fever
rm -f "$CFG.before-bunnie-fever" "$CONF.before-bunnie-fever"; sync
echo "Done. Your old boot menu is back."
