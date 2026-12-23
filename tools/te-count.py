# Count TE (gpio12) edges for 1 s by polling the TLMM input register
import mmap, os, time, struct, sys
gpio = int(sys.argv[1]) if len(sys.argv) > 1 else 12
f = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
m = mmap.mmap(f, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x03d00000 + 0x1000 * gpio)
rise = hi = n = 0; last = 0; t = time.time()
while time.time() - t < 1:
    v = struct.unpack_from("<I", m, 4)[0] & 1
    n += 1; hi += v
    if v and not last: rise += 1
    last = v
print("gpio%d cfg %08x rising %d/s high %.1f%% samples %d" % (gpio, struct.unpack_from("<I", m, 0)[0], rise, 100.0 * hi / n, n))
