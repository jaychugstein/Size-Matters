# The title's scissors (for CUT IT IN HALF): drawn level at 8x, turned, then shrunk to pixels so the blades stay smooth;
# the finger rings stamped on clean afterwards.
import numpy as np
from PIL import Image, ImageDraw
SS = 8
def make(angle=-18, W=27, H=19, thr=118):
    # drawn level (pointing right) at 8x on a roomy canvas, then turned and shrunk to pixels
    CW, CH = 40, 30; im = Image.new('L', (CW * SS, CH * SS), 0); d = ImageDraw.Draw(im)
    ox, oy = 8, 15
    S = lambda x, y: ((x + ox) * SS, (y + oy) * SS)
    P = (10.5, 0)
    for s in (-1, 1):
        d.polygon([S(*P), S(P[0] + .5, s * 2.3), S(16.0, s * 4.7), S(24.3, s * 5.3), S(P[0] + 1.5, -s * .5)], fill=255)
        d.polygon([S(P[0] + .8, -s * .2), S(P[0] + .8, s * 1.4), S(5.4, -s * 2.4), S(5.4, -s * 4.0)], fill=255)
    d.ellipse([S(P[0] - .45, -.45), S(P[0] + .45, .45)], fill=0)   # the screw
    im = im.rotate(angle, resample=Image.BICUBIC, center=S(P[0], 0))
    g = np.asarray(im.resize((CW, CH), Image.BOX)) >= thr
    import math
    RING = [".####.", "##..##", "#....#", "#....#", "##..##", ".####."]
    a = math.radians(-angle)
    for s in (-1, 1):                                    # the finger rings, stamped clean where they land after the turn
        dx, dy = 3.0 - P[0], -s * 4.5
        cx = P[0] + ox + dx * math.cos(a) - dy * math.sin(a); cy = oy + dx * math.sin(a) + dy * math.cos(a)
        x0, y0 = int(round(cx - 3)), int(round(cy - 3))
        for r, row in enumerate(RING):
            for c, ch in enumerate(row):
                if ch == '#': g[y0 + r, x0 + c] = True
                elif 0 < r < 5 and 0 < c < 5: g[y0 + r, x0 + c] = False
    ys, xs = np.nonzero(g); return g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
