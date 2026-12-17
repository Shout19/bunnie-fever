#!/usr/bin/env bash
# Brings back the Spicetify settings you had before install.sh and removes the theme.
set -eu
command -v spicetify >/dev/null || { echo "Missing: spicetify" >&2; exit 1; }
config=$(spicetify -c)
data="${XDG_DATA_HOME:-$HOME/.local/share}/bunnie-fever"
before="$data/spotify-before"
[ -f "$before" ] || { echo "Nothing to undo, install.sh never ran" >&2; exit 1; }
cp "$config" "$config.before-uninstall"
while IFS='=' read -r key value; do
    # written straight into the file, so that an empty value stays empty
    sed -i "s|^\($key *= *\).*|\1$value|" "$config"
done < "$before"
spicetify apply
rm -rf "$(dirname "$config")/Themes/bunnie-fever" "$before"
echo "Done. Your config before this step: $config.before-uninstall"
