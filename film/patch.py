"""Lay newly rendered mouths (opening.py --mouths) over the frames of the film: python film/patch.py patches old_frames new_frames [shot ...]"""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter
P, A, B = sys.argv[1:4]
for s in sys.argv[4:] or sorted(os.listdir(P)):
    n = 0; far = 0
    for j in sorted(x for x in os.listdir(f'{P}/{s}') if x.endswith('.json')):
        k = j[:-5]; a = Image.open(f'{A}/{s}/{k}.png').convert('RGB'); b = Image.open(f'{P}/{s}/{k}.png').convert('RGB'); W, H = a.size; m = Image.new('L', a.size); e = int(W * .008) + 2
        for x0, y0, x1, y1 in json.load(open(f'{P}/{s}/{j}')):
            box = [0 if x0 <= 0 else int(x0 * W) + e, 0 if y1 >= 1 else int((1 - y1) * H) + e, W if x1 >= 1 else int(x1 * W) - e, H if y0 <= 0 else int((1 - y0) * H) - e]; m.paste(255, box)
            if box[1] > 0: r = (box[0] + 2, box[1], box[2] - 2, box[1] + 4); far = max(far, np.abs(np.asarray(a.crop(r), float) - np.asarray(b.crop(r), float)).mean())
        a.paste(b, (0, 0), m.filter(ImageFilter.GaussianBlur(e * .4))); a.save(f'{B}/{s}/{k}.png'); n += 1
    print(s, n, 'frames, largest difference at an edge', round(float(far), 2), 'of 255')
