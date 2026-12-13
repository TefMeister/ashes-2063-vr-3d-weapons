"""Cube fire (ASH-031, 2026-12-13): the game's flat fire pictures as 3D mixed-size cube clouds.
Tefa: "i really want to see fireballs and explosions redone in cubes so they are 3d with sparks flying and hot bits
flying off and bouncing on the ground".

    python cube_fire.py <out folder> [set ...]        sets: see SETS below (default: all)

Each set is one small .md3 per sprite picture of the game's sequence (<set>_<letter>.md3; MODELDEF gives each its
own model number, FrameIndex SPRITE LETTER <n> 0) and one skin of RAMP_STEPS colours.
Cloud: a few overlapping lumpy puffs that grow, drift up and break apart; colour from a temperature that starts
white-hot and cools to red and smoke, mottled by smooth noise, cooler higher up. Mixed sizes as every Ashes cube
asset: double cubes where a 4x4x4 block of half cells is solid, whole cubes where 2x2x2 is, half cubes on the rest.
Sizes in map units, origin = the actor's position (floor), built at the size the game draws the sprite (picture
pixels x actor scale); MODELDEF Scale undoes the actor's scale.
"""
import math
import os
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "kit", "gz_md3.py")).read())   # write_md3

# ---- settings ----
RAMP = [(-1.00, (38, 36, 35)), (-0.70, (56, 49, 45)), (-0.45, (82, 54, 40)), (-0.25, (125, 52, 26)),
        (-0.05, (180, 58, 16)), (0.15, (222, 88, 16)), (0.35, (246, 128, 26)), (0.55, (255, 168, 42)),
        (0.75, (255, 206, 82)), (0.95, (255, 236, 152)), (1.15, (255, 250, 216))]
RAMP_STEPS = 14            # colours in a set's skin (fewer = fewer face slots: every colour needs its busiest frame's count)
CELLS_RADIUS = 11          # whole cubes across the cloud's radius at its biggest (a set's cells= overrides it;
                           # smoke puffs come six at a time, so they are chunkier to stay light in VR)
NOISE_COLOUR = 0.38        # how mottled the colour is
NOISE_SHAPE = 0.22         # how lumpy the puffs are
COOL_UP = 0.30             # cooler higher up (smoke rises)
COOL_CURVE = 1.5           # how long it stays hot: above 1 = fire for longer, then a quick turn to smoke

# name: sprite, letters, peak radius, centre height at the peak, puffs, seed, temperature start/end, growth start,
#       actor scale (MODELDEF undoes it), upward drift (share of radius), dissolve from (share of the sequence)
SETS = {
    # the gas cylinder's blast (PROPExplosiveCylinder Death, BEXP A-K, 117-144 px wide, scale 1)
    "bexp": dict(sprite="BEXP", letters="ABCDEFGHIJK", radius=58, zc=50, puffs=16, seed=11, hot=1.15, cold=-0.95,
                 grow=0.30, scale=1.0, drift=0.45, dissolve=0.62, cells=10),
    # grenades, pipebombs, rockets (HEExplode, SPLO A-P, 73-116 px at scale 2)
    "splo": dict(sprite="SPLO", letters="ABCDEFGHIJKLMNOP", radius=100, zc=80, puffs=18, seed=23, hot=1.15, cold=-1.0,
                 grow=0.35, scale=2.0, drift=0.40, dissolve=0.55, cells=9),
    # fire smoke thrown by blasts (FireSmoke, HIEX A-I, 67-124 px, scale 1): starts as fire, ends as smoke
    "hiex": dict(sprite="HIEX", letters="ABCDEFGHI", radius=34, zc=22, puffs=7, seed=37, hot=0.85, cold=-1.0,
                 grow=0.45, scale=1.0, drift=0.35, dissolve=0.60, cells=6),
    # dark smoke (DarkSmoke, same pictures): smoke only
    "hiexdark": dict(sprite="HIEX", letters="ABCDEFGHI", radius=34, zc=22, puffs=7, seed=41, hot=-0.35, cold=-1.0,
                     grow=0.45, scale=1.0, drift=0.35, dissolve=0.60, cells=6),
}


def lerp_ramp(t):
    if t <= RAMP[0][0]:
        return RAMP[0][1]
    for (a, ca), (b, cb) in zip(RAMP, RAMP[1:]):
        if t <= b:
            f = (t - a) / (b - a)
            return tuple(int(round(ca[k] + (cb[k] - ca[k]) * f)) for k in range(3))
    return RAMP[-1][1]


PALETTE = [lerp_ramp(RAMP[0][0] + (RAMP[-1][0] - RAMP[0][0]) * i / (RAMP_STEPS - 1)) for i in range(RAMP_STEPS)]


def temp_index(t):
    f = (t - RAMP[0][0]) / (RAMP[-1][0] - RAMP[0][0])
    return int(min(RAMP_STEPS - 1, max(0, round(f * (RAMP_STEPS - 1)))))


class Noise:
    """Smooth value noise on a lattice (trilinear), repeatable by seed."""
    def __init__(self, seed):
        self.r = np.random.default_rng(seed).random((32, 32, 32))

    def __call__(self, x, y, z):
        xi, yi, zi = np.floor(x).astype(int), np.floor(y).astype(int), np.floor(z).astype(int)
        fx, fy, fz = x - xi, y - yi, z - zi
        fx, fy, fz = (f * f * (3 - 2 * f) for f in (fx, fy, fz))
        out = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                    out = out + w * self.r[(xi + dx) % 32, (yi + dy) % 32, (zi + dz) % 32]
        return out * 2 - 1      # -1 .. 1


def hash01(a, b, c, s):
    n = (a * 73856093) ^ (b * 19349663) ^ (c * 83492791) ^ (s * 2654435761)
    return ((n & 0xffffff) / float(0xffffff))


FACES = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]),
         ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]), ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
         ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), ((0, 0, -1), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)])]


def blob_faces(centres, radii, C, seed, temp_of, floor=0.0, dissolve=0.0, lump=None, phase=0.0):
    """Mixed-size cubes filling overlapping lumpy balls; temp_of(x, y, z, i, j, k) gives each cube's temperature.
    Returns a list of (palette index, 4 corner points, normal) for the faces that can be seen."""
    h = C / 2
    lump = lump or float(np.max(radii)) * 0.6
    lo = (centres - radii[:, None] * 1.3).min(0)
    hi = (centres + radii[:, None] * 1.3).max(0)
    if floor is not None:
        lo[2] = max(lo[2], floor)
    nh = np.ceil((hi - lo) / h).astype(int) + 1
    gx, gy, gz = np.meshgrid(*(lo[k] + (np.arange(nh[k]) + 0.5) * h for k in range(3)), indexing="ij")
    shape_noise = Noise(seed + 1)(gx / (lump * 0.37), gy / (lump * 0.37), gz / (lump * 0.37) + phase)
    best = np.full(gx.shape, 9.0)
    for c, r in zip(centres, radii):
        best = np.minimum(best, np.sqrt((gx - c[0]) ** 2 + (gy - c[1]) ** 2 + (gz - c[2]) ** 2) / r)
    solid = (best + NOISE_SHAPE * shape_noise) < 1.0
    # break apart: whole blocks of 2x2x2 half cells drop out
    if dissolve > 0:
        ii, jj, kk = np.nonzero(solid)
        for i, j, k in zip(ii, jj, kk):
            if hash01(i // 2, j // 2, k // 2, seed) < dissolve * 0.75:
                solid[i, j, k] = False
    # mixed sizes
    taken = np.zeros_like(solid)
    cubes = []          # (i, j, k, size in half cells)
    for size in (4, 2):
        for i in range(0, nh[0] - size + 1, size):
            for j in range(0, nh[1] - size + 1, size):
                for k in range(0, nh[2] - size + 1, size):
                    blk = solid[i:i + size, j:j + size, k:k + size]
                    if blk.all() and not taken[i:i + size, j:j + size, k:k + size].any():
                        taken[i:i + size, j:j + size, k:k + size] = True
                        cubes.append((i, j, k, size))
    for i, j, k in zip(*np.nonzero(solid & ~taken)):
        cubes.append((i, j, k, 1))
    faces = []

    def filled(a, b, c):
        return 0 <= a < nh[0] and 0 <= b < nh[1] and 0 <= c < nh[2] and solid[a, b, c]

    for i, j, k, size in cubes:
        x0, y0, z0 = lo[0] + i * h, lo[1] + j * h, lo[2] + k * h
        e = size * h
        pi = temp_index(temp_of(x0 + e / 2, y0 + e / 2, z0 + e / 2, i, j, k))
        for nrm, corners in FACES:
            ax = 0 if nrm[0] else (1 if nrm[1] else 2)
            out = (i if ax != 0 else (i + size if nrm[0] > 0 else i - 1),
                   j if ax != 1 else (j + size if nrm[1] > 0 else j - 1),
                   k if ax != 2 else (k + size if nrm[2] > 0 else k - 1))
            rng2 = [range(size) if a != ax else [0] for a in range(3)]
            if all(filled(out[0] + (a if ax != 0 else 0), out[1] + (b if ax != 1 else 0), out[2] + (c if ax != 2 else 0))
                   for a in rng2[0] for b in rng2[1] for c in rng2[2]):
                continue
            faces.append((pi, [(x0 + q[0] * e, y0 + q[1] * e, z0 + q[2] * e) for q in corners], nrm))
    return faces


def cloud_faces(cfg, t):
    """One frame of a blast or smoke puff (t 0..1)."""
    R = cfg["radius"]
    rng = np.random.default_rng(cfg["seed"])
    n = cfg["puffs"]
    dirs = rng.normal(size=(n, 3))
    dirs[:, 2] = np.abs(dirs[:, 2]) * 0.8 + 0.1          # puffs lean up, never into the floor
    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    dist = rng.uniform(0.2, 0.85, n)
    rad = rng.uniform(0.25, 0.5, n)
    s = cfg["grow"] + (1 - cfg["grow"]) * math.sqrt(t)
    zc = cfg["zc"] * (0.55 + 0.45 * s) + cfg["drift"] * R * t
    centres = dirs * (dist * R * s)[:, None] + np.array([0, 0, zc])
    radii = rad * R * s
    colour_noise = Noise(cfg["seed"] + 2)
    base = cfg["hot"] + (cfg["cold"] - cfg["hot"]) * t ** COOL_CURVE

    def temp_of(cx, cy, cz, i, j, k):
        tn = float(colour_noise(np.array(cx / (R * 0.3)), np.array(cy / (R * 0.3)), np.array(cz / (R * 0.3) + 3 * t)))
        return base + NOISE_COLOUR * tn - COOL_UP * (cz - zc) / R + 0.08 * (hash01(i, j, k, 5) - 0.5)
    dis = max(0.0, (t - cfg["dissolve"]) / max(1e-6, 1 - cfg["dissolve"]))
    return blob_faces(centres, radii, R / cfg.get("cells", CELLS_RADIUS), cfg["seed"], temp_of, floor=0.0,
                      dissolve=dis, lump=R * 0.6, phase=7 * t)


# ---- the gas cylinder's leak: a flame jet out of the valve (BAR1 C-E), 54 map units tall in the sprite ----
JET_HEIGHT = 50
JET_WIDTH = 3.6           # the game's jet is a thin spout (7 came out as fat as a fireball, first flat look)
JET_CUBE = 1.0


def jet_faces(seed, offset=(0.0, 0.0, 0.0)):
    """A tall flickering flame: puffs stacked up a line, narrowing and wobbling to the top; white-hot at the valve,
    orange at the tip. offset = the valve top in the model's coordinates."""
    rng = np.random.default_rng(seed)
    n = 26                # close enough that the puffs join (12 left gaps: a string of beads, flat look 2026-12-13)
    zs = np.linspace(0, JET_HEIGHT, n) + rng.uniform(-1.5, 1.5, n)
    zs[0] = 1.5
    sway = np.cumsum(rng.normal(0, 0.35, (n, 2)), axis=0)
    radii = JET_WIDTH / 2 * (1 - zs / (JET_HEIGHT * 1.1)) ** 0.55 * rng.uniform(0.75, 1.15, n) + 0.3
    centres = np.column_stack([sway[:, 0], sway[:, 1], zs])
    noise = Noise(seed + 3)

    def temp_of(cx, cy, cz, i, j, k):
        up = cz / JET_HEIGHT
        return 1.15 - 0.95 * up + 0.2 * float(noise(np.array(cx / 3), np.array(cy / 3), np.array(cz / 5)))
    faces = blob_faces(centres, radii, JET_CUBE, seed, temp_of, floor=0.0, lump=4.0)
    ox, oy, oz = offset
    return [(pi, [(x + ox, y + oy, z + oz) for x, y, z in cs], nrm) for pi, cs, nrm in faces]


# ---- hot bits (NapalmDebris FSPK A-E, the bouncing bits) and sparks ----
BIT_SIZE = 5.0          # map units across (the game's FSPK at scale 0.4 is 4-6 units)


def bit_faces(seed):
    rng = np.random.default_rng(seed)
    n = int(rng.integers(2, 4))
    centres = rng.normal(0, BIT_SIZE * 0.18, (n, 3)) + np.array([0, 0, BIT_SIZE * 0.4])
    radii = rng.uniform(BIT_SIZE * 0.22, BIT_SIZE * 0.35, n)
    hot = rng.uniform(0.6, 1.0)

    def temp_of(cx, cy, cz, i, j, k):
        return hot + 0.35 * (hash01(i, j, k, seed) - 0.5)
    return blob_faces(centres, radii, BIT_SIZE / 3.0, seed, temp_of, floor=None, lump=BIT_SIZE)


def spark_faces():
    """A spark: a thin bright streak of three small cubes (the actor turns it along its flight)."""
    faces = []
    e = 0.7
    for k, temp in enumerate((1.15, 0.95, 0.7)):
        x0, y0, z0 = -e / 2 - k * e, -e / 2, -e / 2
        for nrm, corners in FACES:
            faces.append((temp_index(temp), [(x0 + q[0] * e, y0 + q[1] * e, z0 + q[2] * e) for q in corners], nrm))
    return faces


def png(path, w, h, rgb_rows):
    raw = b"".join(b"\x00" + bytes(row) for row in rgb_rows)

    def chunk(tg, d):
        return struct.pack(">I", len(d)) + tg + d + struct.pack(">I", zlib.crc32(tg + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def build(name, cfg, out):
    n = len(cfg["letters"])
    frames = [cloud_faces(cfg, i / max(1, n - 1)) for i in range(n)]
    side = 1
    while side * side < RAMP_STEPS:
        side *= 2
    uv_of = [(((c % side) + 0.5) / side, 1.0 - ((c // side) + 0.5) / side) for c in range(RAMP_STEPS)]
    # one small model per frame (MODELDEF: Model <n> "<name>_<letter>.md3", FrameIndex SPRITE LETTER <n> 0): a single
    # model with every frame needed a face slot per colour for its busiest frame, 4-14x a frame's own faces
    for letter, fr in zip(cfg["letters"], frames):
        verts, uvs, tris = [], [], []
        for pi, corners, nrm in fr:
            base = len(verts)
            for q in range(4):
                verts.append((corners[q], nrm))
                uvs.append(uv_of[pi])
            tris += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        write_md3(os.path.join(out, "%s_%s.md3" % (name, letter)), name, [verts], (tris, uvs), name + "_skin.png")
    pal = PALETTE + [PALETTE[-1]] * (side * side - RAMP_STEPS)
    rows = [[b for c in pal[y * side:(y + 1) * side] for b in c] for y in range(side)]
    png(os.path.join(out, name + "_skin.png"), side, side, rows)
    per = [len(f) for f in frames]
    print(f"cube_fire {name}: {n} frames, faces per frame {per}, at most {max(per) * 4} vertices")
    return frames


def preview(name, cfg, frames, out):
    """A strip of every frame from the side (no Blender: flat painter's view, good enough to judge shape and colour)."""
    from PIL import Image, ImageDraw
    W = 220
    img = Image.new("RGB", (W * len(frames), W + 20), (40, 40, 40))
    d = ImageDraw.Draw(img)
    R = cfg["radius"]
    span = R * 3.2
    for fi, fr in enumerate(frames):
        ox = fi * W
        def to2(p):
            # view from the front, a little from above: x right, z up, depth y
            return (ox + W / 2 + p[0] / span * W, W - 10 - (p[2] + p[1] * 0.25) / span * W)
        order = sorted(fr, key=lambda f: -sum(c[1] for c in f[1]))
        for pi, corners, nrm in order:
            if nrm[1] > 0:
                continue
            shade = 1.0 if nrm[2] > 0 else (0.85 if nrm[1] < 0 else 0.7)
            col = tuple(int(c * shade) for c in PALETTE[pi])
            d.polygon([to2(c) for c in corners], fill=col)
        d.text((ox + 4, W + 4), cfg["letters"][fi], fill=(200, 255, 200))
    img.save(os.path.join(out, name + "_frames.png"))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or list(SETS)
    for nm in names:
        fr = build(nm, SETS[nm], out)
        preview(nm, SETS[nm], fr, out)
