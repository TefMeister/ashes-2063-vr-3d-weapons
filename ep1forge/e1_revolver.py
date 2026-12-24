"""The .45 revolver, remade from the game's own pictures (ASH-069): a short heavy barrel with the ejector rod under it, dark
steel, a fat wooden grip with a brass stud. Replaces the November one (a long-barrelled grey one). Master: 3D try 1. Measured on
grid_views.py, main cubes, 0.26 m: grip x 0-25 down to z -66; hammer x 12.5-21; cylinder x 28.2-42.5, middle z -30,
radius 6.5; barrel x 49-76.5, bore z -25.7; trigger x 32-38.
- On a reload the cylinder swings out to the LEFT on its crane and home again; six brass rims show at its back, bullets at
  its front. On a shot the hammer drops forward and the trigger moves.
- The bore is cut through the whole barrel. The six chambers are drilled right through, with six rounds in them (a part of
  their own, and one of the empty cases) that fall out and go in on a reload (2026-12-24)."""
import math

from forge import hash01, mul
from e1_kit import load
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, flashes, scuff, set_part

NAME = "e1_revolver"
LENGTH_M = 0.26
BORE = (0.0, -25.7, 1.6, 50, 76.5)
CYL = (28.1, 42.6, -37.1, -23.0)                    # x0, x1, z0, z1
CYL_Z, ROUND_AT, ROUND_R = -30.0, 4.2, 1.45         # the six chambers: how far from the cylinder's middle, how wide
PARK = 90                                          # the empty cases are built this far ahead, brought back by the reload
RIM_R, RIM_X, CASE_X, NOSE_X = 1.75, 0.6, 9.0, 12.4  # a round: its rim, how thick that is, where its case and its nose end
CRANE, SWING = (36.0, 3.2, -37.1), -75.0            # along the barrel, left of and under the cylinder; negative = to the left
HAMMER = (11, 21.4, -28.4, -21.5)
TRIGGER = (31.5, 38, -2, 2, -48, -41)
GRIP = (-1, 25.6, -69, -36.5)
METAL_LUM, SCUFFS, CUTS = 104, 0.05, 14
WOOD, WOOD_LUM = (76, 51, 37), 44
WOOD_EDGE = ((-2, -36), (14, -36.5), (18.4, -37.6), (22.8, -40.8), (25, -44), (25.8, -46.3))
STUD, SCREW = (16.4, -44.1, 1.8), (8.7, -58.2, 1.0)      # x, z, radius, on both sides of the grip
BRASS, COPPER = (150, 118, 52), (122, 72, 46)

CLASSES = {"ep1": ("Revolver.txt", ["revolver"])}
RIG = Rig(mags={"rounds": 0}, rounds={"empties": (0, 0, 0)}, loose=["rounds", "empties"], park={"empties": -PARK},
          open_hinge={"cylinder": (SWING, CRANE, 1)}, recoil={"hammer": -1.5}, trigger="trigger", trigger_back=1.0,
          kick=0.8, flashes=["flash_a", "flash_b"])


def wood_top(x):
    """How high the wood reaches at x: the frame's curved edge over the grip."""
    pts = WOOD_EDGE
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        if x < xb:
            return za + (zb - za) * (x - xa) / (xb - xa)
    return -99.0


def tint(x, y, z, rgb):
    lum = 0.30 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
    if -65.2 < z < wood_top(x):
        if math.hypot(x - STUD[0], z - STUD[1]) < STUD[2] and abs(y) > 2:
            return mul(BRASS, 0.62 + 0.2 * hash01(math.floor(x), 1, math.floor(z), 9))
        if math.hypot(x - SCREW[0], z - SCREW[1]) < SCREW[2] and abs(y) > 2:
            return (38, 40, 44)
        return mul(WOOD, max(0.68, min(1.35, lum / WOOD_LUM)) if lum < 90 else 1.0)
    return scuff(x, y, z, dark_silver(rgb, METAL_LUM), 113, SCUFFS)


def chambers(m):
    """Drill the six chambers and put six rounds in them, and in the same places six empty cases."""
    x0, x1 = CYL[:2]
    for k in range(6):
        a = math.radians(60 * k)
        y, z = ROUND_AT * math.cos(a), CYL_Z + ROUND_AT * math.sin(a)
        m.cyl(x0, x1, y, z, ROUND_R, None, carve=True, size=0.25, edge=None)
        m.cyl(x0, x0 + RIM_X, y, z, RIM_R, None, carve=True, size=0.25, edge=None)
        for c, v in cells_in(m, (x0, x1, y - 3, y + 3, z - 3, z + 3)):
            if v[2] == "cylinder" and math.hypot(c[1] - y, c[2] - z) < ROUND_R + 0.4:
                v[0] = mul(v[0], 0.4)
        for part, dx, nose in (("rounds", 0, True), ("empties", PARK, False)):       # the cases built in front of the muzzle
            x = x0 + dx
            m.cyl(x, x + RIM_X, y, z, RIM_R - 0.1, BRASS, size=0.25, edge=None, part=part)
            m.cyl(x, x + 0.25, y, z, 0.55, (96, 92, 84), size=0.25, edge=None, part=part)
            m.cyl(x + RIM_X, x + CASE_X, y, z, ROUND_R - 0.1, lambda x, y, z: mul(BRASS, 0.85 + 0.25 * hash01(x, y, z, 7)),
                  size=0.25, edge=None, part=part)
            if nose:
                m.cyl(x + CASE_X, x + NOSE_X, y, z, ROUND_R - 0.1, COPPER, r1=0.7, size=0.25, edge=None, part=part)


def build():
    g, m = load(NAME, "revolver", LENGTH_M, tint=tint)
    bore(m, BORE[3], BORE[4], BORE[0], BORE[1], BORE[2])
    x0, x1, z0, z1 = CYL
    set_part(m, lambda x, y, z: x0 <= x < x1 and z0 <= z < z1, "cylinder")
    chambers(m)
    set_part(m, lambda x, y, z: HAMMER[0] <= x < HAMMER[1] and HAMMER[2] <= z < HAMMER[3], "hammer")
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    cut_scratches(m, 131, CUTS, parts={"body", "cylinder", "grip"})
    flashes(m, BORE[4], BORE[1], BORE[0], scale=0.5, names=("flash_a", "flash_b"))
    return m
