#!/bin/bash
# Push modules to the running tablet and flash out/ul.img (verified). Reboots unless "noreboot".
set -euo pipefail
P=$(cd "$(dirname "$0")/../.." && pwd)
REL=7.4.0-gts4l
rsync -a --delete -e "ssh -F $P/research/ssh_config" "$P/out/modinst/lib/modules/$REL/" gts4l:/usr/lib/modules/$REL/
ssh -F "$P/research/ssh_config" gts4l "depmod $REL && sync"
"$P/repo/tools/flash-live.sh" "$@"
