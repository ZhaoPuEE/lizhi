#!/bin/bash
set -euo pipefail
source linux/PKGBUILD
pacman -Syu --noconfirm --needed "${depends[@]}" sway waybar playerctl dbus noto-fonts-cjk mesa xorg-server-xvfb xorg-xdpyinfo xdotool grim python-pillow quickshell pulseaudio
# The headless backend needs no elevated scheduling capabilities.
if getcap /usr/bin/sway | grep -q cap_; then setcap -r /usr/bin/sway; fi
useradd -m runner
chown runner linux
runuser -u runner -- bash -c 'cd linux && makepkg -f --noconfirm'
pacman -U --noconfirm linux/*.pkg.tar.zst
install -d -m700 -o runner -g runner /tmp/lizhi-session
runuser -u runner -- env XDG_RUNTIME_DIR=/tmp/lizhi-session WLR_BACKENDS=headless WLR_RENDERER=pixman WLR_LIBINPUT_NO_DEVICES=1 GDK_BACKEND=wayland WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS=1 dbus-run-session -- bash linux/tests/session.sh
