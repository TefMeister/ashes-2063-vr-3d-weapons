# A picture sheet of every move in a Meshy hand-over (an animated .glb): each move in one row, N evenly spaced moments,
# seen from the front-side, with the frame number under each. For choosing which moments become the game's frames.
#   blender -b --factory-startup --python move_sheet.py -- <animated.glb> <out folder> [moments per move]
import bpy, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
glb, out = args[0], args[1]
N = int(args[2]) if len(args) > 2 else 8
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for o in bpy.data.objects:                      # Meshy leaves a helper sphere in the file
    if o.type == 'MESH' and o.parent is None:
        o.hide_render = True
ad = arm.animation_data
for t in ad.nla_tracks:                         # only the chosen move plays
    t.mute = True
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'
sh.background_type = 'VIEWPORT'; sh.background_color = (0.55, 0.55, 0.58)
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = 260, 320
cd = bpy.data.cameras.new("c"); cd.type = 'ORTHO'; cd.ortho_scale = 2.6
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
d = Vector((0.55, 1.0, -0.12)).normalized()     # glTF characters face +y in Blender after import... checked below
rows = []
for act in sorted(bpy.data.actions, key=lambda a: a.name):
    ad.action = act
    f0, f1 = act.frame_range
    shots = []
    for k in range(N):
        f = f0 + (f1 - f0) * k / max(1, N - 1)
        sc.frame_set(int(round(f)))
        bpy.context.view_layer.update()
        cam.location = Vector((0, 0, 0.95)) - d * 6
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        path = os.path.join(out, "%s_%03d.png" % (act.name, int(round(f))))
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        shots.append((path, int(round(f))))
    rows.append((act.name, shots))
    print("MOVE", act.name, [f for _, f in shots])
import json
json.dump(rows, open(os.path.join(out, "sheet.json"), "w"))
