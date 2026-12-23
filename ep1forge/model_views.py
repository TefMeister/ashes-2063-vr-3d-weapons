"""One picture of a 3D model from six sides, to judge it by eye (Blender, no window):
    blender -b --factory-startup --python model_views.py -- <out.png> <model.glb> [more.glb ...]
One row per model: the picture's side, the other side, from above, from the front end, from behind and above, and the same
from the front. With --person before <out.png>: a standing figure large, from the front, his left, the back and his right (the
two sides, front and back turned a little), and the same four of the chest and head. Unlit colours from the model's own paint with a soft studio light, a grey ground so dark guns show."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

W, H = 560, 360
VIEWS = (("picture side", (0, -1, 0)), ("other side", (0, 1, 0)), ("above", (0, -0.001, 1)), ("front end", (1, 0, 0)),
         ("behind", (-0.75, -0.8, 0.55)), ("front", (0.75, 0.8, 0.45)))
PERSON = (("front", (0, -1, 0)), ("his left", (1, 0, 0)), ("back", (0, 1, 0)), ("his right", (-1, 0, 0)))


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    global W, H
    person = args[0] == "--person"
    if person:
        args, W, H = args[1:], 640, 900
    out, files = args[0], args[1:]
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "TEXTURE", True
    sh.background_type, sh.background_color = "VIEWPORT", (0.42, 0.43, 0.47)
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = W, H
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera, cam.data.type = cam, "ORTHO"
    rows = []
    for f in files:
        for o in [o for o in bpy.data.objects if o is not cam]:
            bpy.data.objects.remove(o)
        bpy.ops.import_scene.gltf(filepath=f)
        obs = [o for o in bpy.data.objects if o.type == "MESH"]
        pts = np.array([o.matrix_world @ Vector(c) for o in obs for c in o.bound_box])
        lo, hi = pts.min(0), pts.max(0)
        mid, size = Vector((lo + hi) / 2), hi - lo
        print("VIEW %s: %.3f x %.3f x %.3f, %d faces" % ((os.path.basename(f),) + tuple(size) + (
            sum(len(o.data.polygons) for o in obs),)), flush=True)
        cells = []
        shots = [(n, d, 0) for n, d in VIEWS] if not person else [(n, d, k) for k in (0, 1) for n, d in PERSON]
        for name, d, close in shots:
            d = Vector(d).normalized()
            cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            cam.location = mid + d * 10
            rot = np.array(cam.rotation_euler.to_matrix())
            c = (np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) - np.array(mid)) @ rot
            cam.data.ortho_scale = 1.08 * max(np.ptp(c[:, 0]) * max(1, H / W), np.ptp(c[:, 1]) * max(1, W / H))
            if close:                                                   # chest and head: the top 45 % of the figure
                cam.data.ortho_scale = 0.45 * size[2] * max(1, W / H) * 1.06
                cam.location = Vector((mid[0], mid[1], hi[2] - 0.225 * size[2])) + d * 10
            tmp = out + ".tmp.png"
            sc.render.filepath = tmp
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(tmp)
            a = np.empty(W * H * 4, "f")
            im.pixels.foreach_get(a)
            bpy.data.images.remove(im)
            cells.append(a.reshape(H, W, 4))
        rows += [np.concatenate(cells[:4], 1), np.concatenate(cells[4:], 1)] if person else [np.concatenate(cells, 1)]
    pic = np.concatenate(rows[::-1], 0)
    im = bpy.data.images.new("sheet", pic.shape[1], pic.shape[0])
    im.pixels.foreach_set(pic.ravel())
    im.filepath_raw, im.file_format = out, "PNG"
    im.save()
    os.remove(out + ".tmp.png")


main()
