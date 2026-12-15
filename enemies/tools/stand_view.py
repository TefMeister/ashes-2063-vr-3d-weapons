# One pose of a cube_thug.py build, front and three-quarter, flat light (the skin's own colours, as the game's unlit
# models show them). Made 2026-12-15 to put the darker thugs beside the old ones and the game's sprite.
#   blender -b <out>/<variant>_test.blend --python stand_view.py -- <out.png> [pose, default stand]
import bpy, sys, math
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out_png = args[0]
pose = args[1] if len(args) > 1 else "stand"
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_WORKBENCH'
except TypeError:
    pass
sc.display.shading.light = 'FLAT'
sc.display.shading.color_type = 'TEXTURE'
sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = False
if sc.world is None:
    sc.world = bpy.data.worlds.new("w")
sc.world.color = (1, 1, 1)
ob = sc.objects[pose]
for o in sc.objects:
    if o.type == 'MESH':
        o.hide_render = o is not ob
for img in bpy.data.images:          # the palette skin: crisp, no blending between neighbouring palette cells
    img.alpha_mode = 'NONE'
for m in bpy.data.materials:
    if m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                n.interpolation = 'Closest'
pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
mid = (lo + hi) / 2
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = (hi.z - lo.z) * 1.08
sc.render.resolution_x, sc.render.resolution_y = 360, 640
paths = []
for i, deg in enumerate((0, 35)):                # he faces -y: the camera stands at -y, then turned round to his right
    a = math.radians(deg)
    d = Vector((math.sin(a), -math.cos(a), 0))
    cam.location = mid + d * 6
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    p = out_png[:-4] + "_%d.png" % i
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    paths.append(p)
print("views", paths)
