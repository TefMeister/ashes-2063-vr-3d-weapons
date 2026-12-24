"""A whole reload as the engine will show it, both hands on the gun, without the game:

    python reload_look.py <HANDHOLD.json> <gun> <PICTURELETTERS,...> <out.png> [from [x,y,z,size]]

from: left (default), wearer, right, below. x,y,z,size: the middle of the picture on the gun and how much of it is seen, metres.

Reads the very file the engine reads, so a wrong place in the data shows here."""
import json
import os
import sys

import numpy as np

import specs
from gun_frame import Gun
from hand_model import Body, Hand
from look import shot, sheet

FROM = {"left": ((-1, 0.25, -0.35), (0, 1, 0)), "wearer": ((-0.35, 0.55, 1), (0, 1, 0)), "right": ((1, 0.25, -0.35), (0, 1, 0)), "below": ((-0.5, -1, 0.3), (0, 0, -1))}


def pose(hand, six, bends):
    from fit_holds import pose as put
    return put(hand, {"pos": six[:3], "rot": six[3:], "bends": np.reshape(bends, (15, 3)).tolist()})


if __name__ == "__main__":
    path, name, seq, out = sys.argv[1:5]
    to, up = FROM[sys.argv[5] if len(sys.argv) > 5 else "left"]
    g = json.load(open(path))["guns"][name]
    gun, body = Gun(os.path.join(specs.PACKS, name + ".pk3")), Body()
    hands = {"r": Hand(body, "R"), "l": Hand(body, "L")}
    look = [float(v) for v in sys.argv[6].split(",")] if len(sys.argv) > 6 else [-0.04, -0.13, -0.09, 0.56]
    tiles, mid = [], np.array(look[:3])
    for w in seq.split(","):
        for pic in [w[:4] + c for c in w[4:]]:
            T, C, M = gun.tris(pic[:4], pic[4])
            keep = np.array([gun.names[i] != "flash" for i in M])
            things, e = [(T[keep], C[keep])], g["frames"].get(pic, {})
            for s in "rl":
                h = g[s]
                things.append(pose(hands[s], e.get(s, h["pos"] + h["rot"]), g["bends"][e[s + "b"]] if s + "b" in e else h["bends"]))
            tiles.append(shot(things, to, up, mid, look[3], (330, 300), "%s %s %s" % (pic, e.get("lb", ""), e.get("rb", "")), n=120000))
    sheet([tiles[i:i + 6] for i in range(0, len(tiles), 6)], out)
