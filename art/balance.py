# Every "cut it in half" picture must have a line that splits it exactly in half (or as close as one pixel allows, when
# its count is odd), both across and down: the game's line sits on a column (or row) and that column's pixels go half
# to each side, rounded down to the left/top, exactly as in leftOf() in the game.
import numpy as np
from scipy import ndimage

def worst(cnt):                          # how far the best line is from an exact half (0 = exact, or 1 pixel off for an odd count)
    T = int(cnt.sum()); cs = np.concatenate(([0], np.cumsum(cnt)[:-1]))
    L = cs + cnt // 2
    return int(np.min(np.abs(2 * L - T))) - (T & 1)

def ok(m, axes=(0, 1)):                 # axes: 0 = a line up and down (columns), 1 = a line across (rows)
    return all(worst(m.sum(a)) == 0 for a in axes)

def _outside(m):                         # the unlit pixels joined to the edge of the picture (not holes inside it)
    lab, _ = ndimage.label(~m)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    return np.isin(lab, list(edge))

def _crumbs(m):                         # how many bits of 1 to 3 pixels stand alone (static and tiles have specks on purpose)
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    return int((np.bincount(lab.ravel())[1:] < 4).sum()) if n else 0

def _state(cnt):                         # the best line, how far off it is (2*left - total), and which way an edit must push it
    T = int(cnt.sum()); cs = np.concatenate(([0], np.cumsum(cnt)[:-1])); d = 2 * (cs + cnt // 2) - T
    c = int(np.argmin(np.abs(d))); d = int(d[c])
    if abs(d) <= (T & 1): req = 0 if not T & 1 else -1 if d > 0 else 1   # (fine now; with an odd count the next edit must go the right way)
    else: req = -1 if d > 0 else 1
    return c, req

def _push(i, s, c, req):                 # does adding (s=1) or removing (s=-1) a pixel at column/row i push the line's error the way req asks
    if i == c: return False
    eff = s if i < c else -s
    return req == 0 or eff == req

def _crop(m):                            # (trimmed to what's lit, in case an edge pixel was shaved off: the halves don't change)
    ys, xs = np.nonzero(m); return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def balance(m, limit=200, axes=(0, 1)):
    m = m.copy().astype(bool); edits = []
    S8 = np.ones((3, 3)); n0 = ndimage.label(m, structure=S8)[1]; k0 = _crumbs(m)
    for _ in range(limit):
        if ok(m, axes): return _crop(m), len(edits)
        cx, rx = _state(m.sum(0)); cy, ry = _state(m.sum(1))
        if 0 not in axes: cx, rx = -1, 0              # (that way doesn't matter)
        if 1 not in axes: cy, ry = -1, 0
        out = _outside(m); p = np.pad(m, 1)
        nb = p[:-2, 1:-1].astype(int) + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
        po = np.pad(out, 1, constant_values=True)
        edge = m & (po[:-2, 1:-1] | po[2:, 1:-1] | po[1:-1, :-2] | po[1:-1, 2:])
        done = False
        for amin, rmax in ((2, 2), (1, 3)):  # (smooth corners first: fill a dent, shave a point)
            c = [(y, x, 1) for y, x in zip(*np.nonzero(out & (nb >= amin)))] + [(y, x, -1) for y, x in zip(*np.nonzero(edge & (nb <= rmax)))]
            c = [t for t in c if _push(t[1], t[2], cx, rx) and _push(t[0], t[2], cy, ry)]
            # spread the edits out: farthest from the ones already made (and from the middle)
            def far(t):
                dm = min([abs(int(t[0]) - a) + abs(int(t[1]) - b) for a, b in edits] or [999])
                return (min(dm, 999), abs(int(t[1]) - cx) + abs(int(t[0]) - cy))
            c.sort(key=far, reverse=True)
            for y, x, s in c[:30]:
                t = m.copy(); t[y, x] = s > 0
                if _crumbs(t) > k0 or ndimage.label(t, structure=S8)[1] > n0: continue   # (no new crumbs, nothing split off)
                m = t; n0 = ndimage.label(m, structure=S8)[1]; k0 = _crumbs(m); edits.append((int(y), int(x))); done = True; break
            if done: break
        if not done: return None, 0
    return (_crop(m), len(edits)) if ok(m, axes) else (None, 0)

def cost(m, axes=(0, 1)):                # (about how many edge pixels it takes to even it out)
    return max(worst(m.sum(a)) for a in axes)

def pick(gen, tries=120, enough=8):
    """the best of up to `tries` pictures from gen() (None = a miss): the one nearest an exact half, then evened out by a few
    edge pixels. Both ways if it can be (a line up and down, and across); if not, one way only. Returns (picture, pixels
    changed, which way: 0 both, 1 up and down only, 2 across only), or (None, 0, 0)."""
    cands = []
    for _ in range(tries):
        m = gen()
        if m is None: continue
        cands.append(m)
        if cost(m) == 0 or len(cands) >= enough: break
    for axes, way in (((0, 1), 0), ((0,), 1), ((1,), 2)):
        for m in sorted(cands, key=lambda m: cost(m, axes)):
            r, e = balance(m, axes=axes)
            if r is not None and e <= 12 + 12 * (way == 0): return r, e, way
    return None, 0, 0
