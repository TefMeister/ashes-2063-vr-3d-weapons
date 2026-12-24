"""HANDHOLD.json and its pack, the file the engine's hand_holds.h reads (2026-12-24, ASH-069, ASH-073):

    python build_holds.py <out.pk3> [gun ...]

Takes the fitted holds (data/<gun>.hold.json, data/<gun>.extra.json) and lets them go along with what the gun does in every
picture of the weapon: the recoil for both hands, the pump for the left one, and through a reload the part each hand is on
(ep1forge/e1_reloads.py, the same table the gun was packed from). How the parts move is MEASURED on the packed gun (parts.py), so
a hand cannot drift from the part it is on; a pack that does not follow the table stops the build."""
import json
import os
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "ep1forge"))
import e1_reloads  # noqa: E402
import specs  # noqa: E402
from hand_model import euler, to_euler  # noqa: E402
from parts import Moves, angle  # noqa: E402

FREE = {"pos": [0.030, -0.075, 0.030], "rot": [-14, -14, 3],        # an empty right hand: where the pistols' holds are, so letting go does not jump
        "open": [[4, 0, 0], [8, 0, 0], [8, 0, 0]] + [[12, 0, 0], [16, 0, 0], [10, 0, 0]] * 4,
        "shut": [[26, 0, 0], [30, 0, 0], [34, 0, 0]] + [[52, 0, 0], [68, 0, 0], [42, 0, 0]] + [[72, 0, 0], [82, 0, 0], [58, 0, 0]] * 3}
STILL = (0.15, 4e-4)            # a turn and a shift too small to bother with (degrees, metres)


def flat(bends):
    return [round(float(v), 1) for b in bends for v in b]


def six(pos, R):
    return [round(float(v), 4) for v in pos] + [round(float(v), 2) for v in to_euler(R)]


def goes(m):
    return m is not None and (angle(m[0]) > STILL[0] or np.linalg.norm(m[1]) > STILL[1])


def after(m, pos, R):
    return (pos, R) if m is None else (m[0] @ pos + m[1], m[0] @ R)


def back(m, pos, R):
    return (pos, R) if m is None else (m[0].T @ (pos - m[1]), m[0].T @ R)


class Way:
    """Where a hand of this gun is in each picture."""

    def __init__(self, name):
        self.name, self.m = name, Moves(name)
        self.H = json.load(open(os.path.join(HERE, "data", name + ".hold.json")))
        p = os.path.join(HERE, "data", name + ".extra.json")
        self.X = json.load(open(p)) if os.path.exists(p) else {}
        self.table = e1_reloads.GUNS.get(name, {})
        self.steps = self.table.get("steps", {})
        for part, box in specs.EXTRA.get(name, {}).get("parts", {}).items():
            at = next((x["pic"] for x in specs.EXTRA[name].values() if isinstance(x, dict) and x.get("part") == part and x.get("pic")), None)
            n = self.m.box(part, *box, at=at)
            assert n > 20, (name, part, "nothing in its box", n)
            setattr(self, "n_" + part, n)
        self.rides = self.table.get("rides")

    def part(self, part, pic):
        r = self.m.of(part, (pic[:4], pic[4]))
        if r is not None and r[2] > 1.6:
            sys.exit("%s %s: %s does not move as one piece (%.1f mm)" % (self.name, pic, part, r[2]))
        return r

    def at(self, side, pic):
        """(place, turn, fingers' name or None, jumps)"""
        st = self.steps.get(pic, {})
        tag = st.get(side)
        body = self.m.of("body", (pic[:4], pic[4]))
        if tag is None:
            h = self.H[side]
            m = self.part(self.rides, pic) if self.rides and side == "l" else body
            pos, R = after(m if goes(m) else None, np.asarray(h["pos"], float), euler(h["rot"]))
            return pos, R, None, goes(m)
        if tag == "hip":
            pos, rot = e1_reloads.HIPS[side]
            return np.asarray(pos, float) / 1000, euler(rot), "open", False
        shift, glide = (0, 0, 0), True
        if isinstance(tag, tuple):
            tag, shift = tag
            # what it brings shows in this very picture: a hand still on its way would leave a round hanging in the air
            glide = not any((v[1] if isinstance(v, tuple) else (0, 0, 0)) == tuple(shift)
                            for p, v in st["parts"].items() if v is not None and p in LOOSE)
        key, _, part = tag.partition("@")
        if part:
            glide = part.endswith("~")
            part = part.rstrip("~")
        x = self.X[key]
        assert x["side"] == side, (self.name, pic, key, "is a hold for the other hand")
        pos, R = np.asarray(x["pos"], float), euler(x["rot"])
        if part:
            now, then = self.part(part, pic), self.part(part, x["pic"])
            assert now is not None, (self.name, pic, "the hand is on a part that is not there:", part)
            pos, R = after(now, *back(then, pos, R))
        return pos + np.asarray(shift, float) / 1000, R, key, not glide

    def check(self):
        """The pack against the table: how far each magazine, shell and round is from where the table has it (mm)."""
        worst, carried = 0.0, self.table.get("carried", {})
        for pic, st in self.steps.items():
            for part, v in st["parts"].items():
                if part not in self.m.part or part in ("body", "mech", "flash") or not self.m.gun.index.get((pic[:4], pic[4], self.m.part[part])):
                    continue
                r = self.part(part, pic)
                if (r is None) != (v is None):
                    sys.exit("%s %s: %s is %s in the pack, the table says otherwise: pack the gun again" % (self.name, pic, part, "away" if r is None else "there"))
                if part in carried and v is not None:              # it lies in another part: that one's own way first
                    c, h = self.part(carried[part], pic), self.home(part)
                    (Rh, th, _), (Ch, uh, _) = self.part(part, h), self.part(carried[part], h)
                    mid = self.m.built(part).mean(0)
                    in_carrier = Ch.T @ (Rh @ mid + th - uh)
                    want = c[0] @ in_carrier + c[1] + np.asarray(e1_reloads.shift_of(self.name, part, v), float) / 1000
                    worst = max(worst, float(np.linalg.norm(r[0] @ mid + r[1] - want)) * 1000)
                elif part in ("mag", "shell", "slug") and v is not None:
                    home = self.part(part, self.home(part))
                    d = np.linalg.norm((r[1] - home[1]) * 1000 - np.asarray(e1_reloads.shift_of(self.name, part, v), float))
                    worst = max(worst, d)
        if worst > 2:
            sys.exit("%s: a part is %.1f mm from where the table has it: pack the gun again" % (self.name, worst))
        return worst

    def home(self, part):
        return next(p for p, st in self.steps.items() if st["parts"].get(part, 0 if part in self.table.get("carried", {}) else 1) in (0, (0, (0, 0, 0))) and self.m.gun.index.get((p[:4], p[4], self.m.part[part])))


LOOSE = ("rounds", "leftshell", "rightshell", "slug", "shell")


def gun(name):
    w = Way(name)
    off = w.check()
    out = {s: {"pos": w.H[s]["pos"], "rot": w.H[s]["rot"], "bends": flat(w.H[s]["bends"])} for s in "rl"}
    if specs.GUNS[name].get("keep"):
        out["keep"] = 1
    frames, used = {}, set()
    for s_, l_ in w.m.gun.frames():
        pic, e, snap = s_ + l_, {}, ""
        for side in "rl":
            pos, R, fingers, jump = w.at(side, pic)
            base = w.H[side]
            if fingers or np.linalg.norm(pos - base["pos"]) > STILL[1] or angle(R @ euler(base["rot"]).T) > STILL[0]:
                e[side] = six(pos, R)
                if fingers:
                    e[side + "b"] = fingers
                    used.add(fingers)
                if jump:
                    snap += side
        if e:
            if snap:
                e["snap"] = 1 if len(snap) == 2 else snap
            frames[pic] = e
    out["frames"] = frames
    if name in e1_reloads.ORDER:
        there = {s_ + l_ for s_, l_ in w.m.gun.frames()}
        out["reload"] = e1_reloads.order(name, lambda p: p in there)
    out["bends"] = {k: flat(w.X[k]["bends"]) if k != "open" else flat(FREE["open"]) for k in sorted(used)}
    return out, w.m.gun.classes, len(w.m.gun.frames()), off


def build(path, names=None):
    guns, classes = {}, {}
    names = list(names or specs.GUNS)
    with ProcessPoolExecutor(min(7, len(names))) as ex:
        built = list(ex.map(gun, names))
    for name, (g, cl, n, off) in zip(names, built):
        guns[name] = g
        for c in cl:
            classes[c] = name
        print("%-20s %-14s %3d pictures, %3d move a hand, fingers %s; parts within %.1f mm of the table" % (
            name, "/".join(cl), n, len(g["frames"]), "/".join(g["bends"]) or "-", off), flush=True)
    data = {"free": {"pos": FREE["pos"], "rot": FREE["rot"], "open": flat(FREE["open"]), "shut": flat(FREE["shut"])}, "classes": classes, "guns": guns}
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("HANDHOLD.json", json.dumps(data, separators=(",", ":")))
    json.dump(data, open(path[:-4] + ".json", "w"))
    print("wrote", os.path.basename(path), os.path.getsize(path), "bytes")
    return data


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2:])
