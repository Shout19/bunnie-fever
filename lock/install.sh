#!/usr/bin/env bash
# Installs the lock screen for your user. No root needed, nothing gets locked.
set -eu
cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" -ne 0 ] || { echo "Run this as your normal user, without sudo" >&2; exit 1; }
[ -f build/Figures.qml ] || { echo "Run ./build.py first" >&2; exit 1; }
for c in qs flock; do command -v $c >/dev/null || { echo "Missing: $c (see the README for the packages)" >&2; exit 1; }; done
for c in grim jq; do command -v $c >/dev/null || echo "Hint: without $c there is no fade when locking"; done
data="${XDG_DATA_HOME:-$HOME/.local/share}/bunnie-fever"
mkdir -p "$data" "$HOME/.local/bin"
rm -rf "$data/lock.new"; cp -r build "$data/lock.new"
rm -rf "$data/lock"; mv "$data/lock.new" "$data/lock"
install -m 755 bunnie-lock "$HOME/.local/bin/bunnie-lock"
cat <<TXT
Installed. Now add this to your Hyprland config (hyprland.lua):

  hl.config({ misc = { allow_session_lock_restore = true } })
  hl.layer_rule({ name = "bunnie-lock-fade", match = { namespace = "bunnie-lock-fade" }, no_anim = true })
  hl.bind("SUPER + L", hl.dsp.exec_cmd("$HOME/.local/bin/bunnie-lock"))

Before you lock for the first time, read "If you get stuck" in lock/README.md.
TXT
