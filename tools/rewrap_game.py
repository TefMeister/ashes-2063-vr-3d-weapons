"""A light game copy of a heavy TRELLIS.2 model with ONE closed skin and freshly laid paint (2026-12-23, ASH-053):

    blender -b --factory-startup --python rewrap_game.py -- <master.glb> <skin.ply> <out.glb> [--faces 40000] [--size 4096] [--tone 0.7]

TRELLIS.2 lays its paint in thousands of tiny scraps and the surface is cut open along each of them. slim_game.py keeps that
layout, so under about 100,000 triangles the skin tears into shards (seen on the Scavenger's body at 40,000); closing the cuts
and slimming that was worse, the crumbs inside kept their triangles and the outside went flat. Here the closed outer skin from
body/outer_skin.py is slimmed, gets a new layout of its own, and the heavy model's colours and fine bumps are painted onto it
(Cycles, graphics card). Written into the .glb: a colour picture and a bump picture. The master is not touched.

--tone: TRELLIS.2 paints leather and cloth darker than the picture, because it expects shine to be added back (measured on the
Scavenger: leather 2.4 times, jeans 1.4 times). The game adds none, so the dark tones are lifted (brightness to this power,
1 = as it is); plain greys of middle brightness (knee pads, metal) stay as they are."""
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
T0 = time.time()


def opt(name, default):
    return type(default)(argv[argv.index(name) + 1]) if name in argv else default


FACES, SIZE = opt("--faces", 40000), opt("--size", 4096)


def say(*a):
    print("REWRAP", *a, "| %.0f s" % (time.time() - T0), flush=True)


def only(*obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[-1]


def graphics_card(scn):
    scn.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type != "CPU"
            scn.cycles.device = "GPU"
            return
        except TypeError:
            continue
    say("no graphics card for Cycles, the processor does it")


def picture(name, mat, colour):
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    return img, tex


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
high = next(o for o in bpy.context.scene.objects if o.type == "MESH")
only(high)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
size = max(high.dimensions)

bpy.ops.wm.ply_import(filepath=argv[1])
low = bpy.context.view_layer.objects.active
low.name = "slim"
low.data.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))      # the .glb's own axes to Blender's
only(low)
say("skin of %d triangles" % len(low.data.polygons))
dec = low.modifiers.new("slim", "DECIMATE")
dec.ratio, dec.use_collapse_triangulate = min(1.0, FACES / len(low.data.polygons)), True
bpy.ops.object.modifier_apply(modifier="slim")
low.data.polygons.foreach_set("use_smooth", [True] * len(low.data.polygons))
say("slimmed to %d triangles" % len(low.data.polygons))

for layer in list(low.data.uv_layers):
    low.data.uv_layers.remove(layer)
low.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.0012, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
say("new layout")

mat = bpy.data.materials.new("game")
mat.use_nodes = True
low.data.materials.clear()
low.data.materials.append(mat)
low.data.polygons.foreach_set("material_index", [0] * len(low.data.polygons))
scn = bpy.context.scene
graphics_card(scn)
scn.cycles.samples = 4
bake = scn.render.bake
bake.use_selected_to_active, bake.cage_extrusion, bake.max_ray_distance, bake.margin = True, size * 0.006, size * 0.016, 12

for m in high.data.materials:                       # the heavy model's paint shines by itself: no light in the picture
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    src = bsdf.inputs["Base Color"].links[0].from_socket
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(src, em.inputs["Color"])
    end = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    m["keep"] = bsdf.name
    nt.links.new(em.outputs["Emission"], end.inputs["Surface"])
paint, paint_tex = picture("colour", mat, True)
mat.node_tree.nodes.active = paint_tex
only(high, low)
bpy.ops.object.bake(type="EMIT")
say("colours laid")
for m in high.data.materials:
    nt = m.node_tree
    end = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    nt.links.new(nt.nodes[m["keep"]].outputs["BSDF"], end.inputs["Surface"])
bump, bump_tex = picture("bumps", mat, False)
mat.node_tree.nodes.active = bump_tex
bake.normal_space = "TANGENT"
bpy.ops.object.bake(type="NORMAL")
say("bumps laid")

TONE = opt("--tone", 1.0)
if TONE != 1.0:
    a = np.empty(SIZE * SIZE * 4, np.float32)
    paint.pixels.foreach_get(a)
    a = a.reshape(-1, 4)
    top = np.maximum(a[:, :3].max(1), 1e-4)
    lum = np.maximum(a[:, :3] @ np.array([0.3, 0.59, 0.11], np.float32), 1e-4)
    grey = np.clip((0.20 - (top - a[:, :3].min(1)) / top) / 0.07, 0, 1) * np.clip((lum - 0.22) / 0.06, 0, 1)
    up = lum ** (TONE + (1 - TONE) * grey) / lum
    black = np.clip((0.09 - lum) / 0.05, 0, 1)[:, None]                   # near black has no colour of its own: lifted, it went navy
    a[:, :3] = a[:, :3] * (1 - black) + lum[:, None] * black
    a[:, :3] = np.clip(a[:, :3] * up[:, None] * np.array([1.04, 1.0, 0.95], np.float32), 0, 1)
    paint.pixels.foreach_set(a.ravel())
    paint.update()
    say("dark tones lifted")

nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(paint_tex.outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(bump_tex.outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
bsdf.inputs["Roughness"].default_value = 0.8
for im in (paint, bump):
    im.pack()
bpy.data.objects.remove(high, do_unlink=True)
only(low)
bpy.ops.export_scene.gltf(filepath=argv[2], export_format="GLB")
say("SAVED", argv[2].replace("\\", "/").split("/")[-1], "%d triangles, %d points" % (len(low.data.polygons), len(low.data.vertices)))
