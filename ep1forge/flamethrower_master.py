"""The Master Blaster's master from its 3D try: mirrored (the game has the red wheel on the left, the picture had it on the
right), the body box slimmed (the maker made it 11 cm wide) and the wheel, which floated beside the gun, pulled in.

    PY flamethrower_master.py <skin.glb> <master.glb>        (PY = the 3D maker's Python; run after skin_master.py)

Numbers are the design's main cubes at 0.88 m, read off grid_views.py; the tank and the barrel keep their round shape."""
import sys

import numpy as np
import trimesh

LONG, TOP = 258.8, -17.0                      # the gun's length in main cubes, and where its top sits
KEEP_HALF, SQUEEZE = 7.0, 0.43                # everything wider than this to each side is pressed in by this much
BODY_X1, BODY_Z0 = 159.5, -71.5
BARREL = (150, -53.5, 9.3)                    # x from, middle z, radius
WHEEL = (100, 135, 25.0, -72)                 # x0, x1, farther out than y, above z
WHEEL_IN = 11.0


def main(src, dst):
    g = trimesh.load(src, force="scene").to_geometry()
    v = np.array(g.vertices)
    k = LONG / np.ptp(v[:, 0])
    x, y, z = (v[:, 0] - v[:, 0].min()) * k, v[:, 2] * k, (v[:, 1] - v[:, 1].max()) * k + TOP      # y already mirrored
    wheel = (x > WHEEL[0]) & (x < WHEEL[1]) & (y > WHEEL[2]) & (z > WHEEL[3])
    barrel = (x > BARREL[0]) & (np.hypot(y, z - BARREL[1]) < BARREL[2])
    body = (x < BODY_X1) & (z > BODY_Z0) & ~wheel & ~barrel & (np.abs(y) > KEEP_HALF)
    y[body] = np.sign(y[body]) * (KEEP_HALF + (np.abs(y[body]) - KEEP_HALF) * SQUEEZE)
    y[wheel] -= WHEEL_IN
    v[:, 2] = -y / k
    g.vertices = v
    g.faces = np.asarray(g.faces)[:, ::-1]
    g.export(dst)
    print("MASTER", dst, "wheel points", int(wheel.sum()), "body points", int(body.sum()))


main(*sys.argv[1:3])
