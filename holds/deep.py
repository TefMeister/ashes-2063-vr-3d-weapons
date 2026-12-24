"""Which bones are inside what:  python deep.py <holds folder> [gun ...]   (mm inside the gun, per finger joint)"""
import json, os, sys
import numpy as np
import specs
from fit_holds import Solid, euler
from gun_frame import Gun
from hand_model import FINGERS, Body, Hand
b = Body()
for n in sys.argv[2:] or specs.GUNS:
    sp = specs.GUNS[n]; gun = Gun(os.path.join(specs.PACKS, n + ".pk3")); T, C, M = gun.tris(*sp["frame"])
    T = T[np.array([gun.names[i] != "flash" for i in M])]
    H = json.load(open(os.path.join(sys.argv[1], n + ".hold.json")))
    for s in H:
        h = Hand(b, s.upper()); at = np.array(sp[s]["at"], float)
        S = Solid([T], at - 0.13, at + 0.13, sp.get("bores", True))
        P = h.posed(H[s]["bends"]) @ euler(H[s]["rot"]).T + np.array(H[s]["pos"])
        own = np.array([h.b.names[i] for i in h.own])
        out = []
        for f in range(5):
            for j in range(3):
                i = np.flatnonzero(own == "%s_%s%d" % (h.side, "Thumb" if f == 0 else FINGERS[f] + "F", j + 1))
                d = -S(P[i]); k = d.argmax()
                if d[k] > 0.003:
                    out.append("%s%d %.0f at %s" % ("Thumb" if f == 0 else FINGERS[f], j + 1, d[k] * 1000, np.round(P[i][k], 3)))
        print(n, s, "; ".join(out) or "clean", flush=True)
