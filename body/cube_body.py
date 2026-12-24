"""The Scavenger in Voxel CubeKit cubes of mixed sizes, on the same 53 bones (ASH-071, step 5 of SCAVENGER-PLAN.md).

    PY cube_body.py <out folder> <piece> [<piece> ...]        (PY = the 3D maker's Python; pieces as in build_body.py)

Tefa, 2026-12-24: "please re-do all the forge2 guns, and the scavenger with our cubekit - the way you have used it, different cubes
and all that". Writes cubes.npz and cubes.glb, which build_body.py and body_look.py take as the piece  cubes:<cubes.npz>:<cubes.glb>.

1. The smooth pieces are cut into cells of 4 mm. They are thin skins, open at the collar and the cuffs, so what is inside is found
   slice by slice, from the floor up to the neck: everything a slice of the skin goes round. Paint and bones come from the skin.
2. ../ep1forge/ck_blocky.py fills them biggest cube first, not looking at bones (only hands and fingers are filled on their own): 32, 16 and 8 mm on the body, 16, 8 and 4 on a hand, 8 and 4 on a finger.
3. Every cube moves as ONE: a limb's cube belongs whole to its bone, a cube of the trunk takes the mix of bones at its middle for
   all its corners, so it never bends and a turning back opens hair cracks everywhere instead of one gap at the waist.
4. A limb that bends would show a gap at the outside of the joint: a ball of cubes sits inside every joint, on the upper bone."""
import math
import os
import sys

import numpy as np
import trimesh
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "ep1forge"), os.path.join(HERE, "..", "..", "blender-cubekit")]
import build_body  # noqa: E402
import ck_blocky  # noqa: E402
import fit_body as B  # noqa: E402
import forge  # noqa: E402

CELL = 0.004                            # metres; a "main cube" of the kit is two of these
TRUNK = ("Root", "Hips", "Spine", "Chest", "Neck", "Hood", "Backpack", "L_Shoulder", "R_Shoulder")
FINGER = ("Index", "Middle", "Ring", "Pinky", "Thumb")
SIZES = {"rest": (4.0, 2.0, 1.0), "hand": (2.0, 1.0, 0.5), "finger": (1.0, 0.5)}
KEEP = {4.0: 0.62, 2.0: 0.42, 1.0: 0.50}
SPREAD = {4.0: 30.0, 2.0: 80.0, 1.0: 120.0}
ACCENT = {4.0: (0.08, 45.0), 2.0: (0.45, 60.0), 1.0: (0.60, 90.0)}
CALM = 1.6                              # cells: the paint is smoothed this far, or its speckle breaks every cube up
NECK_Z = 1.50                           # metres: above this the collar stays open
DEEP = 8                                # cells: a dent up to this deep is the cubes' own step, not a hole
NOISE = 0.07
SHADE = 0.45                            # how much of the kit's light-from-above is painted on; the game lights him as well
STEPS = 4                               # the trunk's bone mix in quarters: cubes with the same mix share no inner faces
BALL = 0.86                             # the joint ball, as a share of the room there is round the joint
TILE = 8                                # picture points per colour
NECK_X, NECK_R, COLLAR_R = 0.05, 0.03, 0.10      # metres: where the neck stands, ahead of the middle; what a slice goes round there is the collar
LOOSE = 1500                            # cells: a clump of cubes smaller than this that hangs on nothing is a lace end, and goes
THIN = 2.5                              # main cubes: only what stands this far off the big ones gets small ones (a strap end, a lace)


def samples(P, F, uv, step):
    """Points all over the skin: (places, picture places, the nearest corner of each, which way out is)."""
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    long = np.max([np.linalg.norm(a - b, axis=1), np.linalg.norm(b - c, axis=1), np.linalg.norm(c - a, axis=1)], axis=0)
    n = np.maximum(1, np.ceil(long / step).astype(int))
    N = np.cross(b - a, c - a)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    out = []
    for k in np.unique(n):
        f = F[n == k]
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij")
        i, j = i[i + j <= k] / k, j[i + j <= k] / k
        w = np.stack([1 - i - j, i, j], 1)
        out.append((np.einsum("sk,fkd->fsd", w, P[f]).reshape(-1, 3), np.einsum("sk,fkd->fsd", w, uv[f]).reshape(-1, 2),
                    f[:, w.argmax(1)].reshape(-1), N[n == k].repeat(len(w), 0)))
    return [np.concatenate(p) for p in zip(*out)]


def kind(bone):
    if bone in TRUNK:
        return "trunk"
    return "finger" if any(w in bone for w in FINGER) else "hand" if bone.endswith("Hand") else "limb"


def cells(todo):
    """The pieces as one grid: (low corner, solid, colour, {cell: its skin point}, bones and shares of the skin points)."""
    got = []
    for what in todo:
        _, npz, glb = [p.replace("|/", ":/") for p in what.replace(":/", "|/").split(":")[:3]]
        z = np.load(npz)
        S, uv, corner, N = samples(z["points"], z["tris"], z["uv"], CELL * 0.6)
        pic = np.asarray(build_body.paint(glb, 2048), np.float32)
        h, w = pic.shape[:2]
        col = pic[((1 - uv[:, 1]) % 1.0 * h).astype(int) % h, (uv[:, 0] % 1.0 * w).astype(int) % w]
        got.append((z["points"], N, S, col, z["bones"][corner], z["shares"][corner]))
        names = [str(n) for n in z["names"]]
    top = ck_blocky.H * 4
    lo = np.floor(np.min([g[0].min(0) for g in got], 0) / (CELL * top) - 1) * CELL * top
    hi = np.ceil(np.max([g[0].max(0) for g in got], 0) / (CELL * top) + 1) * CELL * top
    n = np.round((hi - lo) / CELL).astype(int)
    N, S, col, bones, shares = [np.concatenate([g[k] for g in got]) for k in (1, 2, 3, 4, 5)]
    at = np.floor((S - lo) / CELL).astype(int)
    flat = np.ravel_multi_index(at.T, n)
    order = np.argsort(flat, kind="stable")
    cell, first, many = np.unique(flat[order], return_index=True, return_counts=True)
    mean = np.add.reduceat(col[order], first) / many[:, None]
    skin = np.zeros(n, bool)
    skin.ravel()[cell] = True
    solid = np.zeros(n, bool)
    x, y = [np.arange(n[i]) * CELL + lo[i] for i in (0, 1)]
    off = np.hypot(x[:, None] - NECK_X, y[None, :])
    neck, collar = off < NECK_R, off < COLLAR_R
    for k in range(n[2]):
        solid[:, :, k] = ndimage.binary_fill_holes(skin[:, :, k]) & ~skin[:, :, k]
        if lo[2] + k * CELL >= NECK_Z:
            room, _ = ndimage.label(solid[:, :, k])
            solid[:, :, k] &= ~(np.isin(room, np.unique(room[neck])) & collar)
    solid = ndimage.binary_opening(solid) | ndimage.binary_fill_holes(skin) & ~skin
    solid |= ndimage.binary_closing(solid, np.ones((1, 1, 21), bool)) & ~skin        # slices whose skin has a crack (behind a knee)
    out, off = [np.add.reduceat(v[order], first) / many[:, None] for v in (N, S - lo)]
    behind = (((np.stack(np.unravel_index(cell, n), 1) + 0.5) * CELL - off) * out).sum(1) < 0
    solid.ravel()[cell] |= behind | (np.linalg.norm(out, axis=1) < 0.35)      # the skin's own cells: middle inside, or a thin sheet
    solid |= skin & ~ndimage.binary_dilation(solid)             # straps and edges thinner than a cell
    where = np.full(n, -1, np.int64)
    where.ravel()[cell] = np.arange(len(cell))
    near = ndimage.distance_transform_edt(~skin, return_distances=False, return_indices=True)
    where = where[tuple(near)]
    middle = order[first + many // 2]
    rgb, w = np.zeros((*n, 3), np.float32), ndimage.gaussian_filter(skin.astype(np.float32), CALM)
    for k in range(3):
        one = np.zeros(n, np.float32)
        one.ravel()[cell] = mean[:, k]
        rgb[..., k] = (ndimage.gaussian_filter(one, CALM) / np.maximum(w, 1e-6))[tuple(near)]
    print("CELLS", tuple(int(i) for i in n), "solid", int(solid.sum()), "skin", len(cell))
    return lo, solid, rgb, bones[middle], shares[middle], where, names


def mix(bones, shares, idx, count):
    """The bone mix of some cells in STEPS shares, as a name: 3:3,4:1."""
    total = np.bincount(bones[idx].ravel(), shares[idx].ravel(), count)
    best = np.argsort(-total)[:4]
    k = total[best] / total[best].sum() * STEPS
    whole = np.floor(k + 1e-9).astype(int)
    for i in np.argsort(-(k - whole))[:STEPS - whole.sum()]:
        whole[i] += 1
    return ",".join("%d:%d" % (b, w) for b, w in sorted(zip(best, whole)) if w)


def main():
    out, todo = sys.argv[1], sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    lo, solid, rgb, bones, shares, where, names = cells(todo)
    top = bones[np.arange(len(bones)), shares.argmax(1)][where]              # each cell's own bone
    group = np.full(len(names), 0)
    parts = ["rest"]
    for i, n in enumerate(names):
        if kind(n) in ("hand", "finger"):
            group[i] = len(parts)
            parts.append(n)
    part = np.where(solid, group[top], -1).astype(np.int8)
    m = ck_blocky.Blocky("scavenger_cubes")
    ck_blocky.ACCENT.update(ACCENT)
    ck_blocky.DEEP, ck_blocky.THIN = DEEP, THIN
    base = np.zeros(3, int)                                     # the kit counts in main cubes from the grid's own corner
    ck_blocky.lay(m, base, part, rgb, parts, sizes={p: SIZES["rest" if p == "rest" else kind(p)] for p in parts}, keep=KEEP,
                  spread=SPREAD, break_up={4.0: 0.35, 2.0: 0.06}, pipes=False, crumbs=False)
    forge.NOISE = NOISE
    forge.SHADE = {d: 1 + (s - 1) * SHADE for d, s in forge.SHADE.items()}

    # which cube each cell got, and what moves it
    H, F = ck_blocky.H, forge.FINE
    of = {}
    for c, v in m.full.items():
        of.setdefault(v[1], []).extend((c[0] * H + a, c[1] * H + b, c[2] * H + d) for a in range(H) for b in range(H) for d in range(H))
    for c, sub in m.fine.items():
        for q, v in sub.items():
            if all(i % (F // H) == 0 for i in q):
                of.setdefault(v[1], []).append(tuple(c[i] * H + q[i] // (F // H) for i in range(3)))
    grid, lim = np.zeros(solid.shape, bool), np.array(solid.shape) - 1
    for cs in of.values():
        grid[tuple(np.minimum(np.array(cs), lim).T)] = True
    clump, _ = ndimage.label(grid, np.ones((3, 3, 3)))
    small = np.flatnonzero(np.bincount(clump.ravel()) < LOOSE)
    gone = {cid for cid, cs in of.items() if clump[tuple(np.minimum(cs[0], lim))] in small}
    m.full = {c: v for c, v in m.full.items() if v[1] not in gone}
    m.fine = {c: s for c, s in ((c, {q: v for q, v in s.items() if v[1] not in gone}) for c, s in m.fine.items()) if s}
    print("LOOSE", len(gone), "cubes in", len(small), "clumps")
    whole = {p: "%d:%d" % (names.index(p), STEPS) for p in parts if p != "rest"}
    moved, trunk = {}, np.array([kind(n) == "trunk" for n in names])
    for cid, cs in of.items():
        idx = where[tuple(np.minimum(np.array(cs), lim).T)]
        most = np.bincount(bones[idx].ravel(), shares[idx].ravel(), len(names)).argmax()
        moved[cid] = mix(bones, shares * trunk[bones], idx, len(names)) if trunk[most] else "%d:%d" % (most, STEPS)
    for v in list(m.full.values()) + [v for s in m.fine.values() for v in s.values()]:
        v[2] = whole.get(v[2]) or moved[v[1]]
    m.skin = skin_cubes(m, {"%d:%d" % (i, STEPS) for i, n in enumerate(names) if n.endswith(("UpperArm", "Thigh"))})

    # the balls inside the joints, on the upper bone
    joints = rest_places()
    deep = ndimage.distance_transform_edt(solid)
    balls = ck_blocky.Blocky("balls")
    for i, n in enumerate(names):
        up = joints[n][1]
        if kind(n) == "trunk" or up is None:
            continue
        at = (joints[n][0] - lo) / CELL
        c = np.clip(np.floor(at).astype(int), 0, lim)
        near = tuple(slice(max(0, k - 3), k + 4) for k in c)
        room = deep[near].max() * BALL
        if room < 1.5:
            continue
        size = 2.0 if room > 8 else 1.0 if room > 2.5 else 0.5         # 16 mm cubes in a hip, 8 in an elbow or a finger
        r = int(room) + 1
        g = np.stack(np.meshgrid(*[np.arange(max(0, k - r), min(e, k + r) + 1) for k, e in zip(c, lim)], indexing="ij"), -1).reshape(-1, 3)
        g = g[(np.linalg.norm(g + 0.5 - at, axis=1) < room)]
        g = g[deep[tuple(g.T)] > 1.0]
        step = int(size * H)
        name = "%d:%d" % (names.index(up), STEPS)
        fit, many = np.unique(g // step, axis=0, return_counts=True)
        for q in fit[many >= step ** 3 * 0.6]:
            col = tuple(float(x) * 0.8 for x in rgb[tuple(np.minimum(q * step, lim))])
            balls.put(*(float(x) for x in q * size), col, size, name)
    print("BALLS", len(balls.full), "whole", len(balls.fine), "in halves")
    write(out, [m, balls], lo, names)


def rest_places():
    """{bone: (its place at rest, the name of the bone above it)}."""
    import json
    skel = json.load(open(B.SKELETON, encoding="utf-8"))
    js = skel["joints"]
    out, world = {}, []
    for j in js:
        x, y, z, w = j["q"]
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        T = np.eye(4)
        T[:3, :3], T[:3, 3] = R, j["t"]
        world.append(T if j["parent"] < 0 else world[j["parent"]] @ T)
        out[j["name"]] = (world[-1][:3, 3], js[j["parent"]]["name"] if j["parent"] >= 0 else None)
    return out


def skin_cubes(m, limbs):
    """The numbers of the cubes with an open side, or that sit where an arm or a leg leaves the trunk (wider than the ball inside
    that joint): only those need their inner faces drawn."""
    F, ids = forge.FINE, set()
    for c, v in m.full.items():
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            nb = tuple(a + b for a, b in zip(c, d))
            if nb not in m.full and (nb not in m.fine or not all(m._layer_full(m.fine[nb], d, p) for p in {next(iter(m.fine[nb].values()))[2]})):
                ids.add(v[1])
                break
    for c, sub in m.fine.items():
        for q, v in sub.items():
            p = tuple(a * F + b for a, b in zip(c, q))
            if v[1] not in ids and any(m.get_q(p[0] + d[0], p[1] + d[1], p[2] + d[2]) is None
                                       for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                ids.add(v[1])
    for c, v in m.full.items():
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            nb = tuple(a + b for a, b in zip(c, d))
            w = m.full.get(nb) or next(iter(m.fine.get(nb, {}).values()), None)
            if w is not None and w[2] != v[2] and (w[2] in limbs or v[2] in limbs):
                ids.update((v[1], w[1]))
    return ids


def write(out, models, lo, names):
    pts, tris, uv, bones, shares, pal = [], [], [], [], [], {}
    main_cube = CELL * ck_blocky.H
    for m in models:
        for part, corners, d, rgb in m.faces():
            i = pal.setdefault(tuple(int(c) for c in rgb), len(pal))
            p = [np.array(c) * main_cube + lo for c in corners]
            if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), d) < 0:
                p.reverse()
            n = len(pts)
            pts += p
            tris += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
            uv += [i] * 4
            w = [tuple(map(int, s.split(":"))) for s in part.split(",")]
            w += [(0, 0)] * (4 - len(w))
            bones += [[b for b, _ in w]] * 4
            shares += [[s / STEPS for _, s in w]] * 4
    side = math.ceil(math.sqrt(len(pal)))
    img = np.zeros((side, side, 3), np.uint8)
    for rgb, i in pal.items():
        img[i // side, i % side] = rgb
    img = Image.fromarray(img.repeat(TILE, 0).repeat(TILE, 1))
    i = np.array(uv)
    UV = np.stack([(i % side + 0.5) / side, 1 - (i // side + 0.5) / side], 1)
    P = np.array(pts)
    np.savez_compressed(os.path.join(out, "cubes.npz"), points=P, tris=np.array(tris), uv=UV, bones=np.array(bones), shares=np.array(shares),
                        names=np.array(names), flat=True)
    mat = trimesh.visual.material.PBRMaterial(baseColorTexture=img, roughnessFactor=0.9, metallicFactor=0)
    trimesh.Trimesh(P[:, [1, 2, 0]], np.array(tris), process=False,
                    visual=trimesh.visual.TextureVisuals(uv=UV, material=mat)).export(os.path.join(out, "cubes.glb"))
    print("CUBES %d triangles, %d colours, picture %d" % (len(tris), len(pal), side * TILE))


if __name__ == "__main__":
    main()
