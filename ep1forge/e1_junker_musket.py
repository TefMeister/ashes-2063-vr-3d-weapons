"""The Junker Musket (the game's JunkerMusket), remade from the game's own pictures (ASH-069): an orange-brown stock, a grey
receiver, a long black scope with skulls scratched into it, a bone handle, a dark red strap and a yellow cloth wrap round the
barrel. Replaces the November one (a rag-wrapped dark rifle, another gun). Master: 3D try 1. Measured on grid_views.py, main
cubes, 1.10 m: stock x 12-114, its grip x 72-100; receiver x 112-156, walls y -7 and +7; barrel round z -53.7, radius 5.8, to
x 323.5; scope x 95-230 round z -31.3, radius 9 at the back, 10 in front; bone handle x 143-174 on the right, z -51..-59.
- The bone handle is a bolt: it slides back and uncovers a loading port, on the right only.
- The maker's trigger was a second hoop inside the guard: taken out, a curved blade built instead.
- Both ends of the scope are hollowed and get a dark blue glass; the barrel is bored; two hands."""
import math

from forge import hash01, mul
from e1_kit import load, shade
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, darken_box, fill_box, flashes, scuff, set_part
from meshy_kit import big_shell
from sharp_kit import noise

NAME = "e1_junker_musket"
LENGTH_M = 1.10
BARREL_Z, BARREL_R, BORE_R, BORE_X0, MUZZLE_X = -53.7, 6.0, 3.4, 262, 323.5
SCOPE_X, SCOPE_Z, SCOPE_R = (94.6, 230.4), -31.3, 10.4
LENSES = ((94.6, 97.5, 6.9), (227.5, 230.4, 7.9))   # x0, x1, radius of the hollow at each end
BOLT = (143, 174.5, -25, -6.9, -60, -50.5)
STROKE = 19
PORT = (155, 173, -7, -4, -57, -51)                 # x0, x1, y0, y1, z0, z1
SCREW = (129, 135.5, -13, -7.1, -56, -49)           # in the bolt's way
OLD_TRIGGER = (117.4, 122.6, -4, 4, -83.0, -73.0)
TRIGGER_X, TRIGGER_Z, TRIGGER_CURVE = 121.6, (-80.5, -70.0), 1.7
GUARD_X, GUARD_Z = (113.5, 145), -70.6
GRIP = (72, 100, -92, -60)
FOREND, RECEIVER_X = (153.5, 263), (112, 153.5)
STRAP, WRAP = (176.5, 181.5), (247.3, 258.4)
SKULLS = (109, 224)                                 # the row of cubes where each skull's top is; up is toward the muzzle
SKULL = ("  #####  ",
         " ####### ",
         " #  #  # ",
         " #  #  # ",
         " ### ### ",
         "  #####  ",
         "  # # #  ",
         "#       #",
         " ##   ## ",
         "   ###   ",
         " ##   ## ",
         "#       #")
STEEL_LUM, SCUFFS, CUTS = 118, 0.06, 40
WOOD, WOOD_LUM = (92, 54, 32), 92
BONE, BONE_LUM = (142, 126, 98), 128
CLOTH, CLOTH_LUM = (112, 99, 54), 116
RED, SCOPE, SCOPE_LUM = (88, 26, 30), (33, 34, 38), 46
CHALK, GLASS = (142, 142, 136), (20, 26, 44)

CLASSES = {"ep1": ("Musket.txt", ["JunkerMusket"])}
SLUG = (156.5, -5.7, -54.0, 0.72)                    # the round that lies in the port: its rim, middle, size
RIG = Rig(rounds={"slug": (0, 0, 0)}, loose=["slug"], cycle={"bolt": STROKE}, cycle_in_reload=True, trigger="trigger", trigger_back=1.5, kick=1.2)


def steel(x, y, z, rgb=(118, 118, 124)):
    return scuff(x, y, z, dark_silver(rgb, STEEL_LUM), 241, SCUFFS)


def tint(x, y, z, rgb):
    warm = rgb[0] > 1.2 * rgb[2]
    if SCOPE_X[0] <= x < SCOPE_X[1] and math.hypot(y, z - SCOPE_Z) < SCOPE_R and not (132 < x < 142 or 179 < x < 188):
        return shade(rgb, SCOPE, SCOPE_LUM, 0.6, 3.0)               # the scratched scribbles stay
    if x >= BOLT[0] and x < BOLT[1] and y < BOLT[3] and z > BOLT[4] and z < BOLT[5] or \
            GUARD_X[0] <= x < GUARD_X[1] and z < GUARD_Z:
        return shade(rgb, BONE, BONE_LUM, 0.6, 1.2)
    if WRAP[0] <= x < WRAP[1]:
        turn = 0.78 + 0.34 * hash01(math.floor((x + 0.12 * z) / 1.7), 3, 3, 243)
        return mul(shade(rgb, CLOTH, CLOTH_LUM, 0.75, 1.2), turn)
    if STRAP[0] <= x < STRAP[1] and z < -46:
        return mul(RED, 0.85 + 0.3 * noise(x, y, z, 245, 3.0))
    stock = z < -55.5 and 12 <= x < 110 + max(0.0, min(6.0, (-58.0 - z) * 0.46))
    if stock or FOREND[0] <= x < FOREND[1] and math.hypot(y, z - BARREL_Z) >= BARREL_R and z < -50 and (warm or z < -61):
        return shade(rgb, WOOD, WOOD_LUM, 0.45, 1.25)
    return steel(x, y, z, rgb)


def skulls(m):
    """A skull over crossed bones scratched into the top of the scope at both ends, as in the game's in-hand picture."""
    for top in SKULLS:
        for c, v in cells_in(m, (top - len(SKULL), top, -8, 8, SCOPE_Z + 4, SCOPE_Z + 12)):
            r = math.hypot(c[1], c[2] - SCOPE_Z)
            row, col = int(top - c[0]), math.floor(math.atan2(c[1], c[2] - SCOPE_Z) * 9.5 + len(SKULL[0]) / 2.0)
            if r > 6.5 and 0 <= col < len(SKULL[0]) and SKULL[row][col] == "#":
                v[0] = mul(CHALK, 0.8 + 0.3 * hash01(math.floor(c[0]), col, row, 247))


def build():
    g, m = load(NAME, "junker_musket", LENGTH_M, tint=tint)
    for x0, x1, r in LENSES:
        m.cyl(x0, x1, 0.0, SCOPE_Z, r, None, carve=True, size=0.25, edge=None)
        back = x1 if x0 < 100 else x0
        for c, v in cells_in(m, (back - 1, back + 1, -r, r, SCOPE_Z - r, SCOPE_Z + r)):
            if math.hypot(c[1], c[2] - SCOPE_Z) < r:
                glint = c[1] + c[2] - SCOPE_Z > 0.4 * r and math.hypot(c[1] - 0.35 * r, c[2] - SCOPE_Z - 0.35 * r) < 0.28 * r
                v[0] = mul(GLASS, 3.0 if glint else 1.0)
    skulls(m)
    for box in (SCREW, OLD_TRIGGER):
        m.box(*box, None, size=0.25, carve=True)
    z0, z1 = TRIGGER_Z
    m.part = "trigger"
    for i in range(int((z1 - z0) * 2)):                              # a blade that curves forward at both ends
        z, t = z0 + i / 2.0, i / ((z1 - z0) * 2) * 2 - 1
        x = TRIGGER_X + round(TRIGGER_CURVE * t * t * 4) / 4.0
        m.box(x, x + 2.0, -1.0, 1.0, z, z + 0.5, lambda x, y, z: steel(x, y, z), size=0.25)
    m.part = "body"
    # the loading port under the bone bolt
    x0, x1, y0, y1, z0, z1 = PORT
    set_part(m, lambda x, y, z: BOLT[0] <= x < BOLT[1] and BOLT[2] <= y < BOLT[3] and BOLT[4] <= z < BOLT[5], "bolt")
    fill_box(m, (x0 - 1, x1 + 1, y0, y1 + 1, z0 - 1, z1 + 1), steel)
    m.box(x0, x1, y0, y1, z0, z1, None, size=1.0, carve=True)
    darken_box(m, (x0 - 1, x1 + 1, y0 + 0.5, y1 + 1, z0 - 1, z1 + 1), 0.55, part="body")
    bore(m, BORE_X0, MUZZLE_X, 0.0, BARREL_Z, BORE_R)
    big_shell(m, "slug", *SLUG)
    m.part = "body"
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    cut_scratches(m, 249, CUTS, parts={"body", "grip"})
    flashes(m, MUZZLE_X, BARREL_Z, 0.0, scale=0.9)
    return m
