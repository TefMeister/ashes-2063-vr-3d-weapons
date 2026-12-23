"""The gloved hand's master gets our finger bones (2026-12-23, ASH-053). Processor only:

    PY fit_hand.py <hand.glb> <joints.json> <out folder>        (PY = the 3D maker's Python)

joints.json, in the file's own numbers read off a grid picture:
    {"side": "L", "wrist": [x, y, z], "cuff": [x, y, z], "Index": [knuckle, middle joint, end joint, tip], "Middle": ..., "Ring": ...,
     "Pinky": ..., "Thumb": [root at the wrist, knuckle, joint, tip]}
The hand is laid on the agreed skeleton's hand as one piece, then each finger is brought onto its bones, so the joints are where
the engine bends them. The other hand is its mirror. Written: hand_L.npz, hand_R.npz and poses.png."""
import json
import os
import sys
import time

import numpy as np
import trimesh
from PIL import Image, ImageDraw

import fit_body as B

FINGERS = ("Index", "Middle", "Ring", "Pinky", "Thumb")
VOXEL = 0.0015
POSES = {"open": (0, 0, 0, 0), "half closed": (35, 45, 25, 20), "fist": (75, 95, 55, 40), "trigger finger out": (75, 95, 55, 40)}


def frame(wrist, mid, index, pinky):
    y = (mid - wrist) / np.linalg.norm(mid - wrist)
    x = index - pinky
    x = x - y * (x @ y)
    x /= np.linalg.norm(x)
    return np.stack([x, y, np.cross(x, y)], 1)


def bone(f, k):
    return "%s%d" % (f, k + 1) if f == "Thumb" else "%sF%d" % (f, k + 1)


def picture(P, col, toward, up, title, px=2600, size=(430, 640)):
    """One view of a hand, points painted far to near, lit from the viewer's side by depth steps."""
    t = toward / np.linalg.norm(toward)
    u = up - t * (up @ t)
    u /= np.linalg.norm(u)
    r = np.cross(u, t)
    x, y, d = P @ r, P @ u, P @ t
    x = ((x - (x.min() + x.max()) / 2) * px + size[0] / 2).astype(int)
    y = (size[1] / 2 - (y - (y.min() + y.max()) / 2) * px).astype(int)
    o = np.argsort(d)
    im = np.full((size[1], size[0], 3), 195.0)
    depth = np.full((size[1], size[0]), np.nan)
    ok = (x >= 0) & (x < size[0]) & (y >= 0) & (y < size[1])
    o = o[ok[o]]
    im[y[o], x[o]] = (col[o] / 255.0) ** 0.7 * 255
    depth[y[o], x[o]] = d[o]
    slope = np.nan_to_num(np.gradient(depth, axis=0) * 260) + np.nan_to_num(np.gradient(depth, axis=1) * 160)
    im = Image.fromarray(np.clip(im * (1 + np.clip(slope, -0.5, 0.5))[..., None], 0, 255).astype(np.uint8))
    ImageDraw.Draw(im).text((6, 4), title, fill=(160, 0, 0))
    return im


def main():
    t0 = time.time()
    J, out = json.load(open(sys.argv[2])), sys.argv[3]
    os.makedirs(out, exist_ok=True)
    skel = json.load(open(B.SKELETON, encoding="utf-8"))
    g = {b["name"]: np.array(b["pos"]) for b in skel["global"]}
    ax = {b["name"]: np.array(b["y"]) for b in skel["global"]}
    side = J["side"]
    m = trimesh.load(sys.argv[1], force="scene").to_geometry()
    P, F, uv = np.asarray(m.vertices, float), np.asarray(m.faces), np.asarray(m.visual.uv, float)
    img = getattr(m.visual.material, "baseColorTexture", None) or m.visual.material.image
    a = np.asarray(img.convert("RGB"))
    col = a[((1 - uv[:, 1]) * a.shape[0]).astype(int) % a.shape[0], (uv[:, 0] * a.shape[1]).astype(int) % a.shape[1]]
    j = {k: np.array(v, float) for k, v in J.items() if k != "side"}

    # 1. the whole hand onto the skeleton's hand: turned, sized by wrist to knuckles and the middle finger together
    to = {f: g["%s_%s" % (side, bone(f, 0))] for f in FINGERS}
    A = frame(j["wrist"], j["Middle"][0], j["Index"][0], j["Pinky"][0])
    Z = frame(g[side + "_Hand"], to["Middle"], to["Index"], to["Pinky"])
    thumb_m = (j["Thumb"][3] - j["wrist"]) @ A[:, 2]
    thumb_s = (g[side + "_Thumb3"] - g[side + "_Hand"]) @ Z[:, 2]
    if thumb_m * thumb_s < 0:
        raise SystemExit("STOPPED: the thumb is on the wrong side: this is a %s hand" % ("right" if side == "L" else "left"))
    reach_s = np.linalg.norm(to["Middle"] - g[side + "_Hand"]) + 0.095
    reach_m = np.linalg.norm(j["Middle"][0] - j["wrist"]) + np.linalg.norm(np.diff(j["Middle"], axis=0), axis=1).sum()
    k = reach_s / reach_m
    R = Z @ A.T
    place = lambda p: (np.asarray(p) - j["wrist"]) @ R.T * k + g[side + "_Hand"]
    P = place(P)
    j = {n: place(p) for n, p in j.items()}

    # 2. every bone: where it is in the hand, where the skeleton has it
    pairs, sources = {}, {}
    h = side + "_Hand"
    pairs[h] = ((j["wrist"], j["Middle"][0]), (g[h], to["Middle"]))
    sources[h] = np.vstack([j["wrist"] + (j[f][0] - j["wrist"]) * np.linspace(0, 0.93, 30)[:, None] for f in FINGERS[:4]])
    fa = side + "_Forearm"
    back = -ax[fa] * np.linalg.norm(j["cuff"] - j["wrist"])
    pairs[fa] = ((j["wrist"], j["cuff"]), (g[h], g[h] + back))
    sources[fa] = j["wrist"] + (j["cuff"] - j["wrist"]) * np.linspace(0.25, 1.6, 30)[:, None]
    for f in FINGERS:
        for n in range(3):
            name = "%s_%s" % (side, bone(f, n))
            end = g["%s_%s" % (side, bone(f, n + 1))] if n < 2 else g[name] + ax[name] * (0.025 if f == "Thumb" else {
                "Index": 0.020, "Middle": 0.022, "Ring": 0.021, "Pinky": 0.018}[f])
            pairs[name] = ((j[f][n], j[f][n + 1]), (g[name], end))
            sources[name] = j[f][n] + (j[f][n + 1] - j[f][n]) * np.linspace(0.05, 1, 30)[:, None]
    names = list(pairs)
    W = B.shares(P, B.through(P, F, [sources[n] for n in names], VOXEL), 0.0015)
    W /= W.sum(1, keepdims=True)
    M = B.moves(pairs)
    Q = B.blend(P, W, [M[n] for n in names])

    # 3. four bones a point, both hands, and a look at them bent
    order = [b["name"] for b in skel["global"]]
    full = np.zeros((len(P), len(order)), np.float32)
    for i, n in enumerate(names):
        full[:, order.index(n)] = W[:, i]
    keep = np.argsort(-full, 1)[:, :4]
    share = np.take_along_axis(full, keep, 1)
    share /= share.sum(1, keepdims=True)
    other = "R" if side == "L" else "L"
    swap = np.array([order.index(other + n[1:]) if n.startswith(side + "_") else i for i, n in enumerate(order)])
    np.savez_compressed(os.path.join(out, "hand_%s.npz" % side), points=Q, tris=F, uv=uv, bones=keep, shares=share, names=order)
    np.savez_compressed(os.path.join(out, "hand_%s.npz" % other), points=Q * [1, -1, 1], tris=F[:, ::-1], uv=uv, bones=swap[keep],
                        shares=share, names=order)
    four = np.zeros_like(full)
    np.put_along_axis(four, keep, share, 1)
    palm = np.array(next(b for b in skel["global"] if b["name"] == h)["z"])
    ims = []
    for title, (c1, c2, c3, th) in POSES.items():
        turns = {}
        for f in FINGERS:
            for n, c in enumerate((c1, c2, c3)):
                if title.startswith("trigger") and f == "Index":
                    c = (10, 15, 10)[n]
                turns["%s_%s" % (side, bone(f, n))] = ("x", c if f != "Thumb" else th * (0.5, 1, 1)[n])
        T = B.blend(Q, four, B.turned(skel, turns))
        for what, toward in (("palm", palm), ("back", -palm), ("thumb side", np.array([1.0, 0, 0]))):
            ims.append(picture(T, col, toward, ax[h], "%s, %s" % (title, what)))
    wide = 6
    sheet = Image.new("RGB", (ims[0].width * wide, ims[0].height * (len(ims) // wide)), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, (i % wide * im.width, i // wide * im.height))
    sheet.save(os.path.join(out, "poses.png"))
    e0, e1 = (np.linalg.norm(X[F[::7]] - X[np.roll(F[::7], 1, 1)], axis=2) for X in (P, Q))
    print("HAND %s: %d points, %.0f mm from wrist to fingertip, edges stretched %.2f to %.2f (1 to 99 %%), %.0f s" % (
        (side, len(P), reach_s * 1000) + tuple(np.percentile((e1 / np.maximum(e0, 1e-9))[e0 > 1e-6], (1, 99))) + (time.time() - t0,)))


if __name__ == "__main__":
    main()
