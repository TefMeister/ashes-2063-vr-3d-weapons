"""Where a Meshy gun is wood and where it is metal, seen from one side (2026-11-28, setting the pump's wood edges):
    blender -b --factory-startup --python m2_sidemap.py -- <glb file name> <length m> <x0:x1> <z0:z1> [right|left] [lum]
Prints one line per cube row, top down, x left to right: O for orange (wood or rust) on the first cube seen from that
side, # for metal, . for nothing. Row labels are z; a ruler every 10 x. With "lum", each cube is instead a digit for
its brightness (0 darkest .. 9 brightest, sRGB 0-255 in tenths): dark painted ports and strips show up as low digits."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "blender-cubekit")]
import meshy_kit  # noqa: E402
from m2_kit import glb  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
g = meshy_kit.Meshy(glb(a[0]), float(a[1]))
(x0, x1), (z0, z1) = ((int(float(v)) for v in s.split(":")) for s in a[2:4])
side = a[4] if len(a) > 4 else "right"
LUM = "lum" in a[5:]
Y_REACH = 30                                  # cubes searched in from the side
ys = range(-Y_REACH, Y_REACH) if side == "right" else range(Y_REACH, -Y_REACH, -1)

print("SIDEMAP x", x0, "to", x1, "side", side)
print("      " + "".join(str((x // 10) % 10) if x % 10 == 0 else " " for x in range(x0, x1)))
for z in range(z1 - 1, z0 - 1, -1):
    row = []
    for x in range(x0, x1):
        ch = "."
        for y in ys:
            if g.inside(x + .5, y + .5, z + .5):
                c = g.col(x + .5, y + .5, z + .5)
                if LUM:
                    ch = str(min(9, int((0.30 * c[0] + 0.59 * c[1] + 0.11 * c[2]) / 25.6)))
                else:
                    ch = "O" if meshy_kit.orangeness(c) > 0.3 else "#"
                break
        row.append(ch)
    print("%5d " % z + "".join(row))
