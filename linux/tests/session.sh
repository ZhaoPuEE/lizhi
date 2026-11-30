#!/bin/bash
set -eu
printf 'output * resolution 1280x800\n' > "$XDG_RUNTIME_DIR/sway.conf"
sway -c "$XDG_RUNTIME_DIR/sway.conf" >"$XDG_RUNTIME_DIR/sway.log" 2>&1 &
trap 'kill $(jobs -p) 2>/dev/null || true' EXIT
for i in {1..100}; do compgen -G "$XDG_RUNTIME_DIR/wayland-*" | grep -vq '\.lock$' && break; sleep .1; done
export WAYLAND_DISPLAY=$(basename "$(find "$XDG_RUNTIME_DIR" -type s -name 'wayland-*' | head -1)")
printf '{"modules-right":["tray"],"tray":{"icon-size":16}}' > "$XDG_RUNTIME_DIR/bar.json"
waybar -c "$XDG_RUNTIME_DIR/bar.json" >"$XDG_RUNTIME_DIR/waybar.log" 2>&1 &
timeout 120 python linux/tests/smoke.py || { cat "$XDG_RUNTIME_DIR/"{sway,waybar}.log; exit 1; }
