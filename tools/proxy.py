#!/usr/bin/env python3
"""Minimal HTTP/HTTPS (CONNECT) proxy so the tablet reaches the internet over USB
without root on the host. Usage: proxy.py [bind] [port]"""
import socket, sys, threading, select
from urllib.parse import urlsplit

BIND = sys.argv[1] if len(sys.argv) > 1 else '172.16.43.2'
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 3128

def pipe(a, b):
    socks = [a, b]
    try:
        while True:
            r, _, _ = select.select(socks, [], [], 300)
            if not r:
                return
            for s in r:
                d = s.recv(65536)
                if not d:
                    return
                (b if s is a else a).sendall(d)
    except OSError:
        pass
    finally:
        a.close(); b.close()

def handle(c):
    try:
        data = b''
        while b'\r\n\r\n' not in data:
            d = c.recv(65536)
            if not d:
                c.close(); return
            data += d
        head, rest = data.split(b'\r\n\r\n', 1)
        lines = head.split(b'\r\n')
        method, target, ver = lines[0].split(b' ', 2)
        if method == b'CONNECT':
            host, port = target.decode().rsplit(':', 1)
            u = socket.create_connection((host, int(port)), 20)
            c.sendall(b'HTTP/1.1 200 Connection established\r\n\r\n')
            if rest:
                u.sendall(rest)
        else:
            sp = urlsplit(target.decode())
            u = socket.create_connection((sp.hostname, sp.port or 80), 20)
            path = (sp.path or '/') + ('?' + sp.query if sp.query else '')
            hdrs = [l for l in lines[1:] if not l.lower().startswith((b'proxy-connection', b'connection'))]
            u.sendall(b' '.join([method, path.encode(), ver]) + b'\r\n' + b'\r\n'.join(hdrs) +
                      b'\r\nConnection: close\r\n\r\n' + rest)
        pipe(c, u)
    except Exception:
        c.close()

s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind((BIND, PORT)); s.listen(64)
while True:
    c, _ = s.accept()
    threading.Thread(target=handle, args=(c,), daemon=True).start()
