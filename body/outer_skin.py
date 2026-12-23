"""The outer skin of a heavy TRELLIS.2 model as ONE closed surface, for slimming (2026-12-23, ASH-053). Processor only:

    PY outer_skin.py <model.glb> <out.ply> [--mm 2.5] [--tall 1.60]        (PY = the 3D maker's Python)

TRELLIS.2 builds every surface as a thin double wall with thousands of cuts and crumbs; slimmed as it is, it tears, and cutting
the unseen half away first left crumbs that ate the budget (both tried the same day). Here the space is filled with small
cubes, everything the outside air cannot reach becomes solid, and the skin of that solid is taken, smoothed and pulled back
onto the real surface. --mm is the cube, for a model --tall metres high. No paint: tools/rewrap_game.py lays it from the model."""
import sys
import time

import numpy as np
import trimesh
from scipy import ndimage, sparse
from scipy.spatial import cKDTree
from skimage import measure


def main():
    t0, a = time.time(), sys.argv[1:]
    mm = float(a[a.index("--mm") + 1]) if "--mm" in a else 2.5
    tall = float(a[a.index("--tall") + 1]) if "--tall" in a else 1.60
    m = trimesh.load(a[0], force="scene").to_geometry()
    m = trimesh.Trimesh(m.vertices, m.faces, process=False)
    h = mm / 1000 * np.ptp(m.vertices, 0).max() / tall
    S, on = trimesh.sample.sample_surface(m, int(6 * m.area / h ** 2), seed=1)
    S, SN = np.vstack([S, m.triangles_center]), m.face_normals[np.r_[on, np.arange(len(m.faces))]]
    lo = S.min(0) - 6 * h
    dim = np.ceil((S.max(0) + 6 * h - lo) / h).astype(int)
    wall = np.zeros(dim, bool)
    wall[tuple(((S - lo) / h).astype(np.int32).T)] = True
    shut = ndimage.binary_dilation(wall, iterations=2)                 # small tears closed before the air goes in
    lab, _ = ndimage.label(~shut)
    air = lab == lab[0, 0, 0]
    del lab, shut
    air = ndimage.binary_dilation(air, iterations=2) & ~wall           # the air back up to the wall itself
    solid = ~air
    lab, n = ndimage.label(solid)
    size = np.bincount(lab.ravel())
    size[0] = 0
    solid = lab == size.argmax()                                        # loose crumbs go
    del lab
    soft = ndimage.gaussian_filter(solid.astype(np.float32), 0.9)
    P, F, _, _ = measure.marching_cubes(soft, 0.5)
    P = lo + (P + 0.5) * h
    skin = trimesh.Trimesh(P, F[:, ::-1], process=False)
    if skin.volume < 0:
        skin.invert()
    tree = cKDTree(S)                                                   # back onto the real surface, only along the skin's own way
    d, i = tree.query(skin.vertices, k=8, workers=-1, distance_upper_bound=2.5 * h)
    N = skin.vertex_normals
    i[~np.isfinite(d)] = 0
    ok = np.isfinite(d) & (np.einsum("nkj,nj->nk", SN[i], N) > 0.4)       # thin cloth: never onto the wall that faces the other way
    first = i[np.arange(len(i)), ok.argmax(1)]
    step = np.where(ok.any(1)[:, None], S[first] - skin.vertices, 0)
    far = np.einsum("ij,ij->i", step, N)
    e = skin.edges_unique
    near = sparse.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(N),) * 2).tocsr()
    near = sparse.diags(1 / np.maximum(near.sum(1).A1, 1)) @ near
    for _ in range(3):                                                  # neighbours move alike: no nicks where one point ran off
        far = 0.4 * far + 0.6 * (near @ far)
    skin.vertices = skin.vertices + N * far[:, None] * 0.9
    skin.export(a[1])
    print("SKIN: %s cubes of %.1f mm, %d loose crumbs gone, %d triangles, closed %s, %.0f s" % (
        "x".join(map(str, dim)), mm, n - 1, len(skin.faces), skin.is_watertight, time.time() - t0))


if __name__ == "__main__":
    main()
