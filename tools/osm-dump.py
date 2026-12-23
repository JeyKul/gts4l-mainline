# Read-only dump of the MSM8998 OSM state the bootloader left: enable, desired level, LUT, PLL L-value
import mmap, os, struct, time
f = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
osm = mmap.mmap(f, 0x4000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x179c0000)
rd = lambda m, o: struct.unpack_from("<I", m, o)[0]
for name, base, pll in (("pwrcl", 0x0, 0x17916000), ("perfcl", 0x2000, 0x17816000)):
    p = mmap.mmap(f, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ, offset=pll)
    l = rd(p, 0x4) & 0xff
    print("%s: enable %08x desired %08x cc_ctrl %08x  pll mode %08x L %d -> %d MHz" % (
        name, rd(osm, base + 0x1004), rd(osm, base + 0x1f10), rd(osm, base + 0x1f00), rd(p, 0), l, l * 192 // 10))
    c0 = rd(osm, base + 0x1f04); time.sleep(0.5); c1 = rd(osm, base + 0x1f04)
    print("  cycle counter delta/0.5s: %d" % ((c1 - c0) & 0xffffffff))
    lut = []
    for i in range(40):
        fr, v, ov = rd(osm, base + 0x1154 + 32 * i), rd(osm, base + 0x1158 + 32 * i), rd(osm, base + 0x115c + 32 * i)
        if fr or v:
            lut.append("%d:%08x/%08x/%08x" % (i, fr, v, ov))
    print("  LUT entries: %d %s" % (len(lut), " ".join(lut[:6])))
