#!/usr/bin/env python3
"""Merge the Arch Linux ARM tarball, our overlay and kernel modules into one
tar owned by root, for mke2fs -d (no root needed on the build host).
Usage: mkroot.py ALARM.tar.gz OVERLAY_DIR MODULES_DIR(lib/modules) OUT.tar"""
import os, sys, tarfile

alarm, overlay, modules, out = sys.argv[1:5]

def norm(n):
    n = n[2:] if n.startswith('./') else n
    return n.rstrip('/')

def add_tree(t, src, dst, names):
    for root, dirs, files in os.walk(src):
        dirs.sort()
        rel = os.path.relpath(root, src)
        for n in [''] + sorted(files) + [d for d in dirs if os.path.islink(os.path.join(root, d))]:
            p = os.path.join(root, n) if n else root
            arc = norm(os.path.normpath(os.path.join(dst, rel, n)))
            if arc in ('', '.') or arc in names:
                continue
            ti = t.gettarinfo(p, arc)
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = 'root'
            if ti.isdir():
                ti.mode = 0o700 if arc.endswith(('root', '.ssh')) else 0o755
            elif ti.isreg():
                ti.mode = 0o600 if arc.endswith('authorized_keys') else (0o755 if ti.mode & 0o100 else 0o644)
            names.add(arc)
            if ti.isreg():
                with open(p, 'rb') as f:
                    t.addfile(ti, f)
            else:
                t.addfile(ti)

def planned(src, dst):
    out = set()
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        for n in files + [d for d in dirs if os.path.islink(os.path.join(root, d))]:
            out.add(norm(os.path.normpath(os.path.join(dst, rel, n))))
    return out

# Parents must come first for mke2fs: the tarball, then our files replacing its own
ours = planned(overlay, '.') | planned(modules, 'usr/lib/modules')
with tarfile.open(out, 'w', format=tarfile.PAX_FORMAT) as t:
    names = set()
    with tarfile.open(alarm, 'r|gz') as a:
        for m in a:
            n = norm(m.name)
            if n in ours or n in names or n in ('', '.'):
                continue
            names.add(n)
            m.name = n
            t.addfile(m, a.extractfile(m) if m.isreg() else None)
    add_tree(t, overlay, '.', names)
    add_tree(t, modules, 'usr/lib/modules', names)
print('entries', len(names))
