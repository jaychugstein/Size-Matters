#!/usr/bin/env python3
# Preview sheet: python3 preview.py out.png first last [size] -- things first..last (by number) at size pixels, in all 3 tilts,
# 3x zoom, with each thing's name under it. (Only for looking at the art.)
import sys, numpy as np
from PIL import Image, ImageDraw
import make_art as M

out, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); size = int(sys.argv[4]) if len(sys.argv) > 4 else 600
ks = list(range(a, min(b, M.NSH - 1) + 1)); cols = 4
S = Image.new('L', (cols * 3 * 60 + 8, ((len(ks) + cols - 1) // cols) * 56 + 4), 70); D = ImageDraw.Draw(S)
for i, k in enumerate(ks):
    for v in range(3):
        m = M.make(k, v, size, 52, 38)
        x, y = (i % cols) * 180 + v * 60 + 4, (i // cols) * 56 + 2
        bg = Image.new('L', (58, 44), 0)
        if m is not None: bg.paste(Image.fromarray((m * 255).astype('uint8')), ((58 - m.shape[1]) // 2, (44 - m.shape[0]) // 2))
        S.paste(bg, (x, y))
    D.text(((i % cols) * 180 + 4, (i // cols) * 56 + 46), '%d %s' % (k, M.SHAPES[k][0]), fill=255)
S.resize((S.width * 3, S.height * 3), Image.NEAREST).save(out)
