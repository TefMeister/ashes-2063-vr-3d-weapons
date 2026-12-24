"""The Michonne Ultra (the game's Ingram3), remade from the game's own pictures (ASH-069): the machine pistol in riveted black
plates with its wire stock folded over the top, a canvas strap loop under the front and a fat two-stage silencer. Replaces the
November one (another submachine gun without a silencer). Master: 3D try 2. Measured on grid_views.py, main cubes, 0.50 m: that
makes its receiver as high and wide as the Machine Pistol's (23 x 15 cubes), so the family is one size.
Receiver x 3-69 z -23.5..-46; grip x 3-26 down to z -87, its magazine x 11-21.5 down to z -95; trigger x 28.5-34.5; strap
x 47-54 down to z -82; silencer rings x 70-74.5 and 118-123.5, its tube between them radius 9.8 round z -32.7; the tip
x 123-147, radius 6.7, bored radius 2.
- Port on the RIGHT only, a pocket with the bolt in it that runs back with the knob; the maker's own windows (the same on
  both sides) are filled and painted like the flank below them.
- The strap is thinner than a cube on the master and broke up: it is built again along the same curve, two cubes thick.
- The block on top is the cocking knob and runs back with every shot; the magazine is a whole one, most of it in the grip,
  so the grip is hollow while it is out; the trigger moves. One-handed, like every machine pistol."""
import math

from forge import hash01, mul
from e1_kit import load
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, fill_box, flashes, scuff, set_part
from meshy_kit import orangeness
from smudge_kit import blocky_steel

NAME = "e1_michonne_ultra"
LENGTH_M = 0.50
OWN = ("INGG",)
AXIS_Y, AXIS_Z = 0.0, -32.9
BORE_R, BORE_X0, MUZZLE_X = 2.0, 72, 147.3
CAN_X0 = 69.5                             # from here on it is the silencer: its own colours
CAN_DARK = 0.62                           # the maker's pale paint, toned down to the game's grey-green
KNOB = (38.5, 43.5, -4, 4, -23.3, -18)
TRIGGER = (28, 35.5, -2.5, 2.5, -55, -46.2)
GRIP = (0, 27, -88, -46.2)
MAG_IN = (12, 20, -2, 2, -86, -56)        # the magazine inside the grip
STRAP = (46, 55, -84, -47)                # x0, x1, z0, z1
STRAP_X, STRAP_HALF = (47, 54), 0.85
STRAP_LINE = ((-4, -46), (-3.6, -52), (-2.2, -58), (-1.2, -66), (-1, -74), (0.5, -78.5), (4, -80.2), (8.5, -81), (12, -79),
              (13, -75), (11.2, -69), (8.8, -63), (7.2, -57), (5.4, -52), (4, -46))      # (y, z), read off the slices
CANVAS = (62, 57, 47)
PORT = (24, 38, -31, -26)
WALL_Y, BOLT_Y, POCKET_BACK_Y = -6.2, -5, -3
WINDOWS = ((24, 39, -31, -26), (21, 30, -36, -30))
FLANK_Y, PLAIN_Z = 6.0, -41.5             # the left flank's face, and a plain strip of it to copy
METAL_LUM, BLACK = 68, 0.85               # darker than the dark silver of the other guns: the game draws it black
SCUFFS, CUTS = 0.05, 24

CLASSES = {"ep1": ("Ingram.txt", ["Ingram3"])}
RIG = Rig(recoil={"bolt": 10, "knob": 10}, mags={"mag": 42}, trigger="trigger", trigger_back=1.2, kick=0.6)


def is_mag(x, y, z):
    """Inside the grip, or below the grip's slanted edge: (4, -82) to (20, -87)."""
    a0, a1, b0, b1, c0, c1 = MAG_IN
    return (a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1) or (9 <= x < 24 and z < -82.2 - 0.3125 * (x - 4))


def on_strap(x, y, z):
    for (a, b), (c, d) in zip(STRAP_LINE, STRAP_LINE[1:]):
        t = max(0.0, min(1.0, ((y - a) * (c - a) + (z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
        if math.hypot(y - a - t * (c - a), z - b - t * (d - b)) < STRAP_HALF:
            return True
    return False


def weave(x, y, z):
    rib = 0.88 if int(math.floor(z)) % 2 else 1.0         # the webbing's cross threads, its edges a little darker
    edge = 0.8 if x < STRAP_X[0] + 1 or x > STRAP_X[1] - 1 else 1.0
    return mul(CANVAS, rib * edge * (0.94 + 0.12 * hash01(math.floor(x), math.floor(y), math.floor(z), 5)))


def tint(x, y, z, rgb):
    if x >= CAN_X0:
        return mul(rgb, CAN_DARK)
    if orangeness(rgb) > 0.35:                            # the rust on the stock and the sights
        return mul(rgb, 0.9)
    return scuff(x, y, z, mul(dark_silver(rgb, METAL_LUM), BLACK), 37, SCUFFS)


def build():
    g, m = load(NAME, "michonne_ultra", LENGTH_M, tint=tint)

    def flank(x, y, z):
        return g.col(x, math.copysign(FLANK_Y + 0.3, y), PLAIN_Z + (z % 3.5) - 3.5)
    for x0, x1, z0, z1 in WINDOWS:
        for box in ((x0, x1, 2, 9, z0, z1), (x0, x1, -9, -2, z0, z1)):
            fill_box(m, box, flank, keep_open=lambda x, y, z: not -FLANK_Y <= y < FLANK_Y)
            for c, v in cells_in(m, box):
                v[0] = flank(*c)
    x0, x1, z0, z1 = PORT
    m.box(x0, x1, WALL_Y - 3, POCKET_BACK_Y, z0, z1, None, size=1.0, carve=True)
    for c, v in cells_in(m, (x0 - 1, x1 + 1, POCKET_BACK_Y - 1, POCKET_BACK_Y + 1, z0 - 1, z1 + 1)):
        v[0] = mul(v[0], 0.35)
    m.part = "bolt"
    m.box(x0, x1, BOLT_Y, POCKET_BACK_Y, z0, z1, blocky_steel(4.0), size=1.0)
    m.part = "body"

    x0, x1, z0, z1 = STRAP
    m.box(x0, x1, -8, 16, z0, z1, None, size=0.25, carve=True)
    m.fill(lambda x, y, z: STRAP_X[0] <= x <= STRAP_X[1] and on_strap(x, y, z),
           (STRAP_X[0], STRAP_X[1], -6, 15, -83, -46), weave, size=1.0, edge=0.5, keep=True)
    bore(m, BORE_X0, MUZZLE_X, AXIS_Y, AXIS_Z, BORE_R)

    def box_part(box, part):
        a0, a1, b0, b1, c0, c1 = box
        set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, part)
    box_part(KNOB, "knob")
    box_part(TRIGGER, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    steel = blocky_steel(4.0)
    set_part(m, is_mag, "mag", recolour=lambda x, y, z: mul(steel(x, y, z), 0.8))
    cut_scratches(m, 71, CUTS, parts={"body", "grip", "mag"})
    flashes(m, MUZZLE_X, AXIS_Z, AXIS_Y, scale=0.3)       # silenced: a small flash
    return m
