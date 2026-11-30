# A picture of every pose a cube_thug.py build saved in its <variant>_test.blend, from the front and from his right.
#   blender -b <out>/<variant>_test.blend --python pose_sheet.py -- <out picture prefix>
# Made 2026-12-01 to check where the red thug's shotgun sits in each pose (Blender's quick renderer, the skin's colours).
import bpy, sys, math
from mathutils import Vector

prefix = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_WORKBENCH'
except TypeError:
    pass
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'TEXTURE'
obs = [o for o in sc.objects if o.type == 'MESH' and any(m and m.name.endswith('_cubes') for m in o.data.materials)]   # cube figures only, not the smooth source
xs = [o.location.x for o in obs]
lo, hi = min(xs) - 0.8, max(xs) + 0.8
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = 'ORTHO'
for tag, rot in (("front", 0.0), ("side", math.pi / 2)):
    for o in obs:                                  # each figure turned on its own spot for the side view
        o.rotation_euler = (0, 0, rot)
    cam.data.ortho_scale = (hi - lo)
    cam.location = Vector(((lo + hi) / 2, -30.0, 0.9))
    cam.rotation_euler = (math.pi / 2, 0, 0)
    sc.render.resolution_x = int(220 * len(obs))
    sc.render.resolution_y = 420
    cam.data.ortho_scale = max(hi - lo, 2.1 * sc.render.resolution_x / sc.render.resolution_y)
    sc.render.filepath = f"{prefix}_{tag}.png"
    bpy.ops.render.render(write_still=True)
    print("sheet", sc.render.filepath, [o.name for o in sorted(obs, key=lambda o: o.location.x)])
