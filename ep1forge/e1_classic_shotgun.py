"""The Classic Shotgun (the game's pumpaction2, the pump-action's upgrade), remade from the game's own pictures (ASH-069):
a bird's-head walnut grip, a smooth near-black receiver, a ribbed wooden pump and a brass cap. Replaces the November one
(a rifle stock and a white muzzle: another gun). Measured on grid_views.py, main cubes, 0.67 m like the pump-action:
receiver x 36-101, its walls at y -7 and +7; barrel axis z -26.3, outside radius 5.2, x 101-197; magazine tube axis z -38.8,
radius 5; pump x 120-171; brass cap x 171-187; trigger x 45-51 in its guard.
Tefa's rules for the pump-action are kept: the port on the right only with a shell guard that slides back with the pump,
dark silver metal with small scuffs, wood darker and duller, the barrel bored through, no hands."""
import math

from forge import hash01, mul
from e1_kit import load
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, fill_box, flashes, scuff, set_part
from meshy_kit import big_shell, orangeness
from smudge_kit import blocky_steel

NAME = "e1_classic_shotgun"
LENGTH_M = 0.67
BARREL_Z, BORE_R, BORE_X0, MUZZLE_X = -26.3, 2.9, 101, 197.2
TUBE_Z, TUBE_R = -38.8, 4.9
PUMP_X, PUMP_TOP_Z = (120, 171.5), -31.6
STROKE = 19                              # the pump stops short of the receiver
PORT = (71, 90, -30, -23)                # x0, x1, z0, z1
WALL_Y, POCKET_BACK_Y, GUARD_Y = -7, -4, -6
LEFT_PORT = (68, 93, 0, 9, -32, -22)     # where the maker painted the port on the left as well
PLAIN_X = 60                             # the plain receiver behind the port: its colour covers the left one
STUB = (45, 52, -3, 3, -23.4, -18)       # a pin on top the maker made up
TRIGGER = (44.5, 52, -2.5, 2.5, -53.5, -46)
GRIP = (0, 34, -75, -34)
CAP_X = (171.5, 190)                     # the brass cap keeps its own colour
METAL_LUM = 66
SCUFFS, CUTS = 0.07, 36
WOOD_MEAN, WOOD_DULL, WOOD_DARK = (112, 66, 40), 0.25, 0.80

CLASSES = {"ep1": ("Shotgun.txt", ["pumpaction2"])}
RIG = Rig(cycle={"pump": STROKE, "bolt": STROKE}, trigger="trigger", trigger_back=1.5,
          rounds={"shell": (0.0, 0.0, -14.0)}, cycle_in_reload=True)


def grip_edge(z):
    """Where the wooden grip ends and the receiver starts: a slanted line from (36, -30) to (41, -43)."""
    return 36 + (min(-30.0, max(-43.0, z)) + 30) * (-5.0 / 13.0) if z < -30 else -999


def in_pump(x, y, z):
    return PUMP_X[0] <= x < PUMP_X[1] and z < PUMP_TOP_Z and math.hypot(y, z - TUBE_Z) >= TUBE_R


def tint(x, y, z, rgb):
    if x < grip_edge(z) or in_pump(x, y, z):
        if orangeness(rgb) <= 0.3 or x < 20 and rgb[1] > 0.72 * rgb[0]:      # grey, or the pale butt cap: the wood's own colour
            k = 0.92 + 0.16 * hash01(math.floor(x), math.floor(y), math.floor(z), 41)
            rgb = tuple(c * k for c in WOOD_MEAN)
        lum = 0.30 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
        return tuple(int(round((c + (lum - c) * WOOD_DULL) * WOOD_DARK)) for c in rgb)
    if CAP_X[0] <= x < CAP_X[1] and z < PUMP_TOP_Z - 1:
        return mul(rgb, 0.8)
    return scuff(x, y, z, dark_silver(rgb, METAL_LUM), 31, SCUFFS)


def build():
    g, m = load(NAME, "classic_shotgun", LENGTH_M, tint=tint)
    a0, a1, b0, b1, c0, c1 = STUB
    m.box(a0, a1, b0, b1, c0, c1, None, size=0.25, carve=True)

    def clean(x, y, z):
        return g.col(PLAIN_X + (x % 5), y, z)
    for c, v in cells_in(m, LEFT_PORT):
        v[0] = clean(*c)
    # the right port: a pocket with the shell guard in it, a lid over the channel behind the guard
    x0, x1, z0, z1 = PORT
    fill_box(m, (x0 - 1, x1 + 1, WALL_Y, POCKET_BACK_Y + 1, z0 - 1, z1 + 1), clean,
             keep_open=lambda x, y, z: not g.inside(PLAIN_X + 0.5, y + 0.5, z + 0.5))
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
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    cut_scratches(m, 83, CUTS, sides=("+y", "-y", "+z"), parts={"body", "pump", "grip"})
    big_shell(m, "shell", 62.0, 0.0, -47.0, 1.0)
    flashes(m, MUZZLE_X, BARREL_Z, 0.0, scale=0.6)
    return m
