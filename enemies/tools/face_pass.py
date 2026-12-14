# The face pass: eyes, nose and mouth that still read on a cube enemy (Tefa 2026-12-11: "see if you can make them have
# clearly distinct, even though cubed and blurry eyes or goggles, mouth, nose and like facial features still").
#
# Why faces were lost: a thug cube is 27 mm, so a face is about 8 x 6 cubes, and every cube's colour was half its own
# and half its 2-cube block's (the smudge), read from a texture shrunk to 512. An eye (about 3 cm) was one cube, then
# halved away by the smudge.
# What the pass does, only inside a ball round the head (the face zone), after the body is in mixed cubes:
#   1. every cube there is taken out and filled again in small cubes (half or quarter), so the nose stands out and the
#      eye sockets and the mouth sink in by their real shape;
#   2. each small cube takes the paint at its own nearest surface point, from the full-size texture, with no smudge;
#   3. the face's contrast is raised round its own average brightness (CONTRAST);
#   4. hollows are shaded (a short-range occlusion test, AO_RANGE): eye sockets, nostrils and the mouth go darker, so
#      they read even where Meshy painted them the skin's colour. Bright spots (eye whites, glowing eyes) are shaded less.
# Plain Python on Blender's mathutils; no bpy calls, so both builders (cube_thug.py, cube_enemy.py) share it.
import math
from mathutils import Vector

CONTRAST = 1.55          # brightness differences inside the face times this (1 = as painted)
AO_RANGE = 0.045         # metres: a surface point closed in within this reach is in a hollow
AO_K = 0.55              # how much a fully closed-in point is darkened (0.55 = to 45 %)
AO_BRIGHT = 0.62         # points brighter than this (0-1) are darkened only a third as much (eyes stay lit)
WOBBLE = 0.03            # a small cube-to-cube brightness wobble (the guns' look), smaller than the body's
FINE = 4                 # the kit's quarter cells per main cube (forge.FINE)

_AO_DIRS = []
for _i in range(14):     # a fixed spread of directions (a Fibonacci sphere), the ones facing out are used
    _z = 1 - 2 * (_i + 0.5) / 14
    _r = math.sqrt(max(0.0, 1 - _z * _z))
    _a = _i * 2.399963
    _AO_DIRS.append(Vector((_r * math.cos(_a), _r * math.sin(_a), _z)))


def _lum(c):
    return 0.30 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def occlusion(tree, loc, nrm):
    """Share (0-1) of outward directions from a surface point that hit the model again within AO_RANGE."""
    p = loc + nrm * 0.002
    n = hit = 0
    for d in _AO_DIRS:
        if d.dot(nrm) <= 0.15:
            continue
        n += 1
        h = tree.ray_cast(p, d, AO_RANGE)
        if h[0] is not None:
            hit += 1
    return hit / n if n else 0.0


def face_pass(m, world, tree, paint, zone, step=0.5, cube_m=None, extra=None, drop=None, inside=None):
    """Rebuild the cubes of forge model `m` that lie in `zone` in cubes of `step` main units (0.5 or 0.25).

    world(x, y, z): a point in the model's main units -> the posed mesh's metres (Vector).
    tree: BVHTree of the posed mesh (the same one the body was cubed from).
    paint(loc, face_index) -> (r, g, b) 0-1: the texture at a surface point, full size, no smudge.
    zone: (centre Vector in metres, radius in metres): the face zone, for this pose.
    cube_m: metres per main unit (for the deep-inside test).
    extra(p) -> (r, g, b) 0-255 or None: a shape the builder adds on top of the mesh (the goon's goggles and hair cap);
    where it answers, the small cube is solid and takes that colour as it is.
    drop(rgb 0-1, face_index) -> True: leave that small cube out (what the builder cut away: the goon's green mohawk,
    which came back green under his ginger cap in the first try, 2026-12-11).
    inside(p) -> True: the builder's own inside test for a small cube's centre (2026-12-15: TRELLIS.2's lumpy skin has
    normals that flip from spot to spot, so the nearest-normal test below left holes all over a face, and the inside of
    the back of the head showed through them); without it, the nearest-normal test.
    Returns how many small cubes went in."""
    centre, radius = zone
    q = int(round(step * FINE))
    cells = [c for c in list(m.full) + list(m.fine)
             if (world(c[0] + 0.5, c[1] + 0.5, c[2] + 0.5) - centre).length < radius]
    if not cells:
        return 0
    part = {}
    for c in cells:
        v = m.full.get(c)
        if v is None:
            sub = m.fine.get(c)
            v = next(iter(sub.values())) if sub else None
        part[c] = v[2] if v else 'body'
        m.full.pop(c, None)
        m.fine.pop(c, None)
    deep = 0.75 * (cube_m or 0.03)

    def solid(p):
        if extra is not None and extra(p):
            return True
        if inside is not None:
            return inside(p)
        loc, nrm, fi, dist = tree.find_nearest(p)
        if loc is None:
            return False
        if dist > deep:                    # well away from the skin: inside, since only solid cells are rebuilt
            return True
        return (p - loc).dot(nrm) <= 0.0

    small = []                             # (qx, qy, qz, world point)
    for c in cells:
        for a in range(0, FINE, q):
            for b in range(0, FINE, q):
                for k in range(0, FINE, q):
                    qx, qy, qz = c[0] * FINE + a, c[1] * FINE + b, c[2] * FINE + k
                    p = world((qx + q / 2) / FINE, (qy + q / 2) / FINE, (qz + q / 2) / FINE)
                    if solid(p):
                        small.append((qx, qy, qz, p, part[c]))
    # paint, contrast round the face's own average, hollows shaded
    raw = []
    for qx, qy, qz, p, pt in small:
        e = extra(p) if extra is not None else None
        if e:
            raw.append((e, None))
            continue
        loc, nrm, fi, dist = tree.find_nearest(p)
        c = paint(loc, fi)
        if drop is not None and drop(c, fi):
            raw.append((None, None))
            continue
        raw.append((c, occlusion(tree, loc, nrm)))
    skin = [c for c, o in raw if o is not None]
    kept = 0
    mean = sum(_lum(c) for c in skin) / len(skin) if skin else 0.5
    for (qx, qy, qz, p, pt), (c, occ) in zip(small, raw):
        if c is None:
            continue
        kept += 1
        if occ is None:                    # the builder's own added shape: its colour as it is
            cid = m.new_id()
            for a in range(q):
                for b in range(q):
                    for k2 in range(q):
                        m.put_q(qx + a, qy + b, qz + k2, c, cid, pt)
            continue
        lum = _lum(c)
        k = (mean + (lum - mean) * CONTRAST) / lum if lum > 1e-4 else 1.0
        dark = AO_K * occ * (1 / 3 if lum > AO_BRIGHT else 1.0)
        h = ((qx * 73856093 ^ qy * 19349663 ^ qz * 83492791) % 1000) / 999.0
        w = (1 - dark) * k * (1 + WOBBLE * (2 * h - 1))
        rgb = tuple(max(0.0, min(255.0, 255.0 * c[n] * w)) for n in range(3))
        cid = m.new_id()
        for a in range(q):
            for b in range(q):
                for k2 in range(q):
                    m.put_q(qx + a, qy + b, qz + k2, rgb, cid, pt)
    return kept
