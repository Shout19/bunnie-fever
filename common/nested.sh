# Runs something in a hidden second Hyprland session, so that a preview never
# touches your real one. Used by the preview scripts with --shot.
#   nested_start [WIDTHxHEIGHT]     afterwards everything opens in there
nested_start() {
    command -v Hyprland >/dev/null || { echo "Screenshots need Hyprland 0.55 or newer" >&2; exit 1; }
    local size="${1:-2560x1440}" runtime="$XDG_RUNTIME_DIR/hypr" name
    NEST_TMP=$(mktemp -d); trap nested_stop EXIT
    cat > "$NEST_TMP/nest.lua" <<LUA
hl.monitor({ output = "", mode = "$size@60", position = "auto", scale = 1 })
hl.monitor({ output = "SHOT", mode = "$size@60", position = "auto", scale = 1 })
hl.config({ general = { gaps_in = 0, gaps_out = 0, border_size = 0 }, animations = { enabled = false },
    misc = { disable_hyprland_logo = true, disable_splash_rendering = true },
    ecosystem = { no_update_news = true, no_donation_nag = true } })
hl.window_rule({ name = "shot", match = { class = ".*" }, monitor = "SHOT" })      -- the other output is hidden and draws nothing
LUA
    ls "$runtime" > "$NEST_TMP/before"
    hyprctl dispatch "hl.dsp.exec_cmd(\"env HYPRLAND_NO_SD_VARS=1 HYPRLAND_NO_SD_NOTIFY=1 Hyprland --config $NEST_TMP/nest.lua > $NEST_TMP/log 2>&1\", { workspace = \"special:bunniepreview silent\" })" >/dev/null
    sleep 4
    name=$(ls "$runtime" | grep -vxFf "$NEST_TMP/before" | head -1)
    [ -n "$name" ] || { echo "The test session did not start:" >&2; tail -3 "$NEST_TMP/log" >&2; exit 1; }
    NEST_PID=$(sed -n 1p "$runtime/$name/hyprland.lock")
    WAYLAND_DISPLAY=$(sed -n 2p "$runtime/$name/hyprland.lock")
    export HYPRLAND_INSTANCE_SIGNATURE=$name WAYLAND_DISPLAY QT_QPA_PLATFORM=wayland
    hyprctl output create headless SHOT >/dev/null
    sleep 8                                             # wait for Hyprland's hints to disappear
    hyprctl dispatch 'hl.dsp.focus({ monitor = "SHOT" })' >/dev/null
}
nested_stop() { [ -n "${NEST_PID:-}" ] && kill "$NEST_PID"; rm -rf "$NEST_TMP"; }
