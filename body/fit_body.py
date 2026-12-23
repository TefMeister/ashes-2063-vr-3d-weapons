"""A finished 3D person becomes a body with our bones (2026-12-23, ASH-053). Processor only, no Blender, no graphics card:

    PY fit_body.py look <model.glb> <out.png> [--tall 1.75]          the model from the front and the side on a 10 cm grid
    PY fit_body.py fit  <model.glb> <joints.json> <out folder>       skin it, move it onto the agreed skeleton, check it
        (PY = the 3D maker's Python, it has trimesh and scipy)

joints.json is read off the look picture, in the metres it shows (y = the model's own left, z = up):
    {"tall": 1.75, "neck": [0, 1.50], "hips": [0, 0.98], "shoulder": [0.18, 1.42], "elbow": [0.40, 1.20],
     "wrist": [0.58, 1.00], "hip": [0.10, 0.96], "knee": [0.13, 0.52], "ankle": [0.15, 0.08], "toe": [0.17, 0.03],
     "backpack": [[ymin, ymax], [zmin, zmax], xmax], "hood": the same, "right": {only what differs on the right side}}
A joint's depth is found by itself: the middle of the limb there.

How: the body is filled with 1 cm cubes and every bone's distance to every surface point is measured THROUGH the body, so an
arm hanging beside the ribs does not pull on them. Each point then follows its nearest bones to where the agreed skeleton has
them (body/bones/build/body_bones_skeleton.json), because the engine puts the joints at those places: a model with other
proportions would tear. Hands and the head are not made here (the hand is its own master; there is no head)."""
import json
import math
import os
import sys
import time

import numpy as np
import trimesh
from PIL import Image, ImageDraw
from scipy import ndimage, sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
SKELETON = os.path.join(HERE, "bones", "build", "body_bones_skeleton.json")
VOXEL = 0.010
SHARP = 4.0             # how fast a bone lets go with distance: higher = crisper joints
PX = 520                # look pictures: pixels to a metre
FROM_GLB = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)      # glb (up y, faces +z) -> file (faces +x, left +y, up z)
LIMBS = {"UpperArm": ("shoulder", "elbow"), "Forearm": ("elbow", "wrist"), "Thigh": ("hip", "knee"),
         "Shin": ("knee", "ankle"), "Foot": ("ankle", "toe")}
TRUNK = {"Hips": (-0.10, 0.12, 0.11), "Spine": (0.12, 0.32, 0.10), "Chest": (0.32, 0.55, 0.10)}   # from, to above the hips; half width


def load(path, tall):
    """(points, triangles, uv, colours) in the file's axes, metres, feet on the floor."""
    s = trimesh.load(path, force="scene")
    m = s.to_geometry()
    P = np.asarray(m.vertices, float) @ FROM_GLB.T
    P *= tall / np.ptp(P[:, 2])
    P -= [np.median(P[:, 0]), (P[:, 1].min() + P[:, 1].max()) / 2, P[:, 2].min()]
    uv = np.asarray(m.visual.uv, float) if getattr(m.visual, "uv", None) is not None else np.zeros((len(P), 2))
    col = np.full((len(P), 3), 150, np.uint8)
    mat = getattr(m.visual, "material", None)
    img = getattr(mat, "baseColorTexture", None) or getattr(mat, "image", None)
    if img is not None:
        a = np.asarray(img.convert("RGB"))
        col = a[((1 - uv[:, 1]) * a.shape[0]).astype(int) % a.shape[0], (uv[:, 0] * a.shape[1]).astype(int) % a.shape[1]]
    return P, np.asarray(m.faces), uv, col


def view(P, col, across, depth, lines=(), size=(1.5, 1.95)):
    """Points painted far to near; lines = [(a, b, colour)] on top. across / depth: (axis, sign)."""
    w, h = int(size[0] * PX), int(size[1] * PX)
    im = np.full((h, w, 3), 205, np.uint8)
    x = (P[:, across[0]] * across[1] + size[0] / 2) * PX
    y = h - (P[:, 2] + 0.05) * PX
    o = np.argsort(P[:, depth[0]] * depth[1])
    x, y, c = x[o].astype(int), y[o].astype(int), col[o]
    for dx in (0, 1):
        for dy in (0, 1):
            ok = (x + dx >= 0) & (x + dx < w) & (y + dy >= 0) & (y + dy < h)
            im[y[ok] + dy, x[ok] + dx] = c[ok]
    im = Image.fromarray(im)
    d = ImageDraw.Draw(im)
    for k in range(-7, 8):
        g = (k / 10 + size[0] / 2) * PX
        d.line([(g, 0), (g, h)], fill=(120, 160, 220) if k else (220, 60, 60))
        d.text((g + 2, h - 12), "%.1f" % (k / 10 * across[1]), fill=(20, 20, 120))
    for k in range(0, 19):
        g = h - (k / 10 + 0.05) * PX
        d.line([(0, g), (w, g)], fill=(120, 160, 220) if k % 5 else (220, 60, 60))
        d.text((2, g - 11), "%.1f" % (k / 10), fill=(20, 20, 120))
    for a, b, c in lines:
        pa, pb = [((p[across[0]] * across[1] + size[0] / 2) * PX, h - (p[2] + 0.05) * PX) for p in (a, b)]
        d.line([pa, pb], fill=c, width=3)
        d.ellipse([pa[0] - 4, pa[1] - 4, pa[0] + 4, pa[1] + 4], fill=c)
    return im


def side_by_side(ims, path):
    out = Image.new("RGB", (sum(i.width for i in ims) + 6 * (len(ims) - 1), max(i.height for i in ims)), "white")
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width + 6
    out.save(path)


FRONT, SIDE, BACK = ((1, 1), (0, 1)), ((0, 1), (1, 1)), ((1, -1), (0, -1))     # front: the model's left on the right


def model_joints(P, J):
    """{(side, joint): 3D place}, the depth taken as the middle of what is there."""
    out = {}
    for side, sgn in (("L", 1), ("R", -1)):
        own = J.get("right", {}) if side == "R" else {}
        for k in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle", "toe"):
            y, z = own.get(k, J[k])
            y *= sgn
            near = P[(np.abs(P[:, 1] - y) < 0.03) & (np.abs(P[:, 2] - z) < 0.03)]
            if not len(near):
                raise SystemExit("STOPPED: nothing of the model at the %s %s (%.2f, %.2f)" % (side, k, y, z))
            x = near[:, 0].max() - 0.03 if k == "toe" else (near[:, 0].min() + near[:, 0].max()) / 2
            out[side, k] = np.array([x, y, z])
    return out


def bones_in(P, J, skel):
    """For every body bone: (its place and end in the model, its place and end on the agreed skeleton)."""
    g = {b["name"]: np.array(b["pos"]) for b in skel["global"]}
    mj = model_joints(P, J)
    hz, nz = J["hips"][1], J["neck"][1]
    k = (nz - hz) / 0.55
    mid = P[(np.abs(P[:, 1]) < 0.1) & (np.abs(P[:, 2] - (hz + nz) / 2) < 0.1)]
    cx = float((mid[:, 0].min() + mid[:, 0].max()) / 2) if "spine_x" not in J else J["spine_x"]
    pairs = {}
    for n, (a, b, _) in TRUNK.items():
        pairs[n] = ((np.array([cx, 0, hz + a * k]), np.array([cx, 0, hz + b * k])),
                    (g["Hips"] + [0, 0, a], g["Hips"] + [0, 0, b]))
    pairs["Neck"] = ((np.array([cx, 0, nz]), np.array([cx, 0, nz + 0.07 * k])), (g["Neck"], g["Neck"] + [0, 0, 0.07]))
    for s, sgn in (("L", 1), ("R", -1)):
        sh = mj[s, "shoulder"]
        pairs[s + "_Shoulder"] = ((np.array([sh[0], sgn * 0.04, sh[2]]), sh), (g[s + "_Shoulder"], g[s + "_UpperArm"]))
        ends = {"UpperArm": "Forearm", "Forearm": "Hand", "Thigh": "Shin", "Shin": "Foot", "Foot": "Toe"}
        for n, (a, b) in LIMBS.items():
            pairs["%s_%s" % (s, n)] = ((mj[s, a], mj[s, b]), (g["%s_%s" % (s, n)], g["%s_%s" % (s, ends[n])]))
        t = mj[s, "toe"]
        pairs[s + "_Toe"] = ((t, t + [0.05, 0, 0]), (g[s + "_Toe"], g[s + "_Toe"] + [0.05, 0, 0]))
    return pairs


def through(P, F, sources, voxel):
    """Per point and per source line set, the distance measured THROUGH the solid. Points on loose bits get 9."""
    m = trimesh.Trimesh(P, F, process=False)
    S = np.vstack([P, trimesh.sample.sample_surface(m, 400000, seed=1)[0]])
    lo = P.min(0) - 3 * voxel
    dim = np.ceil((P.max(0) + 3 * voxel - lo) / voxel).astype(int)
    solid = np.zeros(dim, bool)
    solid[tuple(((S - lo) / voxel).astype(int).T)] = True
    solid = ndimage.binary_fill_holes(solid)
    for ax in range(3):                                          # an open neck or cuff: fill slice by slice as well
        for i in range(dim[ax]):
            at = [slice(None)] * 3
            at[ax] = i
            solid[tuple(at)] = ndimage.binary_fill_holes(solid[tuple(at)])
    idx = -np.ones(dim, int)
    where = np.argwhere(solid)
    idx[solid] = np.arange(len(where))
    rows, cols, cost = [], [], []
    for d in np.argwhere(np.ones((3, 3, 3))) - 1:
        if tuple(d) <= (0, 0, 0):
            continue
        q = where + d
        ok = np.all((q >= 0) & (q < dim), 1)
        j = np.where(ok, idx[tuple(np.clip(q, 0, dim - 1).T)], -1)
        ok = j >= 0
        rows.append(np.flatnonzero(ok)), cols.append(j[ok]), cost.append(np.full(ok.sum(), voxel * np.linalg.norm(d)))
    G = sparse.coo_matrix((np.concatenate(cost), (np.concatenate(rows), np.concatenate(cols))), (len(where),) * 2).tocsr()
    tree, D = cKDTree(where * voxel + lo + voxel / 2), []
    at = idx[tuple(((P - lo) / voxel).astype(int).T)]
    for line in sources:
        src = np.unique(tree.query(line)[1])
        D.append(csgraph.dijkstra(G, directed=False, indices=src, min_only=True)[at])
    D = np.array(D).T
    D[~np.isfinite(D)] = 9.0
    print("SOLID: %d cubes of %.1f mm" % (len(where), voxel * 1000), flush=True)
    return D


def shares(P, D, near):
    """Distances to shares that add to 1; loose bits follow their nearest tied point. near: no bone pulls harder than from here."""
    lost = D.min(1) >= 9.0
    W = 1.0 / np.maximum(D, near) ** SHARP
    if lost.any():
        good = np.flatnonzero(~lost)
        W[lost] = W[good[cKDTree(P[good]).query(P[lost])[1]]]
        print("LOOSE: %d points" % lost.sum(), flush=True)
    return W


def weights(P, F, pairs, J):
    """(bone names, one row per point): shares that add to 1, from the distance through the body."""
    names, sources = list(pairs), []
    for name in names:
        (a, b), _ = pairs[name]
        line = a + (b - a) * np.linspace(0, 1, 40)[:, None]
        if name in TRUNK:                                        # the trunk is broad: its bones start as a wide plate
            hw = TRUNK[name][2]
            line = np.vstack([line + [0, y, 0] for y in np.linspace(-hw, hw, 15)])
        sources.append(line)
    W = shares(P, through(P, F, sources, VOXEL), 0.004)
    for s in "LR":                                               # under the ankle the shin lets go: a heel belongs to its foot
        W[:, names.index(s + "_Shin")] *= np.clip(P[:, 2] / pairs[s + "_Shin"][0][1][2], 0, 1) ** 3
    W /= W.sum(1, keepdims=True)
    extra = []
    for part in ("Hood", "Backpack"):
        box = J.get(part.lower())
        if box:
            (y0, y1), (z0, z1), x1 = box
            depth = np.min([P[:, 1] - y0, y1 - P[:, 1], P[:, 2] - z0, z1 - P[:, 2], x1 - P[:, 0]], 0)
            share = np.clip(depth / 0.04, 0, 1)                  # fades in over 4 cm, so nothing tears at the edge
            W = np.hstack([W * (1 - share[:, None]), share[:, None]])
            extra.append(part)
    return names + extra, W


def moves(pairs):
    """Per bone the 4x4 that carries it from the model's place to the skeleton's: turned the short way, stretched along itself."""
    out = {}
    for n, ((a, b), (a2, b2)) in pairs.items():
        u, v = b - a, b2 - a2
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u, v = u / lu, v / lv
        c = np.cross(u, v)
        K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]])
        R = np.eye(3) + K + K @ K / (1 + u @ v)
        M = np.eye(4)
        M[:3, :3] = R @ (np.eye(3) + (lv / lu - 1) * np.outer(u, u))
        M[:3, 3] = a2 - M[:3, :3] @ a
        out[n] = M
    for s in "LR" if "L_Foot" in pairs else "":                  # a foot stays flat: only turned to point ahead, sole on the floor
        (a, b), (a2, b2) = pairs[s + "_Foot"]
        yaw = -math.atan2(b[1] - a[1], b[0] - a[0])
        R = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
        M = np.eye(4)
        M[:3, :3] = np.diag([1, 1, a2[2] / a[2]]) @ R
        M[:3, 3] = a2 - M[:3, :3] @ a
        out[s + "_Foot"] = out[s + "_Toe"] = M
    return out


def blend(P, W, Ms):
    H = np.hstack([P, np.ones((len(P), 1))])
    return np.einsum("nb,bij,nj->ni", W, np.array(Ms), H)[:, :3]


def rest(skel):
    """Every bone's rest frame in the file, as 4x4."""
    out = []
    for g in skel["global"]:
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = g["x"], g["y"], g["z"], g["pos"]
        out.append(M)
    return out


def turned(skel, turns):
    """The skinning matrices with bones turned: {bone: (axis letter, degrees)} about the bone's own axes."""
    R, now = rest(skel), []
    for i, j in enumerate(skel["joints"]):
        p = j["parent"]
        local = R[i] if p < 0 else np.linalg.inv(R[p]) @ R[i]
        if j["name"] in turns:
            ax, deg = turns[j["name"]]
            local = local @ trimesh.transformations.rotation_matrix(math.radians(deg), "xyz".index(ax) == np.arange(3))
        now.append(local if p < 0 else now[p] @ local)
    return [n @ np.linalg.inv(r) for n, r in zip(now, R)]


POSES = {"arms forward": {"L_UpperArm": ("x", 55), "R_UpperArm": ("x", 55), "L_Forearm": ("x", 50), "R_Forearm": ("x", 50)},
         "step": {"L_Thigh": ("x", 40), "L_Shin": ("x", -60), "R_Thigh": ("x", -20)},
         "crouch": {"L_Thigh": ("x", 80), "R_Thigh": ("x", 80), "L_Shin": ("x", -100), "R_Shin": ("x", -100)}}


def main():
    t0, args = time.time(), sys.argv[1:]
    if args[0] == "look":
        tall = float(args[args.index("--tall") + 1]) if "--tall" in args else 1.75
        P, F, uv, col = load(args[1], tall)
        side_by_side([view(P, col, *FRONT), view(P, col, *SIDE)], args[2])
        print("LOOK %d points, size %s, %.0f s" % (len(P), np.ptp(P, 0).round(2), time.time() - t0))
        return
    J, out = json.load(open(args[2])), args[3]
    os.makedirs(out, exist_ok=True)
    skel = json.load(open(SKELETON, encoding="utf-8"))
    P, F, uv, col = load(args[1], J["tall"])
    pairs = bones_in(P, J, skel)
    names, W = weights(P, F, pairs, J)
    M = moves(pairs)
    M["Hood"] = M["Backpack"] = M["Chest"]
    Q = blend(P, W, [M[n] for n in names])
    order = [b["name"] for b in skel["global"]]
    full = np.zeros((len(P), len(order)))
    for k, n in enumerate(names):
        full[:, order.index(n)] += W[:, k]
    keep = np.argsort(-full, 1)[:, :4]
    share = np.take_along_axis(full, keep, 1)
    share /= share.sum(1, keepdims=True)
    np.savez_compressed(os.path.join(out, "fitted.npz"), points=Q, tris=F, uv=uv, bones=keep, shares=share, names=order)
    lines = [(a, b, (230, 0, 230)) for (a, b), _ in pairs.values()]
    lines2 = [(a, b, (0, 170, 0)) for _, (a, b) in pairs.values()]
    side_by_side([view(P, col, *FRONT, lines), view(Q, col, *FRONT, lines2), view(Q, col, *SIDE, lines2)],
                 os.path.join(out, "fit.png"))
    four = np.zeros_like(full)
    np.put_along_axis(four, keep, share, 1)
    ims = []
    for turns in POSES.values():
        T = blend(Q, four, turned(skel, turns))
        ims += [view(T, col, *FRONT), view(T, col, *SIDE)]
    side_by_side(ims, os.path.join(out, "poses.png"))
    e0 = np.linalg.norm(P[F] - P[np.roll(F, 1, 1)], axis=2)
    e1 = np.linalg.norm(Q[F] - Q[np.roll(F, 1, 1)], axis=2)
    stretch = (e1 / np.maximum(e0, 1e-9))[e0 > 1e-4]
    print("SOLES: lowest point %.3f m (0 = on the floor)" % Q[:, 2].min())
    print("FIT: %d points, edges stretched %.2f to %.2f (1 to 99 %%), %.0f s" % (
        (len(P),) + tuple(np.percentile(stretch, (1, 99))) + (time.time() - t0,)))


if __name__ == "__main__":
    main()
