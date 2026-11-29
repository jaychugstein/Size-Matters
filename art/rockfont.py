# Rock-style title lettering, drawn by hand: chunky, lumpy letters with cracks, and a solid stone side dropping to the
# lower right (kept apart from the face by a black seam), like the ROCK lettering the title is modelled on.
# X = stone, c = a crack (black, inside the stone), . = nothing.
import numpy as np
import scipy.ndimage as nd

ROCK = {
'S': ['...XXXXXX....', '.XXXXXXXXXX..', 'XXXXcXXXXXXX.', 'XXXXX...XXXX.', 'XXXXX.....X..', 'XXXXXXX......', '.XXXXXXcXX...', '..XXXXXXXXXX.', '......XXXXXXX', '.X.......XXXX', 'XXX.....XXXXX', 'XXXXXXXXXXXXX', '.XXXXXXXXXXX.', '...XXXXXXX...'],
'I': ['.XXXX.', 'XXXXXX', 'XXXXXX', 'XXcXXX', 'XXXcXX', 'XXXXXX', 'XXXXXX', 'XXXXXX', 'XXXXXX', 'XXXXXX', 'XXXXXX', 'XXXXXX', 'XXXXXX', '.XXXX.'],
'Z': ['XXXXXXXXXXXX.', 'XXXXXcXXXXXXX', 'XXXXXXcXXXXX.', '......XXXXX..', '.....XXXXX...', '....XXXXX....', '...XXXXX.....', '..XXXXX......', '.XXXXX.......', 'XXXXX........', 'XXXXXXXXXXXX.', 'XXXXXXXXXXXXX', '.XXXXXXXXXXXX', '..XXXXXXXXXX.'],
'E': ['.XXXXXXXXXX.', 'XXXXXXXcXXXX', 'XXXXXXXXcXX.', 'XXXXX.......', 'XXXXX.......', 'XXXXXXXXX...', 'XXXXXXXXXX..', 'XXXXXXXXX...', 'XXXXX.......', 'XXXXX.......', 'XXXXXX......', 'XXXXXXXXXXXX', 'XXXXXXXXXXXX', '.XXXXXXXXXX.'],
'M': ['.XXX.......XXX.', 'XXXXX.....XXXXX', 'XXXXXX...XXXXXX', 'XXXXXXX.XXXXXXX', 'XXXXXXXXXXXXXXX', 'XXXX.XXXXX.XXXX', 'XXXX..XXX..XXXX', 'XXXX...X...XXXX', 'XXcX.......XXXX', 'XXXc.......XXXX', 'XXXX.......XXXX', 'XXXXX.....XXXXX', 'XXXXX.....XXXXX', '.XXX.......XXX.'],
'A': ['....XXXXX.....', '...XXXXXXX....', '..XXXXcXXXX...', '.XXXXX.XXXXX..', '.XXXX...XXXX..', 'XXXXX...XXXXX.', 'XXXX.....XXXX.', 'XXXXXXXXXXXXX.', 'XXXXXXXcXXXXXX', 'XXXXXXXXXXXXXX', 'XXXX......XXXX', 'XXXX......XXXX', 'XXXXX....XXXXX', '.XXX......XXX.'],
'T': ['XXXXXXXXXXXXXXXX.', 'XXXXXcXXXXXXXXXXX', 'XXXXXXcXXXXXXXXXX', '.XXXXXXXXXXXXXXX.', '......XXXXX......', '......XXXXX......', '......XXXXX......', '......XXXXX......', '......XXXXX......', '......XXXXX......', '......XXXXX......', '......XXXXXX.....', '.....XXXXXXX.....', '......XXXXX......'],
'R': ['XXXXXXXXXX...', 'XXXXXXXXXXXX.', 'XXXXXXXcXXXXX', 'XXXX....XXXXX', 'XXXX.....XXXX', 'XXXX....XXXXX', 'XXXXXXXXXXXX.', 'XXXXXcXXXXX..', 'XXXXXXXXXXX..', 'XXXX..XXXXX..', 'XXXX...XXXXX.', 'XXXX....XXXXX', 'XXXXX....XXXX', '.XXX......XX.'],
}

def tuck(a, b):                  # how far letter b can slide left into letter a, keeping the faces 2 columns apart in every row and its neighbours
    wa = len(a[0]); R = [max([i for i, c in enumerate(r) if c != '.'], default=-99) for r in a]
    L = [min([i for i, c in enumerate(r) if c != '.'], default=99) for r in b]
    gap = min(wa + 1 + L[j] - R[i] for i in range(len(a)) for j in range(max(0, i - 1), min(len(b), i + 2)))
    return max(0, gap - 2)

def word(text, gap=1, seed=5):
    """the word in ROCK-style letters for a WHITE background: white faces, a black outline, black cracks and a solid black
    drop shadow down and to the right. Returns (lit, used): lit = white pixels, used = the pixels the word covers."""
    gl = [ROCK[c] for c in text]; H = 14
    xs = [1]                                               # where each letter goes: tucked in after an A (so a T sits under nothing but air)
    for i in range(1, len(gl)):
        x = xs[-1] + len(gl[i - 1][0]) + gap
        if text[i - 1] == 'A': x -= tuck(gl[i - 1], gl[i])
        xs.append(x)
    Wd = xs[-1] + len(gl[-1][0])
    F = np.zeros((H + 6, Wd + 6), bool); K = np.zeros_like(F)
    for x, g in zip(xs, gl):
        for y, row in enumerate(g):
            for i, ch in enumerate(row):
                if ch in 'Xc': F[y + 1, x + i] = True
                if ch == 'c': K[y + 1, x + i] = True
    # cracks: from a point on each letter's edge, a jagged line running a few pixels in (never cutting a stroke through)
    import random; rng = random.Random(seed); dist = nd.distance_transform_edt(F)
    for x, g in zip(xs, gl):
        w = len(g[0]); sub = dist[:, x:x + w]
        edge = [(yy, xx) for yy, xx in zip(*np.nonzero(sub == 1)) if sub[max(yy - 1, 0):yy + 2, max(xx - 1, 0):xx + 2].max() >= 3]
        for _ in range(2):
            if not edge: break
            yy, xx = edge[rng.randrange(len(edge))]
            for step in range(4):
                if sub[yy, xx] >= 3 and step >= 2: break
                K[yy, x + xx] = True
                nb = [(yy + dy, xx + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and 0 <= yy + dy < sub.shape[0] and 0 <= xx + dx < w and sub[yy + dy, xx + dx] > sub[yy, xx]]
                if not nb: break
                yy, xx = nb[rng.randrange(len(nb))]
    O = nd.binary_dilation(F, np.ones((3, 3)))              # face plus its outline
    S = np.zeros_like(O)                                     # the shadow: the outlined letters, dropped 2 down and 2 right
    S[2:, 2:] = O[:-2, :-2]
    used = O | S
    lit = F & ~K & nd.binary_erosion(O)                     # white: the faces, less their cracks (the outline and shadow stay black)
    return lit, used
