#!/bin/bash
# Build kernel + modules + uniLoader boot image for the Tab S4.
# Output: out/ul.img (flash to boot), out/modinst (modules).
set -euo pipefail
P=$(cd "$(dirname "$0")/.." && pwd)
REL=7.4.0-gts4l
export ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu-
K="make -s -C $P/src/linux O=$P/out/build KERNELRELEASE=$REL -j$(nproc)"
$K modules qcom/msm8998-samsung-gts4llte.dtb
rm -rf "$P/out/modinst"
$K INSTALL_MOD_PATH="$P/out/modinst" INSTALL_MOD_STRIP=1 modules_install
# Modules stage 1 loads, with their dependencies
M=$P/out/modinst/lib/modules/$REL
rm -rf "$P/initramfs/lib/modules"; mkdir -p "$P/initramfs/lib/modules/$REL"
python3 -I - "$M" "$P/initramfs/lib/modules/$REL" "$P/repo/mods.txt" <<'PY'
import sys, os, shutil
M, O, L = sys.argv[1:]
dep = {}
for l in open(M + '/modules.dep'):
    k, v = l.split(':', 1)
    dep[os.path.basename(k)[:-3].replace('-', '_')] = (k, v.split())
want = [l.strip().replace('-', '_') for l in open(L) if l.strip()]
miss = [w for w in want if w not in dep]
if miss:
    sys.exit('missing modules: %s' % miss)
need = set()
def add(n):
    if n not in need:
        need.add(n)
        for d in dep[n][1]:
            add(os.path.basename(d)[:-3].replace('-', '_'))
for w in want:
    add(w)
for n in need:
    p = dep[n][0]
    os.makedirs(os.path.dirname(O + '/' + p), exist_ok=True)
    shutil.copy(M + '/' + p, O + '/' + p)
for f in ['modules.order', 'modules.builtin', 'modules.builtin.modinfo']:
    shutil.copy(M + '/' + f, O + '/' + f)
PY
depmod -b "$P/initramfs" $REL
cp "$P/repo/mods.txt" "$P/initramfs/mods.txt"
$K Image
B=$P/out/build/arch/arm64/boot
: > "$P/uniloader/blob/ramdisk"  # initramfs is built in: no initrd
# Boot logo (repo/tools/mklogo.py out/logo picture.png for your own); .incbin has no dependency tracking
[ -f "$P/uniloader/blob/logo" ] || python3 -I "$P/repo/tools/mklogo.py" "$P/uniloader/blob/logo"
rm -f "$P/uniloader/lib/simplefb/logo.o"
cp $B/Image "$P/uniloader/blob/Image"; cp $B/dts/qcom/msm8998-samsung-gts4llte.dtb "$P/uniloader/blob/dtb"
make -s -C "$P/uniloader" ARCH=aarch64 CROSS_COMPILE=aarch64-linux-gnu- -j$(nproc) 2>&1 | grep -v RWX || true
cat "$P/uniloader/uniLoader.gz" $B/dts/qcom/msm8998-samsung-gts4llte.dtb > "$P/out/ul-kernel"
mkbootimg --header_version 0 --os_version 10.0.0 --os_patch_level 2022-06 --kernel "$P/out/ul-kernel" \
	--ramdisk "$P/out/small-rd" --pagesize 0x1000 --base 0 --kernel_offset 0x8000 --ramdisk_offset 0x2000000 \
	--second_offset 0 --tags_offset 0x1e00000 --board SRPRA17A005KU --cmdline 'console=0' --out "$P/out/ul.img"
echo "built $P/out/ul.img ($REL)"
