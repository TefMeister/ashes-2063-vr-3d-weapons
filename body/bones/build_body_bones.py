"""The stand-in body (ASH-053, step 0): the box figure as ONE skinned model with the 53 bones of body/STANDARDS.md.

    python build_body_bones.py            -> build/body_bones.iqm, build/body_bones.png, build/body_bones.pk3,
                                             build/body_bones_skeleton.json, ../../engine/body_bones_testdata.h

Boxes, each belonging whole to one bone, box fingers too (the tips bare skin: the gloves are fingerless). It is
here to prove the chain (export, bone names, the engine code that writes the bones each drawn frame, the simulator
run, the first cost numbers) before anything detailed is made. Proportions are engine/body_rig.h's Params for a
1.75 m player, so the rig's joints and this model's joints coincide and nothing stretches at the default height.

File space: +X forward, +Y left, +Z up, metres, origin on the floor between the feet. Every bone's own Y runs along
the bone; a finger bone curls about its own X, positive = closing. Rest pose: an A-pose, arms 45 degrees down, palms
facing the thighs, fingers straight and slightly spread, thumbs out.
"""
import json
import math
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from iqm_write import write_iqm  # noqa: E402

BUILD = os.path.join(HERE, "build")
MODEL_PATH = "models/ashes2063/bodybones"

# ---- proportions (metres; engine/body_rig.h Params, 1.75 m)
ANKLE = 0.08; SHIN = 0.45; THIGH = 0.45
HIP_Z = ANKLE + SHIN + THIGH                    # 0.98
HIP_HALF = 0.10
TORSO = 0.55
NECK_Z = HIP_Z + TORSO                          # 1.53
SHOULDER_HALF = 0.19; SHOULDER_DROP = 0.04
UPPER_ARM = 0.32; FOREARM = 0.27
ARM_DOWN = 45.0                                 # degrees below level, straight out to the side
PALM = 0.09
FINGERS = {  # name: (segment lengths, knuckle place on the palm: along the hand, across it (+ = thumb side), spread degrees)
    "Index":  ((0.040, 0.025, 0.020), 0.090, 0.030, 8.0),
    "Middle": ((0.045, 0.028, 0.022), 0.092, 0.010, 2.5),
    "Ring":   ((0.040, 0.026, 0.021), 0.088, -0.010, -3.0),
    "Pinky":  ((0.032, 0.020, 0.018), 0.080, -0.028, -9.0),
}
THUMB = (0.040, 0.030, 0.025)

COLOURS = {
    "jacket": (40, 38, 38), "knit": (60, 56, 50), "jeans": (44, 62, 96), "boot": (24, 22, 22),
    "strap": (70, 62, 50), "buckle": (130, 128, 118), "belt": (40, 32, 26), "mark": (210, 60, 40),
    "hood": (62, 84, 56), "pack": (96, 68, 42), "glove": (22, 22, 24), "skin": (190, 140, 105),
    "pad": (30, 30, 32), "neck": (176, 128, 98), "markR": (60, 110, 210),
}
CELL = 8


# ---- small vector helpers (plain tuples)
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a):
    n = math.sqrt(dot(a, a))
    return mul(a, 1.0 / n)


def frame(y_dir, z_hint):
    """A bone's rest frame as three columns (x, y, z): Y along the bone, Z as near the hint as it can be, X = Y x Z."""
    y = unit(y_dir)
    z = unit(sub(z_hint, mul(y, dot(z_hint, y))))
    return (cross(y, z), y, z)


def m_apply(m, v):            # columns m[0..2]
    return add(add(mul(m[0], v[0]), mul(m[1], v[1])), mul(m[2], v[2]))


def m_t_apply(m, v):          # transpose (= inverse) times v
    return (dot(m[0], v), dot(m[1], v), dot(m[2], v))


def m_mul_t(a, b):            # a^T * b, as columns
    return tuple(m_t_apply(a, col) for col in b)


def quat(m):
    """Unit quaternion (x, y, z, w) of a rotation given as columns."""
    r = [[m[c][r_] for c in range(3)] for r_ in range(3)]      # r[row][col]
    tr = r[0][0] + r[1][1] + r[2][2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = ((r[2][1] - r[1][2]) / s, (r[0][2] - r[2][0]) / s, (r[1][0] - r[0][1]) / s, 0.25 * s)
    elif r[0][0] > r[1][1] and r[0][0] > r[2][2]:
        s = math.sqrt(1.0 + r[0][0] - r[1][1] - r[2][2]) * 2
        q = (0.25 * s, (r[0][1] + r[1][0]) / s, (r[0][2] + r[2][0]) / s, (r[2][1] - r[1][2]) / s)
    elif r[1][1] > r[2][2]:
        s = math.sqrt(1.0 + r[1][1] - r[0][0] - r[2][2]) * 2
        q = ((r[0][1] + r[1][0]) / s, 0.25 * s, (r[1][2] + r[2][1]) / s, (r[0][2] - r[2][0]) / s)
    else:
        s = math.sqrt(1.0 + r[2][2] - r[0][0] - r[1][1]) * 2
        q = ((r[0][2] + r[2][0]) / s, (r[1][2] + r[2][1]) / s, 0.25 * s, (r[1][0] - r[0][1]) / s)
    if q[3] < 0:
        q = tuple(-c for c in q)
    return q


def rot_about(axis, deg, v):
    """v turned about a unit axis (Rodrigues)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return add(add(mul(v, c), mul(cross(axis, v), s)), mul(axis, dot(axis, v) * (1 - c)))


# ---- the skeleton: (name, parent, place in the file, rest frame)
FWD, LEFT, UP = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
DOWN = (0.0, 0.0, -1.0)


def skeleton():
    bones = []   # dicts: name, parent, pos, m, length

    def bone(name, parent, pos, y_dir, z_hint, length):
        bones.append({"name": name, "parent": parent, "pos": pos, "m": frame(y_dir, z_hint), "len": length})

    bone("Root", None, (0, 0, 0), UP, FWD, 0.0)
    bone("Hips", "Root", (0, 0, HIP_Z), UP, FWD, 0.12)
    bone("Spine", "Hips", (0, 0, HIP_Z + 0.12), UP, FWD, 0.20)
    bone("Chest", "Spine", (0, 0, HIP_Z + 0.32), UP, FWD, TORSO - 0.32)
    bone("Neck", "Chest", (0, 0, NECK_Z), UP, FWD, 0.07)
    bone("Hood", "Chest", (-0.10, 0, NECK_Z - 0.02), (-0.5, 0, -1.0), FWD, 0.16)
    bone("Backpack", "Chest", (-0.11, 0, NECK_Z - 0.10), DOWN, FWD, 0.36)
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        out = (0.0, sgn, 0.0)
        arm = (0.0, sgn * math.cos(math.radians(ARM_DOWN)), -math.sin(math.radians(ARM_DOWN)))
        palm_n = (0.0, -sgn * math.sin(math.radians(ARM_DOWN)), -math.cos(math.radians(ARM_DOWN)))   # the palm faces the thigh
        sh = (0.0, sgn * SHOULDER_HALF, NECK_Z - SHOULDER_DROP)
        el = add(sh, mul(arm, UPPER_ARM))
        wr = add(el, mul(arm, FOREARM))
        bone(f"{side}_Shoulder", "Chest", (0.0, sgn * 0.04, NECK_Z - SHOULDER_DROP), out, FWD, SHOULDER_HALF - 0.04)
        bone(f"{side}_UpperArm", f"{side}_Shoulder", sh, arm, FWD, UPPER_ARM)
        bone(f"{side}_Forearm", f"{side}_UpperArm", el, arm, FWD, FOREARM)
        bone(f"{side}_Hand", f"{side}_Forearm", wr, arm, palm_n, PALM)
        # fingers: across the palm = towards the thumb side, which in this pose is forward (+X)
        for fname, (segs, along, across, spread) in FINGERS.items():
            d = rot_about(palm_n, spread * sgn, arm)                    # fanned out a little in the palm's plane
            p = add(add(wr, mul(arm, along)), mul(FWD, across))
            for k, seg in enumerate(segs):
                parent = f"{side}_Hand" if k == 0 else f"{side}_{fname}F{k}"
                bone(f"{side}_{fname}F{k + 1}", parent, p, d, palm_n, seg)
                p = add(p, mul(d, seg))
        td = unit(add(add(mul(FWD, 0.75), mul(arm, 0.55)), mul(palm_n, 0.25)))      # the thumb: out to the front
        tn = unit(add(palm_n, mul(FWD, -0.6)))                                       # it closes across the palm
        p = add(add(wr, mul(arm, 0.025)), mul(FWD, 0.028))
        for k, seg in enumerate(THUMB):
            parent = f"{side}_Hand" if k == 0 else f"{side}_Thumb{k}"
            bone(f"{side}_Thumb{k + 1}", parent, p, td, tn, seg)
            p = add(p, mul(td, seg))
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        hip = (0.0, sgn * HIP_HALF, HIP_Z)
        knee = add(hip, mul(DOWN, THIGH))
        ank = add(knee, mul(DOWN, SHIN))
        bone(f"{side}_Thigh", "Hips", hip, DOWN, FWD, THIGH)
        bone(f"{side}_Shin", f"{side}_Thigh", knee, DOWN, FWD, SHIN)
        bone(f"{side}_Foot", f"{side}_Shin", ank, (0.12, 0, -ANKLE + 0.02), UP, 0.13)
        bone(f"{side}_Toe", f"{side}_Foot", add(ank, (0.12, 0, -ANKLE + 0.02)), FWD, UP, 0.07)
    index = {b["name"]: i for i, b in enumerate(bones)}
    for b in bones:
        b["pi"] = -1 if b["parent"] is None else index[b["parent"]]
    return bones, index


# ---- geometry: boxes in a bone's own frame (x across, y along the bone from y0 to y1, z the other way across)
def box(bone_i, b, x0, x1, y0, y1, z0, z1, colour, verts, tris):
    faces = [
        ((1, 0, 0),  [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]),
        ((-1, 0, 0), [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)]),
        ((0, 1, 0),  [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)]),
        ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
        ((0, 0, 1),  [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]),
        ((0, 0, -1), [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]),
    ]
    names = list(COLOURS)
    u = (names.index(colour) + 0.5) / len(names)
    for n, corners in faces:
        base = len(verts)
        for c in corners:
            verts.append((add(b["pos"], m_apply(b["m"], c)), (u, 0.5), m_apply(b["m"], n),
                          (bone_i, 0, 0, 0), (255, 0, 0, 0)))
        tris += [(base, base + 1, base + 2), (base, base + 2, base + 3)]


def geometry(bones, index):
    v, t = [], []

    def bx(name, *a):
        box(index[name], bones[index[name]], *a, v, t)

    # torso bones: x = left, z = forward
    bx("Hips", -0.15, 0.15, -0.14, 0.08, -0.11, 0.11, "jeans")
    bx("Hips", -0.155, 0.155, 0.08, 0.12, -0.115, 0.115, "belt")
    bx("Spine", -0.165, 0.165, 0.0, 0.20, -0.10, 0.12, "jacket")
    bx("Chest", -0.17, 0.17, 0.0, TORSO - 0.32 - 0.01, -0.10, 0.12, "jacket")
    bx("Chest", 0.05, 0.09, -0.10, 0.20, 0.12, 0.135, "strap")       # left strap
    bx("Chest", -0.09, -0.05, -0.10, 0.20, 0.12, 0.135, "strap")     # right strap
    bx("Chest", 0.05, 0.09, 0.02, 0.05, 0.135, 0.145, "buckle")
    bx("Chest", -0.09, -0.05, 0.02, 0.05, 0.135, 0.145, "buckle")
    bx("Neck", -0.045, 0.045, 0.0, 0.07, -0.045, 0.045, "neck")       # a neck and no head on top of it
    bx("Hood", -0.15, 0.15, -0.02, 0.16, -0.05, 0.06, "hood")         # the hood, down, bunched on the upper back
    bx("Backpack", -0.13, 0.13, 0.0, 0.36, -0.09, 0.0, "pack")
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        bx(f"{side}_Shoulder", -0.05, 0.05, 0.0, SHOULDER_HALF - 0.04, -0.05, 0.05, "jacket")
        bx(f"{side}_UpperArm", -0.055, 0.055, 0.0, UPPER_ARM, -0.055, 0.055, "jacket")
        # the tell-tale: RED on the outside of the LEFT upper arm, BLUE on the right one
        bx(f"{side}_UpperArm", -0.03, 0.03, 0.10, 0.20, 0.055, 0.061, "mark" if side == "L" else "markR")
        bx(f"{side}_Forearm", -0.05, 0.05, 0.0, FOREARM - 0.07, -0.05, 0.05, "jacket")
        bx(f"{side}_Forearm", -0.055, 0.055, FOREARM - 0.07, FOREARM, -0.055, 0.055, "knit")
        # the hand: x = across the palm (the frame's X), z = the palm's normal; thin through the palm
        bx(f"{side}_Hand", -0.042, 0.042, 0.0, PALM, -0.014, 0.014, "glove")
        for fname, (segs, _a, _c, _s) in FINGERS.items():
            for k, seg in enumerate(segs):
                r = 0.009 - k * 0.001
                bx(f"{side}_{fname}F{k + 1}", -r, r, 0.001, seg - 0.001, -r, r, "skin" if k == 2 else "glove")
        for k, seg in enumerate(THUMB):
            r = 0.011 - k * 0.001
            bx(f"{side}_Thumb{k + 1}", -r, r, 0.001, seg - 0.001, -r, r, "skin" if k == 2 else "glove")
        bx(f"{side}_Thigh", -0.08, 0.08, 0.0, THIGH, -0.08, 0.08, "jeans")
        bx(f"{side}_Shin", -0.065, 0.065, 0.0, SHIN - 0.04, -0.065, 0.065, "jeans")
        bx(f"{side}_Shin", -0.07, 0.07, -0.02, 0.10, 0.04, 0.085, "pad")           # knee pad, on the front
        bx(f"{side}_Foot", -0.07, 0.07, -0.08, 0.13, -0.035, 0.065, "boot")
        bx(f"{side}_Toe", -0.07, 0.07, 0.0, 0.07, -0.02, 0.045, "boot")
    return v, t


def png(path, rows):
    h, w = len(rows), len(rows[0])
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


MODELDEF = f'''// The stand-in body with bones (ASH-053 step 0). Metres in the file; the rig places it in metres too.
Model TefaBodyBones
{{
	Path "{MODEL_PATH}"
	Model 0 "body_bones.iqm"
	Skin 0 "body_bones.png"
	Scale 1 1 1
	DONTCULLBACKFACES
	FrameIndex BOX1 A 0 0
}}
// The same model standing in the level as an ordinary thing (map units), for looks at it without a headset.
Model TefaBodyBonesStatue
{{
	Path "{MODEL_PATH}"
	Model 0 "body_bones.iqm"
	Skin 0 "body_bones.png"
	Scale 34 34 34
	DONTCULLBACKFACES
	FrameIndex BOX1 A 0 0
}}
'''

ZSCRIPT = '''version "4.12"
// Ashes 2063 VR: the stand-in body with bones (ASH-053 step 0). Needs the bones engine with the body rig
// (BodyPart on actors). The engine draws a BodyPart 11 actor as the whole body and writes its bones each drawn frame.
class TefaBodyBones : Actor
{
	Default { +NOGRAVITY; +NOBLOCKMAP; +NOINTERACTION; +DONTSPLASH; +NOTONAUTOMAP; Radius 64; Height 8; }   // a big radius: culling is done against the actor, the rig draws the body up to a metre away
	States { Spawn: BOX1 A -1; Stop; }
}
class TefaBodyBonesStatue : Actor
{
	Default { +NOGRAVITY; Radius 8; Height 56; }
	States { Spawn: BOX1 A -1; Stop; }
}
class TefaBodyBonesHandler : EventHandler
{
	Actor body;
	override void WorldTick()
	{
		let pmo = players[consoleplayer].mo;
		if (!pmo) return;
		if (!body)
		{
			body = Actor.Spawn("TefaBodyBones", pmo.pos);
			body.BodyPart = 11;                    // the whole body, bones written by the engine's rig
		}
		// The rig only exists while the headset view is on; flat, the body stays hidden (the pack still loads).
		body.bInvisible = !pmo.OverrideAttackPosDir;
		body.SetOrigin(pmo.pos + (0, 0, pmo.height * 0.5), true);   // game-side place (sector, light); the drawing ignores it
		body.angle = pmo.angle;
	}
}
'''

MAPINFO = 'GameInfo\n{\n\tAddEventHandlers = "TefaBodyBonesHandler"\n}\n'


def main():
    os.makedirs(BUILD, exist_ok=True)
    bones, index = skeleton()
    joints = []
    for b in bones:
        if b["pi"] < 0:
            t, m = b["pos"], b["m"]
        else:
            p = bones[b["pi"]]
            t = m_t_apply(p["m"], sub(b["pos"], p["pos"]))
            m = m_mul_t(p["m"], b["m"])
        joints.append({"name": b["name"], "parent": b["pi"], "t": t, "q": quat(m)})
    verts, tris = geometry(bones, index)
    iqm = os.path.join(BUILD, "body_bones.iqm")
    size = write_iqm(iqm, "body", "body_bones.png", verts, tris, joints, reach=2.5)
    names = list(COLOURS)
    png(os.path.join(BUILD, "body_bones.png"), [[COLOURS[n] for n in names for _ in range(CELL)]] * CELL)
    with open(os.path.join(BUILD, "body_bones_skeleton.json"), "w") as f:
        json.dump({"units": "metres", "space": "+X forward, +Y left, +Z up", "joints": joints,
                   "global": [{"name": b["name"], "pos": b["pos"], "x": b["m"][0], "y": b["m"][1], "z": b["m"][2]}
                              for b in bones]}, f, indent=1)
    # the rest skeleton as C++ data, for engine/body_bones_test.cpp
    lines = ["// Made by body/bones/build_body_bones.py: the stand-in body's rest skeleton. Do not edit by hand.",
             f"static const int kTestJointCount = {len(joints)};",
             "static const char* const kTestJointName[] = {" + ", ".join(f'"{j["name"]}"' for j in joints) + "};",
             "static const int kTestJointParent[] = {" + ", ".join(str(j["parent"]) for j in joints) + "};",
             "static const double kTestJointT[][3] = {" + ", ".join("{%.9g, %.9g, %.9g}" % tuple(j["t"]) for j in joints) + "};",
             "static const double kTestJointQ[][4] = {" + ", ".join("{%.9g, %.9g, %.9g, %.9g}" % tuple(j["q"]) for j in joints) + "};",
             ""]
    with open(os.path.join(HERE, "..", "..", "engine", "body_bones_testdata.h"), "w", newline="\n") as f:
        f.write("\n".join(lines))
    pk3 = os.path.join(BUILD, "body_bones.pk3")
    with zipfile.ZipFile(pk3, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(iqm, MODEL_PATH + "/body_bones.iqm")
        z.write(os.path.join(BUILD, "body_bones.png"), MODEL_PATH + "/body_bones.png")
        z.writestr("modeldef.bodybones.txt", MODELDEF)
        z.writestr("zscript.txt", ZSCRIPT)
        z.writestr("mapinfo.txt", MAPINFO)
    print(f"{iqm}: {len(verts)} points, {len(tris)} triangles, {len(joints)} bones, {size} bytes")
    print(pk3)


if __name__ == "__main__":
    main()
