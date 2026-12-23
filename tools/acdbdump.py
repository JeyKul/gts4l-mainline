#!/usr/bin/env python3
"""Dump Qualcomm ACDB (QCMSNDDB/AVDB) per-device ADSP parameters.

  acdbdump.py Speaker_cal.acdb DEVID [APPTYPE] [--raw OUTDIR]

LUT rows: ACGI (dev, rate, app, cdft, cdot), ACGD (dev, app, volidx, cdft, cdot).
CDFT/CDOT are [u32 count][...] blocks addressed by byte offset; CDOT entries are
byte offsets into DATAPOOL ([u32 size][data]).
"""
import struct, sys, os

d = open(sys.argv[1], 'rb').read()
dev = int(sys.argv[2]); app = int(sys.argv[3], 0) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 0x11130
raw = sys.argv[sys.argv.index('--raw') + 1] if '--raw' in sys.argv else None
ch = {}; off = 0x20
while off + 12 <= len(d):
    tag = d[off:off + 8].decode(); ln = struct.unpack_from('<I', d, off + 8)[0]
    ch[tag] = d[off + 12: off + 12 + ln]; off += 12 + ln
pool = ch['DATAPOOL']

def block(tab, o, w):
    n = struct.unpack_from('<I', tab, o)[0]
    return [struct.unpack_from('<%dI' % w, tab, o + 4 + 4 * w * i) for i in range(n)]

def resolve(pfx, cdft, cdot):
    mp = block(ch[pfx + 'CDFT'], cdft, 2); dp = block(ch[pfx + 'CDOT'], cdot, 1)
    out = []
    for (m, p), (po,) in zip(mp, dp):
        sz = struct.unpack_from('<I', pool, po)[0]
        out.append((m, p, pool[po + 4: po + 4 + sz]))
    return out

def rows(t, w=5):
    b = ch[t]; n = struct.unpack_from('<I', b, 0)[0]
    return [struct.unpack_from('<%dI' % w, b, 4 + 4 * w * i) for i in range(n)]

for r in rows('ACGILUT0'):
    if r[0] == dev and r[2] == app:
        print('ACGI dev %d rate %d app %#x' % (r[0], r[1], r[2]))
        for m, p, data in resolve('ACGI', r[3], r[4]):
            print('  %08x/%08x %4d bytes: %s' % (m, p, len(data), data[:32].hex()))
            if raw:
                os.makedirs(raw, exist_ok=True)
                open('%s/acgi_%d_%08x_%08x.bin' % (raw, r[1], m, p), 'wb').write(data)
seen = {}
for r in rows('ACGDLUT0'):
    if r[0] == dev and r[1] == app:
        for m, p, data in resolve('ACGD', r[3], r[4]):
            seen.setdefault((m, p, data), []).append(r[2])
            if raw:
                open('%s/acgd_v%02d_%08x_%08x.bin' % (raw, r[2], m, p), 'wb').write(data)
for (m, p, data), vols in seen.items():
    print('ACGD vol %s: %08x/%08x %d bytes: %s' % (vols, m, p, len(data), data[:24].hex()))
