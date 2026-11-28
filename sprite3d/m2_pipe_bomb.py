"""The pipe bomb, Meshy 2026-11-27, in the cube look. A forge design (m2_kit.py). A taped pipe with end caps, wires
and a detonator box on top; nothing on it moves; held round its middle. All three episodes.
- The wires (Tefa 2026-11-28: "the wires on it coloured red and yellow, properly connected - there is a wire that has
  a gap in it"): Meshy's brown wires are broken in places and too close in colour to the rusty pipe to pick out, so
  their raised parts come off (above the tape, z -23 and up, between the caps, outside the detonator box) and two
  clean wires one cube thick are laid instead: red from the left cap over the tape up into the box's left side,
  yellow from the box's right side down to the right cap. Each touches what it joins at both ends.
"""
import math

from forge import hash01
from m2_anim import Rig
from m2_kit import cut_scratches, load, set_part

NAME = "m2_pipe_bomb"
FILE = "pipe bomb"
LENGTH_M = 0.28
GRIP_X = (28, 56)
RED = (150, 32, 26)
YELLOW = (196, 164, 42)
WIRE_WOBBLE = 0.10                       # each cube a little lighter or darker
# Meshy's raised wire parts, taken off (x0, x1, y0, y1, z0, z1): left of the box above the tape, right of it above
# the pipe (the box is x 46-62, the caps end at x 7 and start at x 74)
OLD_WIRES = [(8, 46, -9, 9, -23, -17), (64, 74, -9, 9, -25, -17)]
# the new wires: (y, [(x, z), ...]) a path of whole cubes through these points (z is the cube row; the pipe's top
# cube row is -26, the tape's -25, the box's sides go up from -24)
WIRES = [(1, [(7, -25), (17, -25), (21, -24), (28, -24), (36, -22), (42, -21), (46, -21)], RED),
         (-1, [(63, -21), (65, -22), (68, -24), (70, -25), (74, -25)], YELLOW)]

CLASSES = {"ep1": ("pipebomb.txt", ["pipebomb"]), "afterglow": ("pipebomb.txt", ["pipebomb"]),
           "hardreset": ("pipebomb.txt", ["pipebomb"])}
RIG = Rig(trigger=None, flashes=[], kick=0.0)


def wire(c, base):
    k = 1 + WIRE_WOBBLE * (2 * hash01(math.floor(c[0]), math.floor(c[1]), math.floor(c[2]), 17) - 1)
    return tuple(min(255, int(round(ch * k))) for ch in base)


def path_cells(points):
    """Whole cubes (x, z) along a path, face to face (a diagonal step gets the corner cube too)."""
    cells = []
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        n = int(max(abs(x1 - x0), abs(z1 - z0)) * 4) + 1
        for i in range(n + 1):
            c = (math.floor(x0 + (x1 - x0) * i / n), math.floor(z0 + (z1 - z0) * i / n))
            if cells and c == cells[-1]:
                continue
            if cells and c[0] != cells[-1][0] and c[1] != cells[-1][1]:
                cells.append((c[0], cells[-1][1]))
            cells.append(c)
    return cells


def build():
    g, m = load(NAME, FILE, LENGTH_M)
    for box in OLD_WIRES:
        m.box(*box, None, size=0.25, carve=True)
    for y, points, base in WIRES:
        for x, z in path_cells(points):
            m.put(x, y, z, wire((x, y, z), base))
    set_part(m, lambda x, y, z: GRIP_X[0] <= x < GRIP_X[1], "grip")
    cut_scratches(m, 111, 14, sides=("+y", "-y", "+z", "-z"))
    return m
