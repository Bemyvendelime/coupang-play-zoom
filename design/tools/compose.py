"""Compose the extension icon set from a liquid-metal glyph render.

usage: compose.py <glyph_render.png> <out_dir>
"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops

src, out = sys.argv[1], sys.argv[2]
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
    """Black glassy tile with a soft top light and a hairline rim."""
    mask = squircle_mask(size)
    base = Image.new('RGBA', (size, size), (0, 0, 0, 255))
    # top-to-bottom charcoal -> black
    grad = Image.new('L', (1, size))
    for y in range(size):
        t = y / max(1, size - 1)
        grad.putpixel((0, y), int(34 * (1 - t) ** 1.6 + 4))
    g = grad.resize((size, size))
    base = Image.merge('RGBA', (g, g, ImageChops.add(g, Image.new('L', (size, size), 3)), Image.new('L', (size, size), 255)))
    # hairline rim: mask minus eroded mask
    w = max(1, round(size / 256))
    inner = mask.filter(ImageFilter.MinFilter(2 * w + 1))
    rim = ImageChops.subtract(mask, inner)
    rim_layer = Image.new('RGBA', (size, size), (255, 255, 255, 0))
    rim_layer.putalpha(rim.point(lambda a: int(a * 0.22)))
    base.alpha_composite(rim_layer)
    base.putalpha(mask)
    return base


def master(glyph_scale=0.88, gamma=0.85):
    t = tile(M)
    g = Image.open(src).convert('RGBA')
    gs = int(M * glyph_scale)
    g = g.resize((gs, gs), Image.LANCZOS)
    lut = [int(255 * (i / 255.0) ** gamma) for i in range(256)]
    r_, g_, b_, a_ = g.split()
    g = Image.merge('RGBA', (r_.point(lut), g_.point(lut), b_.point(lut), a_))
    # soft glow under the metal so dark bands still separate from the tile
    glow = Image.new('RGBA', (M, M), (0, 0, 0, 0))
    a = g.split()[3].filter(ImageFilter.GaussianBlur(M * 0.02))
    gl = Image.new('RGBA', (gs, gs), (190, 200, 230, 0))
    gl.putalpha(a.point(lambda v: int(v * 0.28)))
    off = (M - gs) // 2
    glow.alpha_composite(gl, (off, off))
    layer = Image.new('RGBA', (M, M), (0, 0, 0, 0))
    layer.alpha_composite(glow)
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
    col = Image.new('RGBA', (gs, gs), (244, 245, 250, 255))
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

# preview sheet: light and dark toolbars, real size + enlarged
W, H = 1500, 760
sheet = Image.new('RGB', (W, H), (255, 255, 255))
d = ImageDraw.Draw(sheet)
d.rectangle([0, H // 2, W, H], fill=(32, 33, 36))
for row, bg in enumerate([(255, 255, 255), (32, 33, 36)]):
    y0 = row * (H // 2) + 20
    big = m.resize((340, 340), Image.LANCZOS)
    sheet.paste(big, (20, y0), big)
    x = 400
    for name, zoom in (('icon128.png', 2), ('icon48.png', 4), ('icon32.png', 6), ('icon16.png', 10)):
        im = Image.open(os.path.join(out, name))
        z = im.resize((im.width * zoom, im.height * zoom), Image.NEAREST)
        sheet.paste(z, (x, y0), z)
        sheet.paste(im, (x, y0 + 270), im)
        x += z.width + 30
sheet.save(os.path.join(out, 'preview.png'))
print('ok', out)
