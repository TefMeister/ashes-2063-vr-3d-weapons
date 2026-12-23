"""The pipe bomb (the game's pipebomb), remade from the game's own pictures (ASH-069): a grey pipe with taped bands, a detonator
box at one end with a red lamp and a black knob, and a wire hook over it. The November one is a rusty pipe with a radiation
label and no hook or lamp. Master: 3D try 1. Measured on grid_views.py, main cubes, 0.30 m: pipe round z -44, radius 8.3,
x 4-57; tape bands x 18-23 and 53-57; box x 57-72, y -9..9, z -35..-53.5; lamp x 53-58, z -31..-27.5 on a yellow ring; knob
x 63-70, z -25..-22; hook to x 88, z -17. Nothing on it moves; it is held round the pipe between the bands.
Tefa's rule for the wires is kept (2026-11-28): one red, one yellow, each touching what it joins at both ends."""
import math

from forge import hash01, mul
from e1_kit import load, shade
from m2_anim import Rig
from m2_kit import cut_scratches, dark_silver, scuff, set_part

NAME = "e1_pipe_bomb"
LENGTH_M = 0.30
GRIP_X = (24, 51)
BANDS = ((17.6, 23.2), (52.4, 57.2))
PIPE_X, PIPE_Z, PIPE_R = (4, 57.2), -44.2, 9.2
STRIPES = ((23.2, 24.4), (50.0, 51.2))              # the game's thin dark red rings beside the tape
LAMP = (52, 60, -4, 4, -31.2, -27)                  # x0, x1, y0, y1, z0, z1
KNOB = (62.5, 70.5, -25.2, -21.5)                   # x0, x1, z0, z1
SCUFFS, CUTS = 0.07, 16
TAPE, TAPE_LUM = (36, 36, 38), 40
RUST, RED, RED_LUM, YELLOW, YELLOW_LUM = (92, 56, 38), (158, 22, 18), 75, (150, 122, 40), 170
MAROON, BLACK, GREENISH = (82, 32, 34), (38, 38, 44), (0.96, 1.03, 0.95)
WIRE_RED, WIRE_YELLOW = (150, 32, 26), (190, 158, 44)
# each wire: colour, (x0, x1, y) runs of whole cubes on top of the pipe; a jog shares its corner cube
WIRE_Z, WIRES = -36, ((WIRE_RED, ((21, 36, 1), (36, 53, 2))), (WIRE_YELLOW, ((21, 30, -2), (30, 44, -3), (44, 53, -2))))
STEEL_LUM = 158

CLASSES = {"ep1": ("pipebomb.txt", ["pipebomb"])}
RIG = Rig(trigger=None, flashes=[], kick=0.0)


def tint(x, y, z, rgb):
    r, g, b = rgb
    on_pipe = PIPE_X[0] <= x < PIPE_X[1] and math.hypot(y, z - PIPE_Z) < PIPE_R
    if LAMP[0] <= x < LAMP[1] and LAMP[2] <= y < LAMP[3] and z >= LAMP[4]:
        return shade(rgb, RED, RED_LUM, 0.65, 1.35)
    if g > 1.5 * b and r > 90:
        return shade(rgb, YELLOW, YELLOW_LUM, 0.6, 1.2)
    if KNOB[0] <= x < KNOB[1] and z >= KNOB[2] and z < KNOB[3]:
        return shade(rgb, BLACK, 45, 0.7, 1.4)
    if on_pipe and any(a <= x < c for a, c in BANDS):
        return shade(rgb, TAPE, TAPE_LUM, 0.75, 1.3)
    if on_pipe and any(a <= x < c for a, c in STRIPES):
        return mul(MAROON, 0.85 + 0.3 * hash01(math.floor(x), math.floor(y), math.floor(z), 261))
    if r > 1.3 * b:
        return mul(RUST, 0.7 + 0.5 * hash01(math.floor(x), math.floor(y), math.floor(z), 263))
    steel = scuff(x, y, z, dark_silver(rgb, STEEL_LUM), 265, SCUFFS)
    return tuple(int(min(255, c * k * 1.12)) for c, k in zip(steel, GREENISH)) if on_pipe else steel


def build():
    g, m = load(NAME, "pipe_bomb", LENGTH_M, tint=tint)
    for colour, runs in WIRES:
        cells = set()
        for (x0, x1, y), after in zip(runs, runs[1:] + (None,)):
            cells |= {(x, y) for x in range(x0, x1)}
            if after:
                cells.add((x1 - 1, after[2]))
        for x, y in cells:
            m.put(x, y, WIRE_Z, mul(colour, 0.9 + 0.2 * hash01(x, y, 0, 267)))
    set_part(m, lambda x, y, z: GRIP_X[0] <= x < GRIP_X[1], "grip")
    cut_scratches(m, 269, CUTS, sides=("+y", "-y", "+z", "-z"))
    return m
