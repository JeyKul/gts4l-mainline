# Poll the little cluster's OSM/PLL state every 100 ms (run pinned to the big cores)
import mmap, os, struct, sys, time
f = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
osm = mmap.mmap(f, 0x4000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x179c0000)
pll = mmap.mmap(f, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x17916000)
rd = lambda m, o: struct.unpack_from("<I", m, o)[0]
t0 = time.time()
while time.time() - t0 < float(sys.argv[1] if len(sys.argv) > 1 else 20):
    print("%.1f en %x desired %x vote %08x cc %08x | pll mode %08x L %d" % (
        time.time() - t0, rd(osm, 0x1004), rd(osm, 0x1f10), rd(osm, 0x1b04), rd(osm, 0x1f04),
        rd(pll, 0), rd(pll, 4) & 0xff), flush=True)
    time.sleep(0.1)
