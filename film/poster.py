"""The picture at the top of the README, made from two frames of the opening film: python film/poster.py stills docs/poster.jpg
The stills: opening.py -- s6 --scale 1.4 --samples 64 --out stills --frames 79, and s3 --scale 1.2 with frame 60."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S, out = sys.argv[1:3]; W, H = 1600, 840
F = lambda n, i=0: ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc', n, index=i)
men = Image.open(f'{S}/s6/0079.png').convert('RGB'); clk = Image.open(f'{S}/s3/0060.png').convert('RGB')
def place(im, x0, y0, x1, y1, box):  # part of a picture, in fractions, into a box of the poster
    w, h = im.size; c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))); bw = box[2] - box[0]; c = c.resize((bw, int(c.height * bw / c.width)), Image.LANCZOS)
    o = Image.new('RGB', (W, H), (3, 9, 8)); o.paste(c, box[:2]); return np.asarray(o, float), c.size
C, cs = place(clk, .02, 0, .97, 1, (-420, 0, 1080, 0)); M, ms = place(men, .19, 0, .86, 1, (560, 0, 1600, 0))
print(cs, ms); X = np.linspace(0, 1, W)[None, :, None]; Y = np.linspace(0, 1, H)[:, None, None]
st = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
a = st(X, .36, .52); P = C * 1.1 * (1 - a) + M * 1.28 * a
k = st(Y, .5, .755); P = P * (1 - k) + np.array([4, 13, 11]) * k; P *= 1 - .35 * st(abs(X - .5), .36, .5)
P = Image.fromarray(np.clip(P, 0, 255).astype(np.uint8))
sh = Image.new('L', (W, H)); ImageDraw.Draw(sh).text((W / 2, 672), 'The Obliging Witness', font=F(128), fill=255, anchor='mm')
P.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(P)
d.text((W / 2, 672), 'The Obliging Witness', font=F(128), fill=(242, 230, 207), anchor='mm')
d.line((W / 2 - 150, 748, W / 2 + 150, 748), fill=(138, 36, 51), width=3)
d.text((W / 2, 788), 'The clock has named the killer. Sherlock Holmes doubts the clock.', font=F(36, 2), fill=(244, 208, 111), anchor='mm')
P.save(out, quality=88, optimize=True, progressive=True)
