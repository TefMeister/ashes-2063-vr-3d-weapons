"""The Jackhammer (the game's JACKHAMMER, the sledgehammer's upgrade), remade from the game's own pictures (ASH-069): a red
petrol engine with a slotted steel cover, a leather-wrapped arch handle, a black plate with two yellow marks, a second closed
handle on the collar and a thick black hammer tube. Master: 3D try 3. Tefa's own Stun Ram of 2026-11-15 (m2_jackhammer) stays
as it is; this is the choice beside it. Measured on grid_views.py, main cubes, 0.85 m: engine x 23-100, z -44..-97, its
flanks at y -20.5 and 20.5; cover x 52-89, z -83..-53; grip x 21-60 down to z -139; trigger x 67-75; clamp x 99-112; collar
x 139-164; hammer tube round z -85.8, radius 12, x 164-250.
- The hammer shoots 16 cubes forward out of the collar on a hit and comes back; a steel core behind it fills the gap.
- The cover's slots are cut again in clean cubes, dark behind; the plate and its marks are built, the maker's were a smear."""
import math

from forge import hash01, mul
from e1_kit import load
from m2_anim import Rig
from m2_kit import cells_in, cut_scratches, dark_silver, fill_box, scuff, set_part

NAME = "e1_jackhammer"
LENGTH_M = 0.85
TUBE_Z, CORE_R = -85.8, 10.0
COLLAR_X, STROKE = 164, 16
HANDLE_FOOT_Z = -71.5                               # the hammer's top is at -73; above this is the upright handle
TRIGGER = (66.5, 76, -5, 5, -110.6, -98.6)
GRIP = (18, 60, -141, -96)
FACE_Y = 20.5
COVER = (52, 89, -83, -53)                          # x0, x1, z0, z1
SLOT_X, SLOT_Z, SLOT_H = ((59, 67), (73, 84)), (-59.5, -63, -66.5, -71, -74.5, -78), 1.5
PLATE = (56, 87, -97.5, -86)
MARK = ("##...##", ".#####.", ".#...#.", ".#####.", ".#...#.", ".#####.", "##...##")
MARK_AT, MARK_CELL = (60.5, 73.5), 1.15             # the game draws the same ladder-like mark twice
METAL_LUM, BLACK, SCUFFS, CUTS = 72, 0.80, 0.05, 34
RED, RED_LUM = (98, 25, 19), 78                    # the game's deep red; the maker's was pink
LEATHER, LEATHER_LUM = (66, 43, 32), 66
STEEL, COVER_STEEL, YELLOW = (120, 119, 118), (152, 145, 138), (176, 148, 22)

CLASSES = {"ep1": ("Hammer.txt", ["JACKHAMMER"])}
RIG = Rig(forward={"chisel": STROKE}, trigger="trigger", trigger_back=1.5, flashes=[], kick=0.4)


def shade(rgb, colour, ref):
    lum = 0.30 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
    return mul(colour, max(0.5, min(1.35, lum / ref)))


def tint(x, y, z, rgb):
    r, g, b = rgb
    if x < 112 and (z > -41 or (z > -52 and r > 1.3 * g and b < 0.96 * g)):      # the arch handle, bald spots and all
        return shade(rgb, LEATHER, LEATHER_LUM)
    if r > 1.3 * g and b > 0.96 * g and 22 < x < 112 and (z > -97 or x > 59.5):
        return scuff(x, y, z, shade(rgb, RED, RED_LUM), 81, 0.03)
    if 0.30 * r + 0.59 * g + 0.11 * b > 125:                       # bare steel: the clamp, the starter, the trigger
        return shade(rgb, STEEL, 185)
    return scuff(x, y, z, mul(dark_silver(rgb, METAL_LUM), BLACK), 83, SCUFFS)


def cover(x, y, z):
    n = hash01(math.floor(x), 7, math.floor(z), 91)
    edge = 0.8 if min(x - COVER[0], COVER[1] - x, z - COVER[2], COVER[3] - z) < 1 else 1.0
    return mul(COVER_STEEL, edge * (0.88 + 0.2 * n) * (0.62 if n > 0.93 else 1.0))


def plate(side):
    def col(x, y, z):
        across = x if side < 0 else PLATE[0] + PLATE[1] - x            # both sides read from outside
        for x0 in MARK_AT:
            i, j = int((across - x0) // MARK_CELL), int((-87.6 - z) // MARK_CELL)
            if 0 <= j < len(MARK) and 0 <= i < len(MARK[0]) and MARK[j][i] == "#":
                return mul(YELLOW, 0.85 + 0.25 * hash01(math.floor(x * 2), side, math.floor(z * 2), 92))
        return mul((30, 31, 34), 0.85 + 0.3 * hash01(math.floor(x), side, math.floor(z), 93))
    return col


def build():
    g, m = load(NAME, "jackhammer", LENGTH_M, tint=tint)
    x0, x1, z0, z1 = COVER
    for side in (-1, 1):
        def ys(a, b):
            return tuple(sorted((side * a, side * b)))
        a, b = ys(17, 20)
        fill_box(m, (x0, x1, a, b, z0, z1), cover)
        a, b = ys(20, FACE_Y + 0.5)
        m.box(x0, x1, a, b, z0, z1, cover, size=0.5)
        a, b = ys(17, 24)
        for c, v in cells_in(m, (x0, x1, a, b, z0, z1)):
            v[0] = cover(*c)
        a, b = ys(17.5, 24)
        for sx0, sx1 in SLOT_X:
            for z in SLOT_Z:
                m.box(sx0, sx1, a, b, z - SLOT_H, z, None, size=0.5, carve=True)
        a, b = ys(16, 17.5)
        for sx0, sx1 in SLOT_X:
            for c, v in cells_in(m, (sx0 - 1, sx1 + 1, a, b, SLOT_Z[-1] - 2, SLOT_Z[0] + 1)):
                v[0] = (16, 15, 15)
        a, b = ys(18.5, FACE_Y + 0.5)
        m.box(PLATE[0], PLATE[1], *ys(18.5, 24), PLATE[2], PLATE[3], None, size=0.5, carve=True)
        m.box(PLATE[0], PLATE[1], a, b, PLATE[2], PLATE[3], plate(side), size=0.5)

    set_part(m, lambda x, y, z: x >= COLLAR_X and z < HANDLE_FOOT_Z, "chisel")          # the upright handle stays put
    set_part(m, lambda x, y, z: COLLAR_X - STROKE - 1 <= x < COLLAR_X and math.hypot(y, z - TUBE_Z) < CORE_R, "chisel",
             recolour=lambda x, y, z: mul(STEEL, 0.75 + 0.2 * hash01(math.floor(x), math.floor(y), math.floor(z), 94)))
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    cut_scratches(m, 101, CUTS, parts={"body", "chisel", "grip"})
    return m
