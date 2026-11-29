# The things you compare: each has a silhouette (its footprint: that's what's counted) and drawn-on detail (black lines
# and dots inside it, so it looks like the thing and not just a blob). Unit space is about -1..1, with y pointing down;
# p is the size of one screen pixel in unit space, so lines come out 1 pixel wide at any size.
import numpy as np

def C(u, w, cx, cy, r): return (u - cx) ** 2 + (w - cy) ** 2 <= r * r                       # a filled circle
def E(u, w, cx, cy, rx, ry): return ((u - cx) / rx) ** 2 + ((w - cy) / ry) ** 2 <= 1        # a filled ellipse
def ring(u, w, cx, cy, r, p, t=.6): return abs(np.hypot(u - cx, w - cy) - r) < p * t        # a circle drawn as a line
def eline(u, w, cx, cy, rx, ry, p, t=.6):                                                    # an ellipse drawn as a line
    d = np.hypot((u - cx) / rx, (w - cy) / ry); return abs(d - 1) * min(rx, ry) < p * t
def seg(u, w, x1, y1, x2, y2, p, t=.6):                                                      # a line from one point to another
    dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
    k = np.clip(((u - x1) * dx + (w - y1) * dy) / L, 0, 1)
    return np.hypot(u - x1 - k * dx, w - y1 - k * dy) < p * t
def poly(pts):
    P = np.array(pts, float)
    def inside(u, w):
        c = np.zeros(np.shape(u), bool); n = len(P)
        for i in range(n):
            x1, y1 = P[i]; x2, y2 = P[(i + 1) % n]
            m = ((y1 > w) != (y2 > w))
            with np.errstate(divide='ignore', invalid='ignore'):
                xi = x1 + (w - y1) * (x2 - x1) / (y2 - y1)
            c ^= m & (u < xi)
        return c
    return inside
def dot(u, w, cx, cy, r, p): return C(u, w, cx, cy, max(r, p * .75))                         # a dot, never smaller than a pixel

# ---------------------------------------------------------------- the things
PIZ = poly([(0, 1), (-.95, -.62), (.95, -.62)])
def pizza_s(u, w): return PIZ(u, w) | E(u, w, 0, -.62, .98, .32)
def pizza_d(u, w, p):
    d = seg(u, w, -.86, -.5, .86, -.5, p)                                                    # where the crust starts
    for cx, cy, r in ((-.32, -.2, .17), (.3, -.24, .15), (.02, .25, .14)): d |= ring(u, w, cx, cy, r, p) | dot(u, w, cx + .03, cy - .02, .03, p)
    return d

def donut_s(u, w): r = np.hypot(u, w); return (r <= 1) & (r >= .36)
def donut_d(u, w, p):
    a = np.arctan2(w, u); r = np.hypot(u, w)
    d = abs(r - (.8 + .06 * np.sin(a * 9))) < p * .6                                         # the wavy edge of the icing
    for k in range(9):                                                                        # sprinkles
        t = k * 2 * np.pi / 9 + .3; rr = .58 + .08 * (k % 2); cx, cy = rr * np.cos(t), rr * np.sin(t)
        d |= seg(u, w, cx - .05 * np.sin(t + k), cy + .05 * np.cos(t + k), cx + .05 * np.sin(t + k), cy - .05 * np.cos(t + k), p)
    return d

def ghost_s(u, w):
    body = (C(u, w, 0, -.25, .75)) | ((abs(u) <= .75) & (w >= -.25) & (w <= .75 + .15 * np.cos(u * 3 * np.pi / .75)))
    return body
def ghost_d(u, w, p): return E(u, w, -.27, -.3, .12, .2) | E(u, w, .27, -.3, .12, .2) | eline(u, w, 0, .12, .1, .13, p)

def cat_s(u, w): return C(u, w, 0, .12, .82) | poly([(-.8, -.1), (-.68, -.95), (-.18, -.6)])(u, w) | poly([(.8, -.1), (.68, -.95), (.18, -.6)])(u, w)
def cat_d(u, w, p):
    d = E(u, w, -.32, .02, .11, .17) | E(u, w, .32, .02, .11, .17) | poly([(-.1, .25), (.1, .25), (0, .37)])(u, w)
    for s in (-1, 1):
        d |= seg(u, w, s * .2, .42, s * .72, .35, p) | seg(u, w, s * .2, .48, s * .72, .55, p)
        d |= seg(u, w, s * .65, -.7, s * .45, -.45, p)                                       # inside the ears
    return d

def fish_s(u, w): return E(u, w, -.15, 0, .75, .5) | poly([(.45, 0), (1, -.5), (.9, 0), (1, .5)])(u, w)
def fish_d(u, w, p):
    d = dot(u, w, -.6, -.1, .07, p) | (eline(u, w, -.75, 0, .35, .38, p) & (u > -.45))       # the eye and the gill
    for cx in (-.15, .1): d |= ring(u, w, cx, 0, .2, p) & (u > cx)                           # scales
    return d

CHZ = poly([(-1, .6), (1, .6), (1, -.15), (-1, -.6)])
def cheese_s(u, w): return CHZ(u, w)
def cheese_d(u, w, p):
    d = seg(u, w, -1, -.6 + .25, 1, -.15 + .25, p)                                           # the edge of the top
    for cx, cy, r in ((-.55, .2, .14), (.1, .38, .1), (.5, .05, .16), (-.1, -.05, .07)): d |= ring(u, w, cx, cy, r, p)
    return d

def icecream_s(u, w): return C(u, w, 0, -.35, .6) | poly([(-.52, -.05), (.52, -.05), (0, .8)])(u, w)
def icecream_d(u, w, p):
    d = seg(u, w, -.52, -.05, .52, -.05, p)
    cone = poly([(-.52, -.05), (.52, -.05), (0, .8)])(u, w) & (w > 0)
    for k in (-.3, 0, .3): d |= cone & (seg(u, w, k - .3, -.05, k + .3, .8, p) | seg(u, w, k + .3, -.05, k - .3, .8, p))
    d |= ring(u, w, 0, -.35, .4, p) & (u < -.15) & (w < -.45)                                                  # a shine on the scoop
    return d

def mushroom_s(u, w): return (E(u, w, 0, -.05, 1, .8) & (w <= -.05)) | ((abs(u) <= .32) & (w >= -.1) & (w <= .85)) | E(u, w, 0, .85, .32, .1)
def mushroom_d(u, w, p):
    d = seg(u, w, -.9, -.05, .9, -.05, p)
    for cx, cy, r in ((-.45, -.35, .14), (.15, -.55, .16), (.55, -.25, .1), (-.05, -.2, .08)): d |= ring(u, w, cx, cy, r, p)
    return d

def house_s(u, w): return ((abs(u) <= .75) & (w >= -.15) & (w <= .9)) | poly([(-.95, -.1), (0, -.95), (.95, -.1)])(u, w) | ((u >= .4) & (u <= .6) & (w >= -.85) & (w <= -.4))
def house_d(u, w, p):
    d = seg(u, w, -.75, -.15, .75, -.15, p)
    d |= (seg(u, w, -.45, .35, -.45, .9, p) | seg(u, w, -.05, .35, -.05, .9, p) | seg(u, w, -.45, .35, -.05, .35, p))   # the door
    d |= dot(u, w, -.12, .62, .03, p)
    sq = (u >= .2) & (u <= .58) & (w >= .1) & (w <= .45)
    d |= sq & (seg(u, w, .2, .1, .58, .1, p) | seg(u, w, .2, .45, .58, .45, p) | seg(u, w, .2, .1, .2, .45, p) | seg(u, w, .58, .1, .58, .45, p))   # a plain window
    return d

def apple_s(u, w): return C(u, w, -.3, .12, .62) | C(u, w, .3, .12, .62) | E(u, w, 0, .5, .55, .4) | ((abs(u - .02) < .07) & (w > -.85) & (w < -.35)) | E(u, w, .25, -.72, .18, .08)
def apple_d(u, w, p): return seg(u, w, -.6, -.12, -.45, -.3, p) | seg(u, w, -.65, .05, -.62, -.05, p)

def melon_s(u, w): return C(u, w, 0, -.35, 1.05) & (w >= -.35)
def melon_d(u, w, p):
    d = ring(u, w, 0, -.35, .85, p) & (w > -.33)
    for cx, cy in ((-.45, -.15), (0, -.05), (.45, -.15), (-.22, .2), (.22, .2), (0, .45)): d |= E(u, w, cx, cy, .045, .08) | dot(u, w, cx, cy, .03, p)
    return d

def bug_s(u, w): return C(u, w, 0, .15, .8) | C(u, w, 0, -.72, .35)
def bug_d(u, w, p):
    d = seg(u, w, 0, -.6, 0, .95, p) | (ring(u, w, 0, .15, .8, p) & (w < -.45) & (abs(u) < .5))
    for cx, cy, r in ((-.4, -.05, .14), (.4, -.05, .14), (-.35, .45, .12), (.35, .45, .12)): d |= C(u, w, cx, cy, r)
    d |= dot(u, w, -.14, -.8, .06, p) | dot(u, w, .14, -.8, .06, p)
    return d

def cookie_s(u, w): a = np.arctan2(w, u); return np.hypot(u, w) <= .95 + .05 * np.sin(a * 7)
def cookie_d(u, w, p):
    d = np.zeros(np.shape(u), bool)
    for cx, cy in ((-.4, -.35), (.3, -.45), (.45, .2), (-.15, .1), (-.45, .45), (.1, .6), (.15, -.1)): d |= poly([(cx - .1, cy + .06), (cx + .1, cy + .06), (cx, cy - .1)])(u, w)
    return d

def sun_s(u, w):
    a = np.arctan2(w, u); r = np.hypot(u, w); t = (a * 8 / (2 * np.pi) + .5) % 1; off = np.minimum(t, 1 - t)
    return (r <= .62) | ((r <= 1) & (off < .22 * (1 - (r - .55) / .45)))
def sun_d(u, w, p): return ring(u, w, 0, 0, .5, p) | dot(u, w, -.17, -.12, .07, p) | dot(u, w, .17, -.12, .07, p) | (ring(u, w, 0, -.02, .28, p) & (w > .08))

def burger_s(u, w): return (E(u, w, 0, -.3, 1, .55) & (w <= -.1)) | ((abs(u) <= .98) & (w >= -.1) & (w <= .45)) | (E(u, w, 0, .45, .98, .3) & (w >= .45))
def burger_d(u, w, p):
    d = seg(u, w, -.97, -.1, .97, -.1, p) | (abs(w - (.08 + .05 * np.sin(u * 14))) < p * .6) | seg(u, w, -.97, .3, .97, .3, p) | seg(u, w, -.97, .5, .97, .5, p)
    for cx, cy in ((-.45, -.45), (0, -.62), (.45, -.45), (-.2, -.3), (.25, -.3)): d |= E(u, w, cx, cy, .06, .035) | dot(u, w, cx, cy, .02, p)
    return d

def duck_s(u, w): return E(u, w, .05, .35, .9, .5) | C(u, w, -.35, -.35, .4) | poly([(-.7, -.4), (-1, -.25), (-.7, -.2)])(u, w) | poly([(.75, .05), (.98, -.25), (.95, .2)])(u, w)
def duck_d(u, w, p): return dot(u, w, -.4, -.45, .06, p) | (eline(u, w, .25, .25, .3, .18, p) & (w > .25)) | seg(u, w, -.72, -.3, -.95, -.27, p)

def moon_s(u, w): return C(u, w, 0, 0, 1) & ~C(u, w, .55, -.25, .85)
def moon_d(u, w, p): return seg(u, w, -.65, -.25, -.45, -.25, p) | (ring(u, w, -.55, .25, .15, p) & (w > .27)) | ring(u, w, -.35, .62, .1, p)

def heart_s(u, w):
    x = u * 1.15; y = -w * 1.1 + .25
    return (x * x + y * y - 1) ** 3 - x * x * y ** 3 <= 0
def heart_d(u, w, p): return (ring(u, w, -.42, -.32, .25, p) & (u < -.4) & (w < -.25)) | seg(u, w, -.63, -.2, -.6, -.08, p)

def egg_s(u, w):
    a = np.arctan2(w, u); r = np.hypot(u, w); return r <= .9 + .1 * np.sin(a * 3) + .05 * np.sin(a * 5 + 1)
def egg_d(u, w, p): return ring(u, w, .1, .05, .36, p) | seg(u, w, -.05, -.12, .05, -.2, p)

def turtle_s(u, w):
    return (E(u, w, 0, 0, .8, .6) & (w <= .15)) | E(u, w, .9, -.05, .25, .2) | E(u, w, -.5, .28, .18, .15) | E(u, w, .5, .28, .18, .15) | poly([(-.8, 0), (-1, .15), (-.75, .12)])(u, w)
def turtle_d(u, w, p):
    d = seg(u, w, -.8, .15, .8, .15, p) | dot(u, w, 1.0, -.1, .05, p)
    shell = E(u, w, 0, 0, .8, .6) & (w < .12)
    d |= shell & (eline(u, w, 0, -.05, .35, .3, p) | seg(u, w, -.35, -.05, -.75, .1, p) | seg(u, w, .35, -.05, .75, .1, p) | seg(u, w, 0, -.35, 0, -.58, p))
    return d

def balloon_s(u, w): return E(u, w, 0, -.2, .65, .8) | poly([(-.12, .66), (.12, .66), (0, .52)])(u, w) | ((abs(u - .05 * np.sin(w * 9)) < .035) & (w > .6) & (w < 1))
def balloon_d(u, w, p): return ring(u, w, -.2, -.45, .25, p) & (u < -.2) & (w < -.35)

OBJECTS = [   # name, footprint, detail
    ('PIZZA', pizza_s, pizza_d), ('DONUT', donut_s, donut_d), ('GHOST', ghost_s, ghost_d), ('CAT', cat_s, cat_d),
    ('FISH', fish_s, fish_d), ('CHEESE', cheese_s, cheese_d), ('ICE CREAM', icecream_s, icecream_d), ('MUSHROOM', mushroom_s, mushroom_d),
    ('HOUSE', house_s, house_d), ('APPLE', apple_s, apple_d), ('MELON', melon_s, melon_d), ('LADYBUG', bug_s, bug_d),
    ('COOKIE', cookie_s, cookie_d), ('SUN', sun_s, sun_d), ('BURGER', burger_s, burger_d), ('DUCK', duck_s, duck_d),
    ('MOON', moon_s, moon_d), ('HEART', heart_s, heart_d), ('EGG', egg_s, egg_d), ('TURTLE', turtle_s, turtle_d),
    ('BALLOON', balloon_s, balloon_d),
]

# ---------------------------------------------------------------- more things
def cupcake_s(u, w): return poly([(-.7, .05), (.7, .05), (.5, .95), (-.5, .95)])(u, w) | (E(u, w, 0, -.05, .85, .45) & (w <= .1)) | C(u, w, 0, -.55, .25) | C(u, w, 0, -.82, .1)
def cupcake_d(u, w, p):
    d = seg(u, w, -.7, .1, .7, .1, p)
    for x in (-.35, 0, .35): d |= seg(u, w, x * .95, .15, x * .75, .9, p)                        # the paper case's folds
    for cx, cy in ((-.45, -.2), (.4, -.15), (-.05, -.35), (.2, -.3)): d |= seg(u, w, cx - .05, cy, cx + .05, cy - .04, p)
    return d

def mug_s(u, w): return ((abs(u + .15) <= .62) & (w >= -.7) & (w <= .85)) | (ring(u, w, .55, .05, .3, 1, .14) & (u > .4))
def mug_d(u, w, p): return seg(u, w, -.77, -.5, .47, -.5, p) | seg(u, w, -.77, .62, .47, .62, p)

def bell_s(u, w): return (E(u, w, 0, -.1, .62, .75) & (w <= -.05)) | poly([(-.62, -.1), (.62, -.1), (.9, .65), (-.9, .65)])(u, w) | C(u, w, 0, .78, .17) | C(u, w, 0, -.88, .1)
def bell_d(u, w, p): return seg(u, w, -.85, .55, .85, .55, p) | seg(u, w, -.35, -.55, -.5, .3, p)

def tree_s(u, w):
    t = poly([(0, -1), (.5, -.4), (.25, -.4), (.7, .2), (.4, .2), (.85, .7), (-.85, .7), (-.4, .2), (-.7, .2), (-.25, -.4), (-.5, -.4)])(u, w)
    return t | ((abs(u) <= .15) & (w >= .6) & (w <= 1))
def tree_d(u, w, p):
    d = np.zeros(np.shape(u), bool)
    for cx, cy in ((-.1, -.45), (.25, -.05), (-.3, .1), (.1, .45), (-.45, .55), (.5, .55)): d |= ring(u, w, cx, cy, .06, p) | dot(u, w, cx, cy, .02, p)
    return d

def crown_s(u, w): return poly([(-.9, .55), (-.9, -.6), (-.45, -.05), (0, -.75), (.45, -.05), (.9, -.6), (.9, .55)])(u, w)
def crown_d(u, w, p): return seg(u, w, -.9, .25, .9, .25, p) | ring(u, w, 0, .02, .1, p) | ring(u, w, -.5, .07, .08, p) | ring(u, w, .5, .07, .08, p)

def bulb_s(u, w): return C(u, w, 0, -.3, .62) | poly([(-.4, .1), (.4, .1), (.28, .6), (-.28, .6)])(u, w) | ((abs(u) <= .28) & (w >= .55) & (w <= .9))
def bulb_d(u, w, p): return seg(u, w, -.28, .66, .28, .66, p) | seg(u, w, -.28, .78, .28, .78, p) | seg(u, w, -.12, .1, -.06, -.3, p) | seg(u, w, .12, .1, .06, -.3, p) | (ring(u, w, 0, -.3, .1, p) & (w < -.25)) | (ring(u, w, -.15, -.45, .3, p) & (u < -.2) & (w < -.45))

def bone_s(u, w): return ((abs(u) <= .7) & (abs(w) <= .2)) | C(u, w, -.75, -.2, .22) | C(u, w, -.75, .2, .22) | C(u, w, .75, -.2, .22) | C(u, w, .75, .2, .22)
def bone_d(u, w, p): return seg(u, w, -.5, -.08, .4, -.08, p)

def bird_s(u, w): return E(u, w, 0, .1, .7, .5) | C(u, w, -.55, -.35, .35) | poly([(-.85, -.4), (-1, -.3), (-.85, -.25)])(u, w) | poly([(.55, -.05), (1, -.45), (.95, .05), (.6, .3)])(u, w)
def bird_d(u, w, p): return dot(u, w, -.62, -.42, .06, p) | (eline(u, w, .1, .05, .38, .24, p) & (w > .02)) | seg(u, w, -.1, .58, -.2, .75, p, 0)

def butterfly_s(u, w):
    up = E(u, w, -.5, -.35, .5, .45) | E(u, w, .5, -.35, .5, .45); lo = E(u, w, -.38, .4, .35, .38) | E(u, w, .38, .4, .35, .38)
    return up | lo | E(u, w, 0, 0, .12, .7)
def butterfly_d(u, w, p):
    d = seg(u, w, -.1, -.65, -.1, .65, p) | seg(u, w, .1, -.65, .1, .65, p)
    for s in (-1, 1): d |= ring(u, w, s * .5, -.38, .2, p) | dot(u, w, s * .5, -.38, .05, p) | ring(u, w, s * .38, .42, .12, p)
    return d

def flower_s(u, w):
    a = np.arctan2(w, u); r = np.hypot(u, w); return r <= .62 + .38 * np.abs(np.cos(a * 2.5))
def flower_d(u, w, p):
    return ring(u, w, 0, 0, .28, p) | dot(u, w, -.08, -.06, .04, p) | dot(u, w, .09, .05, .04, p) | dot(u, w, -.05, .1, .04, p)

def leaf_s(u, w): return (E(u, w, -.1, 0, .85, .5) & (E(u, w, -.1, -.55, 1.0, 1.0) | (w > 0))) | (seg(u, w, .7, 0, 1, .15, 1, .08))
def leaf_d(u, w, p):
    d = seg(u, w, -.85, 0, .75, 0, p)
    for x in (-.5, -.15, .2, .5): d |= seg(u, w, x, 0, x - .2, -.3, p) | seg(u, w, x, 0, x - .2, .3, p)
    return d

def cactus_s(u, w): return ((abs(u) <= .26) & (w >= -.85) & (w <= .9)) | C(u, w, 0, -.85, .26) | ((u >= -.75) & (u <= -.45) & (w >= -.5) & (w <= .2)) | C(u, w, -.6, -.5, .15) | ((u >= -.75) & (u <= 0) & (w >= .05) & (w <= .3)) | ((u >= .45) & (u <= .75) & (w >= -.7) & (w <= -.05)) | C(u, w, .6, -.7, .15) | ((u >= 0) & (u <= .75) & (w >= -.2) & (w <= .05))
def cactus_d(u, w, p): return seg(u, w, 0, -.95, 0, .85, p) | seg(u, w, -.6, -.55, -.6, .1, p) | seg(u, w, .6, -.75, .6, -.15, p)

def boat_s(u, w): return poly([(-1, .35), (1, .35), (.7, .85), (-.7, .85)])(u, w) | poly([(-.05, -1), (-.05, .25), (-.8, .25)])(u, w) | poly([(.08, -.8), (.08, .25), (.7, .25)])(u, w)
def boat_d(u, w, p): return seg(u, w, -.85, .55, .85, .55, p) | ring(u, w, -.45, .63, .07, p) | ring(u, w, .45, .63, .07, p) | seg(u, w, -.3, -.2, -.3, .15, p)

def tent_s(u, w): return poly([(0, -.85), (1, .75), (-1, .75)])(u, w) | (seg(u, w, 0, -.85, 0, -1, 1, .06))
def tent_d(u, w, p): return poly([(0, -.1), (.35, .75), (-.35, .75)])(u, w) & ~poly([(0, .1), (.25, .75), (-.25, .75)])(u, w) | seg(u, w, 0, -.85, 0, -.1, p)

def star_s(u, w):
    P = [((1 if i % 2 == 0 else .45) * np.cos(-np.pi / 2 + i * np.pi / 5), (1 if i % 2 == 0 else .45) * np.sin(-np.pi / 2 + i * np.pi / 5) + .08) for i in range(10)]
    return poly(P)(u, w)
def star_d(u, w, p): return dot(u, w, -.15, -.05, .06, p) | dot(u, w, .15, -.05, .06, p) | (ring(u, w, 0, .05, .16, p) & (w > .12))

def trophy_s(u, w): return (E(u, w, 0, -.45, .55, .55) & (w >= -.75)) | ((u >= -.55) & (u <= .55) & (w >= -.8) & (w <= -.45)) | (ring(u, w, -.6, -.45, .22, 1, .1) & (u < -.5)) | (ring(u, w, .6, -.45, .22, 1, .1) & (u > .5)) | ((abs(u) <= .1) & (w >= 0) & (w <= .5)) | ((abs(u) <= .45) & (w >= .5) & (w <= .9))
def trophy_d(u, w, p): return seg(u, w, -.35, .68, .35, .68, p) | (ring(u, w, 0, -.4, .22, p) & (w < -.35) & (u < 0)) | star_s((u) / .2, (w + .45) / .2) & (u > 1)

def candy_s(u, w): return E(u, w, 0, 0, .5, .38) | poly([(-.45, 0), (-1, -.45), (-.9, 0), (-1, .45)])(u, w) | poly([(.45, 0), (1, -.45), (.9, 0), (1, .45)])(u, w)
def candy_d(u, w, p): return E(u, w, 0, 0, .5, .38) & (seg(u, w, -.35, .35, -.05, -.4, p) | seg(u, w, -.05, .4, .25, -.35, p) | seg(u, w, .25, .4, .45, -.1, p))

def cherry_s(u, w): return C(u, w, -.45, .45, .42) | C(u, w, .45, .45, .42) | seg(u, w, -.4, .1, .15, -.85, 1, .08) | seg(u, w, .4, .1, .15, -.85, 1, .08) | E(u, w, .45, -.8, .3, .12)
def cherry_d(u, w, p): return (ring(u, w, -.55, .35, .22, p) & (u < -.55) & (w < .35)) | (ring(u, w, .35, .35, .22, p) & (u < .35) & (w < .35))

def strawberry_s(u, w): return poly([(-.8, -.4), (.8, -.4), (.6, .3), (0, 1), (-.6, .3)])(u, w) | E(u, w, 0, -.38, .8, .3) | poly([(-.5, -.6), (0, -.95), (.5, -.6)])(u, w)
def strawberry_d(u, w, p):
    d = seg(u, w, -.75, -.5, .75, -.5, p)
    for cx, cy in ((-.4, -.2), (0, -.15), (.4, -.2), (-.2, .15), (.2, .15), (0, .45), (-.45, .15), (.45, .15)): d |= E(u, w, cx, cy, .035, .06) | dot(u, w, cx, cy, .025, p)
    return d

def pear_s(u, w): return C(u, w, 0, .35, .6) | C(u, w, 0, -.3, .38) | poly([(-.38, -.3), (.38, -.3), (.58, .3), (-.58, .3)])(u, w) | ((abs(u - .05) < .06) & (w > -.95) & (w < -.6))
def pear_d(u, w, p): return ring(u, w, -.2, .35, .3, p) & (u < -.25) & (w > .2) & (w < .55)

def lemon_s(u, w): return E(u, w, 0, 0, .78, .55) | poly([(.7, -.15), (1, 0), (.7, .15)])(u, w) | poly([(-.7, -.15), (-1, 0), (-.7, .15)])(u, w)
def lemon_d(u, w, p): return (eline(u, w, -.1, -.1, .45, .3, p) & (w < -.2) & (u < .2)) | dot(u, w, .3, .15, .03, p) | dot(u, w, -.2, .25, .03, p) | dot(u, w, .1, -.3, .03, p)

def cloud_s(u, w): return C(u, w, -.5, .15, .38) | C(u, w, 0, -.15, .52) | C(u, w, .52, .1, .4) | ((abs(u) <= .85) & (w >= .1) & (w <= .5)) | C(u, w, -.85, .35, .15) | C(u, w, .85, .35, .15)
def cloud_d(u, w, p): return (ring(u, w, 0, -.15, .38, p) & (w < -.25) & (u < 0)) | (ring(u, w, .52, .1, .26, p) & (w < 0) & (u > .5))

def snowman_s(u, w): return C(u, w, 0, .45, .52) | C(u, w, 0, -.3, .38) | ((abs(u) <= .3) & (w >= -.95) & (w <= -.6)) | ((abs(u) <= .45) & (w >= -.66) & (w <= -.58))
def snowman_d(u, w, p): return dot(u, w, -.12, -.35, .05, p) | dot(u, w, .12, -.35, .05, p) | poly([(0, -.25), (.25, -.2), (0, -.15)])(u, w) | dot(u, w, 0, .25, .05, p) | dot(u, w, 0, .5, .05, p) | dot(u, w, 0, .75, .05, p) | seg(u, w, -.3, -.62, .3, -.62, p)

def rocket_s(u, w): return E(u, w, 0, -.15, .42, .75) | poly([(-.38, .15), (-.8, .7), (-.3, .5)])(u, w) | poly([(.38, .15), (.8, .7), (.3, .5)])(u, w) | poly([(-.2, .55), (.2, .55), (0, .85)])(u, w)
def rocket_d(u, w, p): return ring(u, w, 0, -.25, .16, p) | seg(u, w, -.32, -.6, .32, -.6, p) | seg(u, w, 0, .25, 0, .52, p)

def umbrella_s(u, w): return (E(u, w, 0, -.1, 1, .7) & (w <= -.05) & ~((w > -.25) & (np.abs(((u + 1) / .5) % 1 - .5) < .3 * ((w + .25) / .2)))) | ((abs(u) <= .07) & (w >= -.1) & (w <= .75)) | (ring(u, w, -.18, .75, .18, 1, .07) & (w > .75))
def umbrella_d(u, w, p): return seg(u, w, 0, -.75, -.5, -.08, p) | seg(u, w, 0, -.75, .5, -.08, p)

def car_s(u, w): return ((abs(u) <= .95) & (w >= -.05) & (w <= .45)) | poly([(-.55, -.05), (-.35, -.55), (.35, -.55), (.6, -.05)])(u, w) | C(u, w, -.55, .5, .25) | C(u, w, .55, .5, .25)
def car_d(u, w, p): return ring(u, w, -.55, .5, .12, p) | ring(u, w, .55, .5, .12, p) | (poly([(-.45, -.1), (-.3, -.45), (-.02, -.45), (-.02, -.1)])(u, w) ^ poly([(-.38, -.15), (-.26, -.4), (-.07, -.4), (-.07, -.15)])(u, w)) | (poly([(.06, -.1), (.06, -.45), (.32, -.45), (.5, -.1)])(u, w) ^ poly([(.11, -.15), (.11, -.4), (.28, -.4), (.42, -.15)])(u, w)) | dot(u, w, .85, .1, .05, p)

def owl_s(u, w): return E(u, w, 0, .1, .75, .85) | poly([(-.7, -.4), (-.6, -.95), (-.25, -.65)])(u, w) | poly([(.7, -.4), (.6, -.95), (.25, -.65)])(u, w)
def owl_d(u, w, p): return ring(u, w, -.3, -.3, .22, p) | ring(u, w, .3, -.3, .22, p) | dot(u, w, -.3, -.3, .08, p) | dot(u, w, .3, -.3, .08, p) | poly([(-.08, -.08), (.08, -.08), (0, .08)])(u, w) | (ring(u, w, -.2, .45, .15, p) & (w > .45)) | (ring(u, w, .2, .45, .15, p) & (w > .45)) | (ring(u, w, 0, .65, .15, p) & (w > .65))

OBJECTS += [
    ('CUPCAKE', cupcake_s, cupcake_d), ('MUG', mug_s, mug_d), ('BELL', bell_s, bell_d), ('TREE', tree_s, tree_d), ('CROWN', crown_s, crown_d),
    ('BULB', bulb_s, bulb_d), ('BONE', bone_s, bone_d), ('BIRD', bird_s, bird_d), ('BUTTERFLY', butterfly_s, butterfly_d), ('FLOWER', flower_s, flower_d),
    ('LEAF', leaf_s, leaf_d), ('CACTUS', cactus_s, cactus_d), ('BOAT', boat_s, boat_d), ('TENT', tent_s, tent_d), ('STAR', star_s, star_d),
    ('TROPHY', trophy_s, trophy_d), ('CANDY', candy_s, candy_d), ('CHERRIES', cherry_s, cherry_d), ('STRAWBERRY', strawberry_s, strawberry_d), ('PEAR', pear_s, pear_d),
    ('LEMON', lemon_s, lemon_d), ('CLOUD', cloud_s, cloud_d), ('SNOWMAN', snowman_s, snowman_d), ('ROCKET', rocket_s, rocket_d), ('UMBRELLA', umbrella_s, umbrella_d),
    ('CAR', car_s, car_d), ('OWL', owl_s, owl_d),
]
