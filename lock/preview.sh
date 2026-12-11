#!/usr/bin/env bash
# Shows the lock screen without locking and without checking any password.
#   ./preview.sh                          in a window
#   ./preview.sh --shot FILE.png [SIZE]   screenshot, SIZE like 1920x1080
set -eu
HERE=$(dirname "$(readlink -f "$0")")
[ -f "$HERE/build/Figures.qml" ] || { echo "Run ./build.py first" >&2; exit 1; }
if [ "${1:-}" = --shot ]; then
    out=$(realpath -m "${2:?file name missing}")
    . "$HERE/../common/nested.sh"
    nested_start "${3:-2560x1440}"
    timeout 25 qml6 "$HERE/preview/Preview.qml" -- "$out"; echo "$out"
else
    exec qml6 "$HERE/preview/Preview.qml"
fi
