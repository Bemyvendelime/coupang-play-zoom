"""Comparison sheet of icon candidates: big master + real-size 128/48/32/16 on light and dark toolbars.

usage: compare.py <out.png> <label>=<set_dir> ...
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
sets = [a.split('=', 1) for a in sys.argv[2:]]
try:
    font = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 30)
    small = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 18)
except Exception:
    font = small = ImageFont.load_default()

CW, H = 460, 760
sheet = Image.new('RGB', (CW * len(sets), H), (245, 245, 247))
d = ImageDraw.Draw(sheet)
for i, (label, path) in enumerate(sets):
    x = i * CW
    d.text((x + 30, 22), label, fill=(20, 20, 22), font=font)
    m = Image.open(os.path.join(path, 'icon-master-1024.png')).resize((400, 400), Image.LANCZOS)
    sheet.paste(m, (x + 30, 76), m)
    for row, (bg, fg, name) in enumerate([((255, 255, 255), (60, 60, 60), '밝은 툴바'), ((32, 33, 36), (220, 220, 220), '어두운 툴바')]):
        y = 500 + row * 128
        d.rectangle([x + 30, y, x + 430, y + 112], fill=bg)
        d.text((x + 40, y + 6), name, fill=fg, font=small)
        cx = x + 44
        for n in ('icon128.png', 'icon48.png', 'icon32.png', 'icon16.png'):
            im = Image.open(os.path.join(path, n))
            if n == 'icon128.png':
                im = im.resize((76, 76), Image.LANCZOS)
            sheet.paste(im, (cx, y + 32 + (76 - im.height) // 2), im)
            cx += im.width + 28
sheet.save(out)
print(out)
