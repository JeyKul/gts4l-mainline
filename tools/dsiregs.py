# Dump DSI0/DSI1 state (6G: +4 shift on the xml offsets)
import mmap, os, struct
f = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
for n, b in (("dsi0", 0x0c994000), ("dsi1", 0x0c996000)):
    m = mmap.mmap(f, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ, offset=b)
    r = lambda o: struct.unpack_from("<I", m, o + 4)[0]
    print(n, "ctrl %08x status0 %08x ack_err %08x dln0_err %08x lane_ctrl %08x lane_status %08x int %08x cmd_cfg0 %08x cmd_cfg1 %08x" % (
        r(0x00), r(0x04), r(0x64), r(0xb0), r(0xa8), r(0xa4), r(0x10c), r(0x3c), r(0x40)))
