#!/bin/bash
set -eu
printf 'xwayland disable\noutput * resolution 1280x800\n' > "$XDG_RUNTIME_DIR/sway.conf"
sway -c "$XDG_RUNTIME_DIR/sway.conf" >"$XDG_RUNTIME_DIR/sway.log" 2>&1 &
trap 'kill $(jobs -p) 2>/dev/null || true' EXIT
for i in {1..100}; do compgen -G "$XDG_RUNTIME_DIR/wayland-*" | grep -vq '\.lock$' && break; sleep .1; done
export WAYLAND_DISPLAY=$(basename "$(find "$XDG_RUNTIME_DIR" -type s -name 'wayland-*' | head -1)")
printf '{"modules-right":["tray"],"tray":{"icon-size":16}}' > "$XDG_RUNTIME_DIR/bar.json"
waybar -c "$XDG_RUNTIME_DIR/bar.json" >"$XDG_RUNTIME_DIR/waybar.log" 2>&1 &
pulseaudio --start --exit-idle-time=-1
pactl load-module module-null-sink sink_name=ci >/dev/null
export QT_QUICK_BACKEND=software
qs -p "$PWD/linux/tests/tray.qml" >"$XDG_RUNTIME_DIR/qs.log" 2>&1 &
timeout 120 python linux/tests/smoke.py || { cat "$XDG_RUNTIME_DIR/"{sway,waybar}.log; exit 1; }

grep LIZHI_TRAY_MENU_OK "$XDG_RUNTIME_DIR/qs.log" || { cat "$XDG_RUNTIME_DIR/qs.log"; exit 1; }

cp "$XDG_RUNTIME_DIR/now-playing.png" linux/wayland-ci.png
