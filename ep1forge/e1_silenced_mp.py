"""The Silenced Machine Pistol (the game's Ingram2): e1_machine_pistol with the game's two-stage silencer on its thread, a fat
one at the gun and a slimmer one in front, in worn blue-green steel (ASH-069). Built from cubes, read off the game's icon and
its inspect frame (ING2S0). A choice beside the November one (m2_silenced_mp). Bored through; a small flash at its end."""
import math

from forge import hash01, mul
import e1_machine_pistol as MP                     # first: it sets up where the other kits are found
from m2_anim import Rig
from m2_kit import bore, cut_scratches, flashes, scuff
from sharp_kit import noise

NAME = "e1_silenced_mp"
OWN = MP.OWN
STAGES = ((95.5, 98.5, 5.6), (98.5, 140, 7.8), (140, 142, 6.9), (142, 174, 5.9))      # x from, x to, radius
END_X, BORE_R = 174, 2.0
GROOVES = (101, 137, 171)                          # a dark ring cut round each, one cube wide
STEEL, SEED = (44, 54, 57), 161                    # the game's blue-green black

CLASSES = {"ep1": ("Ingram.txt", ["Ingram2"])}
RIG = Rig(recoil={"bolt": 10, "knob": 3}, mags={"mag": 42}, trigger="trigger", trigger_back=1.2, kick=0.5)


def can(x, y, z):
    """Turned steel: long soft streaks along the tube, a lighter band where the light catches it, worn scuffs."""
    turn = math.atan2(z - MP.AXIS_Z, y - MP.AXIS_Y)
    shine = 1.0 + 0.22 * max(0.0, math.cos(2 * (turn - 2.0)))
    streak = 0.82 + 0.36 * noise(x * 0.25, 6 * math.cos(turn), 6 * math.sin(turn), SEED, 2.0)
    if any(a <= x < a + 1 for a in GROOVES):
        return mul(STEEL, 0.45)
    return scuff(x, y, z, mul(STEEL, shine * streak * (0.95 + 0.1 * hash01(math.floor(x), math.floor(y), math.floor(z), SEED))),
                 SEED + 1, 0.05)


def build():
    m = MP.gun(NAME)
    m.part = "body"
    for x0, x1, r in STAGES:
        m.cyl(x0, x1, MP.AXIS_Y, MP.AXIS_Z, r, can, size=1.0, edge=0.5)
    bore(m, STAGES[1][0], END_X, MP.AXIS_Y, MP.AXIS_Z, BORE_R)
    cut_scratches(m, 171, MP.CUTS + 6, parts={"body", "grip", "mag"})
    flashes(m, END_X, MP.AXIS_Z, MP.AXIS_Y, scale=0.25)
    return m
