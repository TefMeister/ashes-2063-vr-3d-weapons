"""One gun of the blockier set (ASH-071): its own design's model, filled again by ck_blocky.py. Runs in Blender (ck_make.py).

The fine model takes a minute or two to build, so it is kept (<set>/fine/<gun>.pickle) and used again as long as neither the
design nor its master has changed: trying another cube size then takes seconds."""
import importlib
import json
import os
import pickle

import forge
import m2_kit
from ck_blocky import reblock, rebore

HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "ep1 cubekit 2026-12-24")
FLASHES = ("flash", "flash_a", "flash_b", "flash_c", "flash_d")

# Long guns are packed smaller than handguns, so their cubes may be bigger: more of a curve goes into big cubes, and colours may
# lie further apart in one (tried on the pump shotgun; 27 mm cubes were tried too and wreck the shape).
LONG = dict(keep={4.0: .62, 2.0: .50}, spread={4.0: 38.0, 2.0: 50.0})
HANDGUNS = ("revolver", "handgun", "machine_pistol", "silenced_mp", "pipe_bomb", "crowbar")
TUNE = {}                               # a gun's own settings for reblock(), by name; else HANDGUNS none, the others LONG


def fine(gun):
    """(the design's finished model without its scratches, the scratches it asked for, the barrels it hollowed), from the kept copy when that is newer
    than all it was made from."""
    keep = os.path.join(SET, "fine", gun + ".pickle")
    made_from = [os.path.join(HERE, "e1_%s.py" % gun)] + [os.path.join(HERE, f) for f in ("e1_kit.py", "f2_kit.py")]
    folder = os.path.join(os.path.dirname(SET), "ep1 forge 2026-12-23", "masters", gun if gun != "jackhammer" else "f2_jackhammer")
    made_from += [os.path.join(folder, f) for f in (os.listdir(folder) if os.path.isdir(folder) else []) if f.endswith("_master.glb")]
    if os.path.exists(keep) and all(os.path.getmtime(p) < os.path.getmtime(keep) for p in made_from):
        m = forge.Model("e1_" + gun)
        m.full, m.fine, m.next_id, m.pivot, scratches, bores = pickle.load(open(keep, "rb"))
        return m, scratches, bores
    d, scratches, bores = importlib.import_module("e1_" + gun), [], []
    d.cut_scratches = lambda m, *a, **k: scratches.append((a, k))
    if hasattr(d, "bore"):
        cut = d.bore
        d.bore = lambda m, *a, **k: (bores.append((a, k)), cut(m, *a, **k))[1]
    m = d.build()
    os.makedirs(os.path.dirname(keep), exist_ok=True)
    pickle.dump((m.full, m.fine, m.next_id, m.pivot, scratches, bores), open(keep, "wb"), protocol=4)
    return m, scratches, bores


def build(gun, **over):
    m, scratches, bores = fine(gun)
    parts = {v[2] for v in m.full.values()} | {v[2] for s in m.fine.values() for v in s.values()}
    out = reblock(m, "ck_" + gun, skip=tuple(p for p in parts if p.startswith("flash")), **{**TUNE.get(gun, {} if gun in HANDGUNS else LONG), **over})
    for a, k in bores:
        rebore(out, m, *a, **k)
    for a, k in scratches:                                      # cut fine into the big cubes, as Tefa wants them
        m2_kit.cut_scratches(out, *a, **k)
    os.makedirs(os.path.join(SET, "blend"), exist_ok=True)
    have = sorted({v[2] for v in out.full.values()} | {v[2] for s in out.fine.values() for v in s.values()})
    json.dump(have, open(os.path.join(SET, "blend", out.name + ".parts.json"), "w"))
    if set(have) != parts:
        raise SystemExit("REFUSED %s: lost the parts %s" % (gun, sorted(parts - set(have))))
    return out
