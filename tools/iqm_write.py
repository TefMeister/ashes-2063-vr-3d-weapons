"""Write an IQM model file (Inter-Quake Model, version 2) with bones: the one writer every Ashes tool uses.

Grown from body/bones/make_finger_iqm.py (which proved the engine loads what this layout writes, 2026-12-16).
No Blender needed: a caller hands over plain lists. The Blender export (tools/iqm_export.py, still to be written)
gathers the same lists from a scene and calls write_iqm().

    joints: list of dicts {name, parent (index or -1), t (x, y, z), q (x, y, z, w)}   rest pose, LOCAL to the parent
    verts:  list of (pos, uv, normal, bone_indexes(4), bone_weights(4, summing to 255))
    tris:   list of (a, b, c)
    parts:  more pieces with a picture of their own, list of (name, material, verts, tris), beside the first one
    anims:  list of (name, frames, framerate) where frames is a list of per-joint quaternion lists; None = one
            animation "rest" of one frame holding the rest pose (the engine needs a frame to stand on)

Parents must come before their children (the bone maths in the engine and in engine/body_bones.h walks in order).
File space is the game's: +X forward, +Y left, +Z up, metres (body/STANDARDS.md).
"""
import struct


def write_iqm(path, mesh_name, material, verts, tris, joints, anims=None, reach=None, parts=()):
    for i, j in enumerate(joints):
        if j["parent"] >= i:
            raise ValueError(f"joint {j['name']}: its parent must come before it")
    if len(joints) > 255:
        raise ValueError("more than 255 bones: the byte bone indexes cannot name them")
    text = bytearray(b"\x00")

    def name(s):
        o = len(text)
        text.extend(s.encode() + b"\x00")
        return o

    mesh, all_v, all_t = b"", [], []
    for n, mat, v, t in [(mesh_name, material, verts, tris), *parts]:
        mesh += struct.pack("<6I", name(n), name(mat), len(all_v), len(v), len(all_t), len(t))
        all_t += [tuple(i + len(all_v) for i in tri) for tri in t]
        all_v += v
    verts, tris = all_v, all_t
    jblob = b""
    poses = b""
    for j in joints:
        t, q = j["t"], j["q"]
        jblob += struct.pack("<Ii10f", name(j["name"]), j["parent"], *t, *q, 1.0, 1.0, 1.0)
        # the four rotation channels are stored (mask 0x78) as 16-bit steps from -1 to +1; place and size are fixed
        offs = [*t, -1.0, -1.0, -1.0, -1.0, 1.0, 1.0, 1.0]
        scal = [0.0, 0.0, 0.0] + [2.0 / 65535] * 4 + [0.0, 0.0, 0.0]
        poses += struct.pack("<iI20f", j["parent"], 0x78, *offs, *scal)

    def q16(q):
        return struct.pack("<4H", *[max(0, min(65535, round((c + 1.0) / 2.0 * 65535))) for c in q])

    if anims is None:
        anims = [("rest", [[j["q"] for j in joints]], 1.0)]
    ablob = b""
    frames = b""
    n_frames = 0
    for aname, aframes, rate in anims:
        ablob += struct.pack("<3IfI", name(aname), n_frames, len(aframes), float(rate), 0)
        for fr in aframes:
            if len(fr) != len(joints):
                raise ValueError(f"animation {aname}: a frame needs one turn per joint")
            frames += b"".join(q16(q) for q in fr)
        n_frames += len(aframes)
    if reach is None:
        reach = max(max(abs(c) for c in v[0]) for v in verts) * 2.0
    bounds = struct.pack("<8f", -reach, -reach, -reach, reach, reach, reach, reach, reach) * n_frames

    pos = b"".join(struct.pack("<3f", *v[0]) for v in verts)
    uv = b"".join(struct.pack("<2f", *v[1]) for v in verts)
    nor = b"".join(struct.pack("<3f", *v[2]) for v in verts)
    bidx = b"".join(struct.pack("<4B", *v[3]) for v in verts)
    bwgt = b"".join(struct.pack("<4B", *v[4]) for v in verts)
    tri = b"".join(struct.pack("<3I", *t) for t in tris)
    adj = struct.pack("<3I", 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF) * len(tris)
    while len(text) % 4:
        text.append(0)

    header_size = 16 + 27 * 4
    blocks = {}
    cur = header_size

    def put(key, data):
        nonlocal cur
        blocks[key] = (cur, data)
        cur += len(data)

    put("text", bytes(text))
    put("meshes", mesh)
    put("va", b"\x00" * (5 * 20))
    put("pos", pos); put("uv", uv); put("nor", nor); put("bidx", bidx); put("bwgt", bwgt)
    put("tri", tri); put("adj", adj); put("joints", jblob); put("poses", poses); put("anims", ablob)
    put("frames", frames)
    if len(frames) % 4:
        blocks["frames"] = (blocks["frames"][0], frames + b"\x00" * (4 - len(frames) % 4))
        cur += 4 - len(frames) % 4
    put("bounds", bounds)

    FLOAT, UBYTE = 7, 1
    va = b""
    for typ, fmt, size, key in ((0, FLOAT, 3, "pos"), (1, FLOAT, 2, "uv"), (2, FLOAT, 3, "nor"),
                                (4, UBYTE, 4, "bidx"), (5, UBYTE, 4, "bwgt")):
        va += struct.pack("<5I", typ, 0, fmt, size, blocks[key][0])
    blocks["va"] = (blocks["va"][0], va)

    o = {k: v[0] for k, v in blocks.items()}
    header = b"INTERQUAKEMODEL\x00" + struct.pack(
        "<27I", 2, cur, 0,
        len(text), o["text"], 1 + len(parts), o["meshes"], 5, len(verts), o["va"], len(tris), o["tri"], o["adj"],
        len(joints), o["joints"], len(joints), o["poses"], len(anims), o["anims"], n_frames, 4 * len(joints),
        o["frames"], o["bounds"], 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(header)
        for k in sorted(blocks, key=lambda k: blocks[k][0]):
            f.write(blocks[k][1])
    import os
    assert os.path.getsize(path) == cur, (os.path.getsize(path), cur)
    return cur
