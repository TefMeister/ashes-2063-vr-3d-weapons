"""The Master Blaster flamethrower (the game's NapalmGun), remade from the game's own pictures (ASH-069): a dark wooden block in
steel plates over a copper tank, a red valve wheel on the LEFT and a pressure gauge on the RIGHT that faces the player, as in
the game's in-hand picture. Replaces the November one (a rifle with a tank, no wheel, no gauge). Master: 3D try 2 through
flamethrower_master.py. Measured on grid_views.py, main cubes, 0.88 m: receiver x 12-62; block x 62-159, z -34..-69,
y -10..10; barrel round z -53.5, radius 8.7, to x 259; tank round z -95, radius 23, x 74-165; grip x 11-39, z -67..-107;
trigger x 41-48; wheel round x 119 z -57.5, y 15-21.
- The gauge is built from cubes (the maker's was a ball looking sideways): brass rim, marks from green to red, a red needle.
- Colours by hand: the maker's tank was pink; it is copper now. The nozzle is bored; the trigger moves; two hands."""
import math

from forge import hash01, mul
from e1_kit import load, shade
from m2_anim import Rig
from m2_kit import bore, cut_scratches, dark_silver, flashes, scuff, set_part
from sharp_kit import noise

NAME = "e1_flamethrower"
LENGTH_M = 0.88
AXIS_Z, BORE_R, BORE_X0, MUZZLE_X = -53.5, 6.0, 200, 258.8
OLD_GAUGE = (32, 60.5, -4, 17, -44.8, -16)
TRIGGER = (40.5, 48.6, -3, 3, -84, -70.5)
GRIP = (10.5, 40, -105.8, -67)
WHEEL = (105, 133, 14.6, -72, -43)                  # x0, x1, farther out than y, z0, z1
WHEEL_AT, WHEEL_TURN = (119.2, 17.5, -57.5), 72.0      # its axle; one of its five spokes on
STEM = (119.2, -57.5, 1.8, 10, 18)                  # x, z, radius, y from, y to
GAUGE_Y, GAUGE_Z, GAUGE_R, FACE_R = -9.5, -33.5, 9.0, 7.6
GAUGE_X = (47.0, 48.0, 52.5)                        # the rim's front edge, the face, the back
PIPE = (50.5, -7.5, 1.7, -46.5, -41)                # x, y, radius, z from, z to
METAL_LUM, SCUFFS, CUTS = 72, 0.05, 38
RED, RED_LUM = (128, 24, 16), 75
COPPER, COPPER_LUM = (124, 68, 41), 125
BANDS, TANK_Z = ((84.5, 91), (149, 156)), -72        # the two steel bands round the tank
WOOD, WOOD_LUM = (52, 37, 26), 41
HANDLE, HANDLE_LUM = (54, 34, 27), 33
RUBBER = (33, 34, 37)
BRASS, WHITE, BLACK = (140, 108, 46), (192, 187, 170), (24, 24, 26)
SCALE = ((150, 232, (52, 104, 48)), (75, 150, (176, 150, 40)), (-52, 75, (150, 30, 22)))      # degrees, colour of the arc
NEEDLE_AT = 38                                      # degrees: 0 = the player's right, 90 = up

CLASSES = {"ep1": ("MBlaster.txt", ["NapalmGun"])}
RIG = Rig(open_hinge={"valve": (WHEEL_TURN, WHEEL_AT, 0)}, trigger="trigger", trigger_back=1.5, kick=0.3)


def tint(x, y, z, rgb):
    r, g, b = rgb
    warm = r > 1.22 * g
    if warm and WHEEL[0] <= x < WHEEL[1] and y > WHEEL[2] and WHEEL[3] <= z < WHEEL[4]:
        return shade(rgb, RED, RED_LUM)
    if warm and 72 <= x < 95 and z > -37:
        return shade(rgb, RED, 110)
    band = z < TANK_Z and any(a <= x < b for a, b in BANDS)
    if warm and 72 <= x < 186 and z < -69 and not band:
        soot = 1.0 - 0.45 * max(0.0, noise(x, y, z, 181, 9.0) - 0.62) / 0.38
        return mul(shade(rgb, COPPER, COPPER_LUM), soot * (0.86 if x > 165 else 1.0))
    if 94 <= x < 150 and z > -69.5 and r > 1.12 * g:
        return shade(rgb, WOOD, WOOD_LUM, 0.6, 1.5)
    if warm and x < 46 and z < -66:
        return shade(rgb, HANDLE, HANDLE_LUM, 0.6, 1.4)
    if band:
        return scuff(x, y, z, shade(rgb, (70, 72, 76), 95, 0.6, 1.2), 187, 0.08)
    if x < 76 and z < -70 or x < 10.5:
        return shade(rgb, RUBBER, 58, 0.7, 1.3)
    steel = dark_silver(rgb, 100 if 218 <= x < 243 else METAL_LUM)
    if 218 <= x < 243:
        steel = mul(steel, 1.3)
    elif x >= 243:                                                     # burnt black
        steel = mul(steel, 0.7)
    return scuff(x, y, z, steel, 183, SCUFFS)


def face(x, y, z):
    """The gauge's face as the player sees it, looking along the gun."""
    u, v = -(y - GAUGE_Y), z - GAUGE_Z
    d, a = math.hypot(u, v), math.degrees(math.atan2(v, u))
    if d < 1.0:
        return BLACK
    n = math.radians(NEEDLE_AT)
    reach, off = u * math.cos(n) + v * math.sin(n), abs(-u * math.sin(n) + v * math.cos(n))
    if -2.0 < reach < 5.6 and off < 0.45:
        return (168, 28, 20)
    turn = a + 360 if a < -90 else a
    if -52 <= turn <= 232:
        if 5.9 < d < 7.0:
            if min((turn + 52) % 28.4, 28.4 - (turn + 52) % 28.4) * math.pi * d / 180 < 0.28:
                return BLACK
            for a0, a1, colour in SCALE:
                if a0 <= turn < a1:
                    return colour
    return mul(WHITE, 0.9 + 0.12 * noise(x, y, z, 185, 2.5))


def brass(x, y, z):
    return mul(BRASS, 0.78 + 0.35 * hash01(math.floor(x), math.floor(y), math.floor(z), 186))


def build():
    g, m = load(NAME, "flamethrower", LENGTH_M, tint=tint)
    set_part(m, lambda x, y, z: y >= WHEEL[2] and math.hypot(x - WHEEL_AT[0], z - WHEEL_AT[2]) < 15.0, "valve")
    x0, x1, y0, y1, z0, z1 = OLD_GAUGE
    m.box(x0, x1, y0, y1, z0, z1, None, size=0.25, carve=True)
    front, plane, back = GAUGE_X
    m.cyl(PIPE[3], PIPE[4], PIPE[0], PIPE[1], PIPE[2], brass, axis="z", size=0.5, edge=0.25)
    m.cyl(plane + 0.5, back, GAUGE_Y, GAUGE_Z, GAUGE_R, brass, size=1.0, edge=0.25)
    m.cyl(front, plane + 0.5, GAUGE_Y, GAUGE_Z, GAUGE_R, brass, hollow=FACE_R, size=0.5, edge=0.25)
    m.cyl(plane, plane + 0.5, GAUGE_Y, GAUGE_Z, FACE_R, face, size=0.25, edge=None)
    m.cyl(STEM[3], STEM[4], STEM[0], STEM[1], STEM[2], lambda x, y, z: dark_silver((80, 80, 86), METAL_LUM), axis="y",
          size=0.5, edge=0.25)
    bore(m, BORE_X0, MUZZLE_X, 0.0, AXIS_Z, BORE_R)
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    cut_scratches(m, 191, CUTS, parts={"body", "grip"})
    flashes(m, MUZZLE_X, AXIS_Z, 0.0, scale=0.9)
    return m
