"""One picture of many guns' holds:  python overview.py <holds folder> <out.png> [gun ...]   each from the right, the left, below, in front"""
import json, os, sys
import numpy as np
import specs
from fit_holds import pose
from gun_frame import Gun
from hand_model import Body, Hand
from look import shot, sheet

SIDES = (("right", (1, 0.1, 0), (0, 1, 0)), ("left", (-1, 0.1, 0), (0, 1, 0)), ("left, below", (-0.7, -0.6, -0.4), (0, 1, 0)), ("above, behind", (0.1, 0.9, 0.6), (0, 1, -1)))
if __name__ == "__main__":
    folder, out, names = sys.argv[1], sys.argv[2], sys.argv[3:] or list(specs.GUNS)
    b = Body()
    H = {s: Hand(b, s, sleeve=-9) for s in "RL"}
    rows = []
    for n in names:
        sp = specs.GUNS[n]
        gun = Gun(os.path.join(specs.PACKS, n + ".pk3"))
        T, C, M = gun.tris(*sp["frame"])
        k = np.array([gun.names[i] != "flash" for i in M])
        holds = json.load(open(os.path.join(folder, n + ".hold.json")))
        hands = [pose(H[s.upper()], holds[s]) for s in holds]
        P = np.concatenate([h[0].reshape(-1, 3) for h in hands])
        lo, hi = P.min(0), P.max(0)
        m = max((hi[2] - lo[2] + 0.04) * 0.75, 0.24)
        rows.append([shot([(T[k], C[k])] + hands, to, up, (lo + hi) / 2, m, (480, 360), "%s, %s" % (n, nm)) for nm, to, up in SIDES])
    sheet(rows, out)
