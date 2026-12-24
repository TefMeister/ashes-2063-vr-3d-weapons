"""The Jackhammer (the game's JACKHAMMER): Tefa's own Stun Ram, the one in the game, modelled again with Forge2 (ASH-070,
f2_jackhammer.py), its piston long enough that a strike never opens a gap. Tefa 2026-12-24: "please use the forge2 on the
jackhammer that is in the game right now, and extend the piston so when operated there is no gap between the tip and the piston
base". The red one of 2026-12-23 is dropped: archive/e1_jackhammer_red.py. Same places as sprite3d/m2_jackhammer.py, 0.85 m.
- The head and the whole piston are one part and go STROKE cubes forward on a hit; the piston's hidden end stays in the collar.
- The throttle under the rear handle's top bar moves."""
import json
import math
import os

from forge import hash01, mul
from f2_kit import load, master
from m2_anim import Rig
from m2_kit import cut_scratches, set_part

NAME = "e1_jackhammer"
LENGTH_M = 0.85
STROKE = 16                                             # as in f2_jackhammer.py (checked against its .json when it is built)
TRIGGER = (18, 47, -25, -17, -82, -69.6)
GRIP = (4, 47, -30, -12, -78, -54)
ROD = (112, 115, 121)                                   # the piston: dark silver, a little brighter than the metal round it

CLASSES = {"ep1": ("Hammer.txt", ["JACKHAMMER"])}
RIG = Rig(forward={"chisel": STROKE}, trigger="trigger", trigger_back=1.5, flashes=[], kick=0.4)


def build():
    f2 = json.load(open(os.path.join(os.path.dirname(master("f2_jackhammer")), "jackhammer.json")))
    assert f2["stroke"] == STROKE, "f2_jackhammer.py and this design disagree on the stroke"
    g, m = load(NAME, "f2_jackhammer", LENGTH_M)
    ay, az = f2["axis"]
    dz = g.hi.z - f2["top_z"]                           # the kit puts the gun's top at its own height
    dx = -f2["butt_x"]
    x0, x1, r = f2["rod_from"] + dx, f2["head_x"] + dx, f2["rod_r"]

    def rod(x, y, z):
        return x0 <= x < x1 and math.hypot(y - ay, z - az - dz) < r + 0.01

    def steel(x, y, z):                                 # turned steel: rings a cube wide, a little oil on the under side
        k = 0.92 + 0.14 * hash01(math.floor(x), 3, 5, 311)
        return mul(ROD, k * (0.80 if z < az + dz - r * 0.45 else 1.0))
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1 and red(m.at(x, y, z)), "trigger")
    a0, a1, b0, b1, c0, c1 = GRIP
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1 and m.at(x, y, z)[2] == "body", "grip")
    set_part(m, lambda x, y, z: x >= x1 and not arm(x, y, z - dz), "chisel")
    set_part(m, rod, "chisel", recolour=steel)
    cut_scratches(m, 101, 22, parts={"body", "chisel", "grip"})
    return m


def red(v):
    return v is not None and v[0][0] > 1.6 * v[0][1]


def arm(x, y, z):
    """The clamp's lower arm and its bolt, which end under the head and stay on the body."""
    return x < 174.6 and z < -88.0 and math.hypot(y + 8.5, z + 78.8) > 10.4
