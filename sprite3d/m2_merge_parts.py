"""Join a Meshy gun that came in several pieces into one textured piece (2026-12-12, the Silenced Machine Pistol: Meshy
kept the plain Machine Pistol and added the suppressor as a second, unpainted piece; meshy_kit.Meshy reads only one).
    blender -b --factory-startup --python m2_merge_parts.py -- <in.glb> <out.glb> [x y z]
The piece with a painted texture keeps its paint. Every other piece takes the paint of the textured piece's surface
point nearest to (x, y, z) in the .glb's own metres (default: the textured piece's muzzle end, -x, at its barrel
height), so a suppressor reads as the barrel's dark metal. The result is one mesh with the textured piece's material."""
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:]
src, out = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']


def painted(o):
    for m in o.data.materials:
        if m and m.node_tree:
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b and b.inputs[0].links and getattr(b.inputs[0].links[0].from_node, 'image', None):
                return True
    return False


main = next(o for o in meshes if painted(o))
others = [o for o in meshes if o is not main]
bm = bmesh.new(); bm.from_mesh(main.data); bm.transform(main.matrix_world)
bm.faces.ensure_lookup_table()
tree = BVHTree.FromBMesh(bm)
if len(a) >= 5:
    at = Vector(tuple(float(v) for v in a[2:5]))
else:                                       # the muzzle end: the lowest x, at the height of the points there
    lo = min(v.co.x for v in bm.verts)
    tip = [v.co for v in bm.verts if v.co.x < lo + 0.02]
    at = sum(tip, Vector()) / len(tip)
loc, nrm, fi, d = tree.find_nearest(at)
uvl = bm.loops.layers.uv.active
uv = bm.faces[fi].loops[0][uvl].uv.copy()
print("MERGE paint for the other pieces from", tuple(round(v, 3) for v in loc), "uv", tuple(round(v, 4) for v in uv))
bm.free()
for o in others:
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    for d_ in me.uv_layers.active.data:
        d_.uv = uv
    me.materials.clear()
    me.materials.append(main.data.materials[0])
bpy.ops.object.select_all(action='DESELECT')
for o in [main] + others:
    o.select_set(True)
bpy.context.view_layer.objects.active = main
bpy.ops.object.join()
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True)
print("MERGE wrote", out, "pieces joined:", 1 + len(others))
