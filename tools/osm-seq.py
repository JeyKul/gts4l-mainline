# Read-only: OSM sequencer registers SEQ_REG(n) = 0x300 + 4n and sequencer memory at 0x500, per cluster
import mmap, os, struct
f = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
m = mmap.mmap(f, 0x4000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x179c0000)
rd = lambda o: struct.unpack_from("<I", m, o)[0]
for name, base in (("pwrcl", 0x0), ("perfcl", 0x2000)):
    seq = [rd(base + 0x300 + 4 * n) for n in range(90)]
    mem = [rd(base + 0x500 + 4 * n) for n in range(64)]
    nz = [(n, v) for n, v in enumerate(seq) if v]
    print("%s: SEQ_REG nonzero %d/90: %s" % (name, len(nz), " ".join("%d=%x" % x for x in nz[:24])))
    print("   seq mem nonzero %d/64, first: %s" % (sum(1 for v in mem if v), " ".join("%x" % v for v in mem[:8])))
