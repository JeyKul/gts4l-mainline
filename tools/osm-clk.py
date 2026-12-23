# Read-only: RCG state of the OSM clock (APCS_COMMON 0x179d1000+0x12c) and GCC hmss_gpll0_clk_src (0x4805c)
import mmap, os, struct
f = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
def rcg(name, base, off):
    m = mmap.mmap(f, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ, offset=base)
    cmd, cfg = struct.unpack_from("<II", m, off)
    print("%s: CMD %08x (root_off %d, root_en %d) CFG %08x (src %d, div %.1f)" % (
        name, cmd, cmd >> 31, (cmd >> 1) & 1, cfg, (cfg >> 8) & 7, ((cfg & 0x1f) + 1) / 2))
rcg("osm_clk_src     ", 0x179d1000, 0x12c)
rcg("hmss_gpll0_clk_src", 0x00148000, 0x05c)
