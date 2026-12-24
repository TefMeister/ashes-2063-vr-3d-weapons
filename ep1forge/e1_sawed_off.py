"""The sawed-off shotgun (the game's SawedOff), remade from the game's own pictures (ASH-069): a curved brown grip sawn from a
stock, a steel break action with a rounded shoulder behind each barrel, two thick barrels side by side, a short paler fore-end.
Master: 3D try 1, made from a drawing (sawed_off_picture.py), one barrel wide. Here it becomes a double: the maker's barrel is
copied to both sides of the middle, the block and the fore-end are stretched sideways to carry both, the shoulders, the rib and
the long top lever are built. Measured on grid_views.py, main cubes, 0.48 m: block x 36-61, its walls at y -6 and +6; barrel round
z -23.6, radius 5.6, x 61-139.9, a plug before it; fore-end x 66-105, z -28..-36.5; triggers x 40-49; guard z -48..-39.
A break action: on a reload the barrels and the fore-end tip down on a hinge under the breech; a shell sits in each, a part of its
own since 2026-12-24 (they fly out, new ones go in)."""
import math

from forge import hash01, mul
from e1_kit import load, shade
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, fill_box, flashes, scuff, set_part
from sharp_kit import BRASS, HULL, noise

NAME = "e1_sawed_off"
LENGTH_M = 0.48
BREECH_X, MUZZLE_X = 61.0, 139.8
BARREL_Y, BARREL_Z, BARREL_R, BORE_R = 5.3, -23.6, 5.6, 3.9
BLOCK_WIDE, WIDE_FROM_X, WIDE_TO_X = 1.72, 32.0, 46.0      # how much wider the block gets, and where
WIDE_FROM_Z = -38.4                                        # the guard and the triggers under it keep their width
WOOD_WIDE, WOOD_X, WOOD_TOP_Z = 1.6, 105.2, -27.5
SHOULDER_X, SHOULDER_R = 9.0, 6.0                          # the round shoulder behind each barrel: how far back, how thick
RIB_Y, RIB_Z = 1.4, (-24.0, -20.4)
SIGHT_X, SIGHT_Z = 134.0, -18.3
LEVER = (35.0, 58.0)                                       # the top lever's ends, along x
LEVER_DISC_X, LEVER_DISC_Z = (31.0, 46.0), -22.5           # the maker's lever, a round plate: taken off
TRIGGERS = (39.5, 50, -2.5, 2.5, -46.4, -39.0)
BLADES, BLADE_THICK, BLADE_Y = (41.6, 45.9), 1.9, 1.25     # the maker's two triggers were thin as wire: where they hang, how thick
GUARD_PLATE = (37, 55, -4, 4, -39, -37)                    # ragged holes over the guard: filled up
GRIP = (0, 30, -66, -30)
HINGE, OPEN_DEG = (61.5, 0.0, -36.5), -38.0                # nose down
BLOCK_LUM, BARREL_LUM, SCUFFS, CUTS = 124, 75, 0.06, 26
BARREL_DIM = 0.8                                           # the game's barrels are darker than its block
STEEL = (125, 124, 131)
WOOD, WOOD_LUM, CHECKER_LUM = (80, 49, 31), 64, 31         # the grip: plain wood, and the maker's near-black checkering
FORE, FORE_LUM = (98, 64, 37), 66
CHECKER_UNDER, SCREW_OVER, CHECKER_DIM = 47, 85, 0.74                      # darker paint than this is checkering

CLASSES = {"ep1": ("Sawedoff.txt", ["SawedOff"])}
SHELLS = (("leftshell", BARREL_Y), ("rightshell", -BARREL_Y))
SHELL_LONG, RIM_R = 20, 4.5                                 # a shell: how long, its rim
RIG = Rig(rounds={"leftshell": (0, 0, 0), "rightshell": (0, 0, 0)}, loose=["leftshell", "rightshell"], open_hinge={"barrels": (OPEN_DEG, HINGE, 0)}, trigger="trigger", trigger_back=1.0, kick=1.2,
          flashes=["flash_a", "flash_b"])


def wide(x, z):
    """How many times wider than the maker's the gun is at x, z (behind the breech)."""
    if z < WIDE_FROM_Z:
        return 1.0
    t = max(0.0, min(1.0, (x - WIDE_FROM_X) / (WIDE_TO_X - WIDE_FROM_X)))
    return 1.0 + (BLOCK_WIDE - 1.0) * t * t * (3 - 2 * t)


def in_barrel(x, y, z, r=BARREL_R):
    return BREECH_X <= x < MUZZLE_X and math.hypot(abs(y) - BARREL_Y, z - BARREL_Z) <= r


def in_rib(x, y, z):
    return BREECH_X <= x < MUZZLE_X and abs(y) < RIB_Y and RIB_Z[0] <= z < RIB_Z[1]


def in_lever(x, y, z):
    if not LEVER[0] <= x < LEVER[1]:
        return False
    half = 1.3 if x > 43 else 1.3 + (43 - x) * 0.2         # a thumb plate at its back end
    top = -21.0 + (min(x, 46.0) - 32.0) * 0.17 + 1.6
    return abs(y) < half and top - 3.0 <= z < top


def two_barrels(g):
    """Change the maker's one-barrel gun into the double before it is filled with cubes."""
    solid, paint = g.inside, g.col
    g.lo.y, g.hi.y = -12.0, 12.0
    g.hi.x = MUZZLE_X + 1

    def inside(x, y, z):
        if x >= BREECH_X:
            if in_barrel(x, y, z) or in_rib(x, y, z):
                return True
            if x > SIGHT_X and z > SIGHT_Z:
                return x < MUZZLE_X and solid(x, y, z)
            if x >= WOOD_X or z >= BARREL_Z:
                return False
            # the fore-end, up to the barrels that lie in it
            return solid(x, y / WOOD_WIDE, min(z, WOOD_TOP_Z - 1.5)) and abs(y) < 4.7 * WOOD_WIDE
        if in_lever(x, y, z):
            return True
        shoulder = ((x - BREECH_X) / SHOULDER_X) ** 2 + ((abs(y) - BARREL_Y) ** 2 + (z - BARREL_Z) ** 2) / SHOULDER_R ** 2
        if shoulder <= 1.0:
            return True
        sy = y / wide(x, z)
        if LEVER_DISC_X[0] <= x < LEVER_DISC_X[1] and z > LEVER_DISC_Z:
            if abs(sy) > 6.0 or z > -21.0 + (x - 32.0) * 0.17:
                return False
        return solid(x, sy, z)

    def col(x, y, z):
        if in_barrel(x, y, z, BARREL_R + 1.0) and not (x < WOOD_X and z < WOOD_TOP_Z and not in_barrel(x, y, z)):
            side = 1.0 if y > 0 else -1.0
            return barrel_steel(x, y, z, paint(x, side * (y - side * BARREL_Y), z))
        if in_rib(x, y, z) or x > SIGHT_X:
            return barrel_steel(x, y, z, paint(x, y, max(z, BARREL_Z)))
        if x >= BREECH_X:
            rgb = paint(x, y / WOOD_WIDE, z)
            return shade(rgb, FORE, FORE_LUM) if x > 66.4 else barrel_steel(x, y, z, rgb)
        if in_lever(x, y, z) or x >= 34.5 and z > LEVER_DISC_Z:      # the lever, and the block's top: shadowed paint there
            return clean(x, y, z)
        rgb = paint(x, y / wide(x, z), z)
        if x < 36.0 and not (x > 34.6 and z < -38.0):
            lum = 0.30 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
            if rgb[2] > rgb[0] and lum > SCREW_OVER:       # the two screws
                return scuff(x, y, z, dark_silver(rgb, BLOCK_LUM), 303, SCUFFS)
            if lum < CHECKER_UNDER:
                return tuple(int(c * CHECKER_DIM) for c in shade(rgb, WOOD, CHECKER_LUM, 0.8, 1.25))
            return shade(rgb, WOOD, WOOD_LUM, 0.6)
        return scuff(x, y, z, dark_silver(rgb, BLOCK_LUM), 303, SCUFFS)

    g.inside, g.col = inside, col


def barrel_steel(x, y, z, rgb):
    return tuple(int(c * BARREL_DIM) for c in scuff(x, y, z, dark_silver(rgb, BARREL_LUM), 305, SCUFFS))


def clean(x, y, z):
    """Plain worn steel, for what is built here."""
    k = 0.86 + 0.3 * noise(x, y, z, 307, 6.0)
    return scuff(x, y, z, dark_silver(tuple(c * k for c in STEEL), BLOCK_LUM), 303, SCUFFS)


def build():
    g, m = load(NAME, "sawed_off", LENGTH_M, shape=two_barrels)
    fill_box(m, GUARD_PLATE, clean)
    set_part(m, lambda x, y, z: x >= BREECH_X, "barrels")
    for part, y in SHELLS:
        bore(m, BREECH_X, MUZZLE_X, y, BARREL_Z, BORE_R)
        # the shell in it, a part of its own: brass at the back, seen when the gun is open, then red
        x = BREECH_X
        m.cyl(x, x + 1, y, BARREL_Z, RIM_R, None, carve=True, size=0.25, edge=None)
        m.cyl(x, x + 1, y, BARREL_Z, RIM_R - 0.1, mul(BRASS, 0.85), size=0.25, edge=None, part=part)
        m.cyl(x, x + 0.5, y, BARREL_Z, 1.0, (92, 90, 88), size=0.25, edge=None, part=part)
        m.cyl(x + 1, x + 5, y, BARREL_Z, BORE_R - 0.1, BRASS, size=0.5, edge=0.25, part=part)
        m.cyl(x + 5, x + SHELL_LONG, y, BARREL_Z, BORE_R - 0.15,
              lambda x, y, z: HULL[0 if hash01(math.floor(x), math.floor(y), math.floor(z), 9) < 0.3 else 1], size=1.0, edge=0.25, part=part)
    m.part = "body"
    # the face behind the barrels was hidden: plain steel with the two firing-pin holes
    for c, v in cells_in(m, (BREECH_X - 1, BREECH_X, -12, 12, -37, -17)):
        v[0] = clean(*c)
        if math.hypot(abs(c[1]) - BARREL_Y, c[2] - BARREL_Z) < 1.0:
            v[0] = (18, 18, 20)
    a0, a1, b0, b1, c0, c1 = TRIGGERS
    m.box(a0, a1, b0, b1, c0, c1, None, size=0.25, carve=True)

    def in_blade(x, y, z):
        t = (c1 - z) / (c1 - c0)                           # 0 at the top .. 1 at the tip, curved like a finger's hook
        return abs(y) < BLADE_Y and any(0 <= x - (b + 2.6 * t * t) < BLADE_THICK * (1 - 0.25 * t) for b in BLADES)
    m.part = "trigger"
    m.fill(in_blade, (a0, a1, b0, b1, c0, c1), clean, size=0.5)
    m.part = "body"
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    cut_scratches(m, 309, CUTS, sides=("+y", "-y", "+z"), parts={"body", "barrels", "grip"})
    # one flash per barrel: the right barrel's on its own (flash_a), the left's (flash_b)
    flashes(m, MUZZLE_X, BARREL_Z, -BARREL_Y, scale=0.65, names=("flash_a",))
    flashes(m, MUZZLE_X, BARREL_Z, BARREL_Y, scale=0.65, names=("flash_b",), first=1)
    return m
