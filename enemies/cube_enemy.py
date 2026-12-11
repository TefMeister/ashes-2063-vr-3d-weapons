# A still cube enemy from one Meshy .glb: the body in the guns' mixed cubes, the head through the face pass
# (tools/face_pass.py), then an MD3 for the game and pictures to judge it. 2026-12-11, Build PC.
# For enemies with no moves yet (the Scabbie Savage, the Pit Fiend beasts): Tefa 2026-12-11, "with the beasts, we need to
# animate them somehow - i think we gotta wait until i get my meshy credits". Until then the game shows this one stance
# on every walking and attacking frame, and the death frames tip it over (TIPS).
#   blender -b --factory-startup --python cube_enemy.py -- <meshy.glb> <out folder> <name> --height <metres>
#       [--kind person|beast] [--step 0.5|0.25] [--face x,y,z,r] [--no-face] [--turn <degrees>]
# Out: <name>.md3 (frames: stand + the tips), <name>_skin.png, <name>.blend, <name>_pic_*.png.
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
CUBEKIT = os.environ.get("CUBEKIT", os.path.join(os.path.expanduser("~"), "github-backups", "blender-cubekit"))
sys.path.insert(0, CUBEKIT)
sys.path.insert(0, os.path.join(HERE, "..", "sprite3d"))
sys.path.insert(0, os.path.join(HERE, "tools"))
import forge_bl, sharp_kit, face_pass
exec(open(os.path.join(HERE, "..", "kit", "gz_md3.py")).read())   # write_md3
MAX_SURFACE_VERTS = 60000        # GZDoom reads at most 32 surfaces; big surfaces are fine (cube_thug.py)

# ---- settings (the thugs' own, cube_thug.py, so every enemy shares one cube size and one look) ----
CUBE_M = 0.0034 * 8              # 27.2 mm whole cube
UNITS_PER_M = 56.0 / 1.80        # map units per metre in the game: the thug, 1.80 m, stands 56 units (after Scale)
NEAR = 0.45                      # a cell within this many cubes of the surface counts as solid (thin parts)
MIX_NEAR = 0.25                  # in the mixed fill, a point this close to the surface is inside
MIX_THIN_NBRS = 3                # a cell with this few solid neighbours or fewer stays whole (thin bits)
TEX_SIDE = 512                   # body: texture shrunk to this, half own colour, half block (the thugs' smudge)
FACE_TEX_SIDE = 2048             # face: the full-size texture
SMUDGE, BLOCK, WOBBLE = 0.5, 2, 0.05
WELD_M = 0.0005
TIPS = {'person': {'stand': 0, 'fall1': 35, 'fall2': 65, 'lying': 90},     # degrees back about the heels
        'beast': {'stand': 0, 'fall1': 30, 'fall2': 60, 'lying': 90}}       # degrees rolled onto its side
FACE_EYE_SHARE = 0.925           # a person's face zone no higher than eye level (cube_thug.py, the same rule)
FACE_ZONE = {'person': (0.11, 0.085), 'beast': (0.16, 0.20)}  # auto zone: (top/front share taken, radius share of height)

args = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, NAME = args[0], os.path.abspath(args[1]), args[2]


def opt(name, default=None):
    return args[args.index(name) + 1] if name in args else default


HEIGHT = float(opt("--height", "1.8"))
ACTOR_SCALE = float(opt("--actor-scale", "0.8"))   # the actor's own Scale: the engine multiplies the model by it
                                                   # (models.cpp), so the model is made that much bigger (cube_thug.py)
KIND = opt("--kind", "person")
STEP = float(opt("--step", "0.5"))
TURN = opt("--turn")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---- load, weld, stand on z = 0, centred, facing -y ----
bpy.ops.import_scene.gltf(filepath=GLB)
src = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.polygons))
img = None
for slot in src.material_slots:
    mt = slot.material
    b = next((n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if mt and mt.node_tree else None
    if b and b.inputs[0].links and getattr(b.inputs[0].links[0].from_node, 'image', None):
        img = b.inputs[0].links[0].from_node.image
        break
rest = bmesh.new(); rest.from_mesh(src.data); rest.transform(src.matrix_world)
bmesh.ops.remove_doubles(rest, verts=rest.verts, dist=WELD_M * 0.2)
bmesh.ops.triangulate(rest, faces=rest.faces)
if KIND == 'beast' or TURN is not None:
    if TURN is not None:
        ang = math.radians(float(TURN))
    else:                        # the body's long axis (its spine) along y; the head is the end that sits higher
        xs = [v.co.x for v in rest.verts]; ys = [v.co.y for v in rest.verts]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs); syy = sum((y - my) ** 2 for y in ys)
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        axis = 0.5 * math.atan2(2 * sxy, sxx - syy)          # long axis angle from +x
        ang = math.pi / 2 - axis                              # turn it onto +y
    R = Matrix.Rotation(ang, 4, 'Z')
    rest.transform(R)
    if KIND == 'beast' and TURN is None:
        # the head end: the end whose top is higher (a hunched beast's shoulders and head stand above its hips)
        ys = sorted(v.co.y for v in rest.verts); lo_y, hi_y = ys[0], ys[-1]; L = hi_y - lo_y
        top_lo = max((v.co.z for v in rest.verts if v.co.y < lo_y + 0.3 * L), default=0)
        top_hi = max((v.co.z for v in rest.verts if v.co.y > hi_y - 0.3 * L), default=0)
        if top_hi > top_lo:
            rest.transform(Matrix.Rotation(math.pi, 4, 'Z')); ang += math.pi
    print("turned", round(math.degrees(ang) % 360, 1), "degrees")
zs = [v.co.z for v in rest.verts]
k = HEIGHT / (max(zs) - min(zs)); z0 = min(zs)
xs = [v.co.x for v in rest.verts]; ys = [v.co.y for v in rest.verts]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
for v in rest.verts:
    v.co = Vector(((v.co.x - cx) * k, (v.co.y - cy) * k, (v.co.z - z0) * k))
rest.verts.ensure_lookup_table(); rest.faces.ensure_lookup_table(); rest.normal_update()
tree = BVHTree.FromBMesh(rest)
uvl = rest.loops.layers.uv.active
face_uv = [tuple(lp[uvl].uv.copy().to_3d() for lp in f.loops) for f in rest.faces]
print("faces", len(rest.faces), "texture", img.name if img else None, tuple(img.size) if img else None)


def shrink(side):
    s = img.copy(); s.scale(side, side)
    px = s.pixels[:]
    bpy.data.images.remove(s)
    return [(px[i], px[i + 1], px[i + 2]) for i in range(0, len(px), 4)], side


TEX = shrink(TEX_SIDE) if img else None
FTEX = shrink(FACE_TEX_SIDE) if img else None


def paint(loc, fi, tex=None):
    from mathutils.geometry import barycentric_transform
    t, side = tex or FTEX
    a, b, c = (lp.vert.co for lp in rest.faces[fi].loops)
    ua, ub, uc = face_uv[fi]
    u = barycentric_transform(loc, a, b, c, ua, ub, uc)
    s = min(side - 1, max(0, int((u.x % 1.0) * side)))
    r = min(side - 1, max(0, int((u.y % 1.0) * side)))
    return t[r * side + s]


def _byte(c):
    return int(round(255 * min(1.0, max(0.0, c))))


# ---- the face zone ----
lo = Vector((min(v.co.x for v in rest.verts), min(v.co.y for v in rest.verts), 0.0))
hi = Vector((max(v.co.x for v in rest.verts), max(v.co.y for v in rest.verts), HEIGHT))
if opt("--face"):
    fx, fy, fz, fr = (float(t) for t in opt("--face").split(","))
    ZONE = (Vector((fx, fy, fz)), fr)
else:
    share, rad = FACE_ZONE[KIND]
    if KIND == 'person':         # the head: the top of the body, its middle pushed forward to the face
        pts = [v.co for v in rest.verts if v.co.z > HEIGHT * (1 - share)]
    else:                        # a beast's head: the front end (-y), above the knees
        L = hi.y - lo.y
        pts = [v.co for v in rest.verts if v.co.y < lo.y + share * L and v.co.z > 0.35 * HEIGHT]
    c = sum(pts, Vector()) / len(pts)
    front = min(p.y for p in pts)
    c = Vector((c.x, (c.y + front) / 2, min(c.z, FACE_EYE_SHARE * HEIGHT) if KIND == 'person' else c.z))
    ZONE = (c, rad * HEIGHT)
print("face zone centre", tuple(round(v, 3) for v in ZONE[0]), "radius", round(ZONE[1], 3))

# ---- cells, colour, mixed cubes ----
DIRS = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
NB6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
LO = Vector((math.floor(lo.x / CUBE_M) * CUBE_M, math.floor(lo.y / CUBE_M) * CUBE_M, 0.0))


def world(x, y, z):
    return LO + Vector((x * CUBE_M, y * CUBE_M, z * CUBE_M))


def body_colour(cell, p):
    i, j, kz = cell
    if not TEX:
        return (128, 120, 110)
    bc = world((math.floor(i / BLOCK) + 0.5) * BLOCK, j + 0.5, (math.floor(kz / BLOCK) + 0.5) * BLOCK)
    l1, n1, f1, d1 = tree.find_nearest(p); l2, n2, f2, d2 = tree.find_nearest(bc)
    own, blk = paint(l1, f1, TEX), paint(l2, f2, TEX)
    w = 1.0 + WOBBLE * (2.0 * ((i * 73856093 ^ j * 19349663 ^ kz * 83492791) % 1000) / 999.0 - 1.0)
    return tuple(_byte((blk[n] * (1 - SMUDGE) + own[n] * SMUDGE) * w) for n in range(3))


def votes(p):
    return sum(1 for d in DIRS if (lambda h: h[0] is not None and h[1].dot(d) > 0)(tree.ray_cast(p, d)))


ni, nj, nk = (int(math.ceil((hi[a] - LO[a]) / CUBE_M)) + 1 for a in range(3))
cells = {}
for i in range(-1, ni + 1):
    for j in range(-1, nj + 1):
        for kz in range(0, nk + 1):
            p = world(i + 0.5, j + 0.5, kz + 0.5)
            loc, nrm, fi, dist = tree.find_nearest(p)
            if loc is None:
                continue
            if dist < NEAR * CUBE_M or votes(p) >= 4:
                cells[(i, j, kz)] = body_colour((i, j, kz), p)
print("cells", len(cells))

m = sharp_kit.start(NAME)


def inside(x, y, z):
    c = (math.floor(x), math.floor(y), math.floor(z))
    if c not in cells:
        return False
    nb = sum(1 for d in NB6 if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) in cells)
    if nb == 6 or nb <= MIX_THIN_NBRS:
        return True
    p = world(x, y, z)
    loc, nrm, fi, dist = tree.find_nearest(p)
    if loc is None:
        return False
    return dist < MIX_NEAR * CUBE_M or votes(p) >= 4


def col(x, y, z):
    return cells.get((math.floor(x), math.floor(y), math.floor(z)), (60, 60, 60))


ks = list(cells)
b0 = [min(c[a] for c in ks) - 1 for a in range(3)]
b1 = [max(c[a] for c in ks) + 2 for a in range(3)]
sharp_kit.chunky(m, inside, (b0[0], b1[0], b0[1], b1[1], b0[2], b1[2]), col, part='body')
if "--no-face" not in args and img:
    n = face_pass.face_pass(m, world, tree, paint, ZONE, step=STEP, cube_m=CUBE_M)
    print("face pass:", n, "small cubes of", STEP, "in the face zone")

# ---- one Blender object on a palette skin (as cube_thug.to_objects) ----
fs = m.faces()
pal = {}
for _, _, _, rgb in fs:
    pal.setdefault(tuple(int(round(c)) for c in rgb), len(pal))
side = max(1, math.ceil(math.sqrt(len(pal))))
pimg = bpy.data.images.new(NAME + "_palette", side, side, alpha=False)
px = [0.0] * (side * side * 4)
for rgb, i in pal.items():
    px[i * 4:i * 4 + 4] = [rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0, 1.0]
pimg.pixels.foreach_set(px)
SKIN = NAME + "_skin.png"
pimg.filepath_raw = os.path.join(OUT, SKIN); pimg.file_format = 'PNG'; pimg.save()
mat = forge_bl._material(NAME + "_cubes", pimg)
verts, polys, uvs = [], [], []
for _, corners, d, rgb in fs:
    i = pal[tuple(int(round(c)) for c in rgb)]
    uv = ((i % side) + 0.5) / side, ((i // side) + 0.5) / side
    pts = [LO + Vector(c) * CUBE_M for c in corners]
    if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(Vector(d)) < 0:
        pts.reverse()
    polys.append([len(verts) + t for t in range(4)]); verts += pts; uvs += [uv] * 4
me = bpy.data.meshes.new(NAME)
me.from_pydata([tuple(p) for p in verts], [], polys); me.update()
me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for uv in uvs for c in uv])
me.materials.append(mat)
for o in list(bpy.data.objects):          # only the cubes stay (the smooth Meshy body hid them in the pictures)
    bpy.data.objects.remove(o)
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
print("cubes by size", m.counts(), "triangles", 2 * len(polys), "colours", len(pal))

# ---- MD3: GZDoom wants +X forward, +Y left, +Z up; the model faces Blender -y, its left is Blender +x ----
tips = TIPS[KIND]
uvd = me.uv_layers.active.data
back = max(v.co.y for v in me.vertices)
right = min(v.co.x for v in me.vertices)
frames = [[] for _ in tips]; tuv = []
for poly in me.polygons:
    loops = list(poly.loop_indices)
    for t in range(1, len(loops) - 1):
        for li in (loops[0], loops[t], loops[t + 1]):
            p = me.vertices[me.loops[li].vertex_index].co
            for fi, deg in enumerate(tips.values()):
                if KIND == 'person':      # falls back about the back of the heels
                    T = Matrix.Translation((0, back, 0)) @ Matrix.Rotation(math.radians(-deg), 4, 'X') \
                        @ Matrix.Translation((0, -back, 0))
                else:                     # rolls onto its right side
                    T = Matrix.Translation((right, 0, 0)) @ Matrix.Rotation(math.radians(-deg), 4, 'Y') \
                        @ Matrix.Translation((-right, 0, 0))
                q = T @ p; nn = (T.to_3x3() @ poly.normal).normalized()
                u = UNITS_PER_M / ACTOR_SCALE
                frames[fi].append(((-q.y * u, q.x * u, q.z * u), (-nn.y, nn.x, nn.z)))
            tuv.append(tuple(uvd[li].uv))
tris = [(a, a + 1, a + 2) for a in range(0, len(tuv), 3)]
PATH = opt("--path", "models/" + NAME)
nsurf, nv, nt = write_md3(os.path.join(OUT, NAME + ".md3"), NAME, frames, (tris, tuv), PATH + "/" + SKIN)
print("md3", NAME, len(frames), "frames (", ", ".join(tips), ")", nsurf, "surfaces", nt, "tris; game size after Scale",
      tuple(round((hi[a] - lo[a]) * UNITS_PER_M, 1) for a in range(2)) + (round(HEIGHT * UNITS_PER_M, 1),))
open(os.path.join(OUT, NAME + "_surfaces.txt"), "w").write(str(nsurf))

# ---- pictures: whole body front, side, three-quarter, and the face close ----
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_WORKBENCH'
except TypeError:
    pass
sc.display.shading.light = 'FLAT'
sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x, sc.render.resolution_y = 800, 800
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
mid = Vector((0, (lo.y + hi.y) / 2, HEIGHT / 2))
span = max(hi.x - lo.x, hi.y - lo.y, HEIGHT)
shots = [("front", mid, Vector((0, -1, 0.05)), span * 1.1), ("side", mid, Vector((1, 0, 0.05)), span * 1.1),
         ("threequarter", mid, Vector((0.7, -1, 0.35)), span * 1.2),
         ("face", ZONE[0], Vector((0, -1, 0.08)), ZONE[1] * 2.6),
         ("face34", ZONE[0], Vector((0.8, -1, 0.15)), ZONE[1] * 2.6)]
for tag, at, d, scale in shots:
    cam.data.ortho_scale = scale
    cam.location = at + d.normalized() * 6
    cam.rotation_euler = (at - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"{NAME}_pic_{tag}.png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, NAME + ".blend"))
print("done", NAME)
