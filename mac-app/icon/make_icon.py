# Market Desk app icon: dark navy tile, a blue zone box and three candles (theme blue #229AFA on #05090E).
import sys
from PIL import Image, ImageDraw, ImageFilter
S = 4096  # draw at 4x, scale down to 1024
def px(v): return int(v * S / 1024)
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
# shadow
sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
d.rounded_rectangle([px(100), px(112), px(924), px(936)], radius=px(185), fill=(0, 0, 0, 110))
sh = sh.filter(ImageFilter.GaussianBlur(px(18))); img.alpha_composite(sh)
# tile with vertical gradient
tile = Image.new("RGBA", (S, S)); td = ImageDraw.Draw(tile)
top, bot = (22, 36, 58), (5, 9, 14)
for y in range(S):
    t = y / S; td.line([(0, y), (S, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).rounded_rectangle([px(100), px(100), px(924), px(924)], radius=px(185), fill=255)
img.paste(tile, (0, 0), mask)
def layer(fn):
    L = Image.new("RGBA", (S, S), (0, 0, 0, 0)); fn(ImageDraw.Draw(L)); img.alpha_composite(L)
blue = (34, 154, 250)
# thin inner edge
layer(lambda q: q.rounded_rectangle([px(100), px(100), px(924), px(924)], radius=px(185), outline=(255, 255, 255, 26), width=px(4)))
# zone box (his rectangle on the chart)
layer(lambda q: q.rectangle([px(210), px(560), px(814), px(680)], fill=blue + (56,)))
layer(lambda q: q.rectangle([px(210), px(560), px(814), px(680)], outline=blue + (190,), width=px(6)))
d = ImageDraw.Draw(img)
# candles: (x, wick top, body top, body bottom, wick bottom, up?)
C = [(330, 560, 600, 720, 760, False), (512, 330, 400, 620, 700, True), (694, 210, 260, 450, 510, True)]
for x, wt, bt, bb, wb, up in C:
    col = (240, 244, 250, 255) if not up else blue + (255,)
    d.rectangle([px(x - 9), px(wt), px(x + 9), px(wb)], fill=col)
    d.rounded_rectangle([px(x - 56), px(bt), px(x + 56), px(bb)], radius=px(14), fill=col)
out = img.resize((1024, 1024), Image.LANCZOS)
out.save(sys.argv[1])
