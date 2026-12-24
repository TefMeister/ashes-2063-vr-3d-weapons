"""The jackhammer that is in the game now (Tefa's Stun Ram, sprite3d/m2_jackhammer.py), modelled again as a clean gun of real
parts (ASH-070; Tefa 2026-12-24: "please use the forge2 on the jackhammer that is in the game right now, and extend the piston
so when operated there is no gap between the tip and the piston base").

    blender -b --factory-startup --python f2_jackhammer.py -- <out folder> [picture size]
    then f2_paint.py (what it has been through: chips, scratches, rust) and f2_to_glb.py (the model file)

Forge2 is presidentkoopa's workshop, used on this PC only and not part of this repo: FORGE2 says where it is, FORGE2_LIBS
where the Python libraries it needs in Blender are. Everything here is measured off Tefa's model on grid_views.py, in main
cubes (3.4 mm): x from the butt to the muzzle, y to the gun's left, z up; C turns them into Forge2's centimetres.

What moves: "chisel" (the head and the whole piston behind it) goes STROKE cubes forward; the piston reaches STROKE plus
HIDDEN cubes back into the engine, so at full stroke its end is still inside the collar. "trigger" is the red throttle."""
import json
import math
import os
import sys

FORGE2 = os.environ.get("FORGE2", "D:/Forge2")
sys.path[:0] = [os.environ.get("FORGE2_LIBS", "D:/forge2-local/py313"), FORGE2]
import numpy as np                                                                  # noqa: E402
from mathutils import Matrix                                                        # noqa: E402
from forge2 import smooth                                                           # noqa: E402

C = 0.34                                            # centimetres in a main cube
STROKE, HIDDEN = 16, 4
AXIS_Y, AXIS_Z, ROD_R = -8.5, -78.8, 8.0            # the piston; Tefa's model leans it a degree down, here it is straight
COLLAR_X0, COLLAR_X1 = 141, 156                     # the black clamp the piston comes out of
HEAD_X = 171
GRIP_Y = -21.0

smooth.MATS.update({                                # linear colour, shine, sharpness, what shows where worn, how easily, mottle
    "ram_red": ((.235, .0130, .0075), .30, .48, (.235, .225, .215), .52, .16),
    "ram_black": ((.0135, .0136, .0142), .34, .46, (.125, .095, .070), .62, .24),
    "tube_black": ((.0105, .0105, .0110), .40, .50, (.150, .098, .062), .80, .40),
    "ram_yellow": ((.44, .25, .012), .20, .40, (.05, .045, .04), .60, .30),
})
smooth.LOOSE = smooth.LOOSE + ("chisel",)           # lit by itself: the piston's hidden half must not come out black


class Ram(smooth.Shop):
    """Forge2's shop taking main cubes, with plates that may lie along any of the three ways."""

    def side(self, part, mat, pts, y0, y1, soft=0.0, edge=.5, corner=0.0, **kw):
        """An outline (x, z) seen from the side, from y0 to y1."""
        return self.plate(part, mat, [(x * C, z * C) for x, z in pts], (y1 - y0) / 2 * C, soft * C, y=(y0 + y1) / 2 * C,
                          edge=edge * C, corner=corner * C if np.isscalar(corner) else [c * C for c in corner], **kw)

    def _turn(self, ob, rows):
        ob.data.transform(Matrix(rows).to_4x4())
        ob.data.update()
        return ob

    def across(self, part, mat, pts, x0, x1, lean=0.0, z_mid=0.0, **kw):
        """An outline (y, z) seen from behind, from x0 to x1. lean: x a cube further forward per cube up."""
        ob = self._turn(self.side(part, mat, pts, -x1, -x0, **kw), ((0, -1, 0), (1, 0, 0), (0, 0, 1)))
        if lean:
            m = Matrix.Identity(4)
            m[0][2], m[0][3] = lean, -lean * z_mid * C
            ob.data.transform(m)
        return ob

    def flat(self, part, mat, pts, z0, z1, **kw):
        """An outline (x, y) seen from above, from z0 to z1."""
        return self._turn(self.side(part, mat, pts, -z1, -z0, **kw), ((1, 0, 0), (0, 0, 1), (0, -1, 0)))

    def block(self, part, mat, x0, x1, y0, y1, z0, z1, edge=.5, turn=None):
        return self.box(part, mat, *(v * C for v in (x0, x1, y0, y1, z0, z1)), edge=edge * C, turn=turn)

    def turned(self, part, mat, prof, at, axis=(1, 0, 0), n=32, edge=.4):
        return self.lathe(part, mat, [(s * C, r * C) for s, r in prof], [v * C for v in at], axis, n, edge * C)

    def bolt(self, part, mat, at, axis, r, deep=1.4, n=6):
        """A hexagon head on a washer."""
        self.turned(part, mat, [(-1, r * 1.12), (deep * .3, r * 1.12), (deep * .3, 0)], at, axis, 16, .15)
        self.screws.append((part, np.array(at) * C, np.array(axis, float) / np.linalg.norm(axis)))
        return self.turned(part, mat, [(0, r * .88), (deep, r * .88), (deep, 0)], at, axis, n, .25)

    def hose(self, part, mat, path, radius, n=16, steps=10, ribs=None, edge=0):
        """A tube along a smooth curve through path (x, y, z). ribs = (how many, how deep in cubes)."""
        P = np.array(path, float)
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        line = []
        for i in range(1, len(Q) - 2):
            a, b, c, d = Q[i - 1:i + 3]
            for t in np.linspace(0, 1, steps, endpoint=False):
                line.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        L = np.array(line + [P[-1]])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
        if ribs:                                        # points enough to show every rib
            s = np.linspace(0, run[-1], ribs[0] * 8 + 1)
            L = np.stack([np.interp(s, run, L[:, k]) for k in range(3)], 1)
            run = s
        T = np.gradient(L, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (0, 1, 0))
        rings = []
        for k in range(len(L)):
            u = u - T[k] * (u @ T[k])
            u /= np.linalg.norm(u)
            w = np.cross(T[k], u)
            r = radius
            if ribs:
                r = radius + ribs[1] * (abs(math.sin(math.pi * ribs[0] * run[k] / run[-1])) ** .5 - .5)
            th = np.arange(n) * 2 * math.pi / n
            rings.append(L[k] + r * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * w))
        vs = np.concatenate(rings) * C
        fs = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(len(L) - 1) for j in range(n)]
        fs += [tuple(range(n))[::-1], tuple(range((len(L) - 1) * n, len(L) * n))]
        return self.add(part, mat, self._mesh(vs, fs), edge)


def ring_of(y0, y1, z0, z1, r):
    """A rounded box outline (y, z), the radius of its corners given to `corner`."""
    return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r


# ------------------------------------------------------------------------------------------------------------ the parts
def rear_handle(s):
    outer = [(0.2, -81.8), (0.2, -73.5), (3, -69.2), (31, -56.2), (37, -55), (67, -55), (67, -68), (55, -68), (55, -98.4), (6.5, -98.4), (3.4, -95.5),
             (2.6, -82)]
    loop = s.side("body", "ram_black", outer, GRIP_Y - 6.2, GRIP_Y + 6.2, soft=2.2, corner=[1, 3, 3, 4, 3, .5, .5, .5, 1, 3, 2, .5])
    s.cut(loop, s.tool(s.side, [(10.2, -79.2), (14, -77.2), (47, -69.8), (46, -87.5), (42.5, -91.3), (14.5, -91.3), (11.4, -88)], GRIP_Y - 20,
                       GRIP_Y + 20, corner=[2.5, 1, 1.5, 2, 1.5, 1.5, 2]))
    top = [(4, -73.5), (5, -70), (31.5, -57.4), (37, -56.2), (47, -56.2), (47, -67.5), (36, -69.8), (14, -75)]
    s.side("body", "rubber", top, GRIP_Y - 7.2, GRIP_Y + 7.2, soft=2.6, corner=[1.5, 2, 3, 3, 1, 1, 2, 1])
    for k in range(9):                                              # ribs across the rubber where the palm lies
        x = 12 + 2.6 * k
        z = -70 + (x - 5) * 12.6 / 26.5
        s.block("body", "rubber", x - .7, x + .7, GRIP_Y - 5, GRIP_Y + 5, z - .8, z + .85, .35, ((0, 1, 0), -25.4))
    for y, n in ((GRIP_Y - 7, -1), (GRIP_Y + 7, 1)):
        s.bolt("body", "steel", (9.2, y, -73.4), (0, n, 0), 1.7, 1.0)
    for y, n in ((GRIP_Y - 6, -1), (GRIP_Y + 6, 1)):
        for x, z, r in ((51.5, -63.2, 1.6), (59, -61.4, 1.9), (10, -94.8, 1.5), (45, -94.8, 1.5)):
            s.bolt("body", "steel", (x, y, z), (0, n, 0), r, 1.0)
    s.side("body", "ram_black", [(52.6, -98.6), (52.6, -56), (55.4, -56), (55.4, -98.6)], GRIP_Y - 8.3, GRIP_Y + 8.3, soft=1, corner=.8)
    # the fuel cap
    s.turned("body", "ram_black", [(-55.6, 8), (-53.4, 8), (-52.8, 7.2), (-52.8, 0)], (52, GRIP_Y, 0), (0, 0, 1), 28)
    cap = [(-53, 5.8), (-50, 5.8), (-49.2, 5), (-49.2, 0)]
    s.turned("body", "ram_black", cap, (52, GRIP_Y, 0), (0, 0, 1), 28)
    for k in range(14):
        a = 2 * math.pi * k / 14
        c, d = math.cos(a), math.sin(a)
        s.rod("body", "ram_black", [(52 + 5.8 * c) * C, (GRIP_Y + 5.8 * d) * C, -52.6 * C], [(52 + 5.8 * c) * C, (GRIP_Y + 5.8 * d) * C, -50 * C], .65 * C, 8, 0)
    s.side("body", "ram_black", [(49, -49.6), (49, -48.4), (55, -48.4), (55, -49.6)], GRIP_Y - 1, GRIP_Y + 1, edge=.4)
    # the throttle under the top bar
    s.side("trigger", "ram_red", [(19.6, -76), (23.6, -80.8), (26.6, -80.8), (37.5, -73), (46.5, -70.6), (46.5, -66), (22, -70)], GRIP_Y - 3.1, GRIP_Y + 3.1,
           soft=1.0, corner=[1, 1.2, 1.2, 3, .3, .3, 1])


def tank(s):
    """The red tank and the black frame arch between the handle and the housing."""
    s.block("body", "ink", 55, 72, GRIP_Y - 6.5, GRIP_Y + 8, -84, -60, .3)
    s.side("body", "ram_red", [(55.5, -97.4), (55.5, -79.4), (71, -79.4), (71, -97.4)], GRIP_Y - 8.6, GRIP_Y + 8, soft=1.6, corner=1.2)
    s.side("body", "ram_red", [(59.4, -95), (59.4, -84), (61.5, -82.4), (70, -82.4), (70, -95)], GRIP_Y - 10.6, GRIP_Y - 7, soft=1.0, corner=1.4)
    s.bolt("body", "steel", (66, GRIP_Y - 10.5, -88.5), (0, -1, 0), 1.7, 1.0)
    s.pipe("body", "ram_black", [(x * C, z * C) for x, z in ((57.2, -78.6), (57.2, -69), (59.5, -65.8), (64, -64.6), (68.5, -66.2), (72, -72.5), (74.4, -80),
                                                          (74.6, -98))], 8.9 * C, 3.6 * C, edge=.6 * C)
    for ob in s.items[-1:]:
        ob[2].data.transform(Matrix.Translation((0, GRIP_Y * C, 0)))
    s.side("body", "ram_black", [(56, -60), (56, -56), (78, -56), (78, -62)], GRIP_Y - 7.6, GRIP_Y + 7.6, soft=1.4, corner=1)
    s.side("body", "ram_red", [(72, -96.5), (72, -84), (66, -58), (69, -55), (74.5, -55), (78, -61.5), (87, -66), (87, -96.5)], GRIP_Y - 7.8, 6,
           soft=1.6, corner=[1, 2, 2, 2, 2, 2, 1, 1])


def housing(s):
    """The black starter housing with the two yellow marks, standing across the engine."""
    lean, mid = .055, -60
    pts, r = ring_of(-18.2, 34.4, -89.6, -28.8, [5, 6, 11, 8])
    s.across("body", "ram_black", pts, 68, 85.5, lean, mid, soft=2.6, corner=r)
    s.across("body", "ram_black", ring_of(-15.4, 31.6, -86.8, -31.6, 0)[0], 66.4, 69, lean, mid, soft=1.0, corner=[4, 5, 9, 6])
    fx = lambda z: 66.4 + lean * (z - mid)                          # the back face at height z
    s.across("body", "ink", ring_of(-9.5, 25, -70.4, -57, 0)[0], 65.9, 67, lean, mid, corner=1.2)
    s.across("body", "ram_black", ring_of(-11, 26.5, -58, -56, 0)[0], 65, 67, lean, mid, corner=.6)
    for k in range(4):                                              # the red fins behind the grille
        z = -60.2 - 2.8 * k
        s.block("body", "ram_red", fx(z) - 1.2, fx(z) + 1, -8.4, 24, z - .75, z + .75, .3)
    s.across("body", "ram_black", ring_of(-11, 30, -85.4, -72.4, 0)[0], 61.8, 67, lean, mid, soft=1.4, corner=2)
    s.across("body", "ram_black", ring_of(-7.5, 26, -83, -75, 0)[0], 60.9, 63, lean, mid, soft=.7, corner=1.4)
    for y, r_ in ((23, 2.1), (-4, 1.6)):
        s.bolt("body", "steel", (60.2, y, -79), (-1, 0, 0), r_, .9)
    for face, x0, x1, flip in (("back", 65.7, 66.9, 1), ("front", 84.9, 86.2, -1)):         # the marks: twice the same, as the game draws them
        for y0 in (15.6, 3.2) if flip > 0 else (3.2, 15.6):
            for a, b, c, d in ((0, 1.7, 2.6, 10.4), (6.7, 8.4, 2.6, 10.4), (0, 8.4, 9, 10.4), (1.2, 7.2, 6.8, 7.8), (1.2, 7.2, 4.6, 5.6), (-1.2, 9.6, 2, 3.5),
                               (.2, 2.2, -.2, 2.2), (6.2, 8.2, -.2, 2.2)):
                s.across("body", "ram_yellow", ring_of(y0 + a, y0 + b, -42.6 + c, -42.6 + d, 0)[0], x0, x1, lean, mid, edge=.12)
    # the brake lever, a horn that leans back
    s.side("body", "ram_black", [(50.9, -29.4), (51.6, -26.6), (54, -26.4), (59.5, -29.2), (66, -34.8), (71, -36), (71, -49.2), (62.4, -49.2), (61, -47.8),
                                 (62, -46), (65.6, -45.4), (64.4, -43.4), (61.4, -41), (57.6, -33.8), (53, -30.6)], -11.6, -6, soft=1.8,
           corner=[1, 1, 1, 4, 3, 1, 1, 1, 1, 1, 1.4, 1.4, 3, 4, 2])
    s.bolt("body", "steel", (66.4, -11.4, -40.5), (0, -1, 0), 1.6, .9)
    # the starter's grip on the left, and its knob
    s.side("body", "ram_black", [(84, -66), (84, -50), (87, -47.6), (93, -47.6), (93, -58), (90, -70), (86, -72)], 18, 29, soft=1.6, corner=1.4)
    s.turned("body", "ram_red", [(20, 3.6), (30.5, 3.6), (31.6, 2.6), (31.6, 0)], (88, 0, -79.6), (0, 1, 0), 24)


def engine(s):
    # the core, wider at the bottom, and the plate it stands on
    s.across("body", "ram_red", [(-30, -66), (-30, -94), (-26, -96), (18, -96), (21.5, -94), (21.5, -66), (12.6, -58), (-22.5, -58)], 78, 112, soft=1.2,
             corner=[1, 2, 1, 1, 2, 1, 1, 1])
    s.across("body", "ram_red", [(-28.8, -94), (-26, -100), (18.2, -100), (21, -94)], 76.4, 100, soft=.8, corner=.8)
    s.across("body", "ram_black", [(-29, -93.6), (-26.2, -100.2), (18.4, -100.2), (21.2, -93.6)], 99, 106.4, soft=.8, corner=.8)
    # the front half: wide behind, narrower at the clamp
    s.flat("body", "ram_red", [(110, -34.4), (138, -31.6), (141.6, -29), (141.6, 12.6), (139, 15), (110, 22.6)], -95.2, -63, soft=1.8,
           corner=[1.5, 2, 1, 1, 2, 1.5])
    s.flat("body", "ram_red", [(98, -22), (136, -20), (140, -16), (140, 8), (136, 12), (98, 12)], -64, -58, soft=1.6, corner=2)
    s.flat("body", "ram_red", [(121, -24), (138, -23), (138, 14), (121, 17)], -65, -61.2, soft=1.0, corner=2)
    # the grey cap on the deck
    s.turned("body", "steel", [(-59, 10), (-56.6, 10), (-56, 9.2), (-56, 0)], (104, 2.5, 0), (0, 0, 1), 36)
    s.turned("body", "steel", [(-56.5, 3), (-55, 3), (-54.6, 2.4), (-54.6, 0)], (104, 2.5, 0), (0, 0, 1), 18)
    # the red fin on the right, with its two bolts
    s.side("body", "ram_red", [(84.5, -58), (86.4, -38.4), (89, -35.2), (94.6, -35.2), (97.4, -37.6), (102.6, -58)], -23, -12.4, soft=3.4,
           corner=[.5, 2.5, 2.5, 2.5, 3, .5])
    for x, z in ((94, -42.8), (95.4, -49.4)):
        s.bolt("body", "steel", (x, -22.6, z), (0, -1, 0), 1.5, .9)
    s.bolt("body", "steel", (89.6, -23, -41.4), (0, -1, 0), 2.6, 1.4)
    # the vents: a steel frame, red behind, steel bars
    for y, side in ((-29.6, -1), (21, 1)):
        out = 8.0 if side < 0 else 4.2
        a, b = sorted((y, y + side * out))
        frame = s.side("body", "steel", [(90.6, -91.5), (90.6, -68.8), (93, -66.2), (110, -66.2), (113.6, -69.6), (113.6, -91), (110.4, -94.4), (93.4, -94.4)], a, b,
                       soft=1.3, corner=1)
        hole = (y + side * (out - 1.8), y + side * (out + 4))
        s.cut(frame, s.tool(s.block, 94, 109.6, min(hole), max(hole), -91.8, -69.4))
        back = sorted((y + side * (out - 2.4), y + side * (out - 1.7)))
        s.block("body", "ram_red", 93.6, 110, *back, -92, -69.2, 0)
        for k in range(8):
            z = -70.9 - 2.75 * k
            bar = sorted((y + side * (out - 1.9), y + side * (out - .35)))
            s.block("body", "steel", 93.6, 110, *bar, z - .8, z + .8, .3)
    # what is bolted to its flanks, square on them: both run in towards the front
    for y0, slope, n in ((-34.4, .1, -1), (22.6, -.262, 1)):
        out = np.array((-slope * n, n, 0)) / math.hypot(slope, 1)
        out = out if out[1] * n > 0 else -out
        at = lambda x, z, lift=0.0: tuple(np.array((x, y0 + (x - 110) * slope, z)) + out * lift)
        for x, z, r in ((117, -65, 1.9), (120.6, -80, 2.1), (117.4, -89.4, 1.7)):
            s.bolt("body", "steel", at(x, z), out, r, 1.2)
        s.turned("body", "ink", [(-.4, 5.2), (.4, 5.2), (.4, 0)], at(133, -80), out, 32, .1)
        s.turned("body", "ram_red", [(-.8, 6.4), (1.1, 6.4), (1.1, 5.0), (-.8, 5.0)], at(133, -80), out, 32, .2)
        s.bolt("body", "steel", at(133, -80, .3), out, 3.0, 2.4)
    s.side("body", "ram_black", [(85.6, -68), (91.4, -58.4), (98, -56.6), (98.4, -59), (93.4, -66), (92, -74.4), (89.4, -75.4), (86.4, -74)], -35.6, -28.6, soft=1.6,
           corner=[1, 2, 1, 1, 2, 1.5, 1, 1])
    s.turned("body", "ram_red", [(28, 3.6), (33, 3.6), (34, 2.6), (34, 0)], (87.6, 0, -80.4), (0, -1, 0), 24)
    # the slanted cover over the engine: red below, steel on top, two banks of slots
    s.side("body", "ram_red", [(105.6, -41.4), (108.6, -39.4), (112, -40.4), (135.6, -61.4), (135.6, -64), (118.6, -64), (112, -54.6)], -17, 18.4, soft=1.4,
           corner=[1, 1, .5, .5, .5, 1, 2])
    cover = s.side("body", "steel", [(107.6, -39.8), (109.6, -36.8), (113.4, -37.4), (136.2, -60.2), (135, -62.6), (131.4, -61.6)], -15.6, 17, soft=1.0,
                   corner=[.6, 1.2, 1.6, 1.2, .8, .5])
    face, turn = 45.0, ((0, 1, 0), 45.0)
    mid = (124.8, -48.8)                                            # the middle of its face
    n_ = (math.sin(math.radians(face)), math.cos(math.radians(face)))               # out of the face
    d_ = (math.cos(math.radians(face)), -math.sin(math.radians(face)))              # down the face

    def on_face(down, out, half_down, half_out, y0, y1):
        cx, cz = mid[0] + d_[0] * down + n_[0] * out, mid[1] + d_[1] * down + n_[1] * out
        return cx - half_down, cx + half_down, y0, y1, cz - half_out, cz + half_out
    for y0, y1 in ((-12.4, -1), (3, 14.4)):
        s.cut(cover, s.tool(s.block, *on_face(0, 0, 11.4, 1.5, y0, y1), turn=turn))
        s.block("body", "ink", *on_face(0, -1.4, 11.4, .3, y0 + .1, y1 - .1), 0, turn)
        for k in range(8):
            s.block("body", "steel", *on_face(-9.1 + 2.6 * k, -.5, .62, .75, y0 - .2, y1 + .2), .2, turn)
    for y in (-14, 0.9, 15.6):
        for down in (-13.2, 13):
            cx, cz = mid[0] + d_[0] * down, mid[1] + d_[1] * down
            s.bolt("body", "steel", (cx, y, cz), (n_[0], 0, n_[1]), .85, .6)


def clamp(s):
    """The black clamp the piston comes out of, its bolts and the arm under the piston."""
    s.across("body", "ram_black", [(1.6, -90), (1.6, -64.4), (9, -63.6), (11.8, -67), (11.8, -87.6), (9.4, -90)], COLLAR_X0 - 1, COLLAR_X1, soft=1.2, corner=1.2)
    s.across("body", "ram_black", [(-20, -91.6), (-20, -66.4), (-16.6, -63.6), (-8, -64.4), (2.4, -66.8), (2.4, -90), (-7, -93.4), (-17, -94)], COLLAR_X0 - 1, 152.4,
             soft=1.2, corner=[1.5, 1.5, 1.5, 1.5, .5, .5, 1.5, 1.5])
    for z, y in ((-68, 5.6), (-85.4, 5.6)):
        s.bolt("body", "steel", (COLLAR_X1, y, z), (1, 0, 0), 3.0, 2.8)
    for z in (-70, -86.4):
        s.bolt("body", "steel", (146.8, -19.8, z), (0, -1, 0), 3.0, 3.0)
    s.side("body", "ram_black", [(140, -92.4), (140, -86.6), (171, -87.4), (171, -96), (169, -96.6)], -20, -6.6, soft=1.6, corner=[.5, .5, 1.4, 1.4, 1])
    s.bolt("body", "steel", (170.8, -13.2, -91.8), (1, 0, 0), 2.8, 3.0)
    # the gland the piston slides through: a steel ring with a dark lip, so the piston always comes OUT of something
    s.turned("body", "steel", [(150, 11), (155.4, 11), (156.6, 10), (156.6, ROD_R + .35), (150, ROD_R + .35)], (0, AXIS_Y, AXIS_Z), n=48)
    s.turned("body", "ink", [(151, ROD_R + 1.6), (157, ROD_R + 1.6), (157, ROD_R + .2), (151, ROD_R + .2)], (0, AXIS_Y, AXIS_Z), n=48, edge=.1)


def ram(s):
    """The head and the whole piston behind it: one moving piece."""
    at = (0, AXIS_Y, AXIS_Z)
    s.turned("chisel", "bright", [(COLLAR_X1 - STROKE - HIDDEN, 0), (COLLAR_X1 - STROKE - HIDDEN, ROD_R), (HEAD_X + 2, ROD_R), (HEAD_X + 2, 0)], at, n=48, edge=.3)
    for x in (HEAD_X - 1.4,):                                       # where the piston is screwed into the head
        s.turned("chisel", "steel", [(x, 0), (x, 9.2), (x + 2, 9.2), (x + 2, 0)], at, n=6, edge=.3)
    s.turned("chisel", "tube_black", [(171, 0), (171, 9.6), (171.6, 10.2), (178, 10.2), (178, 0)], at, n=48)
    for x in (177.2, 184.6):
        s.turned("chisel", "ram_black", [(x, 0), (x, 12.6), (x + 1.3, 14.1), (x + 5.3, 14.1), (x + 6.6, 12.6), (x + 6.6, 0)], at, n=48)
    s.turned("chisel", "tube_black", [(183, 0), (183, 12.2), (190, 12.8), (232, 15.0), (232, 0)], at, n=48)
    s.turned("chisel", "ram_black", [(229.6, 0), (229.6, 15.6), (231.4, 17.5), (239.2, 17.5), (241, 15.9), (241, 0)], at, n=48)
    s.turned("chisel", "tube_black", [(240, 0), (240, 16.2), (247.4, 16.2), (250, 14.2), (250, 12.8), (247.6, 12.2), (247.6, 0)], at, n=48)
    s.turned("chisel", "steel", [(247, 0), (247, 4.4), (248.8, 4.0), (248.8, 0)], at, n=24, edge=.3)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        s.bolt("chisel", "steel", (235.3, AXIS_Y + 17.3 * math.cos(a), AXIS_Z + 17.3 * math.sin(a)), (0, math.cos(a), math.sin(a)), 1.9, 1.3)
    for side in (-1, 1):                                            # the raised plate on each side of the tube
        s.side("chisel", "ram_black", [(203.6, -84.6), (203.6, -73), (217, -73), (217, -84.6)], *sorted((AXIS_Y + side * 11.6, AXIS_Y + side * 14.9)), soft=.5, corner=1)
        s.side("chisel", "tube_black", [(206, -82.4), (206, -75.2), (214.6, -75.2), (214.6, -82.4)], *sorted((AXIS_Y + side * 14.6, AXIS_Y + side * 15.3)), corner=.6, edge=.2)


def front_handle(s):
    """The bent tube over the engine: two rubber boots, the bars, two elbows and the leather grip across the top."""
    s.hose("body", "leather", [(101.4, -28.6, -21.8), (104, -19, -20.6), (107.6, -6, -20.2), (111, 7, -20.4), (114.6, 19, -21.4)], 4.0, 20, ribs=(11, .8))
    for a, b in (((97.2, -35, -28.4), (101.6, -28.4, -21.7)), ((114.4, 19, -21.4), (117.8, 31.4, -26.4))):
        mid = (np.array(a) + b) / 2 + ((-1.4, -2.2, 1.8) if a[1] < 0 else (1.6, 2.6, 2.0))
        s.hose("body", "ram_black", [a, tuple(mid), b], 3.9, 20)
    s.hose("body", "ram_black", [(98, -34.8, -27), (94.6, -34, -34.6), (91.4, -32, -42)], 3.2, 20)
    s.hose("body", "ram_black", [(117.4, 31.4, -25.4), (114.6, 33, -34), (111, 32.4, -43)], 3.2, 20)
    s.hose("body", "ram_black", [(92.6, -32.6, -39), (89.6, -30.6, -47), (87, -27, -56)], 4.6, 20, ribs=(5, 1.5))
    s.hose("body", "ram_black", [(112.4, 32.8, -40), (108.4, 31.6, -50), (103.6, 27, -60)], 4.9, 20, ribs=(6, 1.5))
    for p, q in (((98.6, -34.8, -25.6), (97, -34.6, -29.2)), ((118, 31.4, -23.8), (116.8, 31.9, -27.6))):
        s.rod("body", "steel", np.array(p) * C, np.array(q) * C, 4.4 * C, 24, .3 * C)
    s.side("body", "ram_black", [(97, -67), (97, -57), (110.6, -57), (110.6, -61), (104, -67)], 17.4, 29, soft=1.4, corner=1.4)
    s.side("body", "ram_black", [(82, -62), (82, -54), (93, -54), (93, -62)], -31.4, -21, soft=1.4, corner=1.4)


def build():
    s = Ram()
    for part in (rear_handle, tank, housing, engine, clamp, ram, front_handle):
        part(s)
    return s


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    out, size = a[0], int(a[1]) if len(a) > 1 else 2048
    os.makedirs(out, exist_ok=True)
    s = build()
    print("F2 solids", len(s.items))
    surfaces = s.finish(None, size=size, samples=24, maps="worn", keep=os.path.join(out, "jackhammer_raw.npz"))
    save = {}
    for p, (v, n, uv, t) in surfaces.items():
        save.update({p + "_v": v, p + "_n": n, p + "_uv": uv, p + "_t": t})
        print("F2 part %-8s %6d points %6d triangles" % (p, len(v), len(t)))
    np.savez(os.path.join(out, "jackhammer.npz"), **save)
    json.dump({"cube_cm": C, "stroke": STROKE, "axis": [AXIS_Y, AXIS_Z], "rod_r": ROD_R, "rod_from": COLLAR_X1 - STROKE - HIDDEN,
               "head_x": HEAD_X, "collar_x": COLLAR_X1,
               "butt_x": float(min(v[:, 0].min() for v, *_ in surfaces.values()) / C), "top_z": float(max(v[:, 2].max() for v, *_ in surfaces.values()) / C),
               "screws": [[p, list(map(float, q)), list(map(float, n))] for p, q, n in s.screws]}, open(os.path.join(out, "jackhammer.json"), "w"), indent=1)
    print("F2 done")


if __name__ == "__main__":
    main()
