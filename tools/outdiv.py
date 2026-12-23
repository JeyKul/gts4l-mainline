# Set the DSI0 10nm PLL out divider (OUTDIV_RATE low 2 bits: 0=/1 1=/2 2=/4 3=/8)
import mmap, os, struct, sys
f = os.open("/dev/mem", os.O_RDWR | os.O_SYNC)
m = mmap.mmap(f, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=0x0c994000)
o = 0xa00 + 0x140
v = struct.unpack_from("<I", m, o)[0]
if len(sys.argv) > 1:
    struct.pack_into("<I", m, o, (v & ~3) | int(sys.argv[1]))
print("outdiv %x -> %x" % (v & 3, struct.unpack_from("<I", m, o)[0] & 3))
