# Things 101 to 111: puzzle pieces and optical-illusion / tricky shapes. Then the cut-only shapes.
import numpy as np
from objects import C, E, ring, seg, poly, dot
from objects2 import R, RR, turn

def _piece(u, w, top, right, bottom, left):     # a jigsaw piece: each side 0 = flat, 1 = tab sticking out, -1 = slot cut in
    m = R(u, w, -.6, -.6, .6, .6)
    for side, (cx, cy) in zip((top, right, bottom, left), ((0, -.6), (.6, 0), (0, .6), (-.6, 0))):
        if side == 0: continue
        dx, dy = np.sign(cx), np.sign(cy); kx, ky = cx + dx * .2, cy + dy * .2      # (the knob's centre, just past the edge)
        knob = C(u, w, kx, ky, .2) | (R(u, w, cx - .09, cy - .2, cx + .09, cy + .2) if dx else R(u, w, cx - .2, cy - .09, cx + .2, cy + .09))
        if side == 1: m |= knob
        else:
            kx, ky = cx - dx * .2, cy - dy * .2
            m &= ~(C(u, w, kx, ky, .2) | (R(u, w, cx - .2, cy - .09, cx + .2, cy + .09) if dx else R(u, w, cx - .09, cy - .2, cx + .09, cy + .2)))
    return m
def nod(u, w, p): return np.zeros(np.shape(u), bool)
def puz1_s(u, w): return _piece(u, w, 1, 1, -1, -1)
def puz2_s(u, w): return _piece(u, w, 0, 1, -1, 1)
def puz3_s(u, w): return _piece(u, w, 0, 1, 1, 0)
def puz4_s(u, w): return _piece(u, w, 1, -1, 1, -1)

def jastrow_s(u, w):                            # a Jastrow arc: a slice of a thick ring
    w = w - .55; r = np.hypot(u, w); a = np.degrees(np.arctan2(w, u))
    return (r <= 1.15) & (r >= .62) & (a >= -140) & (a <= -40)

T = lambda k: [(np.cos(np.radians(-90 + 120 * i)) * k, np.sin(np.radians(-90 + 120 * i)) * k + .15) for i in range(3)]
def penrose_s(u, w): return poly(T(1.0))(u, w) & ~poly(T(.3))(u, w)
def penrose_d(u, w, p):                         # the three joins that make it impossible
    O, I, M = T(1.0), T(.3), T(.65); d = np.zeros(np.shape(u), bool)
    for i in range(3):
        a, b = M[i], M[(i + 1) % 3]; c = O[(i + 1) % 3]
        d |= seg(u, w, a[0], a[1], b[0] + (b[0] - a[0]) * 1.0, b[1] + (b[1] - a[1]) * 1.0, p)   # (each beam's middle line runs on past the next corner to the edge)
        e, f = I[i], I[(i + 1) % 3]; d |= seg(u, w, e[0], e[1], e[0] + (e[0] - f[0]) * 3, e[1] + (e[1] - f[1]) * 3, p) & poly(M)(u, w)   # (only as far as the middle line)   # (and the hole's edges run out the other way)
    return d & penrose_s(u, w)

def table_s(u, w):                              # a Shepard tabletop: a long top seen at an angle, and its legs
    top = poly([(-1, -.1), (.35, -.55), (1, -.25), (-.35, .25)])(u, w)
    legs = R(u, w, -.98, -.1, -.84, .45) | R(u, w, -.42, .15, -.28, .7) | R(u, w, .86, -.25, 1.0, .3)
    return top | legs

def spiral_s(u, w):
    r = np.hypot(u, w); a = np.arctan2(w, u) % (2 * np.pi)
    out = False
    for k in range(4):
        rr = .08 + .24 * (a / (2 * np.pi) + k); out = out | (abs(r - rr) < .075)
    return out & (r < .85)
def zigzag_s(u, w):
    pts = [(-1, .4), (-.6, -.4), (-.2, .4), (.2, -.4), (.6, .4), (1, -.4)]; m = np.zeros(np.shape(u), bool)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]): m |= seg(u, w, x1, y1, x2, y2, 1, .14)
    return m
def crescent_s(u, w): return C(u, w, 0, 0, .9) & ~C(u, w, .5, -.25, .7)
def frame_s(u, w): return R(u, w, -.85, -.85, .85, .85) & ~R(u, w, -.55, -.55, .55, .55)

# the cut-only shapes: hard to halve because of where their weight is (only in CUT IT IN HALF)
def lshape_s(u, w): return R(u, w, -.8, -.9, -.3, .9) | R(u, w, -.8, .4, .8, .9)
def tshape_s(u, w): return R(u, w, -.9, -.9, .9, -.4) | R(u, w, -.25, -.9, .25, .9)
def teardrop_s(u, w): return C(u, w, .3, 0, .55) | poly([(-1, 0), (.3, -.55), (.3, .55)])(u, w)
def lump_s(u, w): return C(u, w, -.45, .1, .45) | C(u, w, .2, -.2, .35) | C(u, w, .6, .25, .25) | E(u, w, 0, .25, .6, .3)
def dumbbell_s(u, w): return C(u, w, -.6, 0, .4) | C(u, w, .7, 0, .22) | R(u, w, -.6, -.1, .7, .1)
def wedge_s(u, w): return poly([(-.9, .6), (.9, .6), (.9, -.6)])(u, w)
def keyhole_s(u, w): return R(u, w, -.8, -.9, .8, .9) & ~(C(u, w, 0, -.25, .25) | poly([(-.12, -.1), (.12, -.1), (.22, .55), (-.22, .55)])(u, w))
def arrow_s(u, w): return R(u, w, -.95, -.15, .25, .15) | poly([(.1, -.55), (.95, 0), (.1, .55)])(u, w)
def hook_s(u, w): return R(u, w, .35, -.9, .6, .3) | (ring(u, w, .0, .3, .48, 1, .13) & (w > .3))
CUTONLY = [('L-SHAPE', lshape_s, nod), ('T-SHAPE', tshape_s, nod), ('TEARDROP', teardrop_s, nod), ('LUMP', lump_s, nod),
           ('DUMBBELL', dumbbell_s, nod), ('WEDGE', wedge_s, nod), ('KEYHOLE', keyhole_s, nod), ('ARROW', arrow_s, nod), ('HOOK', hook_s, nod)]

NEW = [('JIGSAW', puz1_s, nod), ('EDGE PIECE', puz2_s, nod), ('CORNER', puz3_s, nod), ('PUZZLE', puz4_s, nod),
       ('ARC', jastrow_s, nod), ('TRIANGLE', penrose_s, penrose_d), ('TABLE', table_s, nod),
       ('SPIRAL', spiral_s, nod), ('ZIGZAG', zigzag_s, nod), ('CRESCENT', crescent_s, nod), ('FRAME', frame_s, nod)]
