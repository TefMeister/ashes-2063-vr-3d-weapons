"""The Machine Pistol (the game's Ingram), remade from the game's own pictures (ASH-069): the stock folded over the top, slanted
ribs at the back, a short magazine and the leather hand strap under the muzzle, all as the game draws it. A choice BESIDE the
November one (m2_machine_pistol: stock out, long magazine), which Tefa picked and tuned while wearing it. Master: 3D try 2.
Measured on grid_views.py, main cubes, 0.36 m, the maker's middle is y -1.8: receiver x 12-90, z -27..-48; port on the right
x 43-64, z -31..-28; cocking knob x 31-39 on top; grip x 37-61 down to z -86.5, the magazine's end x 44-61 down to z -98;
trigger x 65-71; strap x 85-95, z -48..-78; threaded muzzle x 98-106, radius 3.2, middle z -36.
- Port on the RIGHT only: the bolt shows in it and runs back with every shot, the knob with it (a little, the folded stock is
  behind it); the maker's dark window on the left is painted over with the flank below it.
- The strap was a hollow half shell on the master: it is built again as a folded loop of leather with a stitched edge. The
  slanted ribs are too shallow for cubes to show: they are painted, a dark groove with a light edge in front of it.
- The magazine is a whole one, most of it in the grip, so the grip is hollow while it is out. One-handed."""
import math

from forge import hash01, mul
from e1_kit import load
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, flashes, scuff, set_part
from meshy_kit import orangeness
from smudge_kit import blocky_steel

NAME = "e1_machine_pistol"
LENGTH_M = 0.36
OWN = ("INGG",)
AXIS_Y, AXIS_Z, BORE_R, BORE_X0, MUZZLE_X = -1.8, -36.1, 1.7, 90, 106
PORT = (44, 63, -31, -28)
BOLT_Y, POCKET_BACK_Y = -7.5, -5
LEFT_WINDOW = (41, 67, 1, 9, -34, -26.8)
FLANK_Y, PLAIN_Z = 5.2, -42.5                       # the left flank's face, and a plain strip of it to copy
KNOB = (30.5, 39.5, -8, 4, -27, -20)
TRIGGER = (65.3, 71.2, -4.5, 1.5, -58.2, -48.4)
GRIP = (36, 62, -87, -48.4)
MAG_IN, MAG_LOW_Z = (46, 59, -5, 2, -87, -58), -86.7
STRAP = (84, 97, -80, -49.2)
STRAP_Y, STRAP_HALF = (-5.5, 2.0), 0.95
STRAP_LINE = ((91.4, -48.6), (93.4, -54), (93.2, -62), (91.7, -69), (90, -75), (88.1, -77.6), (86.3, -75), (86.6, -69),
              (87.8, -62), (89.6, -54), (91, -48.6))                    # (x, z), the loop seen from the side
RIBS = ((20.3, -28.6, 16.5, -35.6), (24.6, -28.6, 20.0, -36), (29.3, -28.6, 24.4, -36), (33.2, -28.6, 29.0, -36),
        (38.0, -28.6, 35.3, -33.4))                                     # x, z of each rib's top and foot
RIB_HALF, RIB_DARK, RIB_LIGHT = 0.75, 0.42, 1.45
METAL_LUM, SCUFFS, CUTS = 94, 0.05, 22
LEATHER, STITCH = (88, 62, 42), (134, 112, 82)

CLASSES = {"ep1": ("Ingram.txt", ["Ingram"])}
RIG = Rig(recoil={"bolt": 10, "knob": 3}, mags={"mag": 42}, trigger="trigger", trigger_back=1.2, kick=0.5)


def along(px, pz, line):
    """How far (px, pz) is from the nearest stretch of the line (a list of points)."""
    best = 99.0
    for (a, b), (c, d) in zip(line, line[1:]):
        t = max(0.0, min(1.0, ((px - a) * (c - a) + (pz - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
        best = min(best, math.hypot(px - a - t * (c - a), pz - b - t * (d - b)))
    return best


def leather(x, y, z):
    edge = min(y - STRAP_Y[0], STRAP_Y[1] - y)
    if 1.0 <= edge < 1.5 and int(math.floor(z)) % 2:
        return STITCH
    return mul(LEATHER, (0.72 if edge < 0.5 else 1.0) * (0.84 + 0.3 * hash01(math.floor(x), math.floor(y), math.floor(z / 2), 142)))


def tint(x, y, z, rgb):
    if orangeness(rgb) > 0.35:                                          # rust
        return mul(rgb, 0.85)
    return scuff(x, y, z, dark_silver(rgb, METAL_LUM), 141, SCUFFS)


def gun(name):
    """The whole gun without its scratches and muzzle fire; e1_silenced_mp.py puts the silencer on the same one."""
    g, m = load(name, "machine_pistol", LENGTH_M, tint=tint)
    for c, v in cells_in(m, LEFT_WINDOW):
        v[0] = g.col(c[0], FLANK_Y, PLAIN_Z + (c[2] % 3.5) - 3.5)
    for c, v in cells_in(m, (12, 41, -12, 9, -37, -28)):
        if abs(c[1] - AXIS_Y) > 4:
            for xa, za, xb, zb in RIBS:
                if along(c[0], c[2], ((xa, za), (xb, zb))) < RIB_HALF:
                    v[0] = mul(v[0], RIB_DARK)
                    break
                if along(c[0] - 1.3, c[2], ((xa, za), (xb, zb))) < 0.5:
                    v[0] = mul(v[0], RIB_LIGHT)
                    break
    for c, v in cells_in(m, (STRAP[0], STRAP[1], -12, 9, STRAP[3], STRAP[3] + 3)):
        if orangeness(v[0]) > 0.2:                                      # what is left of the maker's strap at the ring
            v[0] = mul(LEATHER, 0.8)
    x0, x1, z0, z1 = STRAP
    m.box(x0, x1, -12, 9, z0, z1, None, size=0.25, carve=True)
    m.fill(lambda x, y, z: STRAP_Y[0] <= y <= STRAP_Y[1] and along(x, z, STRAP_LINE) < STRAP_HALF,
           (x0, x1, STRAP_Y[0] - 1, STRAP_Y[1] + 1, z0, z1 + 1), leather, size=0.5, edge=0.25, keep=True)
    x0, x1, z0, z1 = PORT
    m.box(x0, x1, -12, POCKET_BACK_Y, z0, z1, None, size=1.0, carve=True)
    for c, v in cells_in(m, (x0 - 1, x1 + 1, POCKET_BACK_Y - 1, POCKET_BACK_Y + 1, z0 - 1, z1 + 1)):
        v[0] = mul(v[0], 0.35)
    m.part = "bolt"
    m.box(x0, x1, BOLT_Y, POCKET_BACK_Y, z0, z1, blocky_steel(4.0), size=0.5)
    m.part = "body"
    bore(m, BORE_X0, MUZZLE_X, AXIS_Y, AXIS_Z, BORE_R)

    def box_part(box, part, recolour=None):
        a0, a1, b0, b1, c0, c1 = box
        set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, part, recolour=recolour)
    box_part(KNOB, "knob")
    box_part(TRIGGER, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    steel = blocky_steel(4.0)
    box_part(MAG_IN, "mag", lambda x, y, z: mul(steel(x, y, z), 0.8))
    set_part(m, lambda x, y, z: 42 <= x < 63 and z < MAG_LOW_Z, "mag")
    return m


def build():
    m = gun(NAME)
    cut_scratches(m, 151, CUTS, parts={"body", "grip", "mag"})
    flashes(m, MUZZLE_X, AXIS_Z, AXIS_Y, scale=0.6)
    return m
