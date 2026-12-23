"""A skinned mesh in Blender -> the game's IQM file, checked against body/STANDARDS.md on the way out (2026-12-23).

Used from a Blender script (or: blender -b --factory-startup --python tools/iqm_export.py -- test):
    import iqm_export as X
    bones = X.load_skeleton("body_bones_skeleton.json")      # file space: +X forward, +Y left, +Z up, metres
    rig = X.armature(bones)                                   # the same bones in Blender, a character looking along -Y
    ... bind the mesh, one vertex group per bone ...
    X.export([mesh], bones, "scavenger.iqm", "scavenger.png", budget=40000)

The bones come from the skeleton, never from the armature, so nothing Blender rounds or rolls can creep into the game's
file. A vertex keeps its four heaviest bones. Export refuses with a plain reason instead of writing something off the
standard: a bone name that is not the skeleton's, a vertex without a bone, a transform left on the object, not in metres,
over the triangle budget."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iqm_write import write_iqm  # noqa: E402

TO_FILE = Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1)))        # Blender (looks along -Y) -> file (looks along +X)
TO_BLENDER = TO_FILE.transposed()
MIN_WEIGHT = 0.02                                          # a bone's share under this is dropped
MIN_LEN = 0.02                                             # Blender deletes bones of no length


class OffStandard(Exception):
    pass


def load_skeleton(path):
    """[{name, parent (index), t, q (local rest pose), pos, x, y, z (rest frame in the file), len}], parents first."""
    d = json.load(open(path, encoding="utf-8"))
    kids = {}
    for g, j in zip(d["global"], d["joints"]):
        kids.setdefault(j["parent"], []).append(g)
    out = []
    for i, (j, g) in enumerate(zip(d["joints"], d["global"])):
        along = [Vector(c["pos"]) - Vector(g["pos"]) for c in kids.get(i, [])]
        along = [v.dot(Vector(g["y"])) for v in along if v.length > 1e-6]
        out.append(dict(j, pos=g["pos"], x=g["x"], y=g["y"], z=g["z"], len=max([MIN_LEN] + along)))
    return out


def armature(bones, name="Skeleton"):
    """The skeleton as a Blender armature: head at the bone's place, Y along it, X the axis a finger curls about."""
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    made = []
    for b in bones:
        e = arm.edit_bones.new(b["name"])
        head, y = TO_BLENDER @ Vector(b["pos"]), TO_BLENDER @ Vector(b["y"])
        e.head, e.tail = head, head + y * b["len"]
        e.align_roll(TO_BLENDER @ Vector(b["z"]))
        if b["parent"] >= 0:
            e.parent = made[b["parent"]]
        made.append(e)
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def gather(obs, bones):
    """(verts, tris) for write_iqm: one vertex per corner that differs in place, picture place or shading."""
    index = {b["name"]: i for i, b in enumerate(bones)}
    verts, tris, seen = [], [], {}
    for ob in obs:
        if any(abs(ob.matrix_world[r][c] - (r == c)) > 1e-5 for r in range(4) for c in range(4)):
            raise OffStandard("%s still has a move, turn or size on it: apply it first" % ob.name)
        me = ob.data
        me.calc_loop_triangles()
        uv = me.uv_layers.active
        if uv is None:
            raise OffStandard("%s has no picture layout (UV map)" % ob.name)
        names = [g.name for g in ob.vertex_groups]
        skin, lost = [], 0
        for v in me.vertices:
            w = sorted(((g.weight, index[names[g.group]]) for g in v.groups
                        if g.weight >= MIN_WEIGHT and names[g.group] in index), reverse=True)[:4]
            if not w:
                lost += 1
                skin.append(None)
                continue
            total = sum(x for x, _ in w)
            b = [int(round(255 * x / total)) for x, _ in w]
            b[0] += 255 - sum(b)
            pad = 4 - len(w)
            skin.append((tuple(i for _, i in w) + (0,) * pad, tuple(b) + (0,) * pad))
        strange = {names[g.group] for v in me.vertices for g in v.groups if g.weight >= MIN_WEIGHT} - set(index)
        if strange:
            raise OffStandard("%s is tied to bones the skeleton does not have: %s" % (ob.name, ", ".join(sorted(strange))))
        if lost:
            raise OffStandard("%s has %d points tied to no bone" % (ob.name, lost))
        normals = me.corner_normals
        for t in me.loop_triangles:
            tri = []
            for vi, li in zip(t.vertices, t.loops):
                p, n = TO_FILE @ me.vertices[vi].co, TO_FILE @ normals[li].vector
                u = uv.data[li].uv
                key = (ob.name, vi, round(u.x, 5), round(u.y, 5), round(n.x, 3), round(n.y, 3), round(n.z, 3))
                if key not in seen:
                    seen[key] = len(verts)
                    verts.append((tuple(p), (u.x, 1.0 - u.y), tuple(n)) + skin[vi])
                tri.append(seen[key])
            tris.append(tuple(tri))
    return verts, tris


def export(obs, bones, path, picture, budget=None, height=(1.2, 2.2), anims=None):
    """Check and write. height: what a whole character may measure (None for a hand, a gun, a part)."""
    verts, tris = gather(obs, bones)
    if budget and len(tris) > budget:
        raise OffStandard("%d triangles, the budget is %d" % (len(tris), budget))
    P = np.array([v[0] for v in verts])
    if height:
        tall = np.ptp(P[:, 2])
        if not height[0] <= tall <= height[1]:
            raise OffStandard("it is %.2f tall: not a person in metres" % tall)
        if abs(P[:, 2].min()) > 0.03:
            raise OffStandard("its feet are %.2f m off the floor" % P[:, 2].min())
    joints = [dict(name=b["name"], parent=b["parent"], t=b["t"], q=b["q"]) for b in bones]
    size = write_iqm(path, "body", picture, verts, tris, joints, anims=anims, reach=float(np.abs(P).max() * 1.6))
    print("IQM %s: %d points, %d triangles, %d bones, %.1f MB" % (os.path.basename(path), len(verts), len(tris), len(bones), size / 1e6))
    return verts, tris


def posed(verts, bones, turns):
    """The points after turning bones (turns = {bone: degrees about its own X}), the way the game does it: the check that
    the weights and the skeleton agree, with no game and no Blender armature in between."""
    def mat(b):
        q = b["q"]
        from mathutils import Quaternion
        return Matrix.Translation(b["t"]) @ Quaternion((q[3], q[0], q[1], q[2])).to_matrix().to_4x4()
    rest, now = [], []
    for b in bones:
        local = mat(b)
        turned = local @ Matrix.Rotation(math.radians(turns.get(b["name"], 0.0)), 4, "X")
        p = b["parent"]
        rest.append(local if p < 0 else rest[p] @ local)
        now.append(turned if p < 0 else now[p] @ turned)
    skin = np.array([np.array(n @ r.inverted()) for n, r in zip(now, rest)])
    P = np.array([list(v[0]) + [1.0] for v in verts])
    out = np.zeros((len(P), 3))
    for k in range(4):
        i, w = np.array([v[3][k] for v in verts]), np.array([v[4][k] for v in verts]) / 255.0
        out += w[:, None] * np.einsum("nij,nj->ni", skin[i], P)[:, :3]
    return out


def _test():
    """The stand-in body, already seen working in the game, through Blender and out again: it must be the same body."""
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(here, "..", "body", "bones"))
    import build_body_bones as B
    import tempfile
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    raw, index = B.skeleton()
    v, t = B.geometry(raw, index)
    bones = load_skeleton(os.path.join(here, "..", "body", "bones", "build", "body_bones_skeleton.json"))
    me = bpy.data.meshes.new("standin")
    me.from_pydata([tuple(TO_BLENDER @ Vector(p[0])) for p in v], [], t)
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        uv.data[lp.index].uv = (v[lp.vertex_index][1][0], 1.0 - v[lp.vertex_index][1][1])
    ob = bpy.data.objects.new("standin", me)
    bpy.context.scene.collection.objects.link(ob)
    for i, b in enumerate(bones):
        ob.vertex_groups.new(name=b["name"]).add([k for k, p in enumerate(v) if p[3][0] == i], 1.0, "REPLACE")
    checks = []
    rig = armature(bones)
    worst = max((Vector(TO_FILE @ rig.data.bones[b["name"]].matrix_local.to_3x3().col[k]) - Vector(b[ax])).length
                for b in bones for k, ax in enumerate("xyz"))
    checks.append(("the armature's bones point as the skeleton's do (worst %.5f)" % worst, worst < 1e-3))
    path = os.path.join(tempfile.mkdtemp(), "standin.iqm")
    verts, tris = export([ob], bones, path, "body_bones.png", budget=40000)

    def corners(vv, tt):
        return sorted(tuple(round(c, 4) + 0.0 for c in vv[i][0]) + (vv[i][3][0],) for tri in tt for i in tri)
    checks.append(("same corners on the same bones as the proven file's source", corners(v, t) == corners(verts, tris)))
    checks.append(("every point fully weighted", all(sum(p[4]) == 255 for p in verts)))
    rest = posed(verts, bones, {})
    checks.append(("unturned, nothing moves", float(np.abs(rest - np.array([p[0] for p in verts])).max()) < 1e-5))
    fist = {"%s_%sF%d" % (s, f, k): 60.0 for s in "LR" for f in ("Index", "Middle", "Ring", "Pinky") for k in (1, 2, 3)}
    tip = [i for i, p in enumerate(verts) if bones[p[3][0]]["name"] == "R_MiddleF3"]
    palm = next(b for b in bones if b["name"] == "R_Hand")
    closed = (posed(verts, bones, fist)[tip].mean(0) - rest[tip].mean(0)) @ np.array(palm["z"])
    checks.append(("positive closes the fist: the fingertip moves %.3f m toward the palm's side" % closed, closed > 0.02))
    for why, spoil in (("a point with no bone is refused", lambda: ob.vertex_groups["Hips"].remove(range(8))),
                       ("a size left on the object is refused", lambda: setattr(ob, "scale", (2, 2, 2)))):
        spoil()
        bpy.context.view_layer.update()
        try:
            gather([ob], bones)
            checks.append((why, False))
        except OffStandard as e:
            checks.append(("%s (%s)" % (why, e), True))
    for what, ok in checks:
        print("PASS" if ok else "FAIL", what)
    print("RESULT %d of %d" % (sum(ok for _, ok in checks), len(checks)))


if __name__ == "__main__" and sys.argv[-1] == "test":
    _test()
