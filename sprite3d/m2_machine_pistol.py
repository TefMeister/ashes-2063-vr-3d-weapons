"""The Machine Pistol (a MAC-10 with its wire stock out), Tefa's new Meshy of 2026-11-28 (the 2026-11-27 one replaced:
"please use that one instead"), in the cube look. A forge design (m2_kit.py).
Measured (m2_probe.py, m2_sidemap.py): the wire stock x 0-70; the receiver x 60-150, upper part z -24..-36 (cells y
-8..6), lower part z -37..-47 (y -9..7); cocking knob on top x 123-130 above z -24; the threaded muzzle x 150-162 (Meshy
made it hollow: y -0.5, z -34.5); the grip x 84-106 z -48..-79, the magazine under it x 93-104 down to z -121; trigger
x 108-111 z -48..-57.
- Ports on the RIGHT only (Tefa 2026-11-28: "that needs the bullet guard on the left blending into the gun as well"):
  Meshy painted the window and the long slots on both sides; on the left they are painted over with the plain
  receiver's colour from behind them (its mean at each height, a slight cube-to-cube wobble), so the left reads as
  one plain flank.
- One-handed (Tefa 2026-11-28: "this is not a two handed weapon and has to be steered by right hand only"): Ingram is
  off the two-handed list (kit/gz_shotgun.py LONG_GUNS and the built two-handed helper pk3).
- The barrel is bored from inside the receiver to the muzzle.
- The cocking knob runs back with the bolt on every shot (an open-bolt gun); the magazine drops out on a reload and
  a fresh one comes up; the trigger moves.
"""
import math

from forge import hash01
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, flashes, load, set_part

NAME = "m2_machine_pistol"
FILE = "machine pistol"
LENGTH_M = 0.55
OWN = ("INGG",)
BORE = (-0.5, -34.5, 2.0, 118, 161.8)    # y, z, radius, x from, x to
KNOB = (122, 131, -24, -17)              # x0, x1, z0, z1
TRIGGER = (107.5, 112.5, -3, 2, -57.5, -47.5)
GRIP = (82, 107, -80, -47.5)             # x0, x1, z0, z1
MAG = (90, 107, -123, -79.5)
LEFT_GUARD = (88, 152, 0, 12, -36, -24)  # the left flank's window and slots (cells y >= 0: the left half)
PLAIN = (62, 76)                         # ... painted with the plain left flank's colour at that height (its mean
PLAIN_WOBBLE = 0.06                      #     over x 62-75, same y and z), each cube a little lighter or darker

CLASSES = {"ep1": ("Ingram.txt", ["Ingram"]), "afterglow": ("Ingram.txt", ["Ingram"])}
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
    flashes(m, BORE[4], BORE[1], BORE[0], scale=0.5)
    return m
