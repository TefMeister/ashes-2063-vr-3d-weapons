"""The second, blockier set (ASH-071): a finished cube gun rebuilt in Voxel CubeKit cubes of visibly different sizes.

Tefa, 2026-12-24: "please re-do all the forge2 guns, and the scavenger with our cubekit - the way you have used it, different
cubes and all that. maybe that combination will give the best blockiest results of all".

The first set's cubes are 3.4 mm with 6.8 mm chunks, so fine that a gun hardly reads as cubes. Here every part of the finished
gun is filled again, biggest cube first (SIZES, in main cubes of 3.4 mm):
- a big cube goes wherever enough of it is gun and it is all one colour: flat sides, stocks, barrels, the inside;
- it breaks into smaller ones where the shape curves away, where the colour changes (a mark, a band, wood meeting steel) and
  where something thin stands out (a sight, a trigger, a bolt), so the small cubes are where there is something to see;
- some big ones on plain flats are broken up too, so a flat side is a patchwork and not a grid;
- a cube is ONE colour, the middle colour of what it covers, a shade lighter or darker than its neighbour.
Parts, places and sizes stay as they are, so every moving part moves as before. Numpy only (Blender's Python has it)."""
import math

import numpy as np

import forge
from forge import FINE, hash01

SIZES = (4.0, 2.0, 1.0, 0.5)            # main cubes: 13.6, 6.8, 3.4 and 1.7 mm
KEEP = {4.0: 0.74, 2.0: 0.55, 1.0: 0.50, 0.5: 0.50}      # how much of a cube must be gun for it to be placed whole
SPREAD = {4.0: 24.0, 2.0: 34.0, 1.0: 60.0}               # how far its colours may lie apart (0-255) before it breaks up
BREAK = {4.0: 0.30, 2.0: 0.04}          # the share of big cubes on plain flats broken up all the same
ACCENT = {4.0: (0.05, 38.0), 2.0: (0.10, 42.0), 1.0: (0.30, 60.0)}      # (share, distance): this much of a cube's skin this far off
#                                         its colour is a spot of something else (a stud, a brass rim), and the cube breaks up
THIN = 1.5                              # main cubes: what stands this far off the big cubes is a detail and keeps small ones
NOISE = 0.075                           # each cube's own shade (the first set: 0.03)
LIFT = 1.10                             # a mean of many colours comes out duller than what the eye saw


class Blocky(forge.Model):
    """A Model whose faces are joined wherever they lie flat and share a cube's colour: a big cube's side is one face."""

    skin = None                         # numbers of the cubes with an open side: when set, no inner face is drawn away from those

    def faces(self):
        out, groups = [], {}
        dirs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        shade = {}

        def tint(v, d):
            k = (v[1], d)
            if k not in shade:
                s = forge.SHADE[d] * (1.0 + forge.NOISE * (hash01(v[1], 3) - 0.5) * 2.0)
                shade[k] = tuple(int(round(c)) for c in forge.mul(v[0], s))
            return shade[k]

        def put(q, d, v, n):
            ax = 0 if d[0] else (1 if d[1] else 2)
            u, w = [i for i in range(3) if i != ax]
            plane = q[ax] + (n if d[ax] > 0 else 0)
            groups.setdefault((d, plane, v[2], tint(v, d), n), set()).add((q[u] // n, q[w] // n))
        for cell, v in self.full.items():
            for d in dirs:
                nb = (cell[0] + d[0], cell[1] + d[1], cell[2] + d[2])
                nv = self.full.get(nb)
                if nv is not None and (nv[2] == v[2] or self.skin is not None and not (v[1] in self.skin and nv[1] in self.skin)):
                    continue
                sub = self.fine.get(nb)
                if sub is not None and self._layer_full(sub, d, v[2]):
                    continue
                put(tuple(c * FINE for c in cell), d, v, FINE)
        for cell, sub in self.fine.items():
            for (i, j, k), v in sub.items():
                q = (cell[0] * FINE + i, cell[1] * FINE + j, cell[2] * FINE + k)
                for d in dirs:
                    nv = self.get_q(q[0] + d[0], q[1] + d[1], q[2] + d[2])
                    if nv is None or nv[2] != v[2] and (self.skin is None or v[1] in self.skin and nv[1] in self.skin):
                        put(q, d, v, 1)
        for (d, plane, part, rgb, n), cells in groups.items():
            ax = 0 if d[0] else (1 if d[1] else 2)
            u, w = [i for i in range(3) if i != ax]
            for a, b in sorted(cells):
                if (a, b) not in cells:
                    continue
                wa, hb = 1, 1
                while (a + wa, b) in cells:
                    wa += 1
                while all((a + t, b + hb) in cells for t in range(wa)):
                    hb += 1
                cells.difference_update({(a + t, b + s) for t in range(wa) for s in range(hb)})
                pts = []
                for ea, eb in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    p = [0, 0, 0]
                    p[ax], p[u], p[w] = plane, (a + ea * wa) * n, (b + eb * hb) * n
                    pts.append(tuple(c / FINE for c in p))
                out.append((part, pts, d, rgb))
        return out


DEEP, REACH = 1, 4                      # half cubes: see holes()
BORE = 12                               # half cubes: how far a barrel's wall may be from its middle
H = 2                                   # half cubes per main cube: the grid everything is worked out on


def to_grid(m):
    """The finished model on a grid of half cubes: (low corner, part number or -1, colour, part names)."""
    cells = list(m.full) + list(m.fine)
    top = int(max(SIZES))
    lo = np.array([math.floor(min(c[i] for c in cells) / top) * top - top for i in range(3)])
    hi = np.array([math.ceil((max(c[i] for c in cells) + 1) / top) * top + top for i in range(3)])
    n = (hi - lo) * H
    names = sorted({v[2] for v in m.full.values()} | {v[2] for s in m.fine.values() for v in s.values()})
    num = {p: i for i, p in enumerate(names)}
    part = np.full(n, -1, np.int8)
    rgb = np.zeros((*n, 3), np.float32)
    if m.full:
        c = np.array(list(m.full)) - lo
        p = np.array([num[v[2]] for v in m.full.values()], np.int8)
        k = np.array([v[0] for v in m.full.values()], np.float32)
        for a in range(H):
            for b in range(H):
                for d in range(H):
                    i = tuple((c * H + (a, b, d)).T)
                    part[i], rgb[i] = p, k
    for cell, sub in m.fine.items():
        eight = {}
        for (i, j, k), v in sub.items():
            eight.setdefault((i // 2, j // 2, k // 2), []).append(v)
        for (i, j, k), vs in eight.items():
            if len(vs) < 4:                                     # less than half of a half cube: a scratch or a crumb
                continue
            ps = [v[2] for v in vs]
            p = max(set(ps), key=ps.count)
            q = tuple((np.array(cell) - lo) * H + (i, j, k))
            part[q] = num[p]
            rgb[q] = np.mean([v[0] for v in vs if v[2] == p], axis=0)
    return lo, part, rgb, names


def blocks(a, s):
    """An array seen as blocks of s x s x s: shape (bx, by, bz, s*s*s, ...)."""
    x, y, z = (d // s for d in a.shape[:3])
    rest = a.shape[3:]
    b = a.reshape(x, s, y, s, z, s, *rest)
    return np.moveaxis(b, (0, 2, 4), (0, 1, 2)).reshape(x, y, z, s ** 3, *rest)


def share_of(a, s):
    """How much of every block of s x s x s is set."""
    x, y, z = (d // s for d in a.shape)
    return a.reshape(x, s, y, s, z, s).sum((1, 3, 5)) / s ** 3


def gather(a, at, s):
    """The cells of the blocks numbered `at`: shape (blocks, s*s*s, ...)."""
    o = np.stack(np.meshgrid(*[np.arange(s)] * 3, indexing="ij"), -1).reshape(-1, 3)
    i = at[:, None, :] * s + o
    return a[i[..., 0], i[..., 1], i[..., 2]]


def outside(solid):
    """Cells with an open side."""
    p = np.pad(solid, 1)
    inner = p[2:, 1:-1, 1:-1] & p[:-2, 1:-1, 1:-1] & p[1:-1, 2:, 1:-1] & p[1:-1, :-2, 1:-1] & p[1:-1, 1:-1, 2:] & p[1:-1, 1:-1, :-2]
    return solid & ~inner


def grow(a, n):
    for _ in range(n):
        p = np.pad(a, 1)
        a = (p[1:-1, 1:-1, 1:-1] | p[2:, 1:-1, 1:-1] | p[:-2, 1:-1, 1:-1] | p[1:-1, 2:, 1:-1] | p[1:-1, :-2, 1:-1] | p[1:-1, 1:-1, 2:]
             | p[1:-1, 1:-1, :-2])
    return a


def blocks_open(solid):
    """On how many of its three axes a cell has solid ones on both sides."""
    p = np.pad(solid, 1)
    return ((p[2:, 1:-1, 1:-1] & p[:-2, 1:-1, 1:-1]).astype(int) + (p[1:-1, 2:, 1:-1] & p[1:-1, :-2, 1:-1])
            + (p[1:-1, 1:-1, 2:] & p[1:-1, 1:-1, :-2]))


def broken(left, solid, k):
    """Main cubes of which most is still open though they are gun: they broke up for their colours, so small cubes go there."""
    b = blocks(left, k).mean(-1) >= 0.5
    return b.repeat(k, 0).repeat(k, 1).repeat(k, 2)


def first(solid, axis, back):
    """How deep the first solid cell lies along an axis (from its far end when back), 9999 for none."""
    a = np.flip(solid, axis) if back else solid
    return np.where(a.any(axis), a.argmax(axis), 9999)


def holes(before, after):
    """Cells of the gun to put back: seen from one of the six sides, the new gun lets you look more than DEEP cells further in
    there than the old one did, while beside it (on both sides) its skin is where it was."""
    back = np.zeros_like(before)
    for axis in range(3):
        for far in (False, True):
            a, b = first(before, axis, far), first(after, axis, far)
            hit = a < 9999
            good, bad = hit & (b < 9999) & (b - a <= DEEP), hit & (b - a > DEEP)
            near = np.zeros_like(bad)
            for ax in (0, 1):
                lo, hi = np.zeros_like(bad), np.zeros_like(bad)
                for n in range(1, REACH + 1):
                    g = np.pad(good, REACH)
                    s = [slice(REACH, -REACH)] * 2
                    s[ax] = slice(REACH - n, -REACH - n)
                    lo |= g[tuple(s)]
                    s[ax] = slice(REACH + n, g.shape[ax] - REACH + n)
                    hi |= g[tuple(s)]
                near |= lo & hi
            for u, w in np.argwhere(bad & near):
                d = a[u, w]
                for e in (d, d + 1):
                    at = [u, w]
                    n = before.shape[axis]
                    if e < n:
                        at.insert(axis, n - 1 - e if far else e)
                        back[tuple(at)] = True
    return back & before & ~after


def tubes(solid):
    """The air inside barrels: gun on both sides of it within BORE, to the left and right as well as above and below. Big cubes
    stay out of it, or a barrel would no longer be an open pipe."""
    walled = ~solid
    for axis in (1, 2):
        for far in (False, True):
            near = np.zeros_like(solid)
            for n in range(1, BORE + 1):
                near |= shifted(solid, axis, n if far else -n)
            walled &= near
    return walled


def shifted(a, axis, n):
    out = np.zeros_like(a)
    src, dst = [slice(None)] * 3, [slice(None)] * 3
    src[axis], dst[axis] = (slice(None, -n), slice(n, None)) if n > 0 else (slice(-n, None), slice(None, n))
    out[tuple(dst)] = a[tuple(src)]
    return out


def middle(cols, use):
    """The colour in the middle of the used ones (each channel's mean of the half nearest the mean), and how far they spread."""
    n = np.maximum(use.sum(-1, keepdims=True), 1)
    mean = (cols * use[..., None]).sum(-2) / n
    far = np.abs(cols - mean[..., None, :]).max(-1)
    spread = np.sqrt((far ** 2 * use).sum(-1) / n[..., 0])
    near = use & (far <= np.maximum(spread, 1)[..., None])
    k = np.maximum(near.sum(-1, keepdims=True), 1)
    mid = (cols * near[..., None]).sum(-2) / k
    return mid, spread, np.abs(cols - mid[..., None, :]).max(-1)


def reblock(m, name=None, sizes=SIZES, keep=None, spread=None, break_up=None, seed=5, skip=(), noise=NOISE):
    """The model again in cubes of `sizes`. skip: parts taken over as they are (a muzzle flash)."""
    lo, part, rgb, names = to_grid(m)
    out = Blocky(name or m.name)
    out.pivot, out.notes = m.pivot, list(m.notes)
    lay(out, lo, part, rgb, names, {p: sizes for p in names}, keep, spread, break_up, seed, skip)
    for cell, v in m.full.items():
        if v[2] in skip:
            out.full[cell] = list(v)
    for cell, sub in m.fine.items():
        got = {q: list(v) for q, v in sub.items() if v[2] in skip}
        if got and cell not in out.full:
            out.fine.setdefault(cell, {}).update(got)
    out.next_id = max(out.next_id, m.next_id) + 1
    forge.NOISE = noise
    return out


def lay(out, lo, part, rgb, names, sizes, keep=None, spread=None, break_up=None, seed=5, skip=(), pipes=True, crumbs=True):
    """Fill the grid's parts into `out`, each from its own biggest size down (sizes: {part name: sizes}).
    pipes: keep the air in barrels open. crumbs: small cubes wherever a bigger one did not fit; else only where something thin
    stands out or a crack would show."""
    keep, spread, break_up = {**KEEP, **(keep or {})}, {**SPREAD, **(spread or {})}, {**BREAK, **(break_up or {})}
    sizes_of = sizes
    gun = np.isin(part, [i for i, p in enumerate(names) if p not in skip]) & (part >= 0)
    made = np.zeros_like(gun)
    air = tubes(gun) if pipes else np.zeros_like(gun)
    skin = outside((part >= 0) | air)                           # what the eye sees; a barrel's dark lining does not count
    tally = {s: 0 for s in SIZES}
    for num, pname in enumerate(names):
        if pname in skip:
            continue
        mine, sizes = part == num, sizes_of[pname]
        where = np.argwhere(mine)
        if not len(where):
            continue
        top = int(sizes[0] * H)
        a0 = where.min(0) // top * top - top
        a1 = (where.max(0) // top + 2) * top
        a0, a1 = np.maximum(a0, 0), np.minimum(a1, part.shape)
        box = tuple(slice(a, b) for a, b in zip(a0, a1))
        A, other, C = mine[box], (part[box] >= 0) & ~mine[box], rgb[box]
        seen, S = skin[box] & A, outside(A)
        left, solid, T = A.copy(), np.zeros_like(A), air[box]
        detail = np.ones_like(A)
        for s in sizes:
            k = int(round(s * H))
            ok = (share_of(left, k) >= keep[s]) & (share_of(solid, k) == 0)
            theirs = share_of(other, k)
            ok &= theirs == 0 if s > 1 else theirs < 0.5        # never over another part's cubes
            ok &= share_of(T, k) <= (0.0 if s > 1 else 0.3)
            at = np.argwhere(ok)
            if not len(at):
                continue
            Lb, Eb, Sb, Cb = [gather(a, at, k) for a in (left, seen, S, C)]
            use = Eb & Lb                                       # its colour: from what is seen, else from any skin, else all of it
            use = np.where(use.any(-1, keepdims=True), use, Sb & Lb)
            use = np.where(use.any(-1, keepdims=True), use, Lb)
            col, wide, off = middle(Cb, use)
            ok = np.ones(len(at), bool)
            if s in spread and s != sizes[-1]:
                ok &= wide <= spread[s]
            if s in ACCENT and s != sizes[-1]:
                ok &= (use & (off > ACCENT[s][1])).sum(-1) <= ACCENT[s][0] * use.sum(-1)
            skinny = Sb.any(-1)
            for n in np.flatnonzero(ok):
                (bx, by, bz), shown = at[n], skinny[n]
                g = (np.array((bx, by, bz)) * k + a0) / H + lo
                if shown and s in break_up and s != sizes[-1] and hash01(int(g[0] * 2), int(g[1] * 2), int(g[2] * 2), seed) < break_up[s]:
                    continue
                if s == sizes[-1] and not detail[bx * k:(bx + 1) * k, by * k:(by + 1) * k, bz * k:(bz + 1) * k].any():
                    continue
                c = tuple(float(min(255, v * LIFT)) for v in col[n])
                out.put(*(float(v) for v in g), c, s, pname)
                sl = (slice(bx * k, (bx + 1) * k), slice(by * k, (by + 1) * k), slice(bz * k, (bz + 1) * k))
                solid[sl], left[sl] = True, False
                tally[s] += 1
            if s == sizes[-2]:
                thin = grow(left & ~grow(solid, int(THIN * H)), int(THIN * H) + 1)      # something thin that stands out
                seam = grow(other, 2)                           # beside another part: what is left out here is a crack
                buried = left & (blocks_open(solid) >= 2)       # between big cubes on two sides: a crack too
                detail = thin | seam | buried | (broken(left, solid, H) if crumbs else False)
        made[box] |= solid
    mended = 0
    for q in np.argwhere(holes(gun, made)):
        q = tuple(q)
        if made[q]:
            continue
        cube = tuple(slice(i // H * H, i // H * H + H) for i in q)          # a whole cube where one fits, or a half one
        mine = part[cube] == part[q]
        whole = mine.mean() >= 0.5 and not made[cube].any() and not (gun[cube] & ~mine).any() and not air[cube].any()
        if not whole and sizes_of[names[part[q]]][-1] > 1 / H:
            continue                                            # this part has no cubes that small
        at = cube if whole else tuple(slice(i, i + 1) for i in q)
        c = rgb[at][part[at] == part[q]].mean(0)
        out.put(*(float(i.start / H + low) for i, low in zip(at, lo)), tuple(float(min(255, v * LIFT)) for v in c), 1.0 if whole else 1 / H,
                names[part[q]])
        made[at] = True
        mended += 1
    print("BLOCKY", out.name, " ".join("%g:%d" % (s, n) for s, n in tally.items()), "mended", mended)


def rebore(out, fine, x0, x1, yc, zc, r, axis_dir=1):
    """A barrel's hole cut again where the finished gun had it, in quarter cubes, and its lining dark again (m2_kit.bore)."""
    lo, hi = (x0, x1 + 3) if axis_dir > 0 else (x0 - 3, x1)
    span = range(math.floor((yc - r) * FINE) - 1, math.ceil((yc + r) * FINE) + 1), range(math.floor((zc - r) * FINE) - 1, math.ceil((zc + r) * FINE) + 1)
    hole = [(j, k) for j in span[0] for k in span[1] if math.hypot((j + .5) / FINE - yc, (k + .5) / FINE - zc) < r + .1]
    n = 0
    for i in range(math.floor(lo * FINE), math.ceil(hi * FINE)):
        for j, k in hole:
            if fine.get_q(i, j, k) is None and out.get_q(i, j, k) is not None:
                out.clear_q(i, j, k)
                n += 1
    R = r + .55
    for (x, y, z), v in list(out.full.items()):
        if lo <= x + .5 < hi and math.hypot(y + .5 - yc, z + .5 - zc) < R:
            w = fine.at(x + .5, y + .5, z + .5)
            v[0] = w[0] if w else forge.mul(v[0], .4)
    for (x, y, z), sub in out.fine.items():
        if lo <= x + .5 < hi and math.hypot(y + .5 - yc, z + .5 - zc) < R + 1:
            for (a, b, c), v in sub.items():
                if math.hypot(y + (b + .5) / FINE - yc, z + (c + .5) / FINE - zc) < R:
                    w = fine.at(x + (a + .5) / FINE, y + (b + .5) / FINE, z + (c + .5) / FINE)
                    v[0] = w[0] if w else forge.mul(v[0], .4)
    return n
