#!/usr/bin/env bash
# Removes the lock screen. Your Hyprland config stays as it is.
set -eu
rm -rf "${XDG_DATA_HOME:-$HOME/.local/share}/bunnie-fever/lock"
rm -f "$HOME/.local/bin/bunnie-lock"
rmdir "${XDG_DATA_HOME:-$HOME/.local/share}/bunnie-fever" 2>/dev/null || true
echo "Removed. Please also delete the bunnie-lock lines from your Hyprland config."
