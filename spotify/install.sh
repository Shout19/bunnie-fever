#!/usr/bin/env bash
# Installs the Spotify theme with Spicetify, for your user. No root needed.
# Spotify restarts once if it is running.
set -eu
cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" -ne 0 ] || { echo "Run this as your normal user, without sudo" >&2; exit 1; }
[ -f build/user.css ] || { echo "Run ./build.py first" >&2; exit 1; }
command -v spicetify >/dev/null || { echo "Missing: spicetify (see the README)" >&2; exit 1; }
config=$(spicetify -c)
[ -f "$config" ] || { echo "No Spicetify config found, run spicetify once first" >&2; exit 1; }
themes="$(dirname "$config")/Themes"
data="${XDG_DATA_HOME:-$HOME/.local/share}/bunnie-fever"
scheme=$(cat build/scheme)
mkdir -p "$data" "$themes"

# Your settings, only the first time, so that uninstall.sh can bring them back
if [ ! -f "$data/spotify-before" ]; then
    for key in current_theme color_scheme inject_css inject_theme_js replace_colors; do
        printf '%s=%s\n' "$key" "$(sed -n "s/^$key *= *//p" "$config" | head -1)"
    done > "$data/spotify-before"
fi

rm -rf "$themes/bunnie-fever.new"; cp -r build "$themes/bunnie-fever.new"; rm -f "$themes/bunnie-fever.new/scheme"
rm -rf "$themes/bunnie-fever"; mv "$themes/bunnie-fever.new" "$themes/bunnie-fever"
spicetify config current_theme bunnie-fever color_scheme "$scheme" inject_css 1 inject_theme_js 1 replace_colors 1
spicetify apply
echo "Installed in $scheme. Back to your old theme: ./uninstall.sh"
