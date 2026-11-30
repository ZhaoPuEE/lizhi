#!/bin/bash
set -eu
printf 'xwayland disable\noutput * resolution 1280x800\n' > "$XDG_RUNTIME_DIR/sway.conf"
export DISPLAY=:99 WLR_BACKENDS=x11
Xvfb :99 -screen 0 1280x800x24 -ac &
for i in {1..50}; do xdpyinfo >/dev/null 2>&1 && break; sleep .1; done
sway -c "$XDG_RUNTIME_DIR/sway.conf" >"$XDG_RUNTIME_DIR/sway.log" 2>&1 &
trap 'kill $(jobs -p) 2>/dev/null || true' EXIT
for i in {1..100}; do compgen -G "$XDG_RUNTIME_DIR/wayland-*" | grep -vq '\.lock$' && break; sleep .1; done
export SWAYSOCK=$(find "$XDG_RUNTIME_DIR" -type s -name 'sway-ipc.*.sock' | head -1)
export WAYLAND_DISPLAY=$(basename "$(find "$XDG_RUNTIME_DIR" -type s -name 'wayland-*' | head -1)")
printf '{"modules-right":["tray"],"tray":{"icon-size":16}}' > "$XDG_RUNTIME_DIR/bar.json"
waybar -c "$XDG_RUNTIME_DIR/bar.json" >"$XDG_RUNTIME_DIR/waybar.log" 2>&1 &
pulseaudio --start --exit-idle-time=-1
pactl load-module module-null-sink sink_name=ci >/dev/null
export QT_QUICK_BACKEND=software
qs -p "$PWD/linux/tests/tray.qml" >"$XDG_RUNTIME_DIR/qs.log" 2>&1 &
timeout 120 python linux/tests/smoke.py || { grim "$XDG_RUNTIME_DIR/debug.png" && cp "$XDG_RUNTIME_DIR/debug.png" linux/wayland-debug.png; cat "$XDG_RUNTIME_DIR/"{sway,waybar}.log; exit 1; }

grep LIZHI_TRAY_MENU_OK "$XDG_RUNTIME_DIR/qs.log" || { cat "$XDG_RUNTIME_DIR/qs.log"; exit 1; }

for view in now-playing search; do
  cp "$XDG_RUNTIME_DIR/$view.png" "linux/wayland-$view.png"
done
python - <<'PYTEST'
from PIL import Image, ImageChops, ImageStat
a, b = [Image.open("linux/wayland-"+name+".png").convert("RGB").crop((40,90,1240,740)) for name in ("now-playing","search")]
for img in (a,b):
    assert min(ImageStat.Stat(img).stddev) > 10, "Blank WebKit surface"
assert max(ImageStat.Stat(ImageChops.difference(a,b)).mean)>10, "View did not visibly change"
PYTEST
