"""The outer skin of a 3D maker's model, as the gun's master (2026-12-23). Processor only:

    PY skin_master.py <try.glb> <master.glb> [--loose 0.004]        (PY = the 3D maker's Python)

TRELLIS.2 builds real insides: a receiver is a shell with a cavity, a pump has the magazine tube in it. The cube filler
(meshy_kit.Solid) counts a cavity as outside, so the gun would be a crust half a cube thick. Kept are the faces whose front
looks at a place that can be reached from outside; the insides go, and so do loose bits under --loose of the faces.
Colours, corners and shading stay as they were. Prints how solid the gun is before and after."""
import sys
import time

import numpy as np
import trimesh
from scipy import ndimage, sparse
from scipy.sparse import csgraph

CELL_SHARE = 1.0 / 800                  # the grid: the length in 800 steps, about a quarter of a main cube


def outside_of(pts, lo, dim, cell, close):
    surf = np.zeros(dim, bool)
    surf[tuple(((pts - lo) / cell).astype(int).T)] = True
    if close:
        surf = ndimage.binary_dilation(surf, iterations=close)
    lab, _ = ndimage.label(~surf)
    return lab == lab[0, 0, 0], surf


def main():
    a, t0 = sys.argv[1:], time.time()
    loose = 0.004
    if "--loose" in a:
        i = a.index("--loose")
        loose = float(a[i + 1])
        del a[i:i + 2]
    m = trimesh.load(a[0], force="scene").to_geometry()
    P, F = np.asarray(m.vertices, float), np.asarray(m.faces)
    cell = np.ptp(P[:, 0]) * CELL_SHARE
    t = P[F]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = np.linalg.norm(n, axis=1)
    n = n / np.maximum(area, 1e-15)[:, None]
    pts = np.vstack([P, t.mean(1), trimesh.sample.sample_surface(trimesh.Trimesh(P, F, process=False), 6000000, seed=1)[0]])
    lo = P.min(0) - 8 * cell
    dim = np.ceil((P.max(0) + 8 * cell - lo) / cell).astype(int)
    out0, surf0 = outside_of(pts, lo, dim, cell, 0)
    out1, _ = outside_of(pts, lo, dim, cell, 1)
    out1 = ndimage.binary_dilation(out1, iterations=1) & ~surf0         # back to the skin, without what only a pinhole reached
    leak = float((out0 & ~ndimage.binary_dilation(out1, iterations=2)).sum()) / max(1, (~out0).sum())
    mid = t.mean(1)
    keep = np.zeros(len(F), bool)
    for step in (1.5, 2.25, 3.0):
        q = ((mid + n * step * cell - lo) / cell).astype(int)
        keep |= out1[tuple(np.clip(q, 0, dim - 1).T)]
    _, same = np.unique(P.round(6), axis=0, return_inverse=True)        # loose bits: joined by place, not by the file's seams
    G = same.ravel()[F[keep]]
    k = int(same.max()) + 1
    g = sparse.coo_matrix((np.ones(2 * len(G)), (np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]])), (k, k))
    _, lab = csgraph.connected_components(g, directed=False)
    size = np.bincount(lab[G[:, 0]])
    ok = size[lab[G[:, 0]]] >= loose * len(G)
    ids = np.flatnonzero(keep)[ok]
    m.update_faces(np.isin(np.arange(len(F)), ids))
    m.remove_unreferenced_vertices()
    m.export(a[1])
    print("SKIN %d of %d faces kept, %d in loose bits dropped, %d pieces left; solid %.0f %% of the skin's room before; "
          "%.1f %% reached only through pinholes; %.0f s" % (
              len(ids), len(F), int((~ok).sum()), int((size >= loose * len(G)).sum()),
              100.0 * float((~out0).sum()) / float((~out1).sum()), 100 * leak, time.time() - t0))


if __name__ == "__main__":
    main()
