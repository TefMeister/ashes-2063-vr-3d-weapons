"""One gun's hold from many sides without the sleeves:  python closeup.py <holds folder> <gun> <out.png> [r|l]"""
import json, os, sys
import numpy as np
import specs
from fit_holds import pose
from gun_frame import Gun
from hand_model import Body, Hand
from look import shot, sheet

SIDES = (("right", (1, 0, 0), (0, 1, 0)), ("left", (-1, 0, 0), (0, 1, 0)), ("above", (0, 1, 0), (0, 0, -1)),
         ("below", (0, -1, 0), (0, 0, -1)), ("front", (0, 0.1, -1), (0, 1, 0)), ("behind", (0, 0.35, 1), (0, 1, 0)))


def closeup(folder, name, out, only="rl", metres=0.24, body=None):
    sp = specs.GUNS[name]
    gun = Gun(os.path.join(specs.PACKS, name + ".pk3"))
    T, C, M = gun.tris(*sp["frame"])
    k = np.array([gun.names[i] != "flash" for i in M])
    holds = json.load(open(os.path.join(folder, name + ".hold.json")))
    body = body or Body()
    hands = []
    for s in only:
        if s in holds:
            h = Hand(body, s.upper(), sleeve=-9)
            hands.append(pose(h, holds[s]))
    mid = np.concatenate([h[0].reshape(-1, 3) for h in hands]).mean(0)
    pics = [shot([(T[k], C[k])] + hands, to, up, mid, metres, (560, 480), "%s %s, %s" % (name, only, nm)) for nm, to, up in SIDES]
    sheet([pics[:3], pics[3:]], out)


if __name__ == "__main__":
    closeup(sys.argv[1], sys.argv[2], sys.argv[3], *(sys.argv[4:5] or ["rl"]))
