#!/bin/sh
# Re-run panel unprepare/prepare via an atomic CRTC off/on (crtc-cycle.c) (no driver teardown).
# Usage: cycle.sh [param=value ...]   e.g. cycle.sh sleep_out=1 both_links=1
# Loads the display stack first if needed. Reports panel log, TE edges, ping-pong line.
P=/sys/module/panel_samsung_ana38401/parameters
if ! lsmod | grep -q "^msm "; then
	systemctl stop sddm 2>/dev/null
	modprobe panel_samsung_ana38401; modprobe msm; sleep 3
fi
echo 0 > /sys/class/vtconsole/vtcon1/bind 2>/dev/null
for kv in "$@"; do echo "${kv#*=}" > $P/${kv%%=*}; done
dmesg -C
/root/crtc-cycle 500 >/dev/null
sleep 1
dmesg | grep -E "ana38401|dsi_err|timeout|Invalid|ACK" | grep -v "Modules linked"
python3 /root/te.py 12
