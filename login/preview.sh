#!/usr/bin/env bash
# Takes a picture of the login screen. The real greeter runs for this in a
# hidden second Hyprland session, with a stand-in instead of greetd: no real
# password, no failed login, nothing on your system changes.
#   ./preview.sh [FILE.png] [SIZE]      default: build/preview.png 2560x1440
set -eu
HERE=$(dirname "$(readlink -f "$0")")
B="$HERE/build"
[ -f "$B/greeter.toml" ] || { echo "Run ./build.py first" >&2; exit 1; }
command -v noctalia-greeter-compositor >/dev/null || { echo "noctalia-greeter is not installed" >&2; exit 1; }
out=$(realpath -m "${1:-$B/preview.png}")
size="${2:-2560x1440}"
. "$HERE/../common/nested.sh"
nested_start "$size"
S=$(mktemp -d -p "$NEST_TMP")
cp "$B/bunnie-login.jpg" "$S/"
sed -e "s#@STATE@#$S#; s#@USER@#$USER#; s#@LAYOUT@#us#" "$B/greeter.toml" > "$S/greeter.toml"
timeout 20 python3 "$HERE/preview/fake-greetd.py" "$S/sock" & fake=$!
sleep .5
GREETD_SOCK="$S/sock" NOCTALIA_GREETER_STATE_DIR="$S" NOCTALIA_GREETER_LOG=stderr GREETER_BIN="$(command -v noctalia-greeter)" \
    noctalia-greeter-compositor -- --session Hyprland > "$B/preview.log" 2>&1 & greeter=$!
sleep 4
hyprctl dispatch "hl.dsp.cursor.move({ x = $((2 * ${size%x*} - 1)), y = $((${size#*x} - 1)) })" >/dev/null
sleep 1
timeout 8 grim -o SHOT "$out" && echo "$out"
kill $greeter $fake 2>/dev/null || true
grep -E "\[(WRN|ERR)\]" "$B/preview.log" || true
