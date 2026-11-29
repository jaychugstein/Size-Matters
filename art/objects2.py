# The second set of things (objects.py has the first 48). Same rules: a footprint (that's what's counted) and drawn-on
# black detail; unit space about -1..1 with y pointing down; p is one screen pixel in unit space.
import numpy as np
from objects import C, E, ring, eline, seg, poly, dot

def R(u, w, x0, y0, x1, y1): return (u >= x0) & (u <= x1) & (w >= y0) & (w <= y1)                    # a filled box
def RR(u, w, x0, y0, x1, y1, r):                                                                         # a box with round corners
    cx = np.clip(u, x0 + r, x1 - r); cy = np.clip(w, y0 + r, y1 - r)
    return (u - cx) ** 2 + (w - cy) ** 2 <= r * r
def turn(u, w, deg):                                                                                      # unit space turned by deg
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); return u * c + w * s, -u * s + w * c
def box(u, w, x0, y0, x1, y1, p):                                                                         # a box drawn as a line
    return seg(u, w, x0, y0, x1, y0, p) | seg(u, w, x1, y0, x1, y1, p) | seg(u, w, x1, y1, x0, y1, p) | seg(u, w, x0, y1, x0, y0, p)
def arc(u, w, cx, cy, r, a0, a1, p):                                                                      # part of a circle (angles in degrees, 0 = right, 90 = down)
    a = np.degrees(np.arctan2(w - cy, u - cx)) % 360; a0 %= 360; a1 %= 360
    inside = (a >= a0) & (a <= a1) if a0 <= a1 else (a >= a0) | (a <= a1)
    return ring(u, w, cx, cy, r, p) & inside

# ---- 1 guitar
def guitar_s(u, w): return C(u, w, -.35, .35, .48) | C(u, w, -.05, .02, .36) | seg(u, w, 0, -.05, .75, -.6, 1, .14) | RR(u, w, .7, -.85, 1, -.5, .06)
def guitar_d(u, w, p): return ring(u, w, -.25, .25, .14, p) | seg(u, w, -.6, .55, -.3, .62, p) | dot(u, w, .8, -.75, .03, p) | dot(u, w, .9, -.62, .03, p)
# ---- 2 sneaker
def sneaker_s(u, w): return poly([(-.95, .1), (-.9, -.55), (-.35, -.5), (-.1, -.15), (.6, .05), (.95, .25), (.95, .55), (-.95, .55)])(u, w) | RR(u, w, -.95, .3, .95, .62, .1)
def sneaker_d(u, w, p):
    d = seg(u, w, -.95, .35, .95, .35, p) | seg(u, w, -.85, -.35, -.4, -.33, p)
    for k in range(4): x = -.55 + k * .17; d |= seg(u, w, x, -.38 + k * .1, x + .12, -.3 + k * .1, p)
    d |= dot(u, w, .78, .48, .03, p) | dot(u, w, .55, .48, .03, p) | dot(u, w, .32, .48, .03, p) | dot(u, w, .09, .48, .03, p)
    return d
# ---- 3 teapot
def teapot_s(u, w): return E(u, w, -.05, .2, .62, .5) | poly([(.45, .25), (.95, -.35), (1, -.25), (.55, .45)])(u, w) | (ring(u, w, -.68, .15, .26, 1, .09) & (u < -.55)) | (E(u, w, -.05, -.25, .35, .18) & (w < -.25)) | C(u, w, -.05, -.48, .09) | RR(u, w, -.42, .6, .32, .76, .05)
def teapot_d(u, w, p): return seg(u, w, -.42, -.25, .32, -.25, p) | (ring(u, w, -.25, .2, .25, p) & (u < -.25) & (w < .2)) | seg(u, w, -.42, .64, .32, .64, p)
# ---- 4 hot dog
def hotdog_s(u, w): return RR(u, w, -1, -.2, 1, .2, .2) | RR(u, w, -.88, -.05, .88, .45, .22)
def hotdog_d(u, w, p): return seg(u, w, -.85, .02, .85, .02, p) | (abs(w + .02 - .07 * np.sin(u * 14)) < p * .6) & (abs(u) < .75) | seg(u, w, -.7, .3, .7, .3, p)
# ---- 5 boot
def boot_s(u, w): return R(u, w, -.55, -1, .05, .5) | RR(u, w, -.55, .1, .85, .75, .18) | R(u, w, -.62, -1, .12, -.82)
def boot_d(u, w, p): return seg(u, w, -.55, .55, .85, .55, p) | seg(u, w, -.62, -.82, .12, -.82, p) | dot(u, w, -.25, -.55, .03, p) | dot(u, w, -.25, -.3, .03, p) | dot(u, w, -.25, -.05, .03, p) | (ring(u, w, .2, .45, .3, p) & (w < .3) & (u > .2))
# ---- 6 kite
KITE = poly([(-.1, -.95), (.75, -.4), (.25, .55), (-.6, -.1)])
def kite_s(u, w): return KITE(u, w) | ((abs(w - .55 - .1 * np.sin(u * 10)) < .045) & (u > -.9) & (u < .25)) | E(u, w, -.35, .62, .09, .05) | E(u, w, -.7, .5, .09, .05)
def kite_d(u, w, p): return KITE(u, w) & (seg(u, w, -.1, -.95, .25, .55, p) | seg(u, w, -.6, -.1, .75, -.4, p))
# ---- 7 anchor
def anchor_s(u, w): return (ring(u, w, 0, -.72, .17, 1, .11)) | R(u, w, -.15, -.58, .15, .7) | R(u, w, -.52, -.47, .52, -.27) | (ring(u, w, 0, .05, .72, 1, .2) & (w > .1)) | poly([(-.95, .05), (-.6, .2), (-.95, .4)])(u, w) | poly([(.95, .05), (.6, .2), (.95, .4)])(u, w)
def anchor_d(u, w, p): return seg(u, w, -.03, -.55, -.03, .7, p)
# ---- 8 key
def key_s(u, w): return C(u, w, -.6, 0, .4) | R(u, w, -.25, -.1, 1, .1) | R(u, w, .6, .1, .72, .35) | R(u, w, .82, .1, .94, .28)
def key_d(u, w, p): return C(u, w, -.6, 0, .14)                  # (just the hole in its bow: a line down the blade cost too many lit pixels)
# ---- 9 piggy bank
def piggy_s(u, w): return E(u, w, 0, .05, .85, .6) | RR(u, w, -1.05, -.12, -.75, .22, .08) | poly([(-.45, -.45), (-.3, -.8), (-.15, -.5)])(u, w) | R(u, w, -.55, .5, -.35, .85) | R(u, w, .3, .5, .5, .85) | (ring(u, w, .95, -.05, .12, 1, .05) & (u > .85))
def piggy_d(u, w, p): return dot(u, w, -.55, -.2, .055, p) | dot(u, w, -.95, .0, .03, p) | dot(u, w, -.95, .12, .03, p) | seg(u, w, -.1, -.5, .2, -.5, p, 1.2) | (ring(u, w, .1, .05, .5, p) & (w > .35) & (abs(u - .1) < .3))
# ---- 10 robot
def robot_s(u, w): return RR(u, w, -.55, -.75, .55, -.15, .08) | RR(u, w, -.65, -.1, .65, .7, .08) | R(u, w, -.05, -1, .05, -.75) | C(u, w, 0, -.95, .08) | R(u, w, -.9, -.05, -.68, .45) | R(u, w, .68, -.05, .9, .45) | R(u, w, -.45, .7, -.15, 1) | R(u, w, .15, .7, .45, 1)
def robot_d(u, w, p): return ring(u, w, -.25, -.48, .12, p) | ring(u, w, .25, -.48, .12, p) | dot(u, w, -.25, -.48, .04, p) | dot(u, w, .25, -.48, .04, p) | box(u, w, -.25, -.3, .25, -.22, p) | box(u, w, -.35, .05, .35, .45, p) | dot(u, w, -.15, .25, .04, p) | dot(u, w, .15, .25, .04, p) | seg(u, w, -.05, .15, .05, .15, p)
# ---- 11 dinosaur
def dino_s(u, w):                                          # a long-necked one: big body, neck up to a little head, long tail
    body = E(u, w, -.05, .25, .55, .35); neck = poly([(.25, .05), (.55, -.5), (.72, -.45), (.5, .2)])(u, w); head = E(u, w, .72, -.55, .2, .12)
    tail = poly([(-.5, .15), (-1, .45), (-.5, .45)])(u, w); legs = R(u, w, -.45, .4, -.28, .9) | R(u, w, -.15, .4, .02, .9) | R(u, w, .15, .4, .32, .9)
    return body | neck | head | tail | legs
def dino_d(u, w, p): return dot(u, w, .78, -.59, .04, p) | (ring(u, w, -.05, .25, .38, p) & (w < .05) & (u > -.35) & (u < .25)) | seg(u, w, -.28, .62, -.15, .62, p)
# ---- 12 shark
def shark_s(u, w): return E(u, w, -.05, .15, .85, .32) | poly([(-.25, -.1), (0, -.75), (.2, -.1)])(u, w) | poly([(.7, .1), (1, -.4), (.88, .15), (1, .55)])(u, w) | poly([(-.2, .35), (.05, .75), (.1, .35)])(u, w)
def shark_d(u, w, p): return dot(u, w, -.6, .05, .05, p) | seg(u, w, -.85, .25, -.55, .3, p) | seg(u, w, -.4, .05, -.4, .3, p) | seg(u, w, -.33, .05, -.33, .3, p) | seg(u, w, -.26, .07, -.26, .28, p)
# ---- 13 whale
def whale_s(u, w):
    body = (E(u, w, -.15, .1, .8, .5) & (w < .45)) | (R(u, w, -.75, .1, .4, .45) & E(u, w, -.15, .1, .9, .6))
    tail = poly([(.5, .1), (.85, -.2), (1, -.55), (.88, -.15), (.95, .1), (.65, .35)])(u, w) | poly([(.85, -.2), (.6, -.6), (.75, -.15)])(u, w)
    spout = ((abs(u + .45) < .05) & (w > -.75) & (w < -.4)) | (ring(u, w, -.6, -.75, .15, 1, .05) & (w < -.75)) | (ring(u, w, -.3, -.75, .15, 1, .05) & (w < -.75))
    return body | tail | spout
def whale_d(u, w, p): return dot(u, w, -.7, .05, .05, p) | (ring(u, w, -.75, .15, .3, p) & (w > .3) & (u > -.95)) | seg(u, w, -.4, .32, .2, .32, p) | seg(u, w, -.3, .4, .15, .4, p)

# ---- 14 snail
def snail_s(u, w): return C(u, w, .05, -.1, .58) | RR(u, w, -.95, .35, .85, .58, .11) | poly([(-.95, .4), (-.75, -.05), (-.55, .4)])(u, w) | seg(u, w, -.82, -.05, -.9, -.4, 1, .04) | seg(u, w, -.72, -.05, -.65, -.4, 1, .04)
def snail_d(u, w, p):
    t = np.arctan2(w + .1, u - .05) % (2 * np.pi); r = np.hypot(u - .05, w + .1)
    spiral = (abs(((r - .06 * t / (2 * np.pi) * 2.5) / .155) % 1 - .5) > .5 - p * .6 / .155) & (r < .5) & (r > .05)
    return spiral | dot(u, w, -.78, .1, .04, p)
# ---- 15 pineapple
def pineapple_s(u, w): return E(u, w, 0, .3, .5, .66) | poly([(-.35, -.35), (-.5, -.85), (-.15, -.5), (0, -1), (.15, -.5), (.5, -.85), (.35, -.35)])(u, w)
def pineapple_d(u, w, p):
    body = E(u, w, 0, .3, .45, .6)
    d = body & ((abs(((u + w) / .28) % 1 - .5) > .5 - p * .6 / .28 * 1.4) | (abs(((u - w) / .28) % 1 - .5) > .5 - p * .6 / .28 * 1.4))
    return d | seg(u, w, -.35, -.33, .35, -.33, p)
# ---- 16 banana
def banana_s(u, w):
    r = np.hypot(u, w + 1.1); a = np.arctan2(u, w + 1.1)
    return (r >= 1.08) & (r <= 1.08 + .58 * np.cos(a * 1.3)) & (abs(a) < 1.05) | E(u, w, .95, -.45, .1, .14)
def banana_d(u, w, p):
    r = np.hypot(u, w + 1.1); a = np.arctan2(u, w + 1.1)
    return np.zeros(np.shape(u), bool)                       # (no lines on it: a line across its tip cut a crumb off the end)
# ---- 17 carrot
def carrot_s(u, w):
    u, w = turn(u * 1.25, w * 1.25, -50); return poly([(-.5, -.35), (.5, -.35), (0, 1)])(u, w) | E(u, w, 0, -.38, .5, .14) | poly([(-.1, -.45), (-.45, -1), (-.05, -.6), (0, -1), (.08, -.6), (.45, -.95), (.12, -.45)])(u, w)
def carrot_d(u, w, p):
    u, w = turn(u * 1.25, w * 1.25, -50); p *= 1.25; return seg(u, w, -.28, 0, -.08, 0, p) | seg(u, w, .25, .2, .05, .22, p) | seg(u, w, -.15, .45, 0, .45, p) | seg(u, w, .12, .65, .02, .66, p) | seg(u, w, -.38, -.28, .38, -.28, p)
# ---- 18 cake (a slice)
def cake_s(u, w): return poly([(-.95, .7), (-.95, -.2), (.7, -.65), (.95, -.55), (.95, .7)])(u, w) | C(u, w, .62, -.78, .14)
def cake_d(u, w, p): return seg(u, w, -.95, .2, .95, .2, p) | seg(u, w, -.95, -.2, .95, -.55, p) | seg(u, w, -.95, -.05, .95, -.4, p) | (abs(w - .2 - .07 * np.sin(u * 12)) < p * .6) | dot(u, w, .58, -.84, .04, p)
# ---- 19 lollipop
def lolly_s(u, w): return C(u, w, 0, -.35, .6) | R(u, w, -.06, .2, .06, 1)
def lolly_d(u, w, p):
    t = np.arctan2(w + .35, u); r = np.hypot(u, w + .35)
    return (abs(((r * 3.5 - t / (2 * np.pi)) % 1) - .5) > .5 - p * .6 * 3.5) & (r < .55) & (r > .06)
# ---- 20 alarm clock
def clock_s(u, w): return C(u, w, 0, .05, .7) | C(u, w, -.55, -.62, .25) | C(u, w, .55, -.62, .25) | poly([(-.5, .6), (-.7, .95), (-.5, .95), (-.3, .7)])(u, w) | poly([(.5, .6), (.7, .95), (.5, .95), (.3, .7)])(u, w)
def clock_d(u, w, p):
    d = ring(u, w, 0, .05, .58, p) | seg(u, w, 0, .05, 0, -.35, p) | seg(u, w, 0, .05, .28, .2, p)
    for k in range(12): a = k * np.pi / 6; d |= dot(u, w, .47 * np.cos(a), .05 + .47 * np.sin(a), .03, p)
    return d | (ring(u, w, -.55, -.62, .25, p) & (w > -.55)) | (ring(u, w, .55, -.62, .25, p) & (w > -.55))
# ---- 21 camera
def camera_s(u, w): return RR(u, w, -.95, -.4, .95, .6, .12) | RR(u, w, -.35, -.65, .25, -.35, .06) | R(u, w, .55, -.55, .8, -.4)
def camera_d(u, w, p): return ring(u, w, -.05, .12, .38, p) | ring(u, w, -.05, .12, .22, p) | (ring(u, w, -.12, .05, .1, p) & (w < .05)) | seg(u, w, -.95, -.2, -.48, -.2, p) | seg(u, w, .38, -.2, .95, -.2, p) | box(u, w, .55, -.3, .8, -.15, p)
# ---- 22 lamp
def lamp_s(u, w): return poly([(-.45, -.8), (.45, -.8), (.85, .05), (-.85, .05)])(u, w) | R(u, w, -.08, .05, .08, .65) | E(u, w, 0, .72, .55, .16)
def lamp_d(u, w, p): return seg(u, w, -.78, -.08, .78, -.08, p) | seg(u, w, -.42, -.7, .42, -.7, p) | seg(u, w, -.45, .68, .45, .68, p) | seg(u, w, .3, .05, .32, .3, p) | dot(u, w, .31, .33, .04, p)
# ---- 23 chair
def chair_s(u, w): return R(u, w, -.7, -.85, -.4, .8) | R(u, w, -.7, -.05, .75, .25) | R(u, w, .45, .2, .75, .8) | R(u, w, -.7, -.85, .15, -.6)
def chair_d(u, w, p): return seg(u, w, -.4, -.35, .1, -.35, p) | seg(u, w, -.4, -.2, .1, -.2, p) | seg(u, w, -.65, .1, .7, .1, p) | seg(u, w, -.55, -.75, .05, -.75, p)
# ---- 24 sock
def sock_s(u, w): return R(u, w, -.45, -1, .2, .2) | RR(u, w, -.45, -.1, .95, .5, .3) | C(u, w, .65, .2, .3)
def sock_d(u, w, p): return seg(u, w, -.45, -.7, .2, -.7, p) | seg(u, w, -.45, -.55, .2, -.55, p) | (ring(u, w, .65, .2, .2, p) & (u > .55)) | (ring(u, w, -.45, .2, .25, p) & (u < -.3) & (w > .1)) | seg(u, w, -.25, -.3, .0, -.3, p)
# ---- 25 mitten
def mitten_s(u, w): return RR(u, w, -.45, -.85, .45, .6, .4) | E(u, w, -.55, -.05, .2, .32) | R(u, w, -.5, .55, .5, .95)
def mitten_d(u, w, p): return seg(u, w, -.5, .62, .5, .62, p) | seg(u, w, -.5, .78, .5, .78, p) | (ring(u, w, -.35, -.05, .2, p) & (u > -.4) & (u < -.2)) | dot(u, w, .1, -.35, .05, p) | dot(u, w, .2, 0, .05, p) | dot(u, w, 0, .25, .05, p)
# ---- 26 top hat
def tophat_s(u, w): return R(u, w, -.5, -.85, .5, .55) | E(u, w, 0, .58, .95, .22)
def tophat_d(u, w, p): return seg(u, w, -.5, .1, .5, .1, p) | seg(u, w, -.5, .35, .5, .35, p) | seg(u, w, -.35, -.65, -.35, -.05, p) | seg(u, w, -.5, .55, .5, .55, p)

# ---- 27 sunglasses
def shades_s(u, w): return RR(u, w, -.95, -.35, -.1, .3, .2) | RR(u, w, .1, -.35, .95, .3, .2) | R(u, w, -.2, -.3, .2, -.15) | R(u, w, -1, -.35, 1, -.2)
def shades_d(u, w, p): return seg(u, w, -.75, -.15, -.5, -.15, p) | seg(u, w, .3, -.15, .55, -.15, p) | seg(u, w, -.8, .0, -.65, -.12, p) | seg(u, w, .25, .0, .4, -.12, p)
# ---- 28 lighthouse
def lighthouse_s(u, w): return poly([(-.4, .85), (-.25, -.3), (.25, -.3), (.4, .85)])(u, w) | R(u, w, -.32, -.65, .32, -.3) | poly([(-.38, -.65), (0, -.95), (.38, -.65)])(u, w) | R(u, w, -.75, .8, .75, .98) | poly([(.32, -.6), (1, -.85), (1, -.25), (.32, -.4)])(u, w)
def lighthouse_d(u, w, p): return seg(u, w, -.36, .55, .36, .55, p) | seg(u, w, -.31, .1, .31, .1, p) | seg(u, w, -.28, -.25, .28, -.25, p) | box(u, w, -.18, -.6, .18, -.38, p) | box(u, w, -.08, .62, .08, .85, p)
# ---- 29 castle
def castle_s(u, w):
    s = R(u, w, -.75, -.3, .75, .85) | R(u, w, -.95, -.65, -.55, .85) | R(u, w, .55, -.65, .95, .85)
    for x in (-.95, -.75, .55, .75): s |= R(u, w, x, -.85, x + .14, -.6)
    for x in (-.4, -.1, .2): s |= R(u, w, x, -.45, x + .17, -.25)
    return s
def castle_d(u, w, p): return (E(u, w, 0, .55, .25, .32) ^ E(u, w, 0, .55, .25 - p * .9, .32 - p * .9)) & (w < .85) | seg(u, w, -.25, .85, .25, .85, p) | box(u, w, -.82, -.35, -.68, -.15, p) | box(u, w, .68, -.35, .82, -.15, p) | seg(u, w, 0, .25, 0, .85, p)
# ---- 30 plane
def plane_s(u, w): return E(u, w, 0, 0, .95, .3) | poly([(-.15, -.1), (.3, -.1), (-.1, -.85), (-.4, -.85)])(u, w) | poly([(-.15, .1), (.3, .1), (-.1, .85), (-.4, .85)])(u, w) | poly([(-.7, 0), (-.95, -.4), (-.8, -.4), (-.55, -.05)])(u, w) | poly([(-.7, 0), (-.95, .4), (-.8, .4), (-.55, .05)])(u, w)
def plane_d(u, w, p):
    d = seg(u, w, -.25, -.55, .0, -.12, p) | seg(u, w, -.25, .55, .0, .12, p)
    for x in (.3, .45, .6): d |= dot(u, w, x, 0, .03, p)
    return d | (ring(u, w, .75, 0, .12, p) & (u > .78))
# ---- 31 train (engine)
def train_s(u, w): return R(u, w, -.95, -.25, .55, .55) | R(u, w, -.95, -.8, -.35, -.2) | R(u, w, .25, -.65, .45, -.25) | R(u, w, .15, -.8, .55, -.62) | poly([(.55, .2), (1, .55), (.55, .55)])(u, w) | C(u, w, -.6, .65, .25) | C(u, w, -.05, .65, .25) | C(u, w, .4, .68, .18)
def train_d(u, w, p): return box(u, w, -.85, -.7, -.45, -.35, p) | seg(u, w, -.95, .05, .55, .05, p) | ring(u, w, -.6, .65, .12, p) | ring(u, w, -.05, .65, .12, p) | seg(u, w, -.6, .65, -.05, .65, p) | seg(u, w, -.35, -.25, -.35, .55, p)
# ---- 32 skateboard
def skate_s(u, w): return RR(u, w, -1, -.25, 1, .02, .13) | C(u, w, -.6, .25, .2) | C(u, w, .6, .25, .2) | R(u, w, -.7, .0, -.5, .1) | R(u, w, .5, .0, .7, .1)
def skate_d(u, w, p): return dot(u, w, -.6, .25, .06, p) | dot(u, w, .6, .25, .06, p) | seg(u, w, -.3, -.12, .3, -.12, p) | dot(u, w, -.8, -.12, .03, p) | dot(u, w, .8, -.12, .03, p)
# ---- 33 football
def football_s(u, w): return (abs(w) <= .6 * np.sqrt(np.clip(1 - u * u, 0, 1)) * (1 - .15 * u * u))
def football_d(u, w, p):
    d = seg(u, w, -.35, 0, .35, 0, p)
    for x in (-.25, -.12, 0, .12, .25): d |= seg(u, w, x, -.1, x, .1, p)
    return d | (ring(u, w, -1.15, 0, .55, p) & (abs(w) < .45)) | (ring(u, w, 1.15, 0, .55, p) & (abs(w) < .45))
# ---- 34 bowling pin
PIN_W = [-1, -.8, -.6, -.4, -.25, -.1, .2, .5, .75, .95]; PIN_R = [.0, .17, .2, .14, .11, .17, .34, .38, .3, .2]
def pin_s(u, w):
    u, w = turn(u * 1.15, w * 1.15, -35); return (abs(u) <= np.interp(w, PIN_W, PIN_R) * 1.15) & (w >= -.95) & (w <= .95)
def pin_d(u, w, p):
    u, w = turn(u * 1.15, w * 1.15, -35); p *= 1.15; return seg(u, w, -.14, -.38, .14, -.38, p) | seg(u, w, -.13, -.3, .13, -.3, p) | (ring(u, w, -.05, .35, .22, p) & (u < -.12) & (w < .4) & (w > .1))
# ---- 35 acorn
def acorn_s(u, w): return (E(u, w, 0, -.3, .68, .45) & (w < -.15)) | R(u, w, -.68, -.3, .68, -.1) | E(u, w, 0, .1, .55, .75) & (w > -.15) | R(u, w, -.05, -.95, .08, -.65)
def acorn_d(u, w, p):
    cap = (E(u, w, 0, -.3, .68, .45) & (w < -.15)) | R(u, w, -.68, -.3, .68, -.1)
    d = cap & (abs(((u + w) / .3) % 1 - .5) > .5 - p * .6 / .3 * 1.4)   # (stripes one way only: a crisscross left tiny loose bits)
    return d | seg(u, w, -.65, -.1, .65, -.1, p) | (ring(u, w, -.15, .25, .25, p) & (u < -.2) & (w > .1) & (w < .45))
# ---- 36 pumpkin
def pumpkin_s(u, w): return E(u, w, -.45, .15, .5, .65) | E(u, w, .45, .15, .5, .65) | E(u, w, 0, .15, .5, .7) | poly([(-.08, -.5), (-.02, -.9), (.18, -.92), (.1, -.5)])(u, w)
def pumpkin_d(u, w, p): return (eline(u, w, 0, .15, .38, .62, p) & (abs(w - .15) < .5)) | (eline(u, w, 0, .15, .72, .66, p) & (abs(w - .15) < .45) & (abs(u) > .5))
# ---- 37 popsicle
def pops_s(u, w): return RR(u, w, -.45, -1, .45, .45, .42) | RR(u, w, -.1, .4, .1, 1, .08)
def pops_d(u, w, p): return seg(u, w, -.45, -.25, .45, -.4, p) | (abs(w + .25 - .06 * np.sin(u * 15)) < p * .6) & (abs(u) < .4) | seg(u, w, -.15, -.7, -.15, -.45, p) | seg(u, w, .15, .05, .15, .3, p)
# ---- 38 taco
def taco_s(u, w): return (C(u, w, 0, .6, 1) & (w <= .55)) | (E(u, w, 0, -.15, .9, .25) & (w < .1))
def taco_d(u, w, p):
    d = ring(u, w, 0, .6, .82, p) & (w < .5) & (w > -.25)
    for x in (-.6, -.3, 0, .3, .6): d |= ring(u, w, x, -.2, .1, p) & (w < -.15)
    return d
# ---- 39 sandwich
def bottle_s(u, w): return RR(u, w, -.4, -.35, .4, .95, .14) | poly([(-.4, -.25), (-.15, -.65), (.15, -.65), (.4, -.25)])(u, w) | R(u, w, -.13, -.95, .13, -.6) | R(u, w, -.17, -.98, .17, -.85)
def bottle_d(u, w, p): return box(u, w, -.4, .05, .4, .55, p) | seg(u, w, -.2, .3, .2, .3, p) | seg(u, w, -.17, -.82, .17, -.82, p) | seg(u, w, -.25, -.25, -.25, -.05, p)

# ---- 40 octopus
def octo_s(u, w):
    s = E(u, w, 0, -.3, .6, .55) & (w < .15) | E(u, w, 0, .1, .5, .14)   # (the head, and a skirt under it the arms all hang from)
    for k in range(5):
        x0 = -.42 + k * .21; s |= (abs(u - x0 - .12 * np.sin((w - .1) * 7 + k)) < .09) & (w >= .05) & (w <= .85 - .1 * (k % 2))
    return s
def octo_d(u, w, p): return C(u, w, -.22, -.35, .1) | C(u, w, .22, -.35, .1) | (ring(u, w, 0, -.15, .15, p) & (w > -.1) & (w < .1)) | (ring(u, w, -.25, -.55, .25, p) & (u < -.3) & (w < -.55))
# ---- 41 crab
def crab_s(u, w): return E(u, w, 0, .2, .65, .4) | C(u, w, -.78, -.45, .22) | C(u, w, .78, -.45, .22) | seg(u, w, -.5, .05, -.75, -.3, 1, .07) | seg(u, w, .5, .05, .75, -.3, 1, .07) | seg(u, w, -.2, -.1, -.25, -.4, 1, .04) | seg(u, w, .2, -.1, .25, -.4, 1, .04) | C(u, w, -.25, -.42, .08) | C(u, w, .25, -.42, .08) | (seg(u, w, -.55, .35, -.95, .65, 1, .05) | seg(u, w, -.5, .5, -.8, .85, 1, .05) | seg(u, w, .55, .35, .95, .65, 1, .05) | seg(u, w, .5, .5, .8, .85, 1, .05))
def crab_d(u, w, p): return dot(u, w, -.25, -.42, .04, p) | dot(u, w, .25, -.42, .04, p) | poly([(-.78, -.45), (-.6, -.6), (-.6, -.45)])(u, w) | poly([(.78, -.45), (.6, -.6), (.6, -.45)])(u, w) | (ring(u, w, 0, .1, .18, p) & (w > .15))
# ---- 42 jellyfish
def jelly_s(u, w):
    s = (E(u, w, 0, -.1, .75, .7) & (w < -.05)) | (abs(w + .05 - .05 * np.sin(u * 20)) < .07) & (abs(u) < .75)
    for k in range(4):
        x0 = -.45 + k * .3; s |= (abs(u - x0 - .08 * np.sin(w * 9 + k * 2)) < .05) & (w > -.05) & (w < .95 - .12 * (k % 2))
    return s
def jelly_d(u, w, p): return dot(u, w, -.25, -.35, .05, p) | dot(u, w, .25, -.35, .05, p) | (ring(u, w, 0, -.25, .12, p) & (w > -.2)) | (ring(u, w, -.3, -.4, .3, p) & (u < -.35) & (w < -.45))
# ---- 43 frog
def frog_s(u, w): return E(u, w, 0, .2, .8, .55) | C(u, w, -.45, -.35, .25) | C(u, w, .45, -.35, .25) | E(u, w, -.75, .7, .3, .14) | E(u, w, .75, .7, .3, .14)
def frog_d(u, w, p): return C(u, w, -.45, -.35, .1) | C(u, w, .45, -.35, .1) | (ring(u, w, 0, -.05, .5, p) & (w > .3) & (abs(u) < .45)) | dot(u, w, -.1, .05, .03, p) | dot(u, w, .1, .05, .03, p)
# ---- 44 bunny
def bunny_s(u, w): return C(u, w, 0, .3, .55) | E(u, w, -.22, -.5, .14, .45) | E(u, w, .22, -.5, .14, .45)
def bunny_d(u, w, p): return E(u, w, -.22, -.5, .05, .3) | E(u, w, .22, -.5, .05, .3) | dot(u, w, -.2, .2, .06, p) | dot(u, w, .2, .2, .06, p) | poly([(-.07, .35), (.07, .35), (0, .43)])(u, w) | seg(u, w, -.15, .45, -.45, .42, p) | seg(u, w, .15, .45, .45, .42, p) | seg(u, w, -.15, .5, -.42, .55, p) | seg(u, w, .15, .5, .42, .55, p)
# ---- 45 bee
def tooth_s(u, w):                                         # a happy tooth
    top = RR(u, w, -.7, -.85, .7, .15, .35); roots = poly([(-.7, 0), (-.55, .9), (-.3, .9), (-.12, .35), (.12, .35), (.3, .9), (.55, .9), (.7, 0)])(u, w)
    return (top | roots) & ~(C(u, w, 0, -.95, .2))
def tooth_d(u, w, p): return dot(u, w, -.25, -.3, .06, p) | dot(u, w, .25, -.3, .06, p) | (ring(u, w, 0, -.15, .2, p) & (w > -.05)) | (ring(u, w, -.35, -.5, .2, p) & (u < -.4) & (w < -.45))
# ---- 46 gift
def gift_s(u, w): return R(u, w, -.75, -.3, .75, .85) | R(u, w, -.85, -.5, .85, -.25) | E(u, w, -.28, -.65, .28, .18) | E(u, w, .28, -.65, .28, .18)
def gift_d(u, w, p): return (R(u, w, -.12, -.5, .12, .85) ^ R(u, w, -.12 + p * .9, -.5, .12 - p * .9, .85)) | seg(u, w, -.85, -.25, .85, -.25, p) | ring(u, w, -.28, -.65, .1, p) | ring(u, w, .28, -.65, .1, p)
# ---- 47 soda can
def can_s(u, w): return RR(u, w, -.45, -.85, .45, .9, .1)
def can_d(u, w, p): return seg(u, w, -.45, -.68, .45, -.68, p) | seg(u, w, -.45, .7, .45, .7, p) | ring(u, w, 0, -.1, .25, p) | seg(u, w, -.15, -.1, .15, -.1, p) | seg(u, w, -.3, -.8, -.1, -.8, p) | seg(u, w, -.35, .25, -.35, .55, p)
# ---- 48 penguin
def penguin_s(u, w): return E(u, w, 0, .1, .55, .82) | E(u, w, -.55, .15, .15, .4) | E(u, w, .55, .15, .15, .4) | E(u, w, -.22, .9, .2, .08) | E(u, w, .22, .9, .2, .08)
def penguin_d(u, w, p): return eline(u, w, 0, .2, .38, .62, p) & (w > -.2) | dot(u, w, -.15, -.4, .05, p) | dot(u, w, .15, -.4, .05, p) | poly([(-.1, -.28), (.1, -.28), (0, -.15)])(u, w) | (eline(u, w, -.55, .15, .15, .4, p) & (u > -.55)) | (eline(u, w, .55, .15, .15, .4, p) & (u < .55))
# ---- 49 corn
def corn_s(u, w):
    u, w = turn(u * 1.15, w * 1.15, -30)
    return E(u, w, 0, -.2, .33, .7) | poly([(-.32, -.1), (-.6, .4), (-.2, .9), (0, .4)])(u, w) | poly([(.32, -.1), (.6, .4), (.2, .9), (0, .4)])(u, w)
def corn_d(u, w, p):
    u, w = turn(u * 1.15, w * 1.15, -30); p *= 1.15; c = E(u, w, 0, -.2, .27, .64) & (w < .15)
    return c & ((abs((u / .13) % 1 - .5) > .5 - p * .6 / .13) | (abs(((w + .2) / .13) % 1 - .5) > .5 - p * .6 / .13)) | seg(u, w, -.3, .0, -.05, .7, p) | seg(u, w, .3, .0, .05, .7, p)
# ---- 50 hammer
def hammer_s(u, w):                                        # lying down: the handle to the left, the head standing up at the right
    u, w = turn(u, w, -15)
    return RR(u, w, -1, -.13, .45, .13, .08) | RR(u, w, .3, -.7, .78, .55, .06)
def hammer_d(u, w, p):
    u, w = turn(u, w, -15)
    return seg(u, w, -.85, -.13, -.85, .13, p) | seg(u, w, -.7, -.13, -.7, .13, p) | seg(u, w, -.55, -.13, -.55, .13, p) | seg(u, w, .3, -.52, .78, -.52, p) | seg(u, w, .3, .37, .78, .37, p)
# ---- 51 peanut
def peanut_s(u, w):
    u, w = turn(u, w, 30)
    return E(u, w, -.48, 0, .48, .42) | E(u, w, .48, 0, .48, .42) | E(u, w, 0, 0, .35, .3)
def peanut_d(u, w, p):
    u, w = turn(u, w, 30); d = np.zeros(np.shape(u), bool)
    for cx in (-.7, -.45, -.2, .25, .5, .75):
        for cy in (-.15, .12): d |= dot(u, w, cx + (.08 if cy > 0 else 0), cy, .025, p)
    return d
# ---- 52 bus
def bus_s(u, w): return RR(u, w, -1, -.6, 1, .5, .15) | C(u, w, -.55, .5, .22) | C(u, w, .55, .5, .22)
def bus_d(u, w, p):
    d = ring(u, w, -.55, .5, .1, p) | ring(u, w, .55, .5, .1, p) | seg(u, w, -1, .2, 1, .2, p)
    for x in (-.85, -.45, -.05, .35): d |= box(u, w, x, -.45, x + .3, -.1, p)
    return d | box(u, w, .72, -.45, .9, .1, p) | dot(u, w, .93, .32, .04, p)


def wider(f, a):                                           # the same thing drawn a times wider (for things too thin to fill a box)
    if f.__code__.co_argcount == 3: return lambda u, w, p: f(u / a, w, p)
    return lambda u, w: f(u / a, w)

OBJECTS2 = [
    ('GUITAR', guitar_s, guitar_d), ('SNEAKER', sneaker_s, sneaker_d), ('TEAPOT', teapot_s, teapot_d), ('HOT DOG', hotdog_s, hotdog_d),
    ('BOOT', boot_s, boot_d), ('KITE', kite_s, kite_d), ('ANCHOR', wider(anchor_s, 1.2), wider(anchor_d, 1.2)), ('KEY', key_s, key_d), ('PIGGY BANK', piggy_s, piggy_d),
    ('ROBOT', robot_s, robot_d), ('DINOSAUR', dino_s, dino_d), ('SHARK', shark_s, shark_d), ('WHALE', whale_s, whale_d),
    ('SNAIL', snail_s, snail_d), ('PINEAPPLE', pineapple_s, pineapple_d), ('BANANA', banana_s, banana_d), ('CARROT', wider(carrot_s, 1.3), wider(carrot_d, 1.3)),
    ('CAKE', cake_s, cake_d), ('LOLLIPOP', wider(lolly_s, 1.25), wider(lolly_d, 1.25)), ('CLOCK', clock_s, clock_d), ('CAMERA', camera_s, camera_d), ('LAMP', lamp_s, lamp_d),
    ('CHAIR', wider(chair_s, 1.12), wider(chair_d, 1.12)), ('SOCK', sock_s, sock_d), ('MITTEN', mitten_s, mitten_d), ('TOP HAT', tophat_s, tophat_d),
    ('SUNGLASSES', shades_s, shades_d), ('LIGHTHOUSE', lighthouse_s, lighthouse_d), ('CASTLE', castle_s, castle_d), ('PLANE', wider(plane_s, 1.0), wider(plane_d, 1.0)),
    ('TRAIN', train_s, train_d), ('SKATEBOARD', skate_s, skate_d), ('FOOTBALL', football_s, football_d), ('BOWLING PIN', pin_s, pin_d),
    ('ACORN', acorn_s, acorn_d), ('PUMPKIN', pumpkin_s, pumpkin_d), ('POPSICLE', wider(pops_s, 1.35), wider(pops_d, 1.35)), ('TACO', taco_s, taco_d), ('BOTTLE', wider(bottle_s, 1.35), wider(bottle_d, 1.35)),
    ('OCTOPUS', octo_s, octo_d), ('CRAB', crab_s, crab_d), ('JELLYFISH', jelly_s, jelly_d), ('FROG', frog_s, frog_d), ('BUNNY', bunny_s, bunny_d),
    ('TOOTH', tooth_s, tooth_d), ('GIFT', gift_s, gift_d), ('SODA CAN', can_s, can_d), ('PENGUIN', penguin_s, penguin_d), ('CORN', corn_s, corn_d),
    ('HAMMER', hammer_s, hammer_d), ('PEANUT', peanut_s, peanut_d), ('BUS', bus_s, bus_d),
]
