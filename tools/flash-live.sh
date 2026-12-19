#!/bin/bash
# Flash out/ul.img to boot from the running tablet (debug shell on /dev/ttyACM0
# or SSH), verify, then reboot. Needs the http server on 172.16.43.2:8000.
set -euo pipefail
P=$(cd "$(dirname "$0")/../.." && pwd)
S=/mnt/builddrive/gts4l/srv
cp "$P/out/ul.img" $S/ul.img
H=$(sha256sum $S/ul.img | cut -c1-64)
C='wget -q -O /tmp/ul.img http://172.16.43.2:8000/ul.img && B=/dev/$(basename $(dirname $(grep -l "^PARTNAME=boot$" /sys/class/block/*/uevent))) && dd if=/tmp/ul.img of=$B bs=1M conv=fsync 2>/dev/null && head -c $(stat -c %s /tmp/ul.img) $B | sha256sum'
if ssh -F "$P/research/ssh_config" -o ConnectTimeout=3 gts4l true 2>/dev/null; then
	R=$(ssh -F "$P/research/ssh_config" gts4l "$C")
else
	R=$(python3 "$P/research/acm.py" "$C" 30)
fi
echo "$R" | grep -q "$H" || { echo "verify FAILED: $R"; exit 1; }
echo "boot verified $H"
[ "${1:-}" = noreboot ] && exit 0
ssh -F "$P/research/ssh_config" -o ConnectTimeout=3 gts4l 'systemctl reboot' 2>/dev/null || python3 "$P/research/acm.py" 'sync; reboot -f' 2 || true
