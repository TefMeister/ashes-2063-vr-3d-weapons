"""A gun built of closed solids (f2_<gun>.py) into the kit's mixed cubes (ASH-070). Runs in Blender inside a forge design.

The other masters are one skin, and meshy_kit.Solid votes with rays through it. A Forge2 gun is hundreds of closed pieces that
stand in each other, so here a point is inside when it is inside ANY piece, and a cube takes its colour only from skin that can
be seen: a face buried in another piece never lends its colour."""
import math
import os
import sys

from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "sprite3d")]
import meshy_kit                                                        # noqa: E402
from meshy_kit import TOP_M, Meshy                                      # noqa: E402
from m2_kit import _manifest_at_exit                                    # noqa: E402
from e1_kit import master                                               # noqa: E402

PICTURE_SIDE = 512                      # the kit reads pictures at 256; this gun's paint is cut into hundreds of small pieces
OFF_SKIN = 0.03                         # main cubes in front of a face where it is asked whether another piece covers it
TILT = Vector((1.0, 0.00137, 0.00219)).normalized()      # rays a hair off the axis, so none runs along a face or an edge


class Pieces:
    """Inside any of the closed pieces. A ray from the point crosses a piece's skin an odd number of times from inside it."""

    def __init__(self, tris):
        home, faces = {}, {}
        up = {}

        def root(a):
            while up[a] != a:
                up[a] = up[up[a]]
                a = up[a]
            return a
        corner = []
        for t, _ in tris:
            ids = []
            for v in t:
                key = (round(v.x * 200), round(v.y * 200), round(v.z * 200))
                i = home.setdefault(key, len(home))
                up.setdefault(i, i)
                ids.append(i)
            corner.append(ids)
            a = root(ids[0])
            for b in ids[1:]:
                up[root(b)] = a
        for k, ids in enumerate(corner):
            faces.setdefault(root(ids[0]), []).append(k)
        self.of = {}
        self.pieces = []
        for ks in faces.values():
            pts, polys = [], []
            for k in ks:
                self.of[k] = len(self.pieces)
                polys.append((len(pts), len(pts) + 1, len(pts) + 2))
                pts += list(tris[k][0])
            lo = tuple(min(p[i] for p in pts) for i in range(3))
            hi = tuple(max(p[i] for p in pts) for i in range(3))
            self.pieces.append((lo, hi, BVHTree.FromPolygons(pts, polys)))
        self.pieces_n = len(self.pieces)

    @staticmethod
    def _in(bvh, p, span):
        n, q = 0, p
        while n < 200:
            loc, _, _, d = bvh.ray_cast(q, TILT, span)
            if loc is None:
                break
            n += 1
            q = loc + TILT * 1e-4
        return n % 2 == 1

    def __call__(self, x, y, z, but=None):
        p = Vector((x, y, z))
        for i, (lo, hi, bvh) in enumerate(self.pieces):
            if i != but and lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and lo[2] <= z <= hi[2] and self._in(bvh, p, hi[0] - x + 2):
                return True
        return False


def load(name, gun, length_m, tint=None, top_m=TOP_M):
    """(meshy, model) as e1_kit.load gives them."""
    meshy_kit.TEX_SIDE = PICTURE_SIDE
    g = Meshy(master(gun), length_m, top_m=top_m, turn_deg=180.0)
    if tint:
        g.tint = tint
    solid = Pieces(g.tris)
    pts, polys, seen = [], [], []
    for k, (t, uv) in enumerate(g.tris):
        n = (t[1] - t[0]).cross(t[2] - t[0])
        if n.length < 1e-9:
            continue
        c = (t[0] + t[1] + t[2]) / 3 + n.normalized() * OFF_SKIN
        if solid(*c, but=solid.of[k]):
            continue
        polys.append((len(pts), len(pts) + 1, len(pts) + 2))
        pts += list(t)
        seen.append((t, uv))
    print("F2KIT", name, "pieces", solid.pieces_n, "faces", len(g.tris), "seen", len(seen))
    g.tris, g.bvh, g.inside = seen, BVHTree.FromPolygons(pts, polys), solid
    m = g.model(name)
    _manifest_at_exit(m)
    return g, m
