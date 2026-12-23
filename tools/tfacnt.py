#!/usr/bin/env python3
"""Dump an NXP TFA98xx container (.cnt): devices, profiles, register/bitfield items.

  tfacnt.py Tfa9896.cnt [tfa9896_tfafieldnames.h]

Layout from the 4.19 tfa98xx driver (inc/tfa98xx_parameters.h, src/tfa_container.c).
"""
import re, struct, sys

d = open(sys.argv[1], 'rb').read()
names = {}
if len(sys.argv) > 2:
    for m in re.finditer(r'TFA\w*?_BF_(\w+)\s*=\s*0x([0-9a-fA-F]+)', open(sys.argv[2]).read()):
        names.setdefault(int(m.group(2), 16), m.group(1))

TYPES = ['Device', 'Profile', 'Register', 'String', 'File', 'Patch', 'Marker', 'Mode',
         'SetInputSelect', 'SetOutputSelect', 'SetProgramConfig', 'SetLagW', 'SetGains',
         'SetvBatFactors', 'SetSensesCal', 'SetSensesDelay', 'Bitfield', 'Default', 'LiveData',
         'LiveDataString', 'Group', 'Cmd', 'SetMBDrc', 'Filter', 'NoInit', 'Features', 'CfMem',
         'SetFwkUseCase', 'SetVddpConfig']

def ptr(o):
    v = struct.unpack_from('<I', d, o)[0]
    return v & 0xffffff, v >> 24

def string(off):
    return d[off:d.index(b'\0', off)].decode(errors='replace')

def item(off, t):
    tn = TYPES[t] if t < len(TYPES) else 'type%d' % t
    if tn == 'Register':
        a, v, m = struct.unpack_from('<BHH', d, off)
        return 'reg 0x%02x = 0x%04x mask 0x%04x' % (a, v, m)
    if tn == 'Bitfield':
        v, f = struct.unpack_from('<HH', d, off)
        return 'bf %s (0x%04x: reg 0x%02x bits %d..%d) = %d' % (
            names.get(f, '?'), f, f >> 8, (f >> 4) & 15, ((f >> 4) & 15) + (f & 15), v)
    if tn in ('File', 'Patch'):
        no, _ = ptr(off)
        return '%s %s (%d bytes)' % (tn.lower(), string(no), struct.unpack_from('<I', d, off + 4)[0])
    if tn == 'String':
        return 'string %s' % string(off)
    if tn == 'Mode':
        return 'mode %d' % struct.unpack_from('<i', d, off)[0]
    return tn

hdr = struct.unpack_from('<2s2s2sIIH8s8s8sHHH', d, 0)
print('container %s%s%s customer=%s app=%s type=%s ndev=%d nprof=%d' % (
    hdr[0].decode(), hdr[1].decode(), hdr[2].decode(), hdr[6].rstrip(b'\0').decode(),
    hdr[7].rstrip(b'\0').decode(), hdr[8].rstrip(b'\0').decode(), hdr[9], hdr[10]))
def profile(off):
    w = struct.unpack_from('<I', d, off)[0]
    no, _ = ptr(off + 4)
    print('    profile %s (group %d)' % (string(no), (w >> 8) & 0xff))
    for j in range((w & 0xff) - 1):
        o, tt = ptr(off + 8 + 4 * j)
        print('      ' + item(o, tt))

for i in range(hdr[9]):
    off, t = ptr(46 + 4 * i)
    ln, bus, dev, func, devid = struct.unpack_from('<BBBBI', d, off)
    no, _ = ptr(off + 8)
    print('\ndevice %s i2c 0x%02x' % (string(no), dev))
    for j in range(ln):
        o, tt = ptr(off + 12 + 4 * j)
        if tt == 1:
            profile(o)
        else:
            print('    ' + item(o, tt))
