#!/bin/sh
# Short names and matching icons for a finished grub.cfg, and no "Loading ..."
# lines that flash over the theme.   ./polish.sh FILE
# Run it again if you called grub-mkconfig yourself.
set -eu
sed -i -E \
  -e "/^[[:blank:]]*echo[[:blank:]]+'(Loading (Linux|initial ramdisk)|Linux .* wird geladen|Initiale Ramdisk wird geladen)/d" \
  -e "s/^([[:blank:]]*submenu) 'Advanced options for ([^']*)'/\1 '\2 (advanced)' --class advanced/" \
  -e "s/^([[:blank:]]*menuentry) 'UEFI Firmware Settings'/\1 'UEFI settings' --class uefi/" \
  -e "s/^([[:blank:]]*menuentry) '[^']*, with Linux ([^']*)'/\1 'Linux \2'/" \
  -e "s/^([[:blank:]]*menuentry) 'Linux linux'/\1 'Linux'/" \
  -e "s/^([[:blank:]]*menuentry) 'Linux (linux-[^']*)'/\1 '\2'/" \
  -e "s/^([[:blank:]]*menuentry) 'Windows Boot Manager[^']*'/\1 'Windows'/" \
  "$1"
