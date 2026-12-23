# 2560x1600 display test chart
from PIL import Image, ImageDraw, ImageFont
import sys
W, H = 2560, 1600
im = Image.new("RGB", (W, H), (40, 40, 40))
d = ImageDraw.Draw(im)
f = ImageFont.load_default(size=30)
fs = ImageFont.load_default(size=22)
M = 60  # margin
w = W - 2 * M

def label(y, t):
    d.text((M, y), t, fill=(255, 255, 255), font=f)

# 1. 32-step grey scale
y = 40; label(y, "32 grey steps (0..255)"); y += 40
for i in range(32):
    v = round(i * 255 / 31)
    x0 = M + i * w // 32; x1 = M + (i + 1) * w // 32
    d.rectangle([x0, y, x1 - 1, y + 150], fill=(v, v, v))
    d.text((x0 + 6, y + 155), str(v), fill=(200, 200, 200), font=fs)
y += 200

# 2. smooth ramps
for name, c in (("grey", (1, 1, 1)), ("red", (1, 0, 0)), ("green", (0, 1, 0)), ("blue", (0, 0, 1)),
                ("cyan", (0, 1, 1)), ("magenta", (1, 0, 1)), ("yellow", (1, 1, 0))):
    label(y, name + " ramp 0 -> 255"); y += 38
    for x in range(w):
        v = round(x * 255 / (w - 1))
        d.line([M + x, y, M + x, y + 70], fill=tuple(v * k for k in c))
    y += 82

# 3. near black / near white, primaries, gamma check
y += 10; label(y, "near black 0,2,4,8,12,16,24,32   |   near white 224,232,240,248,252,255   |   primaries   |   1px checker vs grey 128 / 186"); y += 40
x = M
for v in (0, 2, 4, 8, 12, 16, 24, 32):
    d.rectangle([x, y, x + 110, y + 170], fill=(v, v, v)); d.text((x + 8, y + 175), str(v), fill=(200, 200, 200), font=fs); x += 120
x += 40
for v in (224, 232, 240, 248, 252, 255):
    d.rectangle([x, y, x + 110, y + 170], fill=(v, v, v)); d.text((x + 8, y + 175), str(v), fill=(200, 200, 200), font=fs); x += 120
x += 40
for c in ((255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255)):
    d.rectangle([x, y, x + 110, y + 170], fill=c); x += 120
x += 40
for xx in range(x, x + 160):
    for yy in range(y, y + 170):
        v = 255 if (xx + yy) & 1 else 0
        im.putpixel((xx, yy), (v, v, v))
d.text((x + 8, y + 175), "checker", fill=(200, 200, 200), font=fs); x += 170
d.rectangle([x, y, x + 110, y + 170], fill=(128, 128, 128)); d.text((x + 8, y + 175), "128", fill=(200, 200, 200), font=fs); x += 120
d.rectangle([x, y, x + 110, y + 170], fill=(186, 186, 186)); d.text((x + 8, y + 175), "186", fill=(200, 200, 200), font=fs)
im.save(sys.argv[1])
