"""Take the head and the hands off a finished person and close the holes (2026-12-23, ASH-053). Processor only:

    PY cut_person.py <person.glb> <cuts.json> <out.glb> [<look.png>]        (PY = the 3D maker's Python)

cuts.json, in the metres of `fit_body.py look` (x ahead, y the model's own left, z up, feet at 0):
    {"tall": 1.75, "cuts": [{"what": "head", "at": [0, 0, 1.50], "off": [-0.35, 0, 1]},
                            {"what": "left hand", "at": [0, 0.58, 1.00], "off": [0, 0.7, -0.7], "within": 0.12}]}
Everything on the `off` side of the plane through `at` goes; with "within" only what is that close (metres) to the line
from `at` along `off`, for 0.35 m: a hand goes, the leg beside it stays. The edge is moved onto the plane and closed with a flat lid in the darkest colour of the paint,
so looking down in the headset shows a dark collar, not a hollow man. A tilted head plane keeps the hood behind the neck."""
import json
import os
import sys
import time

import numpy as np
import trimesh
from scipy import sparse
from scipy.sparse import csgraph

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit_body as B  # noqa: E402


def by_place(P):
    return np.unique(P.round(6), axis=0, return_inverse=True)[1].ravel()


def parts(F, n):
    g = sparse.coo_matrix((np.ones(2 * len(F)), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n))
    return csgraph.connected_components(g, directed=False)[1]


def loops(F):
    """Closed rings of edges that have only one triangle, by corner number."""
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    n = int(e.max()) + 1
    key, back = e[:, 0] * n + e[:, 1], e[:, 1] * n + e[:, 0]
    rim = e[~np.isin(key, back)]
    nxt = {}
    for a, b in rim:
        nxt.setdefault(int(a), []).append(int(b))
    out = []
    while nxt:
        a = next(iter(nxt))
        ring = [a]
        while True:
            b = nxt.get(ring[-1])
            if not b:
                break
            c = b.pop()
            if not b:
                del nxt[ring[-1]]
            if c == ring[0]:
                break
            ring.append(c)
        out.append(ring)
    return out


def main():
    t0, (src, cuts, dst) = time.time(), sys.argv[1:4]
    J = json.load(open(cuts))
    m = trimesh.load(src, force="scene").to_geometry()
    raw = np.asarray(m.vertices, float)
    P, F, uv, col = B.load(src, J["tall"])
    A = np.linalg.lstsq(np.c_[raw, np.ones(len(raw))], P, rcond=None)[0]         # file place -> metres, to come back at the end
    lum = col.astype(float).sum(1)
    dark = uv[np.argsort(lum)[len(lum) // 200]]
    for c in J["cuts"]:
        at, off = np.array(c["at"], float), np.array(c["off"], float)
        off /= np.linalg.norm(off)
        d = (P - at) @ off
        gone = (d[F] > 0).all(1)
        if "within" in c:
            side = np.linalg.norm(P - at - d[:, None] * off, axis=1)
            gone &= ((side < c["within"]) & (d < 0.35))[F].all(1)
        kept = F[~gone]
        same = by_place(P)                                   # by place, not by number: the paint's cuts run through the rim too
        edge = np.isin(same, same[F[gone]]) & np.isin(same, same[kept])
        P[edge] -= d[edge, None] * off                       # the rim onto the plane
        same = by_place(P)
        first = np.full(int(same.max()) + 1, -1)
        first[same[::-1]] = np.arange(len(P))[::-1]
        lids, F, not_shut = 0, kept, []
        for ring in loops(same[kept]):
            pts = P[first[ring]]
            if len(ring) < 12 or np.abs((pts - at) @ off).max() > 0.004:
                if len(ring) >= 12 and np.linalg.norm(pts.mean(0) - at) < 0.15:
                    not_shut.append("%d corners, %.0f mm off the plane" % (len(ring), 1000 * np.abs((pts - at) @ off).max()))
                continue                                     # a small tear of the maker's own, or a rim elsewhere
            n0 = len(P)
            P = np.vstack([P, pts, pts.mean(0)])
            uv = np.vstack([uv, np.tile(dark, (len(pts) + 1, 1))])
            col = np.vstack([col, np.tile(col[np.argsort(lum)[len(lum) // 200]], (len(pts) + 1, 1))])
            i = np.arange(len(pts))
            F = np.vstack([F, np.c_[n0 + np.roll(i, -1), n0 + i, np.full(len(i), n0 + len(pts))]])
            lids += 1
        same = by_place(P)
        size = np.bincount(parts(same[F], int(same.max()) + 1)[same[F[:, 0]]])
        F = F[size[parts(same[F], int(same.max()) + 1)[same[F[:, 0]]]] > 0.002 * len(F)]      # crumbs the cut left hanging
        print("CUT %-10s %6d triangles off, %d lid(s)%s" % (c["what"], int(gone.sum()), lids,
              "; rims left open: " + "; ".join(not_shut) if not_shut else ""), flush=True)
    M = A[:3].T
    back = (P - A[3]) @ np.linalg.inv(M).T
    out = trimesh.Trimesh(back, F, process=False, visual=trimesh.visual.TextureVisuals(uv=uv, material=m.visual.material))
    out.remove_unreferenced_vertices()
    out.export(dst)
    if len(sys.argv) > 4:
        used = np.unique(F)
        B.side_by_side([B.view(P[used], col[used], *B.FRONT), B.view(P[used], col[used], *B.SIDE),
                        B.view(P[used], col[used], *B.BACK)], sys.argv[4])
    print("LEFT %d triangles, top at %.3f m, %.0f s" % (len(F), P[F].reshape(-1, 3)[:, 2].max(), time.time() - t0))


if __name__ == "__main__":
    main()
