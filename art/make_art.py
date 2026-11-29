#!/usr/bin/env python3
# Makes everything the game draws: the fonts (SizeMatters/font.h) and, on the FX chip, the title and the shape
# libraries (SizeMatters/fxdata/ and fxdata.h).
#
# The shapes: every shape is made with an exact number of LIT pixels (the drawn-on dark details don't count), so the game
# always knows the true answer.
#   SMALL library: each of the 111 things to compare (objects.py, objects2.py, objects3.py), in 3 tilts, at every size from
#                  300 to 700 pixels in steps of 20, each fitting 52x38 (2 clear pixels inside the game's 56x42 box). Packed
#                  tightly: FX_SMALLIX is a table of 3-byte offsets into FX_SMALL, one for each (size, thing, tilt): entry
#                  ((s - 300) / 20 * NSH + thing) * NV + tilt; FFFFFF where a thing can't take that tilt at that size (every
#                  thing has at least one at every size: checked below). Each picture is an FX bitmap (4-byte header) of its own size.
#   BIG library:   each thing, and the cut-only shapes, turned to 4 awkward angles, for "cut it in half" (fits 116x40), each evened out so a line can split it exactly in half; packed
#                  the same way, with FX_BIGIX holding a 3-byte offset into FX_BIG for each.
# Also the title (sound on and off), Stretch the giraffe (giraffe.py) and the game's two fonts.
import os, math, random
import numpy as np
import scipy.ndimage as nd
from fonts import BIG, TINY

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'SizeMatters')
rng = random.Random(7)

# ---------------------------------------------------------------- the shapes, in unit space (about -1..1)
from objects import OBJECTS
from objects2 import OBJECTS2
from objects3 import NEW, CUTONLY
import patterns as PAT
PAT0 = len(OBJECTS + OBJECTS2 + NEW)                       # (the pattern things come after the drawn ones: made fresh at each size)
SHAPES = OBJECTS + OBJECTS2 + NEW + [(k, None, None) for k in PAT.KINDS]
NSH = len(SHAPES); NV = 3                                  # (the things compared: every size, every tilt)
SHAPES = SHAPES + CUTONLY                                  # (and after them, shapes only for cutting in half)
NAMEK = {n[0]: i for i, n in enumerate(SHAPES)}
from fonts import BIG as _B
for _n in SHAPES:                                          # (every name must fit the cut question: CUT THE .. IN HALF, or HALVE THE ..)
    assert sum(len(_B[c][0]) + 1 for c in 'HALVE THE ' + _n[0]) - 1 <= 124, _n[0]
VARIANTS = [(1.0, 0), (1.0, -24), (1.0, 28)]   # (how wide, turned by degrees): as it is, stretched wide, turned

def render(k, v, s, W, H, rot=None, asp=None, detail=False):   # the footprint (and, if asked, the drawn-on detail) at scale s
    a, r = VARIANTS[v]; a = asp if asp is not None else a; r = rot if rot is not None else r
    yy, xx = np.mgrid[:H, :W]; x = xx - (W - 1) / 2; y = yy - (H - 1) / 2
    c, si = math.cos(math.radians(r)), math.sin(math.radians(r))
    u = (x * c + y * si) / (s * a); w = (-x * si + y * c) / (s / a)
    sil = SHAPES[k][1](u, w)
    return (sil, SHAPES[k][2](u, w, 1 / s)) if detail else sil

def exact(sil, det, target):     # nudge a shape until exactly target pixels are lit (its footprint less its drawn-on detail): fill
    sil = sil.copy(); n = int((sil & ~det).sum()); K = np.ones((3, 3)); K[1, 1] = 0   # in nooks on its outline / shave off bumps,
    while n != target:                                     # a pixel at a time, never touching the detail
        nb = nd.convolve(sil.astype(int), K, mode='constant')
        if n < target:
            ok = ~sil & ~det & (nb >= 1); cand = np.argwhere(ok); best = nb[ok]; pick = cand[best == best.max()]
            y, x = pick[rng.randrange(len(pick))]; sil[y, x] = True; n += 1
        else:
            ok = sil & ~det & (nb <= 7); cand = np.argwhere(ok); best = nb[ok]; pick = cand[best == best.min()]
            y, x = pick[rng.randrange(len(pick))]; sil[y, x] = False; n -= 1
    return sil

def lit(k, v, s, CW, CH, rot, a):  # the footprint and detail at scale s, and how many pixels are lit (the score is lit pixels)
    sil, det = render(k, v, s, CW, CH, rot, a, True); det = det & sil
    return sil, det, int((sil & ~det).sum())

CLIPPED = []
FALLBACK = [(None, 1.2), (None, .85), (90, 1.0), (28, .85), (None, .75), (-80, 1.0), (75, 1.0), (90, 1.2), (None, 1.4), (-60, 1.0), (None, 1.6), (90, 1.4), (30, 1.2), (15, 1.0), (-30, .75), (60, 1.0), (-15, 1.0), (45, .85)]
def make(k, v, target, W, H, rot=None, asp=None, roomy=False):   # the shape with exactly target LIT pixels, cropped, or None if it won't fit W x H
    a0 = VARIANTS[v][0] if asp is None else asp; best = None
    CW, CH = (2 * W + 8, 2 * H + 8) if roomy else (W + 8, H + 8)   # (the canvas it's drawn on: roomy when a part would stick out of the small one)
    for da in (1.0, .96, 1.04, .92, 1.08, .94, 1.06, .98, 1.02):   # (squarish shapes jump in whole rows: a touch more or less wide evens that out)
        lo, hi = 1.0, 60.0
        for _ in range(26):
            s = (lo + hi) / 2
            if lit(k, v, s, CW, CH, rot, a0 * da)[2] < target: lo = s
            else: hi = s
        for s in (lo, hi):
            sil, det, n = lit(k, v, s, CW, CH, rot, a0 * da); d = abs(n - target)
            if best is None or d < best[0]: best = (d, sil, det)
        if best[0] <= target * .01: break
    if best[0] > target * .04: return None
    if best[1][0].any() or best[1][-1].any() or best[1][:, 0].any() or best[1][:, -1].any():   # a bit cut off at the canvas edge (a whale's spout, say): draw it again with room
        if roomy: return None
        CLIPPED.append((SHAPES[k][0], target)); return make(k, v, target, W, H, rot, asp, True)
    sil = exact(best[1], best[2], target); det = best[2]
    for _ in range(20):                                    # no crumbs: a bit of 1 to 3 pixels cut off from the rest (by a drawn-on
        lab, n = nd.label(sil & ~det, np.ones((3, 3)))     # line, or the pixel grid) is taken away, and the count made up again
        if n < 2: break                                    # round the outline
        sz = np.bincount(lab.ravel()); crumbs = np.isin(lab, np.nonzero(sz < 4)[0]) & (lab > 0)
        if not crumbs.any(): break
        sil = exact(sil & ~crumbs, det | crumbs, target)
    lab, n = nd.label(sil & ~det, np.ones((3, 3)))
    if n > 1 and (np.bincount(lab.ravel())[1:] < 4).any(): return None   # (still crumbs: don't use this one)
    ys, xs = np.nonzero(sil & ~det); sil = sil[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; det = det[ys.min():ys.max() + 1, xs.min():xs.max() + 1]   # (cropped to what's lit)
    if sil.shape[1] > W or sil.shape[0] > H or sil.shape[1] < 8 or sil.shape[0] < 8: return None
    m = sil & ~det; assert int(m.sum()) == target       # (what's drawn: exactly target pixels lit, the detail dark)
    return m

def fxbitmap(m, W=0, H=0):       # an FX bitmap (4-byte header, then 8-pixel-high strips), padded to a W x H slot if given
    h, w = m.shape; out = bytearray([0, w, 0, h])
    for p in range((h + 7) // 8):
        for x in range(w): out.append(sum(int(p * 8 + b < h and m[p * 8 + b, x]) << b for b in range(8)))
    return bytes(out) + b'\x00' * max(0, 4 + W * ((H + 7) // 8) - len(out))

# ---------------------------------------------------------------- the title: SIZE MATTERS
# the title's own small letters (4x6), a tad smaller than the game's big font, for the buttons line
MID = {
' ': ['....'] * 6,
'A': ['.XX.', 'X..X', 'X..X', 'XXXX', 'X..X', 'X..X'],
'D': ['XXX.', 'X..X', 'X..X', 'X..X', 'X..X', 'XXX.'],
'F': ['XXXX', 'X...', 'XXX.', 'X...', 'X...', 'X...'],
'N': ['X..X', 'XX.X', 'XX.X', 'X.XX', 'X.XX', 'X..X'],
'O': ['.XX.', 'X..X', 'X..X', 'X..X', 'X..X', '.XX.'],
'R': ['XXX.', 'X..X', 'X..X', 'XXX.', 'X.X.', 'X..X'],
'S': ['.XXX', 'X...', '.XX.', '...X', '...X', 'XXX.'],
'T': ['XXXXX', '..X..', '..X..', '..X..', '..X..', '..X..'],
'U': ['X..X', 'X..X', 'X..X', 'X..X', 'X..X', '.XX.'],
}
def mid(img, x, y, t):
    for ch in t:
        g = MID[ch]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == 'X': img[y + r, x + c] = False
        x += len(g[0]) + 1
    return x
def midw(t): return sum(len(MID[c][0]) + 1 for c in t) - 1

def title(sound):                # SIZE MATTERS centred in ROCK letters on a white screen; under it the buttons line (also centred),
    from rockfont import word    # and a tape measure along the very bottom, its case at the left and the hook bent down at the right
    img = np.ones((64, 128), bool)
    yy, xx = np.mgrid[:64, :128]
    def put(w, y):
        lit, used = w; ys, xs = np.nonzero(used); x = (128 - (xs.max() + 1)) // 2
        reg = img[y:y + lit.shape[0], x:x + lit.shape[1]]; reg[used] = False; reg[lit] = True
        return y + ys.max()                                   # (its last row)
    put(word('SIZE', seed=9), 2); bot = put(word('MATTERS'), 21)
    # under it, centred and one above the other: SOUND ON / OFF between two d-pad buttons, then the round B button and START.
    # (The sound line is laid out for the longer SOUND OFF, so nothing moves when it's switched.)
    bh = 7
    def pad(x, y, left):                                      # a square d-pad button (corners rounded) with a white arrow
        img[y:y + bh, x:x + 7] = False
        for cx, cy in ((x, y), (x + 6, y), (x, y + 6), (x + 6, y + 6)): img[cy, cx] = True
        for i in range(3): img[y + 3 - i:y + 4 + i, x + (2 + i if left else 4 - i)] = True
    y = bot + 3; w = 7 + 2 + midw('SOUND OFF') + 2 + 7; x = (128 - w) // 2
    pad(x, y, True); t = 'SOUND ON' if sound else 'SOUND OFF'; mid(img, x + 9 + (midw('SOUND OFF') - midw(t) + 1) // 2, y + 1, t); pad(x + w - 7, y, False)
    y += bh + 1; w = 7 + 2 + midw('START'); x = (128 - w) // 2
    img[(xx - (x + 3)) ** 2 + (yy - (y + 3)) ** 2 <= 12] = False     # the round B button, a white B in it
    for r, row in enumerate(['XX.', 'X.X', 'XX.', 'X.X', 'XX.']):
        for c, v in enumerate(row):
            if v == 'X': img[y + 1 + r, x + 2 + c] = True
    mid(img, x + 9, y + 1, 'START')
    # the tape measure along the very bottom: its case at the left (beside the buttons), the tape under everything
    tape(img, 2, 43, 124, 22, 18)                             # (its hook ends 1 pixel above the bottom edge)
    from scissors import make as scissors                     # a pair of scissors either side of SIZE, tilted down at it
    words = ~img.copy(); g = scissors(-15); h, w = g.shape
    for x0, gg in ((2, g), (126 - w, g[:, ::-1])):
        assert not (nd.binary_dilation(words, np.ones((5, 5)))[2:2 + h, x0:x0 + w] & gg).any()   # (2 clear pixels from the words)
        img[2:2 + h, x0:x0 + w][gg] = False
    ys, xs = np.nonzero(~img); assert xs.min() >= 2 and xs.max() <= 125 and ys.min() >= 2 and ys.max() <= 62, (xs.min(), xs.max(), ys.min(), ys.max())
    t = np.ones_like(img); tape(t, 2, 43, 124, 22, 18)             # (and 2 clear pixels all round the tape measure)
    assert not (nd.binary_dilation(~t, np.ones((5, 5))) & ~img & t).any()
    return img

def tape(img, x0, y0, xend, W=15, H=12):   # the case (W x H, its lock button on top at y0) and its tape out of the bottom right to xend
    yy, xx = np.mgrid[:64, :128]
    y0 += 1; x1, y1 = x0 + W - 1, y0 + H - 1
    cx = np.clip(xx, x0 + 3, x1 - 3); cy = np.clip(yy, y0 + 3, y1 - 3); case = (xx - cx) ** 2 + (yy - cy) ** 2 <= 10
    img[case] = False                                      # the case: solid black
    k = H / 12; d = np.hypot(xx - (x0 + H / 2), yy - (y0 + (H - 1) / 2))   # its round label: a white ring, black, white, a black dot
    img[(d < 4.6 * k) & case] = True; img[(d < 3.5 * k) & case] = False; img[(d < 2.3 * k) & case] = True; img[d < 1.0 * k] = False
    img[y0 - 1, x0 + 3:x0 + 3 + W // 4] = False            # the lock button on top
    img[y0 + 2, x1 - 2] = img[y1 - 2, x1 - 2] = True       # screws
    ty = y1 - 3; img[ty:ty + 4, x1 - 1:xend + 1] = False; img[ty + 1:ty + 3, x1 + 1:xend - 1] = True   # the tape, with its marks
    for i, x in enumerate(range(x1 + 2, xend - 2, 2)): img[ty + 1:ty + (3 if i % 5 == 0 else 2), x] = False
    img[ty:ty + 5, xend - 1:xend + 2] = False              # the hook, bent down at the end

# ---------------------------------------------------------------- fonts, for the game itself
def font(name, F, W):
    out = []
    for c in range(32, 96):
        g = F.get(chr(c))
        if g is None: out += [0] * (W + 1); continue
        w = len(g[0]); out.append(w)
        for x in range(W): out.append(sum(int(x < w and g[y][x] == 'X') << y for y in range(len(g))))
    return 'const uint8_t %s[] PROGMEM = {   // for each character from space to _: its width, then %d columns\n  %s };\n' % (name, W, ', '.join('0x%02x' % v for v in out))

if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'fxdata'), exist_ok=True)
    open(os.path.join(OUT, 'font.h'), 'w').write('// made by art/make_art.py: do not edit by hand\n#pragma once\n' + font('BIGF', BIG, 5) + font('TINYF', TINY, 5))

    parts = []
    parts.append(('FX_TITLE', fxbitmap(title(True), 128, 64), 'the title, sound on, 128x64'))
    parts.append(('FX_TITLE_OFF', fxbitmap(title(False), 128, 64), 'the title, sound off'))
    from giraffe import stretch                            # Stretch the giraffe: 3 frames (as is, talking, blinking)
    gf = [stretch(), stretch(True), stretch(False, True)]
    parts.append(('FX_GIRAFFE', fxbitmap(gf[0]) + b''.join(fxbitmap(f)[4:] for f in gf[1:]), 'Stretch the giraffe, 3 frames: still, talking, blinking'))

    import pickle                                         # (the small library takes a while: SMALL_CACHE=1 reuses the last one)
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.small_cache.pkl')
    if os.environ.get('SMALL_CACHE') and os.path.exists(cache):
        small, six, made, st = pickle.load(open(cache, 'rb')); rng.setstate(st)
    else:
        small = bytearray(); six = bytearray(); made = 0
        for s in range(300, 701, 20):
            for k in range(NSH):
                if k >= PAT0:                                  # a pattern: made at this size, then the same one turned 90 and 180 degrees
                    p = PAT.small(SHAPES[k][0], s, k * 1000 + s); assert p is not None, (SHAPES[k][0], s)
                    for v, m in enumerate((p, np.rot90(p), np.rot90(p, 2))):
                        if m.shape[1] > 52 or m.shape[0] > 38: six += b'\xff\xff\xff'; continue
                        six += len(small).to_bytes(3, 'little'); small += fxbitmap(m); made += 1
                    continue
                ms = [make(k, v, s, 52, 38) for v in range(NV)]
                if all(m is None for m in ms):                 # (too big for the box every way: a detailed thing needs a big footprint for
                    for rot, asp in FALLBACK:                  #  all its lit pixels. Try it wider, or lying down)
                        ms[0] = make(k, 0, s, 52, 38, rot=rot, asp=asp)   # (52 x 38: 2 clear pixels inside the 56 x 42 box, so nothing touches its frame)
                        if ms[0] is not None: break
                for m in ms:
                    if m is None: six += b'\xff\xff\xff'; continue
                    six += len(small).to_bytes(3, 'little'); small += fxbitmap(m); made += 1
        gaps = [(SHAPES[k][0], 300 + 20 * i) for i in range(21) for k in range(NSH) if all(six[((i * NSH + k) * NV + v) * 3 + 2] == 0xFF for v in range(NV))]
        assert not gaps, gaps                                  # (every thing must have a picture at every size)
        pickle.dump((small, six, made, rng.getstate()), open(cache, 'wb'))
    parts.append(('FX_SMALLIX', bytes(six), 'where each small picture is (3 bytes each, see above)'))
    parts.append(('FX_SMALL', bytes(small), 'the small pictures: %d of %d made' % (made, 21 * NSH * NV)))

    from balance import pick                       # (every cut picture can be split exactly in half: see balance.py)
    big = bytearray(); bix = bytearray(); nb = 0; BIGK = []; EDITS = []; WAY = []
    for k in range(len(SHAPES)):
        if PAT0 <= k < NSH:                                # a pattern: 4 different lopsided ones, flipped every way
            for j in range(4):
                seeds = iter(range(k * 100 + j, 10 ** 6, 1000))
                def gen(j=j):
                    m = PAT.big(SHAPES[k][0], next(seeds))
                    m = m[:, ::-1] if j & 1 else m; return m[::-1] if j & 2 else m
                m, e, w = pick(gen, tries=12, enough=12); assert m is not None, SHAPES[k][0]; EDITS.append(e); WAY.append(w)
                bix += len(big).to_bytes(3, 'little'); big += fxbitmap(m); nb += 1; BIGK.append(k)
            continue
        for j in range(4):                                         # 4 awkward turns of each, at random sizes
            m, e, w = pick(lambda: make(k, 0, rng.randrange(700, 2000, 10), 116, 40, rot=rng.choice([-38, -27, -16, 14, 25, 36]) + j, asp=1.0), tries=90, enough=5)
            if m is None:                                  # (a tall thing won't go in a 116x40 space at those angles: lay it down)
                m, e, w = pick(lambda: make(k, 0, rng.randrange(450, 1100, 10), 116, 40, rot=rng.choice([-80, -70, 70, 80, 90, -30, 30, 0]) + j, asp=1.0), tries=60, enough=5)
            if m is None: continue
            EDITS.append(e); WAY.append(w)                 # (evened out: a line can split it exactly in half, across and down)
            bix += len(big).to_bytes(3, 'little'); big += fxbitmap(m); nb += 1; BIGK.append(k)
    print('cut pictures evened out by', sum(EDITS), 'edge pixels in all, at most', max(EDITS), 'in one; one way only:', sum(w > 0 for w in WAY))
    print('redrawn with room (were cut off):', len(CLIPPED), sorted(set(c[0] for c in CLIPPED)))
    parts.append(('FX_BIGIX', bytes(bix), 'where each big picture is (3 bytes each)'))
    parts.append(('FX_BIG', bytes(big), 'the big pictures, for cutting in half: %d of them' % nb))

    data = bytearray(); hdr = []
    for name, blob_, note in parts:
        hdr.append('constexpr uint24_t %-10s = 0x%06X;   // %s' % (name, len(data), note)); data += blob_
    while len(data) % 256: data.append(0xFF)
    dpage = 0x10000 - (len(data) + 4096) // 256; spage = 0x10000 - 16
    open(os.path.join(OUT, 'fxdata', 'fxdata-data.bin'), 'wb').write(data)
    open(os.path.join(OUT, 'fxdata', 'fxdata-save.bin'), 'wb').write(b'\xff' * 4096)
    open(os.path.join(OUT, 'fxdata', 'fxdata.bin'), 'wb').write(bytes(data) + b'\xff' * 4096)
    open(os.path.join(OUT, 'fxdata.h'), 'w').write('// made by art/make_art.py: do not edit by hand\n#pragma once\n#include <ArduboyFX.h>\n'
        'constexpr uint16_t FX_DATA_PAGE = 0x%04X;   // %d bytes of FX data\nconstexpr uint16_t FX_SAVE_PAGE = 0x%04X;   // a 4K block for the best score\n' % (dpage, len(data), spage)
        + 'constexpr uint8_t NSH = %d, NV = %d, NALL = %d, PAT0 = %d;   // things compared, versions of each in the small library; all things (with the cut-only ones); where the patterns start\nconstexpr uint16_t NBIG = %d;   // big shapes\n' % (NSH, NV, len(SHAPES), PAT0, nb)
        + ''.join('const char NAME%d[] PROGMEM = "%s";\n' % (i, n[0]) for i, n in enumerate(SHAPES))
        + 'const char* const NAMES[] PROGMEM = { %s };   // what each thing is called (the cut-only ones too)\n' % ', '.join('NAME%d' % i for i in range(len(SHAPES)))
        + 'const uint8_t BIGK[] PROGMEM = { %s };   // which thing each big one is\n' % ', '.join(map(str, BIGK))
        + 'const uint8_t BIGWAY[] PROGMEM = { %s };   // which way each can be cut exactly in half: 0 both, 1 only up and down, 2 only across\n' % ', '.join(map(str, WAY))
        + '\n'.join(hdr) + '\n')
    print('fonts, fxdata.h and fxdata/ written: %d bytes of FX data, %d small shapes, %d big' % (len(data), made, nb))
