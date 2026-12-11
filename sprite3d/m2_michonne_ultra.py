"""The Michonne Ultra (Episode 1 and Afterglow, the game's Ingram3, "Ultra Machine pistol"): Tefa's Meshy of
2026-12-12, a welded post-apocalyptic SMG in the MP5K shape (taped grips, a vertical fore grip, a curved magazine),
in the cube look. A forge design (m2_kit.py). The strongest of the machine pistols in the game: 7 a bullet against 6,
a tighter spread.
Measured (m2_probe.py, m2_sidemap.py lum, 0.45 m long): the receiver x 4-120 z -28..-64; the pistol grip at the rear
x 0-31 z -64..-100; the trigger blade x 34-38 y -2..0 z -71..-64 inside its guard (x 31-55, bottom z -76); the
magazine x 55-85 from z -65 curving forward down to z -114; the fore grip x 97-112 z -56..-89; the flash hider x
120-132 hollow round y -0.5 z -46 (Meshy made it hollow); the ejection port window x 49-67 z -38..-45, painted on
BOTH sides.
- Port on the RIGHT only (Tefa, every gun): the left window is painted with the plain left flank 20 cubes forward.
- The barrel is bored from inside the hand guard to the flash hider.
- The magazine drops on a reload and a fresh one comes up; the trigger moves; the gun kicks. No bolt part: the
  cocking handle could not be told apart in the mesh.
- One-handed, like every machine pistol (Ingram3 inherits from Ingram, off the two-handed list).
"""
from m2_anim import Rig
from m2_kit import bore, cover_from, cut_scratches, flashes, load, set_part

NAME = "m2_michonne_ultra"
FILE = "Michonne Ultra"
LENGTH_M = 0.45
OWN = ("INGG",)
BORE = (-0.5, -46.0, 2.0, 100, 132.4)       # y, z, radius, x from, x to
TRIGGER = (33.5, 38.5, -3, 1, -72, -63.5)   # x0, x1, y0, y1, z0, z1
GRIP = (0, 31, -101, -64)                   # x0, x1, z0, z1
MAG = (53, 87, -116, -64.5)
LEFT_PORT = (48, 68, 0, 12, -46, -37)       # x0, x1, y0, y1, z0, z1: the left window
PLAIN_DX = 20                               # ... painted with the left flank this many cubes forward

CLASSES = {"ep1": ("Ingram.txt", ["Ingram3"]), "afterglow": ("Ingram.txt", ["Ingram3"])}
RIG = Rig(mags={"mag": 30}, trigger="trigger", trigger_back=1.2, kick=0.6)


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    cover_from(g, m, LEFT_PORT, dx=PLAIN_DX)
    bore(m, BORE[3], BORE[4], BORE[0], BORE[1], BORE[2])
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    set_part(m, lambda x, y, z: MAG[0] <= x < MAG[1] and MAG[2] <= z < MAG[3], "mag")
    cut_scratches(m, 71, 20, parts={"body", "grip", "mag"})
    flashes(m, BORE[4], BORE[1], BORE[0], scale=0.5)
    return m
