# Loose pistol rounds built from simple shapes (2026-12-13). TRELLIS.2 merged the .45 rounds of Tefa's picked picture
# into one lump, so small round things like cartridges are built here: a brass case with a rim, a rounded copper
# bullet, copies laid out as in the picture (two upright side by side, one lying in front), then cube_prop.py.
#   blender -b --factory-startup --python build_rounds.py -- <out.glb> <look>
# looks: clean (bright brass, copper tip: Tefa's pick 3), old (dark tarnished brass with green spots, dull brown tips,
#        in a heap), dusty (dull brass, scratched, two standing and two lying)
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:]
OUT, LOOK = args[0], args[1]

CASE_R, CASE_L, RIM_R, RIM_L = 1.0, 3.6, 1.08, 0.18      # a .45 ACP: 12 mm wide, 23 mm case, 32 mm overall
TIP_L = 1.7
COLOURS = {   # (case, rim, tip, spot) as 0-255
    "clean": ((214, 166, 74), (190, 140, 60), (184, 104, 64), None),
    "old": ((160, 124, 62), (132, 102, 52), (138, 86, 58), (104, 112, 70)),
    "dusty": ((176, 140, 80), (150, 118, 66), (150, 96, 70), (190, 180, 160)),
}
LAYOUT = {    # (x, y, lying?, turn degrees)
    "clean": [(-1.15, 0.0, False, 0), (1.15, 0.2, False, 0), (0.6, -2.6, True, 20)],
    "old": [(-1.6, 0.0, True, 70), (0.6, 0.6, True, 140), (0.2, -1.6, True, 10), (0.4, -0.4, True, 95)],
    "dusty": [(-1.1, 0.4, False, 0), (1.3, 0.8, False, 0), (-0.4, -2.4, True, -25), (2.2, -1.8, True, 60)],
}

bpy.ops.wm.read_factory_settings(use_empty=True)
# a 4-texel picture: case, rim, tip, spot; every face's UV points at one texel
img = bpy.data.images.new("rounds", 4, 1)
cols = list(COLOURS[LOOK])
cols[3] = cols[3] or cols[0]
px = []
for c in cols:
    px += [v / 255.0 for v in c] + [1.0]                    # a byte picture holds sRGB values as they are (2.2 darkened it)
img.pixels = px
img.filepath_raw = OUT.replace(".glb", "_tex.png")
img.file_format = "PNG"
img.save()
mat = bpy.data.materials.new("rounds")
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = img
tex.interpolation = "Closest"
mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

bm = bmesh.new()
uvl = bm.loops.layers.uv.new()


def part(r, z0, z1, texel, segs=24, dome=False):
    """A ring of side faces from z0 to z1 (or a rounded tip when dome), capped, UVs on one texel."""
    u = (texel + 0.5) / 4.0
    rings = []
    if dome:
        steps = 6
        for k in range(steps + 1):
            a = (k / steps) * (math.pi / 2)
            rings.append((r * math.cos(a) if k < steps else 0.0001, z0 + (z1 - z0) * math.sin(a)))
    else:
        rings = [(r, z0), (r, z1)]
    vs = [[bm.verts.new((rr * math.cos(2 * math.pi * s / segs), rr * math.sin(2 * math.pi * s / segs), zz))
           for s in range(segs)] for rr, zz in rings]
    faces = []
    for a, b in zip(vs, vs[1:]):
        for s in range(segs):
            faces.append(bm.faces.new((a[s], a[(s + 1) % segs], b[(s + 1) % segs], b[s])))
    faces.append(bm.faces.new(list(reversed(vs[0]))))
    if not dome:
        faces.append(bm.faces.new(vs[-1]))
    for f in faces:
        for l in f.loops:
            l[uvl].uv = (u, 0.5)
    return [v for ring in vs for v in ring]


import random
rnd = random.Random(7)
for x, y, lying, turn in LAYOUT[LOOK]:
    before = set(bm.verts)
    part(RIM_R, 0.0, RIM_L, 1)
    part(CASE_R * 0.92, RIM_L, RIM_L + 0.25, 1)                 # the groove above the rim
    for k in range(6):                                          # the case in six rings, so tarnish makes patches, not
        z0 = RIM_L + 0.25 + (CASE_L - RIM_L - 0.25) * k / 6     # stripes the full length (a green line, Tefa 2026-12-13)
        part(CASE_R, z0, z0 + (CASE_L - RIM_L - 0.25) / 6, 0)
    part(CASE_R * 0.98, CASE_L, CASE_L + TIP_L, 2, dome=True)
    new = [v for v in bm.verts if v not in before]
    m = Matrix.Identity(4)
    if lying:
        m = Matrix.Translation((0, 0, RIM_R)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")
    bmesh.ops.transform(bm, matrix=Matrix.Translation((x, y, 0)) @ m, verts=new)
# spots of tarnish / dust: a few faces of each case recoloured
if COLOURS[LOOK][3]:
    for f in bm.faces:
        if f.loops[0][uvl].uv.x == 0.125 and abs(f.normal.z) < 0.5 and rnd.random() < 0.12:
            for l in f.loops:
                l[uvl].uv = (3.5 / 4.0, 0.5)
me = bpy.data.meshes.new("rounds")
bm.to_mesh(me)
ob = bpy.data.objects.new("rounds", me)
ob.data.materials.append(mat)
bpy.context.scene.collection.objects.link(ob)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB")
print("rounds", LOOK, OUT)
