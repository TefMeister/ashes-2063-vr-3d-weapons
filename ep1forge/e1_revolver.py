"""The .45 revolver, remade from the game's own pictures (ASH-069): a short heavy barrel with the ejector rod under it, dark
steel, a fat wooden grip with a brass stud. Replaces the November one (a long-barrelled grey one). Master: 3D try 1. Measured on
grid_views.py, main cubes, 0.26 m: grip x 0-25 down to z -66; hammer x 12.5-21; cylinder x 28.2-42.5, middle z -30,
radius 6.5; barrel x 49-76.5, bore z -25.7; trigger x 32-38.
- On a reload the cylinder swings out to the LEFT on its crane and home again; six brass rims show at its back, bullets at
  its front. On a shot the hammer drops forward and the trigger moves.
- The bore is cut through the whole barrel."""
import math

from forge import hash01, mul
from e1_kit import load
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, flashes, scuff, set_part

NAME = "e1_revolver"
LENGTH_M = 0.26
BORE = (0.0, -25.7, 1.6, 50, 76.5)
CYL = (28.1, 42.6, -37.1, -23.0)                    # x0, x1, z0, z1
CYL_Z, ROUND_AT, ROUND_R = -30.0, 4.2, 1.35         # the six chambers: how far from the cylinder's middle, how wide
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
RIG = Rig(open_hinge={"cylinder": (SWING, CRANE, 1)}, recoil={"hammer": -1.5}, trigger="trigger", trigger_back=1.0,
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


def rounds(m, x0, x1, colour, rim):
    """Six round marks on the cylinder's end between x0 and x1: `colour` inside, a dark ring of width `rim` round it."""
    for c, v in cells_in(m, (x0, x1, -8, 8, CYL[2], CYL[3])):
        for k in range(6):
            a = math.radians(60 * k)
            d = math.hypot(c[1] - ROUND_AT * math.cos(a), c[2] - CYL_Z - ROUND_AT * math.sin(a))
            if d < ROUND_R + rim:
                v[0] = mul(colour, 0.9 + 0.2 * hash01(k, 3, 5, 7)) if d < ROUND_R else (18, 18, 20)
                break


def build():
    g, m = load(NAME, "revolver", LENGTH_M, tint=tint)
    bore(m, BORE[3], BORE[4], BORE[0], BORE[1], BORE[2])
    x0, x1, z0, z1 = CYL
    set_part(m, lambda x, y, z: x0 <= x < x1 and z0 <= z < z1, "cylinder")
    rounds(m, x0, x0 + 1.0, BRASS, 0.3)
    rounds(m, x1 - 1.6, x1, COPPER, 0.35)
    set_part(m, lambda x, y, z: HAMMER[0] <= x < HAMMER[1] and HAMMER[2] <= z < HAMMER[3], "hammer")
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    cut_scratches(m, 131, CUTS, parts={"body", "cylinder", "grip"})
    flashes(m, BORE[4], BORE[1], BORE[0], scale=0.5, names=("flash_a", "flash_b"))
    return m
