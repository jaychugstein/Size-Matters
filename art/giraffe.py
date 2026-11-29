# Stretch the giraffe, who explains the game: a hand-drawn head facing right, the neck running down out of the bottom of
# the screen. White on the black screen. stretch(mouth, blink) gives one frame, 46 x 64 (the screen's left side).
import numpy as np, math, random
import scipy.ndimage as nd
W, H = 46, 64
yy, xx = np.mgrid[:H, :W].astype(float)
def ell(cx, cy, rx, ry, a=0):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); x, y = xx - cx, yy - cy
    return ((x * c + y * s) / rx) ** 2 + ((-x * s + y * c) / ry) ** 2 <= 1
def poly(pts):
    n = len(pts); inside = np.zeros((H, W), bool)
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        cond = ((y1 > yy) != (y2 > yy)) & (xx < (x2 - x1) * (yy - y1) / (y2 - y1 + 1e-9) + x1)
        inside ^= cond
    return inside
def seg(x1, y1, x2, y2, r):
    dx, dy = x2 - x1, y2 - y1; t = np.clip(((xx - x1) * dx + (yy - y1) * dy) / (dx * dx + dy * dy), 0, 1)
    return (xx - x1 - t * dx) ** 2 + (yy - y1 - t * dy) ** 2 <= r * r

HEAD = [
"...............XXX...XXX..................",
"..............XXXXX.XXXXX.................",
"...............XXX...XXX..................",
"................X.....X...................",
"................X.....X...................",
"..XXXXX......XXXXXXXXXXXX.................",
".XXXXXXXXX.XXXXXXXXXXXXXXXX...............",
"..XXXXXXXXXXXXXXXXXXXXXXXXXX.............",
".....XXXXXXXXXXXXXXXXXXXXXXXXXX...........",
".......XXXXXXXXXXXXXXXXXXXXXXXXXX.........",
".........XXXXXXXXXXXXXXXXXXXXXXXXXX.......",
"..........XXXXXXXXXXXXXXXXXXXXXXXXXXX.....",
"..........XXXXXXXXXXXXXXXXXXXXXXXXXXXX....",
"..........XXXXXXXXXXXXXXXXXXXXXXXXXXXXX...",
"..........XXXXXXXXXXXXXXXXXXXXXXXXXXXXX...",
"...........XXXXXXXXXXXXXXXXXXXXXXXXXXXX...",
"...........XXXXXXXXXXXXXXXXXXXXXXXXXXXX...",
"...........XXXXXXXXXXXXXXXXXXXXXXXXXXX....",
"............XXXXXXXXXXXXXXXXXXXXXXXXXX....",
"............XXXXXXXXXXXXXXXXXXXXXXXXX.....",
"............XXXXXXXXXXXXXXXXXXXXXXX.......",
"............XXXXXXXXXXXXXX................",
]
def put(img, pts, v):
    for y, x in pts: img[y, x] = v
def rows(y, x0, x1): return [(y, x) for x in range(x0, x1 + 1)]

def body():
    neck = poly([(12, 18), (25, 19), (26, 64), (5, 64)])
    img = neck.copy()
    rng = random.Random(4); seeds = []
    for y in range(20, 70, 7):
        for x in range(4, 30, 7): seeds.append((x + rng.uniform(-2, 2) + (3 if (y // 7) % 2 else 0), y + rng.uniform(-2, 2)))
    d = np.stack([np.hypot(xx - sx, yy - sy) for sx, sy in seeds]); d.sort(0)
    img &= ~((d[1] - d[0] > 1.6) & neck & nd.binary_erosion(neck, np.ones((3, 3))) & (yy > 24))
    for y in range(18, 64):
        x = int(round(12 + (5 - 12) * (y - 18) / 46)); img[y, x] = False
        if y % 3 != 0: img[y, x - 1] = True
        if y % 3 == 1: img[y, x - 2] = True
    return img

def stretch(mouth=False, blink=False):
    img = body()
    for y, r in enumerate(HEAD):
        for x, c in enumerate(r):
            if c == 'X': img[y + 1, x] = True
    Y = 1                                                       # (the head starts a row down)
    put(img, rows(6 + Y, 4, 7), False)                          # inner ear
    put(img, [(12 + Y, 36), (12 + Y, 37), (13 + Y, 37)], False) # nostril
    # eye
    if blink:
        put(img, rows(9 + Y, 21, 26), False); put(img, [(10 + Y, 22), (10 + Y, 24), (10 + Y, 26)], False)        # (closed: a lid line, lashes under)
    else:
        put(img, rows(7 + Y, 22, 25) + rows(8 + Y, 21, 26) + rows(9 + Y, 21, 26) + rows(10 + Y, 21, 26) + rows(11 + Y, 22, 25), False)
        put(img, [(8 + Y, 22), (8 + Y, 23), (9 + Y, 22)], True)                       # the glint
        put(img, [(6 + Y, 26), (5 + Y, 27)], False)                                   # a lash
    # mouth
    if mouth:
        put(img, rows(16 + Y, 28, 35) + rows(17 + Y, 28, 35) + rows(18 + Y, 29, 34), False)
        put(img, rows(19 + Y, 27, 35) + rows(20 + Y, 28, 34), True)                   # the chin, dropped
        put(img, [(16 + Y, 36)], False)
    else:
        put(img, rows(17 + Y, 28, 34) + [(16 + Y, 35), (15 + Y, 36), (16 + Y, 27)], False)
    return img

if __name__ == '__main__':                                 # (a preview: python3 giraffe.py out.png)
    import sys
    from PIL import Image
    fr = [stretch(), stretch(True), stretch(False, True)]
    Wd = np.zeros((H, (W + 4) * 3), bool)
    for i, f in enumerate(fr): Wd[:, i * (W + 4):i * (W + 4) + W] = f
    Image.fromarray((Wd * 255).astype('uint8')).resize((Wd.shape[1] * 5, H * 5), 0).save(sys.argv[1])
