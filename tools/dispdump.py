# Dump DSI0/1 controller registers and DPU ping-pong 0/1 + VSYNC_SEL as "name off value" lines.
# Only run while the display hardware is powered (bootloader pipeline, or msm loaded).
import mmap, os, struct, sys
f = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
def dump(name, base, length):
    m = mmap.mmap(f, length, mmap.MAP_SHARED, mmap.PROT_READ, offset=base)
    for o in range(0, length, 4):
        print("%s %03x %08x" % (name, o, struct.unpack_from("<I", m, o)[0]))
dump("dsi0", 0x0c994000, 0x300)
dump("dsi1", 0x0c996000, 0x300)
dump("pp0", 0x0c971000, 0xd4)
dump("pp1", 0x0c971800, 0xd4)
m = mmap.mmap(f, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x0c901000)
print("mdp 414 %08x" % struct.unpack_from("<I", m, 0x414)[0])
