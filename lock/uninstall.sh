#!/usr/bin/env bash
# Removes the lock screen. Your Hyprland config stays as it is.
set -eu
rm -rf "${XDG_DATA_HOME:-$HOME/.local/share}/y2k-bunny/lock"
rm -f "$HOME/.local/bin/y2k-lock"
rmdir "${XDG_DATA_HOME:-$HOME/.local/share}/y2k-bunny" 2>/dev/null || true
echo "Removed. Please also delete the y2k-lock lines from your Hyprland config."
