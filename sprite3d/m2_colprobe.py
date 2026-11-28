"""The colours a Meshy gun gives its cubes inside a box (2026-11-28, setting the dark-silver recolour from numbers):
    blender -b --factory-startup --python m2_colprobe.py -- <glb file name> <length m> <x0:x1> <y0:y1> <z0:z1>
Prints the mean colour and the 10 / 50 / 90 % brightness of the surface cells in the box (sRGB bytes, as the cubes
get them), split into orange (wood or rust) and the rest."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "blender-cubekit")]
import meshy_kit  # noqa: E402
from m2_kit import glb  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
g = meshy_kit.Meshy(glb(a[0]), float(a[1]))
(x0, x1), (y0, y1), (z0, z1) = ((float(v) for v in s.split(":")) for s in a[2:5])


def surface(x, y, z):
    return g.inside(x, y, z) and not all(g.inside(x + dx, y + dy, z + dz) for dx, dy, dz in
                                         ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))


groups = {"orange": [], "rest": []}
x = x0
while x < x1:
    y = y0
    while y < y1:
        z = z0
        while z < z1:
            if surface(x + .5, y + .5, z + .5):
                c = g.col(x + .5, y + .5, z + .5)
                groups["orange" if meshy_kit.orangeness(c) > 0.3 else "rest"].append(c)
            z += 1
        y += 1
    x += 1
for k, cs in groups.items():
    if not cs:
        print("COLPROBE", k, "none")
        continue
    n = len(cs)
    mean = [round(sum(c[i] for c in cs) / n) for i in range(3)]
    lum = sorted(0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] for c in cs)
    print("COLPROBE", k, n, "cells, mean", mean, "lum 10/50/90", round(lum[n // 10]), round(lum[n // 2]),
          round(lum[9 * n // 10]))
