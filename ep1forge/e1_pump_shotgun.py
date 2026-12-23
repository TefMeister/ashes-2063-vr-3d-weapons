"""The pump-action shotgun (the game's pumpaction), remade from the game's own pictures (ASH-069): a bird's-head wooden grip,
a dark blue cloth wrap and a brass band at the wrist, a smooth receiver, a ribbed barrel and a fat wooden pump. The November
one (tuned with Tefa) has no wrap and no brass; it stays beside this one. Master: 3D try 2. Measured on grid_views.py, main
cubes, 0.67 m: receiver x 44-113, walls at y -8 and +8, z -20..-45.5; brass ring x 110-113.5; barrel round z -28.3, radius
7.5, x 113-197; magazine tube round z -40, radius 6.3; ribbed wood x 114-134; pump x 133-183; trigger x 48-53.
Tefa's rules for the pump-action are kept: the port on the right only with a shell guard that slides back with the pump,
dark silver metal with small scuffs, wood darker and duller, the barrel bored, no hands."""
import math

from forge import hash01, mul
from e1_kit import load, shade
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, fill_box, flashes, scuff, set_part
from meshy_kit import big_shell
from sharp_kit import noise
from smudge_kit import blocky_steel

NAME = "e1_pump_shotgun"
LENGTH_M = 0.67
BARREL_Z, BARREL_R, BORE_R, BORE_X0, MUZZLE_X = -28.3, 7.6, 4.3, 113, 197.2
TUBE_Z, TUBE_R = -40.0, 6.4
PUMP_X, PUMP_TOP_Z = (133, 183.5), -30.5
RIBS_X, RIBS_TOP_Z = (113.5, 140), -31.8  # they run on under the pump's scooped back end
RING_X = (109.7, 114)
STROKE = 19                              # the pump stops just short of the brass ring
PORT = (71, 91, -34, -29)                # x0, x1, z0, z1
WALL_Y, POCKET_BACK_Y, GUARD_Y = -8, -5, -7
LEFT_PORT = (69, 108, 4, 8, -36, -24)    # the maker made the port and its groove on the left as well: filled up
PLAIN_X = 65                             # the plain receiver behind the port: its shape covers the left one
KNOB = (37.5, 45, -4, 4, -31.8, -26)     # a knob on the wrist the maker made up
GUARD_TOP_Z = -45.8
TRIGGER = (48, 53.5, -2.5, 2.5, -54, -46)
GRIP = (0, 34, -75, -34)
METAL_LUM, SCUFFS, CUTS = 144, 0.07, 36
STEEL = (144, 143, 153)                  # the maker's plain receiver, for what is filled up
WOOD, GRIP_LUM, PUMP_LUM = (80, 49, 31), 80, 92
CLOTH, CLOTH_LUM = (30, 37, 60), 29
BRASS, BRASS_LUM = (104, 82, 42), 148

CLASSES = {"ep1": ("Shotgun.txt", ["pumpaction"])}
RIG = Rig(cycle={"pump": STROKE, "bolt": STROKE}, trigger="trigger", trigger_back=1.5,
          rounds={"shell": (0.0, 0.0, -14.0)}, cycle_in_reload=True)


def wrist(x, z):
    """What the slanted wrist is made of: wood, then the cloth wrap, the brass band, then the receiver (None)."""
    if x > 47.5 or z > -31 and x > 44 or x > 38.5 and z < GUARD_TOP_Z:
        return None
    t = max(0.0, min(1.0, (-34.0 - z) / 14.0))
    if x < 30.5 + 4.5 * t:
        return "wood"
    if x < 40.0 + 4.5 * t:
        return "cloth"
    return "brass" if x < 45.0 + 2.5 * t else None


def in_pump(x, y, z):
    return (PUMP_X[0] <= x < PUMP_X[1] and z < PUMP_TOP_Z and math.hypot(y, z - BARREL_Z) >= BARREL_R
            and math.hypot(y, z - TUBE_Z) >= TUBE_R)


def tint(x, y, z, rgb):
    what = wrist(x, z)
    if what == "wood":
        return shade(rgb, WOOD, GRIP_LUM)
    if what == "cloth":
        fold = 0.82 + 0.3 * hash01(math.floor((x * 0.95 + z * 0.3) / 1.6), 7, 7, 201)      # its turns, as stripes
        return mul(shade(rgb, CLOTH, CLOTH_LUM, 0.8, 1.25), fold)
    ribs = RIBS_X[0] <= x < RIBS_X[1] and z < RIBS_TOP_Z and math.hypot(y, z - BARREL_Z) >= BARREL_R
    if what == "brass" or RING_X[0] <= x < RING_X[1] and z < -21.5:
        return shade(rgb, BRASS, BRASS_LUM if what is None else 70, 0.6, 1.2)
    if in_pump(x, y, z) or ribs:
        return shade(rgb, WOOD, PUMP_LUM)
    return scuff(x, y, z, dark_silver(rgb, METAL_LUM), 203, SCUFFS)


def clean(x, y, z):
    """Plain worn steel, for what is filled up or was hidden."""
    k = 0.86 + 0.3 * noise(x, y, z, 207, 6.0)
    return scuff(x, y, z, dark_silver(tuple(c * k for c in STEEL), METAL_LUM), 203, SCUFFS)


def build():
    g, m = load(NAME, "pump_shotgun", LENGTH_M, tint=tint)
    a0, a1, b0, b1, c0, c1 = KNOB
    m.box(a0, a1, b0, b1, c0, c1, None, size=0.25, carve=True)

    def outside(x, y, z):
        return not g.inside(PLAIN_X + 0.5, y + 0.5, z + 0.5)
    fill_box(m, LEFT_PORT, clean, keep_open=outside)
    x0, x1, y0, y1, z0, z1 = LEFT_PORT
    for c, v in cells_in(m, (x0, x1, 0, y1 + 1, z0, z1)):
        v[0] = clean(*c)
    # the right port: a pocket with the shell guard in it, a lid over the channel behind the guard
    x0, x1, z0, z1 = PORT
    fill_box(m, (x0 - 1, x1 + 1, WALL_Y, POCKET_BACK_Y + 1, z0 - 1, z1 + 1), clean, keep_open=outside)
    for c, v in cells_in(m, (x0 - 2, x1 + 2, WALL_Y - 2, POCKET_BACK_Y + 1, z0 - 2, z1 + 2)):
        v[0] = clean(*c)
    m.box(x0, x1, WALL_Y - 2, POCKET_BACK_Y, z0, z1, None, size=1.0, carve=True)
    fill_box(m, (x0, x1, GUARD_Y + 1, POCKET_BACK_Y, z1 - 1, z1), clean)
    m.part = "bolt"
    m.box(x0, x1, GUARD_Y, GUARD_Y + 1, z0, z1, blocky_steel(4.0), size=1.0)
    m.part = "body"

    bore(m, BORE_X0, MUZZLE_X, 0.0, BARREL_Z, BORE_R)

    # the magazine tube's core stays on the body when the pump slides back over it
    set_part(m, in_pump, "pump")
    for c, v in cells_in(m, (RIBS_X[1], PUMP_X[1], -9, 9, -50, PUMP_TOP_Z)):
        if v[2] == "body":
            v[0] = clean(*c)
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    cut_scratches(m, 205, CUTS, sides=("+y", "-y", "+z"), parts={"body", "pump", "grip"})
    big_shell(m, "shell", 62.0, 0.0, -47.0, 1.0)
    flashes(m, MUZZLE_X, BARREL_Z, 0.0, scale=0.7)
    return m
