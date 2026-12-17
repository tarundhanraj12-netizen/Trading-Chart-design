# Market Desk app icon: the app's own "M" mark (top-left logo in app/market-desk.html, viewBox 0 0 30 30)
# on a dark navy tile in the app's dark theme (#05090E). Draws at 4x, saves 1024 px.
import sys
from PIL import Image, ImageDraw, ImageFilter
S = 4096
def px(v): return int(v * S / 1024)
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([px(100), px(112), px(924), px(936)], radius=px(185), fill=(0, 0, 0, 110))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(px(18))))
tile = Image.new("RGBA", (S, S)); td = ImageDraw.Draw(tile)
top, bot = (22, 36, 58), (5, 9, 14)
for y in range(S):
    t = y / S; td.line([(0, y), (S, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).rounded_rectangle([px(100), px(100), px(924), px(924)], radius=px(185), fill=255)
img.paste(tile, (0, 0), mask)
edge = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(edge).rounded_rectangle([px(100), px(100), px(924), px(924)], radius=px(185), outline=(255, 255, 255, 26), width=px(4))
img.alpha_composite(edge)
# the logo's paths, in its 30x30 viewBox
STROKES = [[(3, 24), (9.5, 6), (14.5, 6), (8, 24)], [(12, 24), (18.5, 6), (23.5, 6), (17, 24)]]
TRI = [(21, 24), (25.5, 11.5), (28, 24)]
k = 22.4  # viewBox units -> 1024 px
cx, cy = 15.5, 15.0
def P(pts): return [(px(512 + (x - cx) * k), px(512 + (y - cy) * k)) for x, y in pts]
# gradient #3AA8FF -> #1663D6, top-left to bottom-right over the two strokes' box (x 3..23.5, y 6..24)
x0, y0 = P([(3, 6)])[0]; x1, y1 = P([(23.5, 24)])[0]
a, b = (0x3A, 0xA8, 0xFF), (0x16, 0x63, 0xD6)
w, h = x1 - x0, y1 - y0
import numpy as np
X, Y = np.meshgrid(np.arange(S, dtype=np.float32), np.arange(S, dtype=np.float32))
t = np.clip(((X - x0) / w + (Y - y0) / h) / 2, 0, 1)
arr = np.zeros((S, S, 4), np.uint8)
for c in range(3): arr[..., c] = (a[c] + (b[c] - a[c]) * t).astype(np.uint8)
arr[..., 3] = 255
g = Image.fromarray(arr, "RGBA")
m = Image.new("L", (S, S), 0); md = ImageDraw.Draw(m)
for s in STROKES: md.polygon(P(s), fill=255)
img.paste(g, (0, 0), m)
tri = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(tri).polygon(P(TRI), fill=(0x22, 0x9A, 0xFA, int(255 * 0.55)))
img.alpha_composite(tri)
img.resize((1024, 1024), Image.LANCZOS).save(sys.argv[1])
