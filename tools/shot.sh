#!/bin/bash
# Screenshot of the bootloader framebuffer (simplefb/simpledrm) -> PNG on the host
set -euo pipefail
P=$(cd "$(dirname "$0")/../.." && pwd)
O=${1:-/tmp/claude-1000/fb.png}
ssh -F "$P/research/ssh_config" gts4l 'python3 -c "
import mmap,os,sys
fd=os.open(\"/dev/mem\",os.O_RDONLY|os.O_SYNC)
m=mmap.mmap(fd,2560*1600*4,mmap.MAP_SHARED,mmap.PROT_READ,offset=0x9d400000)
sys.stdout.buffer.write(m[:])
"' | python3 -c "
import sys
from PIL import Image
d=sys.stdin.buffer.read()
Image.frombytes('RGBX',(2560,1600),d,'raw','BGRX').convert('RGB').resize((1280,800)).save('$O')"
echo "$O"
