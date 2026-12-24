"""HANDHOLD.json and its pack, the file the engine's hand_holds.h reads (2026-12-24, ASH-069):

    python build_holds.py <out.pk3>

Takes the fitted holds (data/<gun>.hold.json) and lets them go along with what the gun does in every picture of the weapon: the
recoil for both hands, and for the left one the part it holds (specs.py "rides": the pump). The guns' own packs say how the parts
move (parts.py), so a hand cannot drift from the part it is on."""
import json
import os
import sys
import zipfile

import numpy as np

import specs
from hand_model import euler, to_euler
from parts import Moves, angle

HERE = os.path.dirname(os.path.abspath(__file__))
FREE = {"pos": [0.030, -0.075, 0.030], "rot": [-14, -14, 3],        # an empty right hand: where the pistols' holds are, so letting go does not jump
        "open": [[4, 0, 0], [8, 0, 0], [8, 0, 0]] + [[12, 0, 0], [16, 0, 0], [10, 0, 0]] * 4,
        "shut": [[26, 0, 0], [30, 0, 0], [34, 0, 0]] + [[52, 0, 0], [68, 0, 0], [42, 0, 0]] + [[72, 0, 0], [82, 0, 0], [58, 0, 0]] * 3}


def flat(bends):
    return [round(float(v), 1) for b in bends for v in b]


def six(pos, R):
    return [round(float(v), 4) for v in pos] + [round(float(v), 2) for v in to_euler(R)]


def moved(hold, m):
    """The hold carried along by a rigid move."""
    R, t = m[0], m[1]
    return R @ np.asarray(hold["pos"], float) + t, R @ euler(hold["rot"])


def gun(name):
    sp = specs.GUNS[name]
    H = json.load(open(os.path.join(HERE, "data", name + ".hold.json")))
    m = Moves(name)
    out = {"r": {"pos": H["r"]["pos"], "rot": H["r"]["rot"], "bends": flat(H["r"]["bends"])},
           "l": {"pos": H["l"]["pos"], "rot": H["l"]["rot"], "bends": flat(H["l"]["bends"])}}
    if sp.get("keep"):
        out["keep"] = 1
    rides = None
    if "rides" in sp:
        rides = "rides"
        n = m.box(rides, *sp["rides"])
        assert n > 20, (name, "nothing in the box of the part the left hand rides", n)
    frames = {}
    for fr in m.gun.frames():
        e = {}
        b = m.of("body", fr)
        part = m.of(rides, fr) if rides else None
        if part is not None and part[2] > 1.0:
            sys.exit("%s %s%s: the ridden part does not move as one piece (%.1f mm)" % (name, *fr, part[2]))
        for side, move in (("r", b), ("l", part or b)):
            if move is not None and (angle(move[0]) > 0.15 or np.linalg.norm(move[1]) > 4e-4):
                e[side] = six(*moved(H[side], move))
        if e:
            e["snap"] = 1                                       # the gun's own pictures jump: the hand on it jumps along
            frames["".join(fr)] = e
    out["frames"] = frames
    return out, m.gun.classes, len(m.gun.frames())


def build(path):
    guns, classes = {}, {}
    for name in specs.GUNS:
        g, cl, n = gun(name)
        guns[name] = g
        for c in cl:
            classes[c] = name
        print("%-20s %-14s %3d pictures, %3d of them move a hand" % (name, "/".join(cl), n, len(g["frames"])), flush=True)
    data = {"free": {"pos": FREE["pos"], "rot": FREE["rot"], "open": flat(FREE["open"]), "shut": flat(FREE["shut"])}, "classes": classes, "guns": guns}
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("HANDHOLD.json", json.dumps(data, separators=(",", ":")))
    print("wrote", os.path.basename(path), os.path.getsize(path), "bytes")
    return data


if __name__ == "__main__":
    d = build(sys.argv[1])
    json.dump(d, open(sys.argv[1][:-4] + ".json", "w"))
