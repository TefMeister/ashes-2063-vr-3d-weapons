"""The smallest model with bones: one finger of three joints, written straight to an IQM file (no Blender).

    python make_finger_iqm.py <out folder>       -> finger.iqm + finger.png

Why: to prove, in the running game, what GZDoomVR 4.13.2.2 does with bones (board row ASH-053). The finger lies along
the file's +X, each segment SEG long and THICK across; three bones (prox, mid, dist) in a chain; the skin is bent
smoothly at the two inner joints (two bones share the ring of points there). One animation, "curl": frame 0 straight,
frame 1 every joint bent 60 degrees. The picture gives each segment its own colour so a bend is easy to see.

File layout: Inter-Quake Model version 2, exactly the fields models_iqm.cpp reads.
"""
import math
import os
import struct
import sys
import zlib

SEG = 8.0        # one finger segment, in map units (big on purpose: easy to see)
THICK = 4.0
BEND = 60.0      # degrees per joint in the "curl" frame
RINGS_PER_SEG = 4


def png(path, rows):
    """rows: list of lists of (r, g, b)."""
    h, w = len(rows), len(rows[0])
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def quat_y(deg):
    """A turn about the file's Y (sideways) axis: the finger curls in the up-down plane, easy to see from the front."""
    a = math.radians(deg) / 2
    return (0.0, math.sin(a), 0.0, math.cos(a))


def build():
    verts = []   # (pos, uv, normal, bone indexes, bone weights)
    tris = []
    total = 3 * SEG
    n_rings = 3 * RINGS_PER_SEG + 1
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for r in range(n_rings):
        x = total * r / (n_rings - 1)
        seg = min(2, int(x // SEG))
        at_joint = r % RINGS_PER_SEG == 0 and 0 < r < n_rings - 1
        if at_joint:                                   # the ring ON a joint is shared half and half
            bi, bw = (seg - 1, seg, 0, 0), (128, 127, 0, 0)
        else:
            bi, bw = (seg, 0, 0, 0), (255, 0, 0, 0)
        for k, (cy, cz) in enumerate(corners):
            n = math.sqrt(2) / 2
            verts.append(((x, cy * THICK / 2, cz * THICK / 2), (x / total, k / 3.0), (0.0, cy * n, cz * n), bi, bw))
    for r in range(n_rings - 1):
        for k in range(4):
            a, b = r * 4 + k, r * 4 + (k + 1) % 4
            c, d = a + 4, b + 4
            tris += [(a, c, b), (b, c, d)]
    tris += [(0, 1, 2), (0, 2, 3)]                      # the two end caps
    e = (n_rings - 1) * 4
    tris += [(e, e + 2, e + 1), (e, e + 3, e + 2)]
    tris += [(t[0], t[2], t[1]) for t in tris]          # both windings: seen from either side, whatever the engine culls
    return verts, tris


def write(folder):
    os.makedirs(folder, exist_ok=True)
    verts, tris = build()
    text = bytearray(b"\x00")

    def name(s):
        o = len(text)
        text.extend(s.encode() + b"\x00")
        return o

    mesh = struct.pack("<6I", name("finger"), name("finger.png"), 0, len(verts), 0, len(tris))
    joints = b""
    poses = b""
    for i, jn in enumerate(("prox", "mid", "dist")):
        t = (0.0, 0.0, 0.0) if i == 0 else (SEG, 0.0, 0.0)
        joints += struct.pack("<Ii10f", name(jn), i - 1, *t, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0)
        # rotation channels are stored (mask 0x78), as 16-bit steps from -1 to +1; the rest is fixed
        offs = [*t, -1.0, -1.0, -1.0, -1.0, 1.0, 1.0, 1.0]
        scal = [0.0, 0.0, 0.0] + [2.0 / 65535] * 4 + [0.0, 0.0, 0.0]
        poses += struct.pack("<iI20f", i - 1, 0x78, *offs, *scal)
    anim = struct.pack("<3IfI", name("curl"), 0, 2, 1.0, 0)

    def q16(q):
        return struct.pack("<4H", *[round((c + 1.0) / 2.0 * 65535) for c in q])

    frames = q16(quat_y(0)) * 3 + q16(quat_y(BEND)) * 3
    reach = 3 * SEG
    bounds = struct.pack("<8f", -reach, -reach, -reach, reach, reach, reach, reach, reach) * 2

    pos = b"".join(struct.pack("<3f", *v[0]) for v in verts)
    uv = b"".join(struct.pack("<2f", *v[1]) for v in verts)
    nor = b"".join(struct.pack("<3f", *v[2]) for v in verts)
    bidx = b"".join(struct.pack("<4B", *v[3]) for v in verts)
    bwgt = b"".join(struct.pack("<4B", *v[4]) for v in verts)
    tri = b"".join(struct.pack("<3I", *t) for t in tris)
    adj = struct.pack("<3I", 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF) * len(tris)
    while len(text) % 4:
        text.append(0)

    HEADER = 16 + 27 * 4
    blocks = {}
    cur = HEADER

    def put(key, data):
        nonlocal cur
        blocks[key] = (cur, data)
        cur += len(data)

    put("text", bytes(text))
    put("meshes", mesh)
    put("va", b"\x00" * (5 * 20))                       # filled in below, once the data offsets are known
    put("pos", pos); put("uv", uv); put("nor", nor); put("bidx", bidx); put("bwgt", bwgt)
    while cur % 4:
        blocks["bwgt"] = (blocks["bwgt"][0], blocks["bwgt"][1] + b"\x00")
        cur += 1
    put("tri", tri); put("adj", adj); put("joints", joints); put("poses", poses); put("anims", anim)
    put("frames", frames); put("bounds", bounds)

    FLOAT, UBYTE = 7, 1
    va = b""
    for typ, fmt, size, key in ((0, FLOAT, 3, "pos"), (1, FLOAT, 2, "uv"), (2, FLOAT, 3, "nor"),
                                (4, UBYTE, 4, "bidx"), (5, UBYTE, 4, "bwgt")):
        va += struct.pack("<5I", typ, 0, fmt, size, blocks[key][0])
    blocks["va"] = (blocks["va"][0], va)

    o = {k: v[0] for k, v in blocks.items()}
    header = b"INTERQUAKEMODEL\x00" + struct.pack(
        "<27I", 2, cur, 0,
        len(text), o["text"], 1, o["meshes"], 5, len(verts), o["va"], len(tris), o["tri"], o["adj"],
        3, o["joints"], 3, o["poses"], 1, o["anims"], 2, 12, o["frames"], o["bounds"], 0, 0, 0, 0)
    out = os.path.join(folder, "finger.iqm")
    with open(out, "wb") as f:
        f.write(header)
        for k in sorted(blocks, key=lambda k: blocks[k][0]):
            f.write(blocks[k][1])
    assert os.path.getsize(out) == cur

    # the picture: red / green / blue thirds along the finger, a darker stripe at each joint
    row = []
    for x in range(48):
        c = [(200, 60, 50), (60, 180, 70), (60, 90, 210)][x // 16]
        if x % 16 == 0:
            c = (30, 30, 30)
        row.append(c)
    png(os.path.join(folder, "finger.png"), [row] * 8)
    print(f"{out}: {len(verts)} points, {len(tris)} triangles, 3 bones, 2 frames, {cur} bytes")


if __name__ == "__main__":
    write(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "build"))
