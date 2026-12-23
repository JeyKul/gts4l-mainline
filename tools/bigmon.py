#!/usr/bin/python3
# bigmon: every 0.5 s log the real big-cluster state to /dev/kmsg (streamed to the host)
import mmap, os, struct, time, glob
fd = os.open('/dev/mem', os.O_RDONLY | os.O_SYNC)
osm = mmap.mmap(fd, 0x4000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x179c0000)   # OSM (read-only, as osm-dump)
pll = mmap.mmap(fd, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ, offset=0x17816000)   # perfcl PLL
kmsg = open('/dev/kmsg', 'w')
zones = glob.glob('/sys/class/thermal/thermal_zone*/temp')
def rd(m, o): return struct.unpack_from('<I', m, o)[0]
dbg = '/sys/kernel/debug/qcom_cpr3/thread1'
c_prev = rd(osm, 0x2000 + 0x1f04); t_prev = time.time()
while True:
    L = rd(pll, 0x4) & 0xff
    c = rd(osm, 0x2000 + 0x1f04); now = time.time()
    mhz = ((c - c_prev) & 0xffffffff) / (now - t_prev) / 1e6; c_prev, t_prev = c, now
    idx = rd(osm, 0x2000 + 0x1f10)
    t = max(int(open(z).read()) for z in zones) // 1000
    res = ''
    try:
        for l in open(dbg):
            if 'cpr_result_0' in l: res = l.split('=')[1].strip()
            if 'error_steps' in l: res += ' ' + l.strip().strip('[]')
    except OSError: pass
    kmsg.write('bigmon: idx=%d L=%d cc=%.0fMHz temp=%dC cpr %s\n' % (idx, L, mhz, t, res)); kmsg.flush()
    time.sleep(0.5)
