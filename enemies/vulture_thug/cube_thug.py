# Vulture Thug (the 9mm enemy) as an animated cube model, from a Meshy .glb. THROWAWAY TEST (2026-11-29, Workshop).
#   blender -b --factory-startup --python cube_thug.py -- <meshy.glb> <out folder> [thug|goon]
# goon = the revolver Vulture Thug from the same body (VARIANTS below; Build PC 2026-11-29).
# The smooth Meshy body is cut into parts (thighs, shins, upper arms, forearms) by where each vertex is, each pose turns
# the parts at measured joints, and every pose is turned into cubes on its own (stop-motion: fresh cubes each frame).
# Shape: a cube is solid if its centre is inside the mesh (6-ray vote) or within NEAR cubes of the surface.
# Colour: from Meshy's own texture when the .glb has one (the "texture" export; 2026-11-29 Build PC, read like the
# guns'); the untextured "generate" export falls back to PLACEHOLDER colours by body region, from the sprite.
# Out: thug_test.pk3 = one MD3 per pose + one skin + MODELDEF on the game's own VUL1 frames.
import bpy, bmesh, sys, os, math, zipfile
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "..", "kit")         # this repo's weapons kit (gz_md3.py)
CUBEKIT = os.environ.get("CUBEKIT", os.path.join(os.path.expanduser("~"), "github-backups", "blender-cubekit"))
sys.path.insert(0, CUBEKIT)
import bl as ckbl                                   # cubekit: Space, make_objects (greedy quads + one atlas)
exec(open(os.path.join(KIT, "gz_md3.py")).read())   # write_md3

# ---- settings -------------------------------------------------------------------------------------------------
CUBE_M = 0.0034 * 8          # 8x the project cube (3.4 mm): 27.2 mm, about one pixel of the VUL1 sprite
HEIGHT_M = 1.80              # the thug standing, mohawk included
NEAR = 0.45                  # a cell within this many cubes of the surface counts as solid (thin parts)
GAME_HEIGHT = 56.0           # map units, after the actor's own Scale 0.8 (sprite VUL1A1 is 68 px * 0.8 = 54)
ACTOR_SCALE = 0.8            # PistolThug's Scale; the engine multiplies the model by it (models.cpp:78)
COLOURS = {                  # sRGB 0-255, picked by eye from VUL1A1
    'mohawk': (70, 150, 55), 'skin': (176, 120, 84), 'leather': (38, 36, 38), 'trousers': (52, 52, 56),
    'belt': (92, 64, 38), 'boots': (28, 26, 26), 'metal': (88, 90, 96)}
# joints, Blender metres with the feet on z = 0; he faces -y, his right is -x (measured from the mesh, 2026-11-29)
JOINT = {'hip_r': (-0.12, 0.08, 0.88), 'hip_l': (0.12, 0.08, 0.88), 'knee_r': (-0.24, 0.05, 0.48),
         'knee_l': (0.26, 0.05, 0.48), 'sho_r': (-0.22, 0.10, 1.40), 'sho_l': (0.24, 0.10, 1.40),
         'elb_r': (-0.32, 0.10, 1.08), 'elb_l': (0.36, 0.12, 1.08), 'neck': (0.0, 0.08, 1.50)}
PARENT = {'shin_r': 'thigh_r', 'shin_l': 'thigh_l', 'fore_r': 'arm_r', 'fore_l': 'arm_l'}
PIVOT = {'thigh_r': 'hip_r', 'thigh_l': 'hip_l', 'shin_r': 'knee_r', 'shin_l': 'knee_l',
         'arm_r': 'sho_r', 'arm_l': 'sho_l', 'fore_r': 'elb_r', 'fore_l': 'elb_l', 'head': 'neck'}
# a pose: {part: degrees about the side-to-side axis (negative = forward/up in front of him), or a tuple
# (that, about the up axis, out to his side)}. Options: '_tilt' = whole body tipped back this many degrees about the
# hips; '_ground' = lowered until the lowest cube touches the floor (sitting, sliding).
POSES = {
    'stand': {},
    'walk1': {'thigh_r': -24, 'thigh_l': 20, 'shin_l': 28, 'arm_r': 16, 'arm_l': -16, 'fore_l': -10},
    'walk2': {'thigh_r': -6, 'thigh_l': 6, 'shin_r': 34, 'arm_r': 4, 'arm_l': -4},
    'walk3': {'thigh_r': 20, 'thigh_l': -24, 'shin_r': 28, 'arm_r': -16, 'arm_l': 16, 'fore_r': -10},
    'walk4': {'thigh_r': 6, 'thigh_l': -6, 'shin_l': 34, 'arm_r': -4, 'arm_l': 4},
    'aimhalf': {'arm_r': (-30, 8), 'fore_r': -20},     # 2026-11-29: -82 put the hand at head height; now shoulder height
    'aim': {'arm_r': (-62, 12), 'fore_r': -8},
    'fire': {'arm_r': (-66, 12), 'fore_r': -20},         # the kick: forearm up a little more
    # the wall fake (2026-11-29): thrown backwards, slammed against the wall, sliding down it, sitting slumped
    'thrown': {'arm_r': -70, 'arm_l': -70, 'fore_r': -20, 'fore_l': -20, 'thigh_r': -25, 'thigh_l': -12,
               'shin_r': 30, 'shin_l': 18, 'head': 25, '_tilt': 30},
    'wallhit': {'arm_r': (-20, 0, 55), 'arm_l': (-20, 0, 55), 'fore_r': -10, 'fore_l': -10, 'head': 30},
    'slide': {'thigh_r': -55, 'thigh_l': -48, 'shin_r': 75, 'shin_l': 68, 'arm_r': (0, 0, 30), 'arm_l': (0, 0, 30),
              'head': 10, '_ground': True},
    'sit': {'thigh_r': -88, 'thigh_l': -82, 'shin_r': 6, 'shin_l': 12, 'arm_r': (-10, 0, 15), 'arm_l': (-10, 0, 15),
            'fore_r': -10, 'fore_l': -10, 'head': -35, '_ground': True},
}
WALL_POSES = ('thrown', 'wallhit', 'slide', 'sit')         # only the cube body (CubeThugBody) uses these
# where the standing body is cut into parts (metres, feet on z = 0; measured from the body's width per height)
CUT = {
    'head_z': 1.50, 'head_halfwidth': 0.16,              # above the neck and within the head's width: the head
    'arm_z': (0.60, 1.42),                               # arms hang between these heights
    'arm_reach': ((0.95, 0.31), (1.10, 0.24), (None, 0.21)),   # (below this height, the arm starts this far out)
    'elbow_z': 1.08,                                     # below: forearm and hand; above: upper arm
    'hip_z': 0.88, 'knee_z': 0.48,                       # below the hip: thigh; below the knee: shin
}
TILT_PIVOT = (0.0, 0.10, 0.90)   # the hips: '_tilt' tips the whole body back about here
GRID_LO = (-0.75, -1.0, 0.0)     # one cube grid for every pose (its low corner), so cubes line up between frames
WELD_M = 0.0005                  # Meshy vertices closer than this are joined before cutting
# region(): the placeholder colour bands stay inline on purpose; they go when a textured Meshy export arrives
# whole-body tips of the standing pose (degrees back about the heels), all frames of stand.md3
TIPS = {'stand': 0, 'flinch': 8, 'fall1': 35, 'fall2': 65, 'lying': 90}

# ---- variants: the same Meshy body for both Vulture Thugs of the game ---------------------------------------------
# goon = the revolver one (RevolverThug, sprite VUL2). Tefa 2026-11-29: "make the revolver goon look like this too, just
# with different hair colour and all over head, not just a mohawk - the one game uses, thinner and brown boots, no
# shoulder spikes" and "no crowbar in hand!".
VARIANTS = {
    'thug': {'path': 'models/cubethug', 'sprite': 'VUL1', 'body': ('CubeThugBody', 'CTHG'), 'pk3': 'thug_test.pk3',
             'classes': ('PistolThug', 'ThugTalkative', 'ThugTalkative3', 'DeadThug'), 'logic': True},
    'goon': {'path': 'models/cubegoon', 'sprite': 'VUL2', 'body': ('CubeGoonBody', 'CTGN'), 'pk3': 'goon_test.pk3',
             'classes': ('RevolverThug', 'ThugTalkative2'), 'logic': False,
             'slim': 0.88,            # body width and depth below the neck (the head keeps its size)
             'boots_z': 0.36,         # metres: below this the boots go brown
             'hair': True, 'cut_thin': True},
}
SLIM_RAMP = (1.45, 1.55)          # metres: the slimming fades out from here up to the neck
SLIM_Y_MID = 0.08                 # the body's front-to-back middle, what the depth is slimmed toward
BOOT_BROWN = (1.55, 1.00, 0.55)   # a boot's brightness times these, plus BOOT_LIFT: leather brown
BOOT_LIFT = (22, 12, 4)
HAIR = ((96, 58, 28), (150, 92, 44))     # dark and light ginger-brown, from the game's VUL2 sprite
HAIR_PAD = 1.0                    # cubes of hair outside the skull
HAIRLINE = (1.70, 1.56, 0.04, 0.16)      # hair above z 1.70 at the front (y <= 0.04), down to 1.56 at the back (y >= 0.16)
SKULL_Z = 1.60                    # the skull's middle height, for the hair cap's round shape
# thin bits shaved off (cubes only one or two thick, inside these areas of the standing body): the crowbar below the
# left fist and the spikes on the shoulder pads
THIN_AREAS = (((0.04, 0.80), (-0.40, 0.40), (0.30, 0.86)),            # x, y, z: the crowbar (it runs at fist height)
              ((0.10, 0.60), (-0.40, 0.40), (1.28, 1.64)),            # his left shoulder
              ((-0.60, -0.10), (-0.40, 0.40), (1.28, 1.64)))          # his right shoulder

glb, out = sys.argv[sys.argv.index("--") + 1:][:2]
VARIANT = (sys.argv[sys.argv.index("--") + 1:] + ['thug'] * 3)[2]
V = VARIANTS[VARIANT]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
src = [o for o in bpy.data.objects if o.type == 'MESH'][0]
rest = bmesh.new(); rest.from_mesh(src.data); rest.transform(src.matrix_world)
bpy.data.objects.remove(src)
zs = [v.co.z for v in rest.verts]; k = HEIGHT_M / (max(zs) - min(zs)); z0 = min(zs)
for v in rest.verts:
    v.co = Vector((v.co.x * k, v.co.y * k, (v.co.z - z0) * k))
bmesh.ops.remove_doubles(rest, verts=rest.verts, dist=WELD_M)
bmesh.ops.triangulate(rest, faces=rest.faces)
rest.verts.ensure_lookup_table(); rest.faces.ensure_lookup_table()


def base_colour_image(ob_mats):
    """The image feeding the material's Base Color, or None (the untextured 'generate' export)."""
    for m in ob_mats:
        if not (m and m.node_tree):
            continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b and b.inputs[0].links and getattr(b.inputs[0].links[0].from_node, 'image', None):
            return b.inputs[0].links[0].from_node.image
    return None


# ---- Meshy's own paint, read the way the guns are (sprite3d/meshy_kit.py, Tefa 2026-11-29: "the same sort of style
# as the weapons"): the texture shrunk, read at the nearest surface point, half the cube's own colour and half its
# BLOCK's, so it reads blocky and not photo-smooth; plus the guns' small cube-to-cube brightness wobble.
TEX_SIDE = 512               # the 2048 texture shrunk to this before reading (the guns: 256 for a much smaller thing)
SMUDGE = 0.5                 # share of the cube's own colour; the rest is its block's (meshy_kit.SMUDGE)
BLOCK = 2                    # cubes per colour block (a thug cube is already about one sprite pixel; the guns use 3)
WOBBLE = 0.05                # each cube a little lighter or darker than its neighbour, up to this share
_img = base_colour_image(bpy.data.materials)
TEX = None
if _img is not None:
    small = _img.copy(); small.scale(TEX_SIDE, TEX_SIDE)
    _px = small.pixels[:]
    TEX = [(_px[i], _px[i + 1], _px[i + 2]) for i in range(0, len(_px), 4)]
    _uv = rest.loops.layers.uv.active
    face_uv = [tuple(lp[_uv].uv.copy().to_3d() for lp in f.loops) for f in rest.faces]
print("colour:", "Meshy texture" if TEX else "placeholder regions (untextured file)")


def region(p):
    """Placeholder colour by where a point is on the STANDING body."""
    h = p.z / HEIGHT_M; ax = abs(p.x)
    if h > 0.93: return 'mohawk' if ax < 0.05 else 'skin'
    if h > 0.84: return 'skin' if ax < 0.11 else 'leather'
    if h > 0.555: return 'skin' if ax > 0.21 else 'leather'
    if h > 0.50: return 'skin' if ax > 0.30 else 'belt'
    if ax > 0.33: return 'metal'
    if h > 0.10: return 'trousers'
    return 'boots'


def part(p):
    """Which body part a standing-pose vertex belongs to."""
    x, z = p.x, p.z
    side = 'r' if x < 0 else 'l'
    if z > CUT['head_z'] and abs(x) < CUT['head_halfwidth']:
        return 'head'
    reach = next(r for below, r in CUT['arm_reach'] if below is None or z < below)
    if CUT['arm_z'][0] < z < CUT['arm_z'][1] and abs(x) > reach:
        return ('fore_' if z < CUT['elbow_z'] else 'arm_') + side
    if z < CUT['hip_z']:
        return ('shin_' if z < CUT['knee_z'] else 'thigh_') + side
    return 'body'


face_col = [COLOURS[region(f.calc_center_median())] for f in rest.faces]
vert_part = [part(v.co) for v in rest.verts]


def slim_at(z):
    s = V.get('slim', 1.0)
    t = min(1.0, max(0.0, (z - SLIM_RAMP[0]) / (SLIM_RAMP[1] - SLIM_RAMP[0])))
    return s + (1.0 - s) * t


if V.get('slim'):                 # after the parts are decided, so the cuts stay where they were measured
    for v in rest.verts:
        s = slim_at(v.co.z)
        v.co = Vector((v.co.x * s, SLIM_Y_MID + (v.co.y - SLIM_Y_MID) * s, v.co.z))
    for name, (x, y, z) in list(JOINT.items()):
        s = slim_at(z)
        JOINT[name] = (x * s, SLIM_Y_MID + (y - SLIM_Y_MID) * s, z)
face_rest = [f.calc_center_median() for f in rest.faces]     # where each face sits on the standing body
# the skull as a round shape for the hair cap, measured from close-up pictures of the smooth body (2026-11-29): forehead
# at y -0.05, back of the head at 0.16, the sides at x +-0.10, the shaved crown at z 1.75. A fit to the head's points
# took in the nose and came out a hat brim.
SKULL = (Vector((0.0, 0.055, SKULL_Z)), Vector((0.10, 0.105, 0.15)))


def _byte(c):
    return int(round(255 * min(1.0, max(0.0, c))))


def tex_at(tree, bm, p):
    """Meshy's paint at the surface point nearest p, on the POSED mesh (its faces keep the rest pose's UVs)."""
    from mathutils.geometry import barycentric_transform
    loc, nrm, fi, dist = tree.find_nearest(p)
    a, b, c = (lp.vert.co for lp in bm.faces[fi].loops)
    ua, ub, uc = face_uv[fi]
    u = barycentric_transform(loc, a, b, c, ua, ub, uc)
    s = min(TEX_SIDE - 1, max(0, int((u.x % 1.0) * TEX_SIDE)))
    t = min(TEX_SIDE - 1, max(0, int((u.y % 1.0) * TEX_SIDE)))
    return TEX[t * TEX_SIDE + s]


def cube_colour(tree, bm, cell, p):
    """One cube's colour from the texture: half its own, half its block's, then the wobble."""
    i, j, kz = cell
    bc = LO + Vector(((math.floor(i / BLOCK) + 0.5) * BLOCK * CUBE_M, (j + 0.5) * CUBE_M,
                      (math.floor(kz / BLOCK) + 0.5) * BLOCK * CUBE_M))
    own, blk = tex_at(tree, bm, p), tex_at(tree, bm, bc)
    w = 1.0 + WOBBLE * (2.0 * ((i * 73856093 ^ j * 19349663 ^ kz * 83492791) % 1000) / 999.0 - 1.0)
    return tuple(_byte((blk[n] * (1 - SMUDGE) + own[n] * SMUDGE) * w) for n in range(3))


def rot(name, spec):
    """Matrix turning a part about its own joint; spec is degrees about x, or (about x, about z[, out to the side])."""
    t = tuple(spec) if isinstance(spec, tuple) else (spec,)
    ax, az, ay = (t + (0, 0))[:3]
    c = Vector(JOINT[PIVOT[name]])
    side = 1 if name.endswith('_r') else -1
    R = Matrix.Rotation(math.radians(ay * side), 4, 'Y') @ Matrix.Rotation(math.radians(az * side), 4, 'Z') \
        @ Matrix.Rotation(math.radians(ax), 4, 'X')
    return Matrix.Translation(c) @ R @ Matrix.Translation(-c)


def posed_tree(pose):
    mats = {}
    for name in PIVOT:
        m = rot(name, pose[name]) if name in pose else Matrix.Identity(4)
        mats[name] = mats[PARENT[name]] @ m if name in PARENT else m
    bm = rest.copy()
    bm.verts.ensure_lookup_table()
    for v, pname in zip(bm.verts, vert_part):
        if pname in mats:
            v.co = mats[pname] @ v.co
    head = mats['head']
    if pose.get('_tilt'):
        c = Vector(TILT_PIVOT)
        T = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-pose['_tilt']), 4, 'X') @ Matrix.Translation(-c)
        for v in bm.verts: v.co = T @ v.co
        head = T @ head
    if pose.get('_ground'):
        low = min(v.co.z for v in bm.verts)
        for v in bm.verts: v.co.z -= low
        head = Matrix.Translation((0, 0, -low)) @ head
    bm.normal_update()
    return BVHTree.FromBMesh(bm), bm, head


def _lum(c):
    return 0.30 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def _hash01(i, j, k, seed=0):
    return ((i * 73856093 ^ j * 19349663 ^ k * 83492791 ^ seed * 2654435761) % 1000) / 999.0


NB6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def in_box(p, box):
    return all(lo <= p[a] <= hi for a, (lo, hi) in enumerate(box))


def goon_cells(cells, head):
    """The goon's changes on one pose's cells {(i, j, k): (colour, face)}: thin bits shaved, mohawk out, hair cap on,
    brown boots. Areas are tested on the standing body (each cube's nearest face's place there)."""
    if V.get('cut_thin'):
        solid = set(cells)
        core = {c for c in solid if all((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in solid for d in NB6)}
        kept = core | {(c[0] + d[0], c[1] + d[1], c[2] + d[2]) for c in core for d in NB6}
        gone = [c for c in solid if c not in kept and any(in_box(face_rest[cells[c][1]], b) for b in THIN_AREAS)]
        for c in gone:
            del cells[c]
        print("   shaved thin cubes:", len(gone))
    if V.get('hair') and SKULL:
        centre, radii = SKULL
        pad = HAIR_PAD * CUBE_M
        rx, ry, rz = radii.x + pad, radii.y + pad, radii.z + pad
        inv = head.inverted()
        for c in [c for c, (col, fi) in cells.items()
                  if face_rest[fi].z > 1.50 and col[1] > 1.25 * col[0] and col[1] > 1.25 * col[2]]:
            del cells[c]                                  # the green mohawk
        hp = head @ centre; r = max(rx, ry, rz) / CUBE_M + 1
        ci, cj, ck = int((hp.x - LO.x) / CUBE_M), int((hp.y - LO.y) / CUBE_M), int((hp.z - LO.z) / CUBE_M)
        f0, f1, b0, b1 = HAIRLINE
        n = 0
        for i in range(int(ci - r), int(ci + r) + 1):
            for j in range(int(cj - r), int(cj + r) + 1):
                for k in range(max(0, int(ck - r)), int(ck + r) + 1):
                    q = inv @ (LO + Vector(((i + 0.5) * CUBE_M, (j + 0.5) * CUBE_M, (k + 0.5) * CUBE_M)))
                    e = ((q.x - centre.x) / rx) ** 2 + ((q.y - centre.y) / ry) ** 2 + ((q.z - centre.z) / rz) ** 2
                    t = min(1.0, max(0.0, (q.y - b0) / (b1 - b0)))
                    if e <= 1.0 and q.z > f0 + (f1 - f0) * t:
                        h = 0.55 * _hash01(i // 2, j // 2, k // 2, 3) + 0.45 * _hash01(i, j, k, 7)
                        col = tuple(int(HAIR[0][a] + (HAIR[1][a] - HAIR[0][a]) * h) for a in range(3))
                        cells[(i, j, k)] = (col, cells.get((i, j, k), (None, 0))[1])
                        n += 1
        print("   hair cubes:", n)
    if V.get('boots_z'):
        for c, (col, fi) in list(cells.items()):
            if face_rest[fi].z < V['boots_z']:
                l = _lum(col)
                cells[c] = (tuple(min(255, int(l * BOOT_BROWN[a] + BOOT_LIFT[a])) for a in range(3)), fi)


DIRS = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
LO = Vector(GRID_LO)


def cubes(pose_name):
    tree, bm, head = posed_tree(POSES[pose_name])
    bm.faces.ensure_lookup_table()
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zz = [v.co.z for v in bm.verts]
    i0, i1 = int((min(xs) - LO.x) / CUBE_M) - 1, int((max(xs) - LO.x) / CUBE_M) + 1
    j0, j1 = int((min(ys) - LO.y) / CUBE_M) - 1, int((max(ys) - LO.y) / CUBE_M) + 1
    k1 = int((max(zz) - LO.z) / CUBE_M) + 1
    cells = {}
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            for kz in range(0, k1 + 1):
                p = LO + Vector(((i + 0.5) * CUBE_M, (j + 0.5) * CUBE_M, (kz + 0.5) * CUBE_M))
                loc, nrm, fi, dist = tree.find_nearest(p)
                if loc is None: continue
                ok = dist < NEAR * CUBE_M
                if not ok:
                    inside = 0
                    for d in DIRS:
                        hit = tree.ray_cast(p, d)
                        if hit[0] is not None and hit[1].dot(d) > 0: inside += 1
                    ok = inside >= 4
                if ok:
                    cells[(i, j, kz)] = (cube_colour(tree, bm, (i, j, kz), p) if TEX else face_col[fi], fi)
    bm.free()
    if VARIANT != 'thug':
        goon_cells(cells, head)
    vox = {(j, -i, kz): col for (i, j, kz), (col, fi) in cells.items()}   # cubekit Space: (px, py, pz) -> (-py, px, pz)
    print("pose", pose_name, "cubes", len(vox))
    return vox


specs = [(name, cubes(name), (0, 0, 0)) for name in POSES]
objs = ckbl.make_objects(specs, None, os.path.join(out, VARIANT + "_skin.png"), ckbl.Space(CUBE_M, (0, 0, 0)))

# ---- MD3: GZDoom world models want +X forward, +Y left, +Z up. He faces Blender -y, his left is Blender +x.
unit = GAME_HEIGHT / ACTOR_SCALE / HEIGHT_M
PATH = V['path']
SKIN = VARIANT + "_skin.png"


def export(name, tips):
    ob = objs[name]; me = ob.data; uvl = me.uv_layers.active.data
    pts = [v.co + LO for v in me.vertices]          # cubekit put grid cell (i, j, k) at (i, j, k) * CUBE_M
    back = max(q.y for q in pts)                    # falling backwards turns about the back of the heels
    frames = [[] for _ in tips]; uvs = []
    for poly in me.polygons:
        loops = list(poly.loop_indices)
        for t in range(1, len(loops) - 1):
            for li in (loops[0], loops[t], loops[t + 1]):
                p = pts[me.loops[li].vertex_index]
                for fi, deg in enumerate(tips):
                    T = Matrix.Translation((0, back, 0)) @ Matrix.Rotation(math.radians(-deg), 4, 'X') \
                        @ Matrix.Translation((0, -back, 0))
                    q = T @ p; nn = (T.to_3x3() @ poly.normal).normalized()
                    frames[fi].append(((-q.y * unit, q.x * unit, q.z * unit), (-nn.y, nn.x, nn.z)))
                uvs.append(tuple(uvl[li].uv))
    tris = [(a, a + 1, a + 2) for a in range(0, len(uvs), 3)]
    nsurf, nv, nt = write_md3(os.path.join(out, name + ".md3"), name, frames, (tris, uvs), PATH + "/" + SKIN)
    print("md3", name, len(frames), "frames", nsurf, "surfaces", nt, "tris")
    return nsurf


models = [('stand', list(TIPS.values()))] + [(n, [0]) for n in POSES if n != 'stand']
nsurfs = [export(n, tips) for n, tips in models]
for i, name in enumerate(POSES):                    # side by side in the .blend, for looking at
    objs[name].location = LO + Vector((i * 1.4, 0, 0))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, VARIANT + "_test.blend"))
idx = {n: i for i, (n, _) in enumerate(models)}
tip = {n: i for i, n in enumerate(TIPS)}
FRAMES = {'V': ('stand', 'stand'), 'A': ('walk1', None), 'B': ('walk2', None), 'C': ('walk3', None),
          'D': ('walk4', None), 'W': ('aimhalf', None), 'E': ('aim', None), 'F': ('fire', None),
          'G': ('stand', 'flinch'), 'H': ('stand', 'flinch'), 'I': ('stand', 'fall1'), 'J': ('stand', 'fall2')}
for f in 'KLMNOPQRSTU':
    FRAMES[f] = ('stand', 'lying')
# One Model block per pose model: with all models in one block the engine drew every one of them on every frame
# (seen in the game 2026-11-29: eight thugs on top of each other). Each block knows only its own model 0.
lines = ["// Vulture Thug cube test (%s, 2026-11-29). Generated by cube_thug.py." % VARIANT]
for i, (n, _) in enumerate(models):
    fl = ["   FrameIndex VUL1 %s 0 %d" % (f, tip[t] if t else 0) for f, (m, t) in sorted(FRAMES.items()) if m == n]
    if not fl:
        continue                                    # the wall poses: only the cube body uses them
    fl = [l.replace("VUL1", V['sprite']) for l in fl]
    for cls in V['classes']:                         # the game's subclasses each get the blocks (talkative, dead)
        lines += ["Model %s" % cls, "{", '   Path "%s"' % PATH, '   Model 0 "%s.md3"' % n]
        lines += ['   SurfaceSkin 0 %d "%s"' % (s, SKIN) for s in range(nsurfs[i])]
        lines += ["   Scale 1.0 1.0 1.0", "   AngleOffset 0", "   NOINTERPOLATION"] + fl + ["}", ""]
# the wall fake's cube body (zscript.txt: CubeThugBody) on its own sprite name CTHG
BODY = {'A': ('thrown', 0), 'B': ('wallhit', 0), 'C': ('slide', 0), 'D': ('sit', 0), 'E': ('stand', tip['lying'])}
for f, (n, fr) in sorted(BODY.items()):
    lines += ["Model %s" % V['body'][0], "{", '   Path "%s"' % PATH, '   Model 0 "%s.md3"' % n]
    lines += ['   SurfaceSkin 0 %d "%s"' % (s, SKIN) for s in range(nsurfs[idx[n]])]
    lines += ["   Scale 1.0 1.0 1.0", "   AngleOffset 0", "   NOINTERPOLATION",
              "   FrameIndex %s %s 0 %d" % (V['body'][1], f, fr), "}", ""]
import struct, zlib
def png_chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
PIXEL = (b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
         + png_chunk(b"IDAT", zlib.compress(bytes(5))) + png_chunk(b"IEND", b""))   # MODELDEF needs the sprite to exist
# the zscript (both cube bodies and the wall throw for both thugs) rides in the thug's pack only: load both packs
with zipfile.ZipFile(os.path.join(out, V['pk3']), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("modeldef.cube" + VARIANT, "\n".join(lines))
    for f in BODY:
        z.writestr("sprites/%s%s0.png" % (V['body'][1], f), PIXEL)
    if V['logic']:
        for other in VARIANTS.values():               # every cube body's sprite exists even without its own pack
            for f in BODY:
                if other['body'][1] != V['body'][1]:
                    z.writestr("sprites/%s%s0.png" % (other['body'][1], f), PIXEL)
        z.write(os.path.join(HERE, "zscript.txt"), "zscript.txt")
        z.write(os.path.join(HERE, "mapinfo.txt"), "mapinfo.txt")
    for n, _ in models:
        z.write(os.path.join(out, n + ".md3"), "%s/%s.md3" % (PATH, n))
    z.write(os.path.join(out, SKIN), PATH + "/" + SKIN)
print("pk3", os.path.join(out, V['pk3']))
