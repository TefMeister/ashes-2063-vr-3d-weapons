"""The outer skin of a 3D maker's model, as the gun's master (2026-12-23). Processor only:

    PY skin_master.py <try.glb> <master.glb> [--picture cut_out.png] [--loose 0.004]        (PY = the 3D maker's Python)

First the model is turned: TRELLIS.2 gives every try its own quarter turn, so the turn whose outline fits the picture it was
made from is taken (the cut-out beside the try unless told), and the muzzle ends up at +x with the right side to +z.

TRELLIS.2 builds real insides: a receiver is a shell with a cavity, a pump has the magazine tube in it. The cube filler
(meshy_kit.Solid) counts a cavity as outside, so the gun would be a crust half a cube thick. Kept are the faces whose front
looks at a place that can be reached from outside; the insides go, and so do loose bits under --loose of the faces.
Colours, corners and shading stay as they were. """
import os
import sys
import time

import numpy as np
import trimesh
from PIL import Image
from scipy import ndimage, sparse
from scipy.sparse import csgraph

CELL_SHARE = 1.0 / 800                  # the grid: the length in 800 steps, about a quarter of a main cube
MOST_CELLS = 150e6                      # about 1.5 GB at the peak; a gun has 10 to 40 million


def outline(P, across, up, size=256):
    a, b = P[:, across[0]] * across[1], P[:, up]
    k = (size - 1) / np.ptp(a)
    im = np.zeros((int(np.ptp(b) * k) + 1, size), bool)
    im[((b.max() - b) * k).astype(int), ((a - a.min()) * k).astype(int)] = True
    return ndimage.binary_closing(im, iterations=2)


def turn_like(P, picture):
    """(points with the picture's right at +x and its viewer at +z, the turn in degrees, how well the outlines agree 0..1)."""
    a = np.asarray(Image.open(picture).convert("RGBA"))[:, :, 3] > 100
    ys, xs = np.where(a)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    best = None
    for deg, across in ((0, (0, 1)), (90, (2, -1)), (180, (0, -1)), (270, (2, 1))):
        o = outline(P, across, 1)
        want = np.asarray(Image.fromarray(a).resize((o.shape[1], max(1, int(o.shape[1] * a.shape[0] / a.shape[1])))))
        h = max(o.shape[0], want.shape[0])
        o, want = (np.pad(q, ((0, h - q.shape[0]), (0, 0))) for q in (o, want))
        fit = float((o & want).sum()) / float((o | want).sum())
        if best is None or fit > best[1]:
            best = (deg, fit)
    c, s = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[best[0]]
    R = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]], float)
    return P @ R.T, best[0], best[1]


WALLED = 22                             # of the 26 looks from a spot this many must hit the gun for it to count as inside


def walled_in(surf):
    """For every grid cell: in how many of the 26 directions the gun is in the way. A cavity stays walled in when there is a
    hole in it somewhere; a trigger guard, a window or the gap under a barrel is open on whole sides."""
    count = np.zeros(surf.shape, np.uint8)
    for d in np.ndindex(3, 3, 3):
        d = np.array(d) - 1
        if not d.any():
            continue
        axes = [i for i in range(3) if d[i]]
        ax = min(axes, key=lambda i: surf.shape[i])          # sweep along the shortest side this look moves on
        o = [i for i in range(3) if i != ax]
        s, c = np.moveaxis(surf, ax, 0), np.moveaxis(count, ax, 0)
        order = range(len(s)) if d[ax] > 0 else range(len(s) - 1, -1, -1)
        hit = np.zeros(s.shape[1:], bool)
        for i in order:
            c[i] += hit
            now = hit | s[i]
            hit = np.zeros_like(now)
            src, dst = [], []
            for k in o:
                src.append(slice(None) if d[k] == 0 else (slice(None, -1) if d[k] > 0 else slice(1, None)))
                dst.append(slice(None) if d[k] == 0 else (slice(1, None) if d[k] > 0 else slice(None, -1)))
            hit[tuple(dst)] = now[tuple(src)]
    return count


def outside_of(pts, lo, dim, cell):
    """(what can be reached from outside, the skin's cells). The makers leave holes that open a whole cavity; walled-in
    spots stop the flood, so a hole lets it in only as far as it can be seen into."""
    surf = np.zeros(dim, bool)
    surf[tuple(((pts - lo) / cell).astype(int).T)] = True
    inside = walled_in(surf) >= WALLED
    n = []
    for free in (~surf, ~surf & ~inside):
        lab, _ = ndimage.label(free)
        out = lab == lab[0, 0, 0]
        n.append((~out).sum() / 1e6)
    out = ndimage.binary_dilation(out, iterations=2, mask=~surf)     # the plugs step back from the skin's own recesses
    print("SOLID %.1f M cells if only closed cavities count, %.1f M with the walled-in ones" % tuple(n), flush=True)
    return out, surf


def main():
    a, t0 = sys.argv[1:], time.time()
    loose, picture = 0.004, os.path.join(os.path.dirname(a[0]), "cut_out.png")
    if "--picture" in a:
        i = a.index("--picture")
        picture = a[i + 1]
        del a[i:i + 2]
    if "--loose" in a:
        i = a.index("--loose")
        loose = float(a[i + 1])
        del a[i:i + 2]
    m = trimesh.load(a[0], force="scene").to_geometry()
    P, F = np.asarray(m.vertices, float), np.asarray(m.faces)
    P, deg, fit = turn_like(P, picture)
    print("TURNED %d degrees, outline agrees %.0f %% with the picture" % (deg, 100 * fit), flush=True)
    if fit < 0.6:
        raise SystemExit("STOPPED: no quarter turn looks like the picture")
    m.vertices = P
    cell = np.ptp(P[:, 0]) * CELL_SHARE
    t = P[F]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = np.linalg.norm(n, axis=1)
    n = n / np.maximum(area, 1e-15)[:, None]
    pts = np.vstack([P, t.mean(1), trimesh.sample.sample_surface(trimesh.Trimesh(P, F, process=False), 6000000, seed=1)[0]])
    lo = P.min(0) - 8 * cell
    dim = np.ceil((P.max(0) + 8 * cell - lo) / cell).astype(int)
    if np.prod(dim.astype(float)) > MOST_CELLS:
        raise SystemExit("STOPPED: the grid would be %s cells, too much memory" % (dim,))
    out1, surf = outside_of(pts, lo, dim, cell)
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
    print("SKIN %d of %d faces kept, %d in loose bits dropped, %d pieces left; %.0f s" % (
        len(ids), len(F), int((~ok).sum()), int((size >= loose * len(G)).sum()), time.time() - t0))


if __name__ == "__main__":
    main()
