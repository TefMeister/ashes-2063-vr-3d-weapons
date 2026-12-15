# Cube prop: one Meshy (or other free) .glb -> a mixed-size cube model the game draws in place of a sprite thing.
# 2026-12-01, Build PC. First use: the .45 ammo box (Tefa's Meshy model).
#   blender -b --factory-startup --python cube_prop.py -- <model.glb> <out folder> <name> <length in map units>
#       [--up z|y] [--turn <degrees about up>] [--flip] [--break <degrees>] [--cells <n>] [--hollow] [--trimfloor <layers>] [--paint <picture> [--paint-front -y|+y|-x|+x]]
#       [--picture <reference picture for the clean-up, default the --paint one>] [--noclean]
# Out: <out>/<name>.md3 + <name>_skin.png (one texel per colour), and a line of facts for MODELDEF.
#
# The guns' rule (Tefa 2026-11-29, "always mean different size cubes"): double cubes where a 2x2x2 block is solid,
# whole cubes on the rest, and half cubes where the surface cuts through a cube (curves, thin parts).
# Shape: a point is inside if most of six rays from it hit the mesh from behind (Meshy meshes are not always closed).
# Colour: the model's own texture at the nearest surface point; half the cube's own, half its 3-cube block's, plus a
# small wobble (the guns' smudge look). Units: map units, model centred on x/y with its bottom on z = 0.
import bpy, bmesh, sys, os, math, struct, zlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "kit", "gz_md3.py")).read())   # write_md3
MAX_SURFACE_VERTS = 60000        # GZDoom reads at most 32 surfaces; big surfaces are fine (cube_thug.py)

# ---- settings ----
CELLS_LONG = 56                  # whole cubes along the longest side (.45 box: the label reads from about 50; 2026-12-01)
TEX_SIDE = 1024                  # texture shrunk to this before reading (256 turned the .45 label to mush, 2026-12-01)
SMUDGE = 0.75                    # share of the cube's own colour; the rest is its block's (0.5 blurred print)
BLOCK = 3                        # whole cubes per colour block
WOBBLE = 0.05                    # each cube a little lighter or darker, up to this share
QUANT = 4                        # colours rounded to this step so the skin stays small

args = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, NAME, LENGTH = args[0], os.path.abspath(args[1]), args[2], float(args[3])
if "--cells" in args:            # whole cubes along the longest side (small pickups: fewer, 56 on the .45 rounds = 62k triangles)
    CELLS_LONG = int(args[args.index("--cells") + 1])
UP = args[args.index("--up") + 1] if "--up" in args else "z"
TURN = float(args[args.index("--turn") + 1]) if "--turn" in args else 0.0
# --break <degrees>: round things (2026-12-13, Tefa on the yellow gas cylinder: "long rows of cubes that run perfectly
# from top to bottom ... make it look more round and not like a cuboid with smoothed out edges"). A straight round
# shape steps at the same places at every height, so the steps line up into long seams. Each band of BREAK_BAND whole
# cubes is sampled turned by a random angle up to +-<degrees> about the up axis (and a hair wider or narrower), so the
# steps land somewhere else in every band and the seams break up. 0 = off (boxes keep their straight faces).
BREAK = float(args[args.index("--break") + 1]) if "--break" in args else 0.0
BREAK_BAND = 2                   # whole cubes per band
BREAK_SCALE = 0.025              # +- share of width per band
os.makedirs(OUT, exist_ok=True)

# ---- load and place ----
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=GLB)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
if "--largest" in args:          # a set of things in one file (four wine bottles, a pile of cans): keep the biggest one
    def _span(o):
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return max(max(p[a] for p in bb) - min(p[a] for p in bb) for a in range(3))
    meshes = [max(meshes, key=_span)]
deps = bpy.context.evaluated_depsgraph_get()
bm = bmesh.new()
uv_ok = True
images = []
for o in meshes:
    me = o.evaluated_get(deps).to_mesh()
    me.transform(o.matrix_world)
    bm.from_mesh(me)
    for slot in o.material_slots:
        m = slot.material
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    lk = n.inputs['Base Color'].links
                    if lk and lk[0].from_node.type == 'TEX_IMAGE':
                        images.append(lk[0].from_node.image)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
bmesh.ops.triangulate(bm, faces=bm.faces)
# glTF comes in z-up already in Blender; --up y turns a y-up model upright
if UP == "y":
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, 'X'))
if TURN:
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.radians(TURN), 3, 'Z'))


def _side_profile(xz, bins=32):
    """height of the object in each of <bins> columns across its length, scaled to its tallest column"""
    x0, x1 = min(p_[0] for p_ in xz), max(p_[0] for p_ in xz)
    lo_, hi_ = [None] * bins, [None] * bins
    for x, z in xz:
        b = min(bins - 1, int((x - x0) / max(1e-9, x1 - x0) * bins))
        lo_[b] = z if lo_[b] is None else min(lo_[b], z)
        hi_[b] = z if hi_[b] is None else max(hi_[b], z)
    h = [(hi_[b] - lo_[b]) if lo_[b] is not None else 0.0 for b in range(bins)]
    m = max(h) or 1.0
    return [v / m for v in h]


# a side picture (--paint, no --turn, painted from -y): the model's length must run across the picture, the same way
# round. TRELLIS.2 now and then hands back a gun lying along y (2026-12-15: the Custom Revolver's picture was painted
# onto its muzzle end) or turned half round (the Master Blaster Mk II: nozzle right where the picture has it left, so
# the picture went onto its far side). Of the two turns that lay it across (0/180 or +90/-90) the one whose outline
# seen from -y matches the picture's height profile is kept; 0 unless 180 is clearly better.
if "--paint" in args and "--turn" not in args and "--paint-front" not in args:
    _xs = [v.co.x for v in bm.verts]; _ys = [v.co.y for v in bm.verts]
    _along_y = max(_ys) - min(_ys) > 1.5 * (max(_xs) - min(_xs))
    # the long axis at any angle (2026-12-15: the Turbo P.I.G., pictured three-quarter on, came back lying diagonally,
    # 27.8 long and 40 deep): a model lying 20-70 degrees off is turned to lie across, and its three-quarter picture
    # is not painted on (it would smear across a side-on model); it keeps its own colours
    _mx, _my = sum(_xs) / len(_xs), sum(_ys) / len(_ys)
    _sxx = sum((x - _mx) ** 2 for x in _xs); _syy = sum((y - _my) ** 2 for y in _ys)
    _sxy = sum((x - _mx) * (y - _my) for x, y in zip(_xs, _ys))
    _axis = math.degrees(0.5 * math.atan2(2 * _sxy, _sxx - _syy))          # long axis from +x, -90..90
    _tr, _det = _sxx + _syy, _sxx * _syy - _sxy * _sxy
    _l1 = _tr / 2 + math.sqrt(max(0.0, _tr * _tr / 4 - _det)); _l2 = max(1e-9, _tr - _l1)
    _diag = 20 < abs(_axis) < 70 and _l1 / _l2 > 1.5
    _off = abs(_axis) >= 20 and _l1 / _l2 > 1.3              # lying off the picture's across: turned by its own axis
    if _off:
        _along_y = False
    _im = bpy.data.images.load(args[args.index("--paint") + 1])
    _w, _h = _im.size; _px = _im.pixels[:]
    bpy.data.images.remove(_im)
    _pic = [(x, y) for y in range(0, _h, 3) for x in range(0, _w, 3) if min(_px[(y * _w + x) * 4:(y * _w + x) * 4 + 3]) < 245 / 255]
    _pp = _side_profile(_pic)
    _vs = list(bm.verts)[::3]
    _errs = {}
    for _deg in ((90, -90) if _along_y else ((-_axis, 180 - _axis) if _off else (0, 180))):
        _R = __import__("mathutils").Matrix.Rotation(math.radians(_deg), 3, 'Z')
        _mp = _side_profile([((_R @ v.co).x, v.co.z) for v in _vs])
        _errs[_deg] = sum((a_ - b_) ** 2 for a_, b_ in zip(_pp, _mp))
    if _along_y or _off:
        _turn = min(_errs, key=_errs.get)
    else:
        _turn = 180 if _errs[180] < 0.7 * _errs[0] else 0
    if _turn:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.radians(_turn), 3, 'Z'))
    print("cube_prop: turned", round(_turn, 1), "degrees to match the picture (long axis", round(_axis, 1), "deg; outline errors", {round(k_, 1): round(v_, 2) for k_, v_ in _errs.items()}, ")")
lo = Vector((min(v.co.x for v in bm.verts), min(v.co.y for v in bm.verts), min(v.co.z for v in bm.verts)))
hi = Vector((max(v.co.x for v in bm.verts), max(v.co.y for v in bm.verts), max(v.co.z for v in bm.verts)))
size = hi - lo
k = LENGTH / max(size)
for v in bm.verts:
    v.co = Vector(((v.co.x - (lo.x + hi.x) / 2) * k, (v.co.y - (lo.y + hi.y) / 2) * k, (v.co.z - lo.z) * k))
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
tree = BVHTree.FromBMesh(bm)
uvl = bm.loops.layers.uv.active
C = LENGTH / CELLS_LONG                      # whole cube edge, map units
ext = size * k

# ---- texture ----
TEX = None
if images and uvl:
    img = images[0].copy()
    img.scale(TEX_SIDE, TEX_SIDE)
    TEX = (list(img.pixels[:]), TEX_SIDE)


def lin2srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def outer_hit(p):
    """The nearest place where a ray from p leaves the model (its outer skin): hollow models (a card box) have an inside
    wall too, and reading the nearest surface there lost the printed outside (the .45 label, 2026-12-01)."""
    best = None
    for d in DIRS:
        loc, nrm, fi, dist = tree.ray_cast(p, d, 10 * LENGTH)
        if loc is not None and nrm.dot(d) > 0 and (best is None or dist < best[3]):
            best = (loc, nrm, fi, dist)
    return best


# --paint <prep_square.py picture> [--paint-front -y|+y|-x|+x]: colour the cubes straight from the chosen picture (2026-12-13, TRELLIS.2
# props: its baked texture came out darker than the picture and mangled the gas cylinder's warning label). The picture is
# laid on the model's front from the front and, mirrored, on its back, so a label reads from both sides; where the
# picture shows background (silhouette edges) the model's own texture is used.
PAINT = None
if "--paint" in args and globals().get("_diag"):
    print("cube_prop: the picture is three-quarter on (model lay", round(_axis), "degrees off): not painted, own colours")
if "--paint" in args and not globals().get("_diag"):
    _pim = bpy.data.images.load(os.path.abspath(args[args.index("--paint") + 1]))
    _pw, _ph = _pim.size
    _ppx = list(_pim.pixels[:])
    # per picture row, the object's widest run of non-background pixels: the left-right line-up is done row by row
    # (the whole picture's box was thrown off by valves, guards and a soft floor shadow: labels came out smeared)
    _spans = {}
    for y in range(_ph):
        best, run = None, None
        for x in range(_pw):
            i = (y * _pw + x) * 4
            obj = min(_ppx[i:i + 3]) < 0.995       # only the flooded background is not ours (a white label is)
            if obj and run is None:
                run = x
            if (not obj or x == _pw - 1) and run is not None:
                if best is None or x - run > best[1] - best[0]:
                    best = (run, x)
                run = None
        if best and best[1] - best[0] > 3:
            _spans[y] = best
    _rows = sorted(_spans)
    PAINT = (_ppx, _pw, _ph, _spans, min(_rows), max(_rows))
    _f = args[args.index("--paint-front") + 1] if "--paint-front" in args else "-y"
    PAINT_AXIS, PAINT_SIGN = "xy".index(_f[1]), (1 if _f[0] == "+" else -1)
    print(f"cube_prop paint: picture object rows {min(_rows)}-{max(_rows)}, front {_f}")
ZSPAN = None


GAIN = None


def model_colour_gain():
    """Per channel, how much brighter the picture's object is than the model's own texture (TRELLIS.2 bakes darker):
    used for the faces the picture cannot paint (tops), so they match the painted sides."""
    px, w, h, spans, y0, y1 = PAINT
    pic = sorted(sum(px[(y * w + x) * 4:(y * w + x) * 4 + 3]) for y in range(0, h, 7) for x in range(0, w, 7)
                 if min(px[(y * w + x) * 4:(y * w + x) * 4 + 3]) < 0.995)
    tp, side = TEX
    tex = [tp[i:i + 3] for i in range(0, len(tp), 4 * 37) if tp[i + 3] > 0.5]
    # one gain for all three channels, from brightness (2026-12-15: per-channel medians of a dark or one-colour
    # picture are noise and tinted the tops; cube_enemy.py had the same fault). Brightening keeps the hue.
    lum = lambda c_: 0.299 * c_[0] + 0.587 * c_[1] + 0.114 * c_[2]
    a = sorted(lum(p_) for p_ in tex)
    b = sorted(lum(px[(y * w + x) * 4:(y * w + x) * 4 + 3]) for y in range(0, h, 7) for x in range(0, w, 7)
               if min(px[(y * w + x) * 4:(y * w + x) * 4 + 3]) < 0.995)
    return [min(3.0, max(0.5, b[len(b) // 2] / max(0.02, a[len(a) // 2])))] * 3


def paint_at(loc, nrm):
    global ZSPAN, GAIN
    px, w, h, spans, y0, y1 = PAINT
    if GAIN is None and TEX is not None:
        GAIN = model_colour_gain()
    if nrm.z > 0.6 or abs(nrm[PAINT_AXIS]) < 0.35:
        # tops and side ends: a picture from the front cannot paint them (box lids and can tops came out striped, a box's
        # end got outline lines, 2026-12-13); they take the model's own colour, brightened to the picture's level
        # (tex_at applies GAIN when this says None)
        return None
    across = 1 - PAINT_AXIS                       # the model axis that runs left-right in the picture
    if ZSPAN is None:                             # the model's left-right extent at each height, from its solid cells
        ZSPAN = {}
        for (i, j, kk) in solid:
            a = (i, j)[across]
            lo_, hi_ = ZSPAN.get(kk, (a, a))
            ZSPAN[kk] = (min(lo_, a), max(hi_, a))
    kk = int(loc.z / C)
    a0, a1 = ZSPAN.get(kk, (0, (nx, ny)[across] - 1))
    start = (ox, oy)[across]
    lo_, hi_ = start + a0 * C, start + (a1 + 1) * C
    u = (loc[across] - lo_) / max(1e-6, hi_ - lo_)
    # seen from the front (-y), picture left is model -x; turn that round for the other fronts
    if (PAINT_AXIS == 1 and PAINT_SIGN > 0) or (PAINT_AXIS == 0 and PAINT_SIGN < 0):
        u = 1 - u
    if nrm[PAINT_AXIS] * PAINT_SIGN < 0:          # the back half: the picture mirrored, so it reads from behind
        u = 1 - u
    v = loc.z / ext.z                             # 0 bottom .. 1 top; Blender image rows run bottom-up
    y = int(y0 + min(1, max(0, v)) * (y1 - y0))
    while y not in spans and y < y1:
        y += 1
    l, r = spans.get(y, (0, w - 1))
    x = int(l + min(1, max(0, u)) * (r - l))
    i = (y * w + x) * 4
    c = px[i:i + 3]
    if min(c) > 0.995:                            # background (pure white after prep_square.py's flood fill): not ours
        return None
    return tuple(int(255 * min(1, max(0, c[j]))) for j in range(3))


def warp(p):
    """--break: the sampling point turned (and scaled) about the up axis by its band's random amount."""
    if not BREAK:
        return p
    band = int(math.floor(p.z / (BREAK_BAND * C)))
    n = (band * 2654435761 + 97) & 0xffffffff
    a = math.radians(BREAK * (2 * ((n & 0xffff) / 65535.0) - 1))
    k_ = 1 + BREAK_SCALE * (2 * ((n >> 16) / 65535.0) - 1)
    ca, sa = math.cos(a), math.sin(a)
    return Vector(((p.x * ca - p.y * sa) * k_, (p.x * sa + p.y * ca) * k_, p.z))


def tex_at(p):
    # colour from the true position: --break turns only the shape (turning the colour too scrambled the label)
    hit = outer_hit(p)
    loc, nrm, fi, d = hit if hit and hit[3] < 3 * C else tree.find_nearest(p)
    if PAINT and loc is not None:
        got = paint_at(loc, nrm)
        if got:
            return got
    if fi is None or TEX is None:
        return (128, 128, 128)
    f = bm.faces[fi]
    a, b, c = (l.vert.co for l in f.loops)
    ua, ub, uc = (Vector((l[uvl].uv.x, l[uvl].uv.y, 0)) for l in f.loops)
    uv = barycentric_transform(loc, a, b, c, ua, ub, uc)
    px, side = TEX
    x = int((uv.x % 1.0) * side) % side
    y = int((uv.y % 1.0) * side) % side
    i = (y * side + x) * 4
    g = GAIN if (PAINT and GAIN) else (1.0, 1.0, 1.0)
    return tuple(int(255 * min(1, max(0, px[i + j] * g[j]))) for j in range(3))   # Blender holds image pixels as sRGB bytes/255


DIRS = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]


FILL_HITS = 5     # props: a point closed in by the model on this many of six sides is filled (hollow box, can, bin)
if "--hollow" in args:   # open containers (a bin with no lid) stay hollow: the fill made them full to the brim (2026-12-13)
    FILL_HITS = 99


def inside(p):
    p = warp(p)
    votes = hits = 0
    for d in DIRS:
        hit = tree.ray_cast(p, d, 10 * LENGTH)
        if hit[0] is not None:
            hits += 1
            if hit[1].dot(d) > 0:
                votes += 1
    if votes >= 4 or hits >= FILL_HITS:
        return True
    loc, nrm, fi, dist = tree.find_nearest(p)
    return dist is not None and dist < C * 0.25


# the grid starts exactly at the model's own corner, so flat sides fall on cube faces (whole cubes there, as the guns)
nx, ny, nz = (int(math.ceil(e / C - 1e-6)) for e in ext)
ox, oy = -ext.x / 2, -ext.y / 2


def centre(i, j, kk, s=1.0):
    return Vector((ox + (i + 0.5 * s) * C, oy + (j + 0.5 * s) * C, (kk + 0.5 * s) * C))


solid = {}
for i in range(nx):
    for j in range(ny):
        for kk in range(nz):
            if inside(centre(i, j, kk)):
                solid[(i, j, kk)] = True
# --trimfloor <layers>: TRELLIS.2 reads a soft floor shadow as a thin plate of the object (the crushed box, 2026-12-13);
# cells in the bottom <layers> whose column has nothing solid in the layers just above are cut away
if "--trimfloor" in args:
    TRIM = int(args[args.index("--trimfloor") + 1])
    above = {(i, j) for (i, j, kk) in solid if TRIM <= kk < TRIM + 4}
    cut = [c for c in solid if c[2] < TRIM and (c[0], c[1]) not in above]
    for c in cut:
        del solid[c]
    print(f"cube_prop {NAME}: trimmed {len(cut)} floor cells")
# clean-up (Tefa 2026-12-15): loose bits away, openings the reference picture shows as solid and shut-in cavities filled
# (kit/cube_clean.py); --noclean skips it; --picture <file> gives the reference picture (default: the --paint picture)
ADDED = set()
if "--noclean" not in args:
    import importlib.util as _ilu
    _sp = _ilu.spec_from_file_location("cube_clean", os.path.join(HERE, "..", "kit", "cube_clean.py"))
    cube_clean = _ilu.module_from_spec(_sp); _sp.loader.exec_module(cube_clean)
    _pic = args[args.index("--picture") + 1] if "--picture" in args else (args[args.index("--paint") + 1] if "--paint" in args else None)
    _new, ADDED = cube_clean.clean(set(solid), _pic, name=NAME)
    solid = {c: True for c in _new}
print(f"cube_prop {NAME}: {len(solid)} whole cells, cube {C:.3f} map units")

# ---- mixed sizes ----
DOUBLE_PLAIN = 9.0    # a 2x2x2 block becomes one double cube only if its colours spread less than this (0-255):
                      # big cubes on plain parts, small ones where there is print or detail (the .45 label, 2026-12-01)


def plain(block):
    cols = [tex_at(centre(*c)) for c in block]
    return max(max(c[n] for c in cols) - min(c[n] for c in cols) for n in range(3)) < DOUBLE_PLAIN * 2.5

cubes = []          # (x0, y0, z0, edge, colour source point)
used = set()
for (i, j, kk) in sorted(solid):
    if i % 2 or j % 2 or kk % 2:
        continue
    block = [(i + a, j + b, kk + c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    if all(c in solid for c in block) and plain(block):
        x0, y0, z0 = ox + i * C, oy + j * C, kk * C
        cubes.append((x0, y0, z0, 2 * C))
        used.update(block)
for (i, j, kk) in solid:
    if (i, j, kk) in used:
        continue
    halves = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)
              if inside(Vector((ox + (i + 0.25 + 0.5 * a) * C, oy + (j + 0.25 + 0.5 * b) * C, (kk + 0.25 + 0.5 * c) * C)))]
    if len(halves) >= 6 or len(halves) == 0 or (i, j, kk) in ADDED:      # mostly inside (or filled by the clean-up): one whole cube
        cubes.append((ox + i * C, oy + j * C, kk * C, C))
    else:
        for a, b, c in halves:
            cubes.append((ox + (i + 0.5 * a) * C, oy + (j + 0.5 * b) * C, (kk + 0.5 * c) * C, C / 2))


def h01(i, j, kk):
    n = (i * 73856093) ^ (j * 19349663) ^ (kk * 83492791)
    return ((n & 0xffff) / 65535.0)


def colour(x0, y0, z0, e):
    p = Vector((x0 + e / 2, y0 + e / 2, z0 + e / 2))
    own = tex_at(p)
    bi, bj, bk = (int(math.floor(v / (BLOCK * C))) for v in (p.x, p.y, p.z))
    bp = Vector(((bi + 0.5) * BLOCK * C, (bj + 0.5) * BLOCK * C, (bk + 0.5) * BLOCK * C))
    blk = tex_at(bp)
    w = 1 + WOBBLE * (2 * h01(int(p.x / C * 2), int(p.y / C * 2), int(p.z / C * 2)) - 1)
    c = [min(255, max(0, (SMUDGE * own[n] + (1 - SMUDGE) * blk[n]) * w)) for n in range(3)]
    return tuple(min(255, int(round(v / QUANT) * QUANT)) for v in c)      # 255 rounded up to 256 broke the skin (2026-12-01)


# ---- mesh: faces of each cube not hidden behind another solid point ----
def covered(p, n, e):
    q = p + n * (e * 0.5 + C * 0.26)
    return inside(q) and (Vector((q.x, q.y, q.z)) is not None)


FACES = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]),
         ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]), ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
         ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), ((0, 0, -1), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)])]
occupied = set()
for x0, y0, z0, e in cubes:
    occupied.add((round(x0 / (C / 2)), round(y0 / (C / 2)), round(z0 / (C / 2)), round(e / (C / 2))))


def half_cells(x0, y0, z0, e):
    n = round(e / (C / 2))
    bx, by, bz = round(x0 / (C / 2)), round(y0 / (C / 2)), round(z0 / (C / 2))
    return {(bx + a, by + b, bz + c) for a in range(n) for b in range(n) for c in range(n)}


filled = set()
for cb in cubes:
    filled |= half_cells(*cb)

verts, tris, uvs, colours_of = [], [], [], []
palette = {}
for x0, y0, z0, e in cubes:
    col = colour(x0, y0, z0, e)
    pi = palette.setdefault(col, len(palette))
    n = round(e / (C / 2))
    bx, by, bz = round(x0 / (C / 2)), round(y0 / (C / 2)), round(z0 / (C / 2))
    for nrm, corners in FACES:
        # hidden when every half cell just outside this face is filled
        if nrm[0]:
            xs = [bx + (n if nrm[0] > 0 else -1)]
            outside = {(xs[0], by + b, bz + c) for b in range(n) for c in range(n)}
        elif nrm[1]:
            ys = by + (n if nrm[1] > 0 else -1)
            outside = {(bx + a, ys, bz + c) for a in range(n) for c in range(n)}
        else:
            zs = bz + (n if nrm[2] > 0 else -1)
            outside = {(bx + a, by + b, zs) for a in range(n) for b in range(n)}
        if outside <= filled:
            continue
        base = len(verts)
        for cx, cy, cz in corners:
            verts.append(((x0 + cx * e, y0 + cy * e, z0 + cz * e), nrm))
            colours_of.append(pi)
        tris += [(base, base + 1, base + 2), (base, base + 2, base + 3)]

# skin: one texel per colour, in a square image
side = 1
while side * side < len(palette):
    side *= 2
# no see-through texels: the game's texture smoothing blended empty (alpha 0) ones in and the .45 boxes came out
# ghostly in the first look (2026-12-01); unused texels take the last colour, and the picture is saved without alpha
pix = bytearray(side * side * 4)
last = (128, 128, 128)
for col, idx in palette.items():
    pix[idx * 4:idx * 4 + 4] = bytes((col[0], col[1], col[2], 255))
    last = col
for idx in range(len(palette), side * side):
    pix[idx * 4:idx * 4 + 4] = bytes((last[0], last[1], last[2], 255))
uvs = [(((ci % side) + 0.5) / side, 1.0 - ((ci // side) + 0.5) / side) for ci in colours_of]


def png(path, w, h, rgba):
    rgb = bytes(b for i in range(0, len(rgba), 4) for b in rgba[i:i + 3])     # saved without alpha (see above)
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# --flip: the finished model turned half round about its up axis, colours and all (2026-12-15, Tefa "yes please":
# every gun points the same way; a gun whose picture pointed left is built as pictured, then flipped here)
if "--flip" in args:
    verts = [((-p_[0], -p_[1], p_[2]), (-n_[0], -n_[1], n_[2])) for p_, n_ in verts]
    print("cube_prop: flipped half round (muzzle to the other side)")
png(os.path.join(OUT, NAME + "_skin.png"), side, side, pix)
write_md3(os.path.join(OUT, NAME + ".md3"), NAME, [verts], (tris, uvs), NAME + "_skin.png")
sizes = {}
for *_, e in cubes:
    sizes[round(e / C, 2)] = sizes.get(round(e / C, 2), 0) + 1
print(f"cube_prop {NAME}: cubes by size (in whole cubes) {dict(sorted(sizes.items(), reverse=True))}, "
      f"{len(tris)} triangles, {len(palette)} colours, size {ext.x:.1f} x {ext.y:.1f} x {ext.z:.1f} map units")


# ---- preview picture (Blender's quick renderer, three views) ----
if "--preview" in args:
    me = bpy.data.meshes.new(NAME)
    me.from_pydata([v[0] for v in verts], [], tris)
    attr = me.color_attributes.new("col", 'BYTE_COLOR', 'CORNER')
    inv = {i: c for c, i in palette.items()}
    for poly in me.polygons:
        for li in poly.loop_indices:
            c = inv[colours_of[me.loops[li].vertex_index]]
            attr.data[li].color_srgb = (c[0] / 255, c[1] / 255, c[2] / 255, 1)
    for o_ in bpy.data.objects:               # the source model stays out of the picture (it showed grey beside the cubes)
        o_.hide_render = True
    ob = bpy.data.objects.new(NAME, me)
    bpy.context.scene.collection.objects.link(ob)
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_WORKBENCH'
    except TypeError:
        pass
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'VERTEX'
    sc.render.resolution_x, sc.render.resolution_y = 700, 700
    sc.render.film_transparent = False
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(ext) * 1.3
    centre_pt = Vector((0, 0, ext.z / 2))
    shots = []
    for tag, d in (("iso", Vector((1, -1, 0.8))), ("front", Vector((0, -1, 0.15))), ("side", Vector((1, 0, 0.15)))):
        cam.location = centre_pt + d.normalized() * LENGTH * 4
        cam.rotation_euler = (centre_pt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        f = os.path.join(OUT, f"{NAME}_preview_{tag}.png")
        sc.render.filepath = f
        bpy.ops.render.render(write_still=True)
        shots.append(f)
    print("cube_prop preview:", ", ".join(shots))
