#!/bin/sh
# Test setup: bring up the native display (msm is blacklisted), then KDE and the test chart
systemctl stop sddm
modprobe panel_samsung_ana38401
modprobe msm
sleep 3
systemctl start sddm
sleep 12
systemctl stop chart 2>/dev/null; systemctl reset-failed chart 2>/dev/null
systemd-run -q --unit=chart --uid=1001 --setenv=XDG_RUNTIME_DIR=/run/user/1001 \
	--setenv=WAYLAND_DISPLAY=wayland-1 --setenv=QT_QPA_PLATFORM=wayland qml6 /tmp/chart.qml
