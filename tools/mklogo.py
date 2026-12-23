#!/usr/bin/env python3
"""uniLoader boot logo: any image -> raw logo (u32 w, u32 h, BGRA rows).

  mklogo.py out/logo [image] [--max WxH]

Without an image a text placeholder is drawn. The framebuffer is
2560x1600 landscape (as KDE shows it); the logo is centered on black,
transparent pixels become black.
"""
import argparse
import struct

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('image', nargs='?')
ap.add_argument('--max', default='2560x1600', help='fit inside WxH')
a = ap.parse_args()
mw, mh = map(int, a.max.split('x'))

if a.image:
    im = Image.open(a.image).convert('RGBA')
    im.thumbnail((mw, mh), Image.LANCZOS)
else:
    font = '/usr/share/fonts/noto/NotoSans-Bold.ttf'
    big, small = ImageFont.truetype(font, 120), ImageFont.truetype(font, 56)
    im = Image.new('RGBA', (1400, 360))
    d = ImageDraw.Draw(im)
    d.text((700, 120), 'Galaxy Tab S4', font=big, fill='white', anchor='mm')
    d.text((700, 270), 'mainline Linux', font=small, fill=(23, 147, 209), anchor='mm')

bg = Image.new('RGBA', im.size, 'black')
im = Image.alpha_composite(bg, im)
r, g, b, _ = im.split()
raw = Image.merge('RGBA', (b, g, r, Image.new('L', im.size, 255))).tobytes()
with open(a.out, 'wb') as f:
    f.write(struct.pack('<II', *im.size) + raw)
print('%s: %dx%d, %d bytes' % (a.out, im.size[0], im.size[1], 8 + len(raw)))
