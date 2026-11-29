# Pattern things: mazes, static, spirals and the like, made fresh for every size (not drawn and scaled like the others).
# Each comes with exactly the lit pixels asked for: made close, then nudged a pixel at a time where it won't show
# (a wall's loose end made a pixel longer or shorter; a speck of static added or taken away; a mirror pattern changed
# all four ways at once). Variants: the same pattern turned 0, 90 and 180 degrees (so twins can be one pattern turned).
import numpy as np, random
import scipy.ndimage as nd

K4 = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]]); K8 = np.ones((3, 3), int); K8[1, 1] = 0

def maze(nx, ny, r, cell=4, wall=1, cols=None):
    X = [0]
    for c in (cols or [cell] * nx): X.append(X[-1] + c)
    nx = len(X) - 1; H = ny * cell + wall; W = X[-1] + wall; m = np.ones((H, W), bool)
    def carve(x, y): m[y * cell + wall:(y + 1) * cell, X[x] + wall:X[x + 1]] = False
    seen = {(0, 0)}; st = [(0, 0)]; carve(0, 0)
    while st:
        x, y = st[-1]
        nb = [(x + dx, y + dy, dx) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < nx and 0 <= y + dy < ny and (x + dx, y + dy) not in seen]
        if not nb: st.pop(); continue
        a, b, dx = r.choice(nb); seen.add((a, b)); carve(a, b)
        if dx: xw = X[max(x, a)]; m[y * cell + wall:(y + 1) * cell, xw:xw + wall] = False
        else: yw = max(y, b) * cell; m[yw:yw + wall, X[x] + wall:X[x + 1]] = False
        st.append((a, b))
    return m

def static(W, H, r, dens):
    rs = np.random.RandomState(r.randrange(1 << 30)); m = rs.rand(H, W) < dens
    m[0, :] = m[-1, :] = m[:, 0] = m[:, -1] = True; return m

def spiral(W, H, gap):                                     # one line wound round and in, gap dark pixels between the turns
    m = np.zeros((H, W), bool); L, T, R, B = 0, 0, W - 1, H - 1; x, y = 0, 0; g = gap + 1
    while True:
        if x > R: break
        m[y, x:R + 1] = True; x = R                        # right
        if y > B: break
        m[y:B + 1, x] = True; y = B                        # down
        if L > x: break
        m[y, L:x + 1] = True; x = L                        # left
        T += g
        if T > y - 1: break
        m[T:y + 1, x] = True; y = T                        # up
        L += g; R -= g; B -= g
        if L + 1 > R or T + 1 > B: break
        m[y, x:L + 1] = True; x = L                        # (the step in)
    return m
def boxes(W, H, r, steps):
    m = np.zeros((H, W), bool); i = j = 0; k = 0
    while W - 2 * i > 4 and H - 2 * j > 4:
        m[j, i:W - i] = m[H - 1 - j, i:W - i] = True; m[j:H - j, i] = m[j:H - j, W - 1 - i] = True
        if k:                                              # (a gap cut in every square but the outside one)
            side = r.randrange(4); L = (W - 2 * i) if side < 2 else (H - 2 * j); g = r.randrange(2, max(3, L - 5))
            if side == 0: m[j, i + g:i + g + 3] = False
            elif side == 1: m[H - 1 - j, i + g:i + g + 3] = False
            elif side == 2: m[j + g:j + g + 3, i] = False
            else: m[j + g:j + g + 3, W - 1 - i] = False
        s = r.choice(steps); i += s; j += s; k += 1
    return m

def tile(S, r, dens):                                      # a pattern mirrored four ways (S odd, so it has a middle)
    rs = np.random.RandomState(r.randrange(1 << 30)); h = S // 2 + 1; q = rs.rand(h, h) < dens; q = q | q.T
    top = np.hstack([q, q[:, ::-1][:, 1:]]); m = np.vstack([top, top[::-1][1:]])
    m[0, :] = m[-1, :] = m[:, 0] = m[:, -1] = True; return m

def hatch(W, H, per, thick=1):
    yy, xx = np.mgrid[:H, :W]; m = ((xx + yy) % per < thick)
    m[0, :] = m[-1, :] = m[:, 0] = m[:, -1] = True; return m

# ---------------------------------------------------------------- making the count exact
def tips(m):                                               # wall ends: lit, with exactly one lit neighbour (4-way), not on the edge
    n4 = nd.convolve(m.astype(int), K4, mode='constant'); t = m & (n4 == 1); t[0, :] = t[-1, :] = t[:, 0] = t[:, -1] = False; return t
def growable(m):                                           # dark pixels that would make a wall end one longer, straight on, joining nothing
    n4 = nd.convolve(m.astype(int), K4, mode='constant'); n8 = nd.convolve(m.astype(int), K8, mode='constant')
    P = np.pad(m, 2); H, W = m.shape; straight = np.zeros_like(m)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):      # (the wall comes in from one side: lit next door, and lit again beyond)
        straight |= P[2 + dy:2 + dy + H, 2 + dx:2 + dx + W] & P[2 + 2 * dy:2 + 2 * dy + H, 2 + 2 * dx:2 + 2 * dx + W]
    g = ~m & (n4 == 1) & (n8 <= 2) & straight; g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = False; return g
def crumbs(m):                                             # bits of 1 to 3 pixels on their own (a line pattern shouldn't have any)
    lab, n = nd.label(m, np.ones((3, 3))); sz = np.bincount(lab.ravel()); return np.isin(lab, np.nonzero(sz < 4)[0]) & (lab > 0)

def fix_lines(m, target, r):
    m = m.copy(); n = int(m.sum())
    while n != target:
        c = np.argwhere(growable(m) if n < target else tips(m))
        if not len(c): return None
        y, x = c[r.randrange(len(c))]; m[y, x] = n < target; n += 1 if n < target else -1
    return m
def fix_specks(m, target, r):
    m = m.copy(); n = int(m.sum()); inner = np.zeros_like(m); inner[1:-1, 1:-1] = True
    while n != target:
        c = np.argwhere(inner & (~m if n < target else m))
        if not len(c): return None
        y, x = c[r.randrange(len(c))]; m[y, x] = n < target; n += 1 if n < target else -1
    return m
def fix_mirror(m, target):
    S = m.shape[0]; c = S // 2; m = m.copy(); n = int(m.sum())
    orbits = {}
    for y in range(1, S - 1):
        for x in range(1, S - 1):
            key = tuple(sorted({(y, x), (y, S - 1 - x), (S - 1 - y, x), (S - 1 - y, S - 1 - x)}))
            orbits[key] = 1
    by = sorted(orbits, key=lambda o: -len(o))
    for o in by:
        if n == target: break
        on = m[o[0]]; size = len(o)
        if n < target and not on and n + size <= target: m[tuple(zip(*o))] = True; n += size
        elif n > target and on and n - size >= target: m[tuple(zip(*o))] = False; n -= size
    return m if n == target else None

# ---------------------------------------------------------------- the patterns, small (to compare) and big (to cut)
def _unused_near(cands, target):                                   # the made candidate closest to the target count
    best = None
    for m, fix in cands:
        if m is None: continue
        d = abs(int(m.sum()) - target)
        if best is None or d < best[0]: best = (d, m, fix)
    return best

def fix_hatch(m, target):                                  # crosshatch: only ever a pixel or two taken off a line's end by the frame
    m = m.copy(); n = int(m.sum()); H, W = m.shape
    ring = np.zeros_like(m); ring[1, 1:-1] = ring[-2, 1:-1] = ring[1:-1, 1] = ring[1:-1, -2] = True
    c = [tuple(p) for p in np.argwhere(ring & m)]
    while n > target and c: y, x = c.pop(len(c) // 2); m[y, x] = False; n -= 1
    return m if n == target else None

def small(kind, target, seed, W=52, H=38):
    for tryno in range(6):                                 # (a few goes, in case one comes out unlucky)
        m = _small(kind, target, seed * 31 + tryno, W, H)
        if m is not None: return m
    return None

def _small(kind, target, seed, W, H):
    r = random.Random(seed * 7919 + target); cands = []
    if kind == 'MAZE':
        for cell in (3, 4, 5):
            for nx in range(3, 18):
                for ny in range(3, 13):
                    if nx * cell + 1 <= W and ny * cell + 1 <= H and abs(nx - ny) <= 5: cands.append((lambda nx=nx, ny=ny, cell=cell: maze(nx, ny, r, cell, 1), 'lines'))
    elif kind == 'THICK MAZE':
        for cell in (4, 5, 6, 7):
            for nx in range(2, 13):
                for ny in range(2, 10):
                    if nx * cell + 2 <= W and ny * cell + 2 <= H and abs(nx - ny) <= 3: cands.append((lambda nx=nx, ny=ny, cell=cell: maze(nx, ny, r, cell, 2), 'lines'))
    elif kind == 'STATIC':
        for s in range(20, H + 1):
            d = target / (s * s)
            if .38 <= d <= .62: cands.append((lambda s=s, d=d: static(s, s, r, d * .97), 'specks'))
    elif kind == 'SPIRAL':
        for w in range(16, W + 1):
            for h in range(max(16, w - 8), min(H, w + 8) + 1):
                for gap in (1, 2, 3): cands.append((lambda w=w, h=h, gap=gap: spiral(w, h, gap), 'lines'))
    elif kind == 'BOXES':
        for w in range(16, W + 1):
            for h in range(max(16, w - 8), min(H, w + 8) + 1):
                for st in ((2,), (2, 3), (3,)): cands.append((lambda w=w, h=h, st=st: boxes(w, h, r, st), 'lines'))
    elif kind == 'TILE':
        for s in range(19, H + 1, 2):
            d = target / (s * s)
            if .3 <= d <= .7: cands.append((lambda s=s, d=d: tile(s, r, max(.2, min(.5, d * .6))), 'mirror'))
    elif kind == 'CROSSHATCH':
        for w in range(16, W + 1):
            for h in range(max(16, w - 8), min(H, w + 8) + 1):
                for per, th in ((3, 1), (4, 1), (5, 1), (5, 2), (6, 2), (7, 2), (6, 3), (7, 3)): cands.append((lambda w=w, h=h, per=per, th=th: hatch(w, h, per, th), 'hatch'))
    # quick estimates first: only the closest few are actually made and fixed
    est = []
    for f, fix in cands:
        m = f(); d = int(m.sum()) - target
        if fix == 'hatch' and (d < 0 or d > 10): continue
        est.append((abs(d), m, fix))
    est.sort(key=lambda e: e[0])
    for d, m, fix in est[:20]:
        tol = {'specks': .15, 'mirror': .15, 'hatch': 1}.get(fix, .08 if 'MAZE' in kind else .025)   # (nudges only where they won't show)
        if d > max(6, target * tol): break
        out = fix_lines(m, target, r) if fix == 'lines' else fix_specks(m, target, r) if fix == 'specks' else fix_mirror(m, target) if fix == 'mirror' else fix_hatch(m, target)
        if out is not None and out.shape[0] <= H and out.shape[1] <= W and (fix in ('specks', 'mirror') or not crumbs(out).any()):
            assert int(out.sum()) == target; return out
    return None

def big(kind, seed):                                       # a wide one for cutting in half, lopsided so the middle isn't the half
    r = random.Random(seed)
    if kind in ('MAZE', 'THICK MAZE'):
        thick = kind == 'THICK MAZE'; cols = []
        w = 3 if not thick else 5
        while sum(cols) + w < (110 if not thick else 108): cols.append(int(w)); w *= r.uniform(1.08, 1.18)
        m = maze(0, 7 if not thick else 5, r, 5 if not thick else 7, 2 if thick else 1, cols=cols)
    elif kind == 'STATIC':
        W, H = r.randrange(80, 112), r.randrange(28, 39); rs = np.random.RandomState(r.randrange(1 << 30))
        dens = np.linspace(.2, .7, W)[None, :]; m = rs.rand(H, W) < dens; m[0, :] = m[-1, :] = m[:, 0] = m[:, -1] = True
    elif kind == 'SPIRAL':                                 # two spirals side by side: a tight one and a loose one
        H = r.randrange(28, 39); w1 = r.randrange(30, 50); w2 = r.randrange(30, 55)
        m = np.hstack([spiral(w1, H, 1), np.zeros((H, 3), bool), spiral(w2, H, 3)[:, ::-1]])
    elif kind == 'BOXES':                                  # boxes in boxes, packed tight on the left and loose on the right
        W, H = r.randrange(80, 112), r.randrange(28, 39); m = np.zeros((H, W), bool); l, t, rt, b = 0, 0, W - 1, H - 1
        while rt - l > 4 and b - t > 4:
            m[t, l:rt + 1] = m[b, l:rt + 1] = True; m[t:b + 1, l] = m[t:b + 1, rt] = True
            l += 2; rt -= r.choice((5, 6, 7)); t += 2; b -= 2
    elif kind == 'TILE':
        W, H = r.randrange(70, 110), 39; rs = np.random.RandomState(r.randrange(1 << 30))
        q = rs.rand(H // 2 + 1, W) < np.linspace(.15, .6, W)[None, :]; m = np.vstack([q, q[::-1][1:]])   # (mirrored top to bottom only)
        m[0, :] = m[-1, :] = m[:, 0] = m[:, -1] = True
    elif kind == 'CROSSHATCH':
        W, H = r.randrange(80, 112), r.randrange(28, 39); yy, xx = np.mgrid[:H, :W]
        per = np.clip((xx / W * 6 + 3).astype(int), 3, 9); m = ((xx + yy) % per == 0); m[0, :] = m[-1, :] = m[:, 0] = m[:, -1] = True
    return m

_big = big
def big(kind, seed):                                       # (no crumbs in the line ones either)
    m = _big(kind, seed)
    if kind not in ('STATIC', 'TILE'): m = m & ~crumbs(m)
    return m

KINDS = ['MAZE', 'THICK MAZE', 'STATIC', 'SPIRAL', 'BOXES', 'TILE', 'CROSSHATCH']
