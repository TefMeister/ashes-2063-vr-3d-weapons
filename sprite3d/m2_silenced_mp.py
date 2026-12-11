"""The Silenced Machine Pistol (Episode 1; Afterglow calls it the Michonne Special): Tefa's Meshy of 2026-12-12, the
Machine Pistol with a long suppressor. Meshy kept the Machine Pistol exactly (same bounds) and added the suppressor as a
second, unpainted piece; m2_merge_parts.py joined them, the can painted with the barrel's dark metal. So every measured
part of m2_machine_pistol.py sits in the same place (the same scale: 0.0034 m a unit); only the gun is longer (x 0-200,
the can x 162-200 on the barrel's line y -0.5 z -34.5, measured with m2_probe.py).
- Shoots like the plain Machine Pistol, only silenced (the game's Ingram2): a small flash at the can's end.
- One-handed, like the Machine Pistol (Ingram2 inherits from Ingram, off the two-handed list).
"""
import math

from forge import hash01
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, flashes, load, set_part

NAME = "m2_silenced_mp"
FILE = "Silenced Machine Pistol"
LENGTH_M = round(0.55 * 2.352 / 1.903, 3)   # the Machine Pistol's scale: Meshy kept it and added the can
OWN = ("INGG",)
BORE = (-0.5, -34.5, 2.0, 118, 200.0)    # y, z, radius, x from, x to: on through the can to its end
KNOB = (122, 131, -24, -17)              # x0, x1, z0, z1
TRIGGER = (107.5, 112.5, -3, 2, -57.5, -47.5)
GRIP = (82, 107, -80, -47.5)             # x0, x1, z0, z1
MAG = (90, 107, -123, -79.5)
LEFT_GUARD = (88, 152, 0, 12, -36, -24)  # the left flank's window and slots (cells y >= 0: the left half)
PLAIN = (62, 76)                         # ... painted with the plain left flank's colour at that height (its mean
PLAIN_WOBBLE = 0.06                      #     over x 62-75, same y and z), each cube a little lighter or darker

CLASSES = {"ep1": ("Ingram.txt", ["Ingram2"]), "afterglow": ("Ingram.txt", ["Ingram2"])}
RIG = Rig(recoil={"bolt": 12}, mags={"mag": 30}, trigger="trigger", trigger_back=1.2, kick=0.5)


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    plain = {}
    for c, v in cells_in(m, LEFT_GUARD):
        key = (c[1], c[2])
        if key not in plain:
            cs = [g.col(x + 0.5, c[1], c[2]) for x in range(*PLAIN)]
            plain[key] = [sum(col[i] for col in cs) / len(cs) for i in range(3)]
        k = 1 + PLAIN_WOBBLE * (2 * hash01(math.floor(c[0]), math.floor(c[1]), math.floor(c[2]), 23) - 1)
        v[0] = tuple(min(255, int(round(ch * k))) for ch in plain[key])
    bore(m, BORE[3], BORE[4], BORE[0], BORE[1], BORE[2])
    set_part(m, lambda x, y, z: KNOB[0] <= x < KNOB[1] and KNOB[2] <= z < KNOB[3], "bolt")
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    set_part(m, lambda x, y, z: MAG[0] <= x < MAG[1] and MAG[2] <= z < MAG[3], "mag")
    cut_scratches(m, 61, 18, parts={"body", "grip", "mag"})
    flashes(m, BORE[4], BORE[1], BORE[0], scale=0.25)      # a silenced gun: a small flash
    return m
