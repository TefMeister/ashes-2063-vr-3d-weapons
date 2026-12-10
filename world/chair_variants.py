# Office chair variants: one Meshy chair .glb -> several .glb files with pieces taken away, plus a picture of each.
# 2026-12-11, Build PC. Tefa: "add more variants like one arm rest off, more damage, without the wheels".
#   blender -b --factory-startup --python chair_variants.py -- <chair.glb> <out folder> <tag>
# The Meshy chair (text to 3D, meshy-t2) arrives as loose pieces once its texture seams are welded: back, seat,
# two armrests (pad + support each), five wheels, the star base. A variant is the chair minus some pieces.
# The chair faces -Y, is 2 units tall (z -1..1); cube_prop.py sizes it afterwards.
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, TAG = args[0], os.path.abspath(args[1]), args[2]
os.makedirs(OUT, exist_ok=True)

# ---- settings ----
WELD = 0.0005                    # texture seams closer than this are one piece
ARM_X = 0.30                     # an armrest piece's middle is further than this from the chair's middle line
ARM_Z = (-0.32, 0.26)            # and it sits wholly between these heights
WHEEL_TOP = -0.88                # a wheel piece ends below this height
# name: (armrests kept: "LR", "L", "R" or "", wheel pieces taken away (nearest the front first; 99 = all: the chair has 5 wheels in 8 pieces), lying on its side)
VARIANTS = {
    "full":      ("LR", 0, False),
    "noarms":    ("",   0, False),
    "onearm":    ("L",  0, False),
    "nowheels":  ("",   99, False),
    "wreck":     ("R",  2, True),
}
only = args[3].split(",") if len(args) > 3 else list(VARIANTS)


def load():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=GLB)
    obs = [o for o in bpy.data.objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.data.objects):
        if o != ob:
            bpy.data.objects.remove(o)
    return ob


def pieces(bm):
    bm.verts.ensure_lookup_table()
    seen, out = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack, grp = [v], []
        seen.add(v.index)
        while stack:
            a = stack.pop()
            grp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen:
                    seen.add(b.index)
                    stack.append(b)
        out.append(grp)
    return out


def box(grp):
    lo = Vector([min(v.co[a] for v in grp) for a in range(3)])
    hi = Vector([max(v.co[a] for v in grp) for a in range(3)])
    return lo, hi


def make(name):
    arms, wheels_off, lying = VARIANTS[name]
    ob = load()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=WELD)
    kill, wheels, n_arm = [], [], 0
    for grp in pieces(bm):
        lo, hi = box(grp)
        mid = (lo + hi) / 2
        if hi.z < WHEEL_TOP:
            wheels.append((mid.y, grp))
        elif abs(mid.x) > ARM_X and lo.z > ARM_Z[0] and hi.z < ARM_Z[1]:
            side = "R" if mid.x > 0 else "L"
            n_arm += 1
            if side not in arms:
                kill += grp
    wheels.sort(key=lambda w: w[0])
    for _, grp in wheels[:wheels_off]:
        kill += grp
    print("VARIANT", name, "armrest pieces", n_arm, "wheel pieces", len(wheels), "verts taken away", len(kill))
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    if lying:                    # on its side, turned a little, so it reads as thrown over
        bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Rotation(math.radians(25), 4, 'Z'), verts=bm.verts)
    lo, hi = box(list(bm.verts))
    bmesh.ops.translate(bm, vec=Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)), verts=bm.verts)
    print("SIZE", name, [round(hi[a] - lo[a], 3) for a in range(3)])
    bm.to_mesh(ob.data)
    bm.free()
    path = os.path.join(OUT, "chair_%s_%s.glb" % (TAG, name))
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB')
    # one plain picture, three-quarter from the front
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'FLAT'
    sc.display.shading.color_type = 'TEXTURE'
    sc.render.resolution_x = sc.render.resolution_y = 480
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 2.6
    c = Vector((0, 0, 1.0))
    cam.location = c + Vector((2.0, -3.0, 1.2))
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, "chair_%s_%s.png" % (TAG, name))
    bpy.ops.render.render(write_still=True)


for n in only:
    make(n)
