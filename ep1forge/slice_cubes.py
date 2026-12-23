"""One slice of a finished cube design, quarter cube by quarter cube (2026-12-23), to see a hole or a dark lining:
    blender -b --factory-startup --python slice_cubes.py -- <gun> <x> <y0:y1> <z0:z1>
Letters: the part's first letter, a dot for empty; then the same slice as brightness 0-9."""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "sprite3d"), os.path.join(HERE, "..", "..", "blender-cubekit")]
a = sys.argv[sys.argv.index("--") + 1:]
m = importlib.import_module("e1_" + a[0]).build()
(y0, y1), (z0, z1) = ([int(float(v) * 4) for v in s.split(":")] for s in a[2:4])
x = int(float(a[1]) * 4)
for lum in (False, True):
    for z in range(z1, z0, -1):
        row = ""
        for y in range(y0, y1):
            v = m.get_q(x, y, z)
            row += "." if v is None else str(min(9, int(sum(v[0]) / 3 / 12))) if lum else v[2][0]
        print("SLICE %7.2f %s" % (z / 4, row))
    print("SLICE")
