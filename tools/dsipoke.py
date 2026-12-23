# Write DSI0+DSI1 registers by raw offset: dsipoke.py off=val [off=val ...] (hex)
import mmap, os, struct, sys
f = os.open("/dev/mem", os.O_RDWR | os.O_SYNC)
for b in (0x0c994000, 0x0c996000):
    m = mmap.mmap(f, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=b)
    for a in sys.argv[1:]:
        o, v = (int(x, 16) for x in a.split("="))
        old = struct.unpack_from("<I", m, o)[0]
        struct.pack_into("<I", m, o, v)
        print("%x+%03x %08x -> %08x" % (b, o, old, struct.unpack_from("<I", m, o)[0]))
