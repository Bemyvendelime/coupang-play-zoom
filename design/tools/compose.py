"""Compose the extension icon set from a liquid-metal glyph render.

usage: compose.py <glyph_render.png> <out_dir> [dark|light]

dark  = black tile, bright liquid glyph (default)
light = white tile, glyph inverted to glossy black
"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops

src, out = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else 'dark'
LIGHT = mode == 'light'
os.makedirs(out, exist_ok=True)
M = 1024          # master tile size
SS = 4            # supersample for masks


def squircle_mask(size, n=5.0):
    """Superellipse |x|^n + |y|^n <= 1 mask, antialiased."""
    big = size * SS
    m = Image.new('L', (big, big), 0)
    px = m.load()
    half = big / 2.0
    for y in range(big):
        v = abs((y + 0.5 - half) / half) ** n
        if v >= 1:
            continue
        xr = (1 - v) ** (1.0 / n) * half
        x0, x1 = int(round(half - xr)), int(round(half + xr))
        for x in range(max(0, x0), min(big, x1)):
            px[x, y] = 255
    return m.resize((size, size), Image.LANCZOS)


def tile(size):
    """Glassy tile with a soft top light and a hairline rim."""
    mask = squircle_mask(size)
    grad = Image.new('L', (1, size))
    for y in range(size):
        t = y / max(1, size - 1)
        if LIGHT:
            grad.putpixel((0, y), int(255 - 26 * t ** 1.4))
        else:
            grad.putpixel((0, y), int(34 * (1 - t) ** 1.6 + 4))
    g = grad.resize((size, size))
    blue = g if LIGHT else ImageChops.add(g, Image.new('L', (size, size), 3))
    base = Image.merge('RGBA', (g, g, blue, Image.new('L', (size, size), 255)))
    w = max(1, round(size / 256))
    inner = mask.filter(ImageFilter.MinFilter(2 * w + 1))
    rim = ImageChops.subtract(mask, inner)
    rim_color = (0, 0, 0, 0) if LIGHT else (255, 255, 255, 0)
    rim_layer = Image.new('RGBA', (size, size), rim_color)
    rim_layer.putalpha(rim.point(lambda a: int(a * (0.16 if LIGHT else 0.22))))
    base.alpha_composite(rim_layer)
    base.putalpha(mask)
    return base


def master(glyph_scale=0.88, gamma=0.85):
    t = tile(M)
    g = Image.open(src).convert('RGBA')
    gs = int(M * glyph_scale)
    g = g.resize((gs, gs), Image.LANCZOS)
    r_, g_, b_, a_ = g.split()
    if LIGHT:
        # glossy black: invert brightness only (hue kept, so the prismatic fringe
        # stays red/blue and the body goes neutral black), then push it darker
        y_, cb_, cr_ = Image.merge('RGB', (r_, g_, b_)).convert('YCbCr').split()
        y_ = y_.point([int(255 * ((255 - i) / 255.0) ** 1.55) for i in range(256)])
        soft = [int(128 + (i - 128) * 0.85) for i in range(256)]
        r_, g_, b_ = Image.merge('YCbCr', (y_, cb_.point(soft), cr_.point(soft))).convert('RGB').split()
    else:
        lut = [int(255 * (i / 255.0) ** gamma) for i in range(256)]
        r_, g_, b_ = (c.point(lut) for c in (r_, g_, b_))
    g = Image.merge('RGBA', (r_, g_, b_, a_))
    off = (M - gs) // 2
    layer = Image.new('RGBA', (M, M), (0, 0, 0, 0))
    # dark: soft glow so dark bands separate from the tile; light: soft drop shadow
    blur = a_.filter(ImageFilter.GaussianBlur(M * 0.02))
    if LIGHT:
        sh = Image.new('RGBA', (gs, gs), (0, 0, 0, 0))
        sh.putalpha(blur.point(lambda v: int(v * 0.30)))
        layer.alpha_composite(sh, (off, off + int(M * 0.018)))
    else:
        gl = Image.new('RGBA', (gs, gs), (190, 200, 230, 0))
        gl.putalpha(blur.point(lambda v: int(v * 0.28)))
        layer.alpha_composite(gl, (off, off))
    layer.alpha_composite(g, (off, off))
    mask = t.split()[3]
    layer.putalpha(ImageChops.multiply(layer.split()[3], mask))
    t.alpha_composite(layer)
    return t


def flat_glyph(size, weight=1.0):
    """Simplified bold glyph for 16/32 px: same silhouette, no ripple detail."""
    big = size * 8
    im = Image.new('L', (big, big), 0)
    d = ImageDraw.Draw(im)
    s = big / 1000.0

    def P(x, y):
        return (x * s, y * s)

    def stroke(pts, w):
        w = w * s * weight
        d.line([P(*p) for p in pts], fill=255, width=int(w), joint='curve')
        for x, y in pts:
            d.ellipse([x * s - w / 2, y * s - w / 2, x * s + w / 2, y * s + w / 2], fill=255)

    tri = [(395, 300), (395, 700), (700, 500)]
    d.polygon([P(*p) for p in tri], fill=255)
    stroke(tri + [tri[0]], 70)
    stroke([(225, 355), (100, 500), (225, 645)], 112)
    stroke([(790, 355), (915, 500), (790, 645)], 112)
    return im.resize((size, size), Image.LANCZOS)


def small(size):
    t = tile(size)
    g = flat_glyph(size, 1.0)
    gs = round(size * 0.92)
    g = g.resize((gs, gs), Image.LANCZOS)
    col = Image.new('RGBA', (gs, gs), (12, 12, 14, 255) if LIGHT else (244, 245, 250, 255))
    col.putalpha(g)
    off = (size - gs) // 2
    layer = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    layer.alpha_composite(col, (off, off))
    layer.putalpha(ImageChops.multiply(layer.split()[3], t.split()[3]))
    t.alpha_composite(layer)
    return t


m = master()
m.save(os.path.join(out, 'icon-master-1024.png'))

# 128: 96px artwork + 16px transparent padding (Chrome Web Store guidance)
i128 = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
i128.alpha_composite(m.resize((96, 96), Image.LANCZOS), (16, 16))
i128.save(os.path.join(out, 'icon128.png'))
# 48: extensions page, small padding
i48 = Image.new('RGBA', (48, 48), (0, 0, 0, 0))
i48.alpha_composite(m.resize((44, 44), Image.LANCZOS), (2, 2))
i48.save(os.path.join(out, 'icon48.png'))
small(32).save(os.path.join(out, 'icon32.png'))
small(16).save(os.path.join(out, 'icon16.png'))
print('ok', out, mode)
