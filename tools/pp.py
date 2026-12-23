# Dump ping-pong 0/1 tear check registers 3x, 20 ms apart (DPU must be powered)
import mmap, os, struct, time
f = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
m = mmap.mmap(f, 0x80000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x0c900000)
rd = lambda o: struct.unpack_from("<I", m, 0x1000 + o)[0]
names = ["te_en", "cfg_vsync", "height", "wrcount", "vs_init", "int_cnt", "thresh", "start", "rd_irq", "wr_irq", "outline", "line", "autoref"]
print("vsync_sel %08x" % rd(0x414))
for t in range(3):
    for n, pp in (("pp0", 0x70000), ("pp1", 0x70800)):
        print(n, " ".join("%s=%x" % (k, rd(pp + 4 * i)) for i, k in enumerate(names)))
    time.sleep(0.02)
