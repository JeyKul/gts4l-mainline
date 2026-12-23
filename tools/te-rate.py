# Measure the TE (gpio12) rate precisely: time between first and last rising edge over N seconds
import mmap, os, struct, sys, time
f = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
m = mmap.mmap(f, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x03d00000 + 0x1000 * 12)
dur = float(sys.argv[1]) if len(sys.argv) > 1 else 10
last = 0; edges = []; t0 = time.monotonic()
while time.monotonic() - t0 < dur:
    v = struct.unpack_from("<I", m, 4)[0] & 1
    if v and not last:
        edges.append(time.monotonic())
    last = v
n = len(edges) - 1
print("%d periods, %.4f Hz, period %.3f ms" % (n, n / (edges[-1] - edges[0]), 1000 * (edges[-1] - edges[0]) / n))
