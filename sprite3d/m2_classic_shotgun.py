"""The Classic Shotgun (Episode 1, the game's pumpaction2, the pump-action's upgrade): Tefa's Meshy of 2026-12-12 (Meshy
named it "wasteland retro blaster"): a long walnut stock, a wooden pump fore end under two stacked barrels, a slotted
barrel shroud and a cloth-wrapped muzzle, in the cube look. A forge design (m2_kit.py). Read as the Classic Shotgun
from Tefa's words "the other variant of the shotgun" (Episode 1 has one pump upgrade; Afterglow's are the Bladed and
the Desert Pump): if it is meant as another one, only CLASSES changes.
Measured (m2_probe.py, m2_sidemap.py, 1.0 m long): the stock wood x 0-95; the receiver x 89-170 z -24..-56; the
trigger blade x 109-114 y -2..0 z -62..-56 in its guard (bottom z -68); the wooden pump x 160-238 under the barrels
(z below -48.5); the upper barrel y -0.5 z -34.5, hollow at the muzzle (x 294, inner radius about 4); the lower tube
z -44.5 (the magazine tube, left as Meshy made it).
- The pump slides back STROKE on the game's pump states and comes home; the trigger moves; the gun kicks.
- The upper barrel is bored from the receiver to the muzzle.
- Two-handed: pumpaction2 is on the long-gun list (kit/gz_shotgun.py).
"""
from m2_anim import Rig
from m2_kit import bore, cut_scratches, flashes, load, set_part

NAME = "m2_classic_shotgun"
FILE = "Classic Shotgun"
LENGTH_M = 1.0
BORE = (-0.5, -34.5, 3.0, 170, 294.1)      # y, z, radius, x from, x to
TRIGGER = (108.5, 114.5, -3, 1, -63, -55.5)
PUMP = (158, 240, -70, -48.5)              # x0, x1, z0, z1
STROKE = 20                                # main cubes (about 7 cm)

CLASSES = {"ep1": ("Shotgun.txt", ["pumpaction2"])}
RIG = Rig(cycle={"pump": STROKE}, trigger="trigger", trigger_back=1.2, kick=1.2)


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    bore(m, BORE[3], BORE[4], BORE[0], BORE[1], BORE[2])
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: PUMP[0] <= x < PUMP[1] and PUMP[2] <= z < PUMP[3], "pump")
    cut_scratches(m, 83, 30, parts={"body"})
    flashes(m, BORE[4], BORE[1], BORE[0], scale=1.0)
    return m
