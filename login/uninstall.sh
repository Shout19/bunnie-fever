#!/bin/sh
# Brings back the login screen you had before.   sudo ./uninstall.sh
set -eu
[ "$(id -u)" -eq 0 ] || { echo "Please run this with sudo" >&2; exit 1; }
Z="${NOCTALIA_GREETER_STATE_DIR:-/var/lib/noctalia-greeter}"
if [ -s "$Z/greeter.toml.before-bunnie-fever" ]; then mv -f "$Z/greeter.toml.before-bunnie-fever" "$Z/greeter.toml"
elif [ -e "$Z/no-config.before-bunnie-fever" ]; then rm -f "$Z/greeter.toml" "$Z/no-config.before-bunnie-fever"
else echo "ERROR: no backup found, nothing changed" >&2; exit 1; fi
rm -f "$Z/bunnie-login.jpg"
echo "Done. Your old login screen is back after the next logout."
