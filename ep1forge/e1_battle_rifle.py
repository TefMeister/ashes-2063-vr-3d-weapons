"""The Battle Rifle (the game's FAL), remade from the game's own pictures (ASH-069): wooden stock and slotted wooden fore-end,
a dark silver receiver, a curved steel magazine, a slotted muzzle and the game's big open sight. Replaces the November one (a
scoped AR-style rifle). Master: 3D try 2. Measured on grid_views.py, main cubes, 1.00 m; the maker's middle is y 1.1:
stock x 0-73; receiver x 75-149, z -23..-46; fore-end x 162-221; barrel round y 1.1 z -32.9, radius 3.5, x 238-269; muzzle
piece x 269-294; front sight x 225-239 up to z -17; grip x 73-99 down to z -77; trigger x 103-111; magazine x 119-149 down
to z -84.
- THE SIGHT is built from cubes: no picture maker would draw it. Read off the game's idle frame (FFALA0): a low black block on
  the receiver with a knob on each side, at its front a tall open frame, a round dark glass low in the window with a small
  light cross, the view open above it, and the red badge with white marks on its left.
- The bolt cover on the right runs back with every shot over a dark port; the magazine drops out whole; the trigger moves.
- Held in two hands: FAL is on LONG_GUNS (../kit/gz_shotgun.py)."""
import math

from forge import hash01, mul
from e1_kit import load
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, flashes, scuff, set_part
from meshy_kit import orangeness

NAME = "e1_battle_rifle"
LENGTH_M = 1.00
MID_Y, BARREL_Z, BORE_R, BORE_X0, MUZZLE_X = 1.1, -32.9, 1.8, 224, 294.2
BOLT = (105, 131, -12, -4.8, -34.5, -28.8)
TRIGGER = (102.5, 111.5, -1.5, 3.5, -56, -46.3)
GRIP = (70, 99.2, -79, -46.5)
MAG = (119.6, 152, -86, -46.8)
WOOD_X = ((6.5, 73.5), (162, 221.5))
METAL_LUM, SCUFFS, CUTS = 93, 0.07, 40
WOOD_DULL, WOOD_DARK = 0.15, 0.92          # the maker's wood is already the game's brown: only a little duller and darker

CLASSES = {"ep1": ("FAL.txt", ["FAL"])}
RIG = Rig(recoil={"bolt": 9}, mags={"mag": 42}, trigger="trigger", trigger_back=1.2, kick=1.0)

# the sight, main cubes
BLOCK = (96, 116, MID_Y - 6, MID_Y + 6, -24, -14)
FRAME = (112, 116, MID_Y - 8, MID_Y + 8, -16, 7)          # its walls are 2 thick
GLASS_X, GLASS_Z, GLASS_R = (113, 115), -7.5, 5.5
KNOB_X, KNOB_Z, KNOB_R = 99.5, -18.5, 3.2
BADGE = (103, 115.5, MID_Y + 6, MID_Y + 7.5, -23.5, -13.5)
SIGHT, SIGHT_WORN = (34, 36, 40), (92, 95, 98)
RED, WHITE = (142, 26, 30), (206, 200, 190)
MARKS = ("#.#.##", "#.#.#.", "###.##", "#.#.#.", "#.#.##")     # the badge's white marks, one main cube each


def tint(x, y, z, rgb):
    if any(a <= x < b for a, b in WOOD_X) and orangeness(rgb) > 0.2:
        lum = 0.30 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
        return tuple(int(round((c + (lum - c) * WOOD_DULL) * WOOD_DARK)) for c in rgb)
    if x < 6.5:                                               # the rubber butt plate
        return mul(rgb, 0.6)
    if orangeness(rgb) > 0.45:                                # rust on the muzzle and the magazine
        return mul(rgb, 0.8)
    return scuff(x, y, z, dark_silver(rgb, METAL_LUM), 53, SCUFFS)


def black(x, y, z):
    """The sight's paint: near black, worn light on some of its edges."""
    n = hash01(math.floor(x * 2), math.floor(y * 2), math.floor(z * 2), 61)
    return SIGHT_WORN if n > 0.965 else mul(SIGHT, 0.88 + 0.28 * hash01(math.floor(x), math.floor(y), math.floor(z), 62))


def badge(x, y, z):
    row, col = int((-15.5 - z) // 1.4), int((BADGE[1] - 2.2 - x) // 1.6)      # read from the gun's left: front is on the left
    if 0 <= row < len(MARKS) and 0 <= col < len(MARKS[0]) and MARKS[row][col] == "#":
        return WHITE
    return mul(RED, 0.88 + 0.24 * hash01(math.floor(x), 0, math.floor(z), 63))


def sight(m):
    x0, x1, y0, y1, z0, z1 = BLOCK
    m.box(x0, x1, y0, y1, z0, z1, black, size=1.0)
    m.box(x0 - 0.5, x0 + 5, y0 + 1, y1 - 1, z1, z1 + 1.5, black, size=0.5)         # the rear step
    for a in (0, 5, 10):                                                          # grooves across the top
        m.box(x0 + 6 + a / 2, x0 + 7 + a / 2, y0, y1, z1 - 1, z1, None, size=0.5, carve=True)
    for side in (-1, 1):
        a, b = sorted((MID_Y + side * 6, MID_Y + side * 9.5))
        m.fill(lambda x, y, z: math.hypot(x - KNOB_X, z - KNOB_Z) < KNOB_R and a <= y < b,
               (KNOB_X - 4, KNOB_X + 4, a, b, KNOB_Z - 4, KNOB_Z + 4), black, size=1.0, edge=0.5)
    x0, x1, y0, y1, z0, z1 = FRAME

    def frame(x, y, z):
        if not (x0 <= x < x1 and y0 <= y < y1 and z0 <= z < z1) or (abs(y - MID_Y) > 6.5 and z > z1 - 1.5):
            return False                                                          # the top corners are cut off
        return abs(y - MID_Y) > 6 or z > z1 - 2 or z < z0 + 2.5
    m.fill(frame, (x0, x1, y0, y1, z0, z1), black, size=1.0, edge=0.5)

    def glass(x, y, z):
        r = math.hypot(y - MID_Y, z - GLASS_Z)
        if r > GLASS_R - 1:
            return black(x, y, z)
        return mul((30, 36, 42), 1.0 + 0.5 * max(0.0, (y - MID_Y + z - GLASS_Z) / 9))
    m.cyl(GLASS_X[0], GLASS_X[1], MID_Y, GLASS_Z, GLASS_R, glass, size=1.0, edge=0.25)
    for hy, hz in ((2.0, 0.25), (0.25, 2.0)):                                     # the light cross, standing a hair proud
        m.box(GLASS_X[0] - 0.25, GLASS_X[1] + 0.25, 1 - hy, 1 + hy, GLASS_Z - hz, GLASS_Z + hz, (150, 158, 160), size=0.25)
    x0, x1, y0, y1, z0, z1 = BADGE
    m.fill(lambda x, y, z: not (min(x - x0, x1 - x) + min(z - z0, z1 - z) < 1.6), BADGE, badge, size=0.5, edge=0.25)


def build():
    g, m = load(NAME, "battle_rifle", LENGTH_M, tint=tint)
    bore(m, BORE_X0, MUZZLE_X, MID_Y, BARREL_Z, BORE_R)
    x0, x1, y0, y1, z0, z1 = BOLT
    set_part(m, lambda x, y, z: x0 <= x < x1 and y0 <= y < y1 and z0 <= z < z1, "bolt")
    for c, v in cells_in(m, (x1 - 12, x1 + 1, y1 - 1, y1 + 1.5, z0, z1)):         # what the bolt uncovers
        if v[2] == "body":
            v[0] = mul(v[0], 0.35)

    def box_part(box, part):
        a0, a1, b0, b1, c0, c1 = box
        set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, part)
    box_part(TRIGGER, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    set_part(m, lambda x, y, z: MAG[0] <= x < MAG[1] and MAG[2] <= z < MAG[3], "mag")
    cut_scratches(m, 91, CUTS, parts={"body", "grip", "mag"})
    m.part = "body"
    sight(m)
    flashes(m, MUZZLE_X, BARREL_Z, MID_Y, scale=0.8)
    return m
