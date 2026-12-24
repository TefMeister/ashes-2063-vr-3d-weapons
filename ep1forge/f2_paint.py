"""What a Forge2 gun has been through, painted on it (ASH-070): chipped paint, scratches, knocks, rust under its bolts.

    python f2_paint.py <folder> jackhammer [size]        (any Python with numpy, scipy and Pillow; about a minute at 4096)

Reads what f2_<gun>.py measured (<gun>_raw.npz, <gun>.json), writes <gun>.png (colour), _fx.png (shine) and _n.png (relief).
The painter is Forge2's (forge2/patina.py, presidentkoopa's, on this PC only); the life below is ours, in main cubes."""
import json
import os
import sys

sys.path.insert(0, os.environ.get("FORGE2", "D:/Forge2"))
import numpy as np                                      # noqa: E402
from forge2 import patina, smooth                       # noqa: E402

COATS = {                                               # painted steel: linear colour, shine, sharpness, worn, ease, mottle
    "ram_red": ((.255, .0150, .0080), .30, .44, (.235, .225, .215), .52, .16),
    "ram_black": ((.0150, .0152, .0160), .34, .40, (.125, .095, .070), .62, .24),
    "tube_black": ((.0125, .0122, .0122), .40, .44, (.150, .098, .062), .80, .40),
    "ram_yellow": ((.50, .28, .014), .20, .40, (.05, .045, .04), .60, .30),
}
UNDER = .40                                             # what shows under chips and scratches, as a share of clean steel (Tefa:
#                                                         "only slightly lighter" than what is round it, never bright lines)
LIVES = {"jackhammer": dict(
    touch=[((30, -21, -63), (26, 8, 8), .9), ((107, -4, -21), (10, 28, 6), 1.0), ((25, -21, -78), (6, 4, 5), .9)],
    oil=[((162, -8.5, -79), (9, 9, 9), .55), ((148, -8.5, -79), (6, 10, 10), .5)],
    soot=[((104, -34, -80), (10, 4, 14), .35), ((250, -8.5, -79), (6, 18, 18), .35)],
    rust=[((190, -8, -93), (34, 14, 5), .8), ((236, -8, -79), (7, 19, 19), .55), ((180, -8, -79), (9, 15, 15), .5), ((155, -13, -94), (18, 9, 4), .7),
          ((76, 8, -92), (12, 30, 6), .6), ((104, -8, -100), (8, 24, 3), .6), ((30, -21, -98), (28, 7, 3), .5), ((122, -47, 0), (12, 18, 12), .2)],
    worst=((225, -8, -79), (45, 20, 20)), chips=.07, dents=70, fine=420, cuts=60, gouges=16, rusty=-.05, wear=1.0, bright=2.3, relief=1.6)}


def main():
    folder, gun = sys.argv[1:3]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else None          # a smaller picture for a quick look
    info = json.load(open(os.path.join(folder, gun + ".json")))
    k = info["cube_cm"]
    smooth.MATS.update(COATS)
    patina.PAINTED = patina.PAINTED + tuple(COATS)
    plain = patina.metal

    def metal(L, touch, wear=1.0):                      # clean steel where it is steel; a duller one under the paint
        steel, *rest = plain(L, touch, wear)
        return (steel * UNDER, *rest)
    patina.metal = metal
    life = dict(heat=[], blood=[], **LIVES[gun])
    for name in ("touch", "oil", "soot", "rust"):
        life[name] = [(tuple(v * k for v in at), tuple(v * k for v in size), much) for at, size, much in life[name]]
    life["worst"] = tuple(tuple(v * k for v in p) for p in life["worst"])
    flank = [q for _, q, n in info["screws"] if abs(n[1]) > .5]
    life["seeds"] = [tuple(q) for i, q in enumerate(flank) if (i * 7) % 10 < 6][:18]
    raw = dict(np.load(os.path.join(folder, gun + "_raw.npz")))
    patina.paint(raw, life, os.path.join(folder, gun + ".png"), size=size, say=print)


if __name__ == "__main__":
    main()
