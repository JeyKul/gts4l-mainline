#!/usr/bin/env python3
"""Host side of gts4l-kmsg-forward: append the tablet's kernel log to a file.

  kmsg-listen.py [logfile]   (default /mnt/builddrive/gts4l/kmsg.log)
"""
import socket, sys, time

out = open(sys.argv[1] if len(sys.argv) > 1 else '/mnt/builddrive/gts4l/kmsg.log', 'ab', buffering=0)
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('', 6666))  # any address: usb0 disappears during tablet resets
while True:
    d = s.recv(65536)
    out.write(time.strftime('%H:%M:%S ').encode() + d.rstrip(b'\n') + b'\n')
