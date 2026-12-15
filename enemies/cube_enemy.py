# A still cube enemy from one Meshy .glb: the body in the guns' mixed cubes, the head through the face pass
# (tools/face_pass.py), then an MD3 for the game and pictures to judge it. 2026-12-11, Build PC.
# For enemies with no moves yet (the Scabbie Savage, the Pit Fiend beasts): Tefa 2026-12-11, "with the beasts, we need to
# animate them somehow - i think we gotta wait until i get my meshy credits". Until then the game shows this one stance
# on every walking and attacking frame, and the death frames tip it over (TIPS).
#   blender -b --factory-startup --python cube_enemy.py -- <meshy.glb> <out folder> <name> --height <metres>
#       [--kind person|beast] [--step 0.5|0.25] [--face x,y,z,r] [--no-face] [--turn <degrees>]
#       [--picture <reference picture for the clean-up (kit/cube_clean.py)>] [--noclean]
# Out: <name>.md3 (frames: stand + the tips), <name>_skin.png, <name>.blend, <name>_pic_*.png.
import colorsys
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
MD3_MAX_SURFACES = 32           # GZDoom MD3_MAX_SURFACES (src/common/models/model.h)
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
CUBE_SCALE = float(opt("--cube-scale", "1.0"))   # 2026-12-15 (Tefa, ASH-047): big enemies in bigger cubes so they cost
CUBE_M *= CUBE_SCALE                              # what a thug costs; every size in the mix (whole, half) grows with it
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
TURNED = 0.0                     # how far the model was turned about z (the picture's front turns with it)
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
        # a body about as wide as it is long (a round Matango on spread legs) has no spine to go by: it keeps the
        # pictured facing (2026-12-15: Matango 3 was turned 70 degrees off its front)
        _tr, _det = sxx + syy, sxx * syy - sxy * sxy
        _l1 = _tr / 2 + math.sqrt(max(0.0, _tr * _tr / 4 - _det)); _l2 = _tr - _l1
        if _l2 > 0 and _l1 / _l2 < 1.4:
            axis, ang = math.pi / 2, 0.0
            print("round body (long/short", round(_l1 / _l2, 2), "): pictured facing kept")
    R = Matrix.Rotation(ang, 4, 'Z')
    rest.transform(R)
    if KIND == 'beast' and TURN is None:
        # the head end. The pictures show a beast facing the viewer or three-quarter on, so the end that was nearer the
        # camera (-y) is the head; the turn above put the spine's -x..+x end pair onto -y..+y, the -d end at -y.
        # Only a beast pictured side-on (spine within 20 degrees of across the picture) is judged by height: the end
        # whose top is higher (a hunched beast's shoulders stand above its hips). 2026-12-15: the height test alone
        # turned the front-on Trash Hags round (her cloak's hump behind stands higher than her head).
        if abs(math.sin(axis)) >= math.sin(math.radians(20)):
            flip = math.sin(axis) < 0                         # the +d end was the one nearer the camera
        else:
            ys = sorted(v.co.y for v in rest.verts); lo_y, hi_y = ys[0], ys[-1]; L = hi_y - lo_y
            top_lo = max((v.co.z for v in rest.verts if v.co.y < lo_y + 0.3 * L), default=0)
            top_hi = max((v.co.z for v in rest.verts if v.co.y > hi_y - 0.3 * L), default=0)
            flip = top_hi > top_lo
        if flip:
            rest.transform(Matrix.Rotation(math.pi, 4, 'Z')); ang += math.pi
    print("turned", round(math.degrees(ang) % 360, 1), "degrees")
    TURNED = ang
# --fixturn <degrees>: the model alone turned about z, the picture stays where it is (2026-12-15: TRELLIS.2 handed
# back Black Water Bully 1 lying a quarter round, so its side faced the picture). The picture frame does not follow.
if opt("--fixturn"):
    rest.transform(Matrix.Rotation(math.radians(float(opt("--fixturn"))), 4, 'Z'))
    print("fixturn", opt("--fixturn"), "degrees (model only)")
if KIND == 'person':
    _ex = max(v.co.x for v in rest.verts) - min(v.co.x for v in rest.verts)
    _ey = max(v.co.y for v in rest.verts) - min(v.co.y for v in rest.verts)
    if _ey > 1.25 * _ex:
        print("WARNING: person deeper than wide (", round(_ey / _ex, 2), "): may face sideways; check, --fixturn 90 or -90")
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
        pts = []
        for zmin in (0.35, 0.2, 0.0):     # a crawler's head can hang low (Trash Hag 2): look lower when nothing is found
            pts = [v.co for v in rest.verts if v.co.y < lo.y + share * L and v.co.z > zmin * HEIGHT]
            if pts:
                break
    c = sum(pts, Vector()) / len(pts)
    front = min(p.y for p in pts)
    c = Vector((c.x, (c.y + front) / 2, min(c.z, FACE_EYE_SHARE * HEIGHT) if KIND == 'person' else c.z))
    ZONE = (c, rad * HEIGHT)
print("face zone centre", tuple(round(v, 3) for v in ZONE[0]), "radius", round(ZONE[1], 3))

# ---- colours from the reference picture (2026-12-15, Tefa: accuracy first) ----
# TRELLIS.2 bakes its colours darker than the picture and turns a small face to mush. With --picture (the prep_square
# picture the model was made from, a front view): every surface spot the front camera can see (a ray from it towards
# -y leaves the model) takes the picture's colour; the picture row is the height, the place across the row is the
# model's own left-right extent at that height. In the face zone the extent is the head's alone and the picture run
# is the one under the head, so eyes and mouth land on the head even with hands at the same height. Spots the front
# cannot see (back, sides, under the arms) keep the model's texture, brightened per channel to the picture's level.
PIC = None
PIC_STATS = {"picture": 0, "texture": 0}
if "--picture" in args and "--texture-only" not in args:
    _fim = bpy.data.images.load(opt("--picture"))
    _fw, _fh = _fim.size
    _fpx = list(_fim.pixels[:])
    bpy.data.images.remove(_fim)
    _rows = {}
    for y in range(_fh):                     # Blender rows: y = 0 at the bottom
        xs_ = [x for x in range(0, _fw, 2) if min(_fpx[(y * _fw + x) * 4:(y * _fw + x) * 4 + 3]) < 250 / 255]
        if xs_:
            runs, st, prev = [], xs_[0], xs_[0]
            for x in xs_[1:]:
                if x - prev > 4:
                    runs.append((st, prev)); st = x
                prev = x
            runs.append((st, prev))
            _rows[y] = runs
    _ylo, _yhi = min(_rows), max(_rows)
    # the picture's outline pixels are half background white (soft edges): read a few pixels inside the outline, so the
    # sides of a head do not come out in pale streaks (first try 2026-12-15)
    EDGE_IN = 4
    _cols_obj = {}

    def _obj(x, y):
        return 0 <= x < _fw and 0 <= y < _fh and min(_fpx[(y * _fw + x) * 4:(y * _fw + x) * 4 + 3]) < 250 / 255

    def _inward(x, y):
        """Step a sample that sits within EDGE_IN pixels of the background away from it."""
        for _ in range(EDGE_IN):
            dx = (not _obj(x + EDGE_IN, y)) - (not _obj(x - EDGE_IN, y))
            dy = (not _obj(x, y + EDGE_IN)) - (not _obj(x, y - EDGE_IN))
            if not dx and not dy:
                break
            x, y = x - dx, y - dy
        return x, y
    _top = sorted(_rows, reverse=True)[:40]
    _head_mid = sum((_rows[y][0][0] + _rows[y][-1][1]) / 2 for y in _top) / len(_top)
    # the picture looks at the model as TRELLIS.2 made it, from -y; a beast was turned since (its spine along y), so the
    # picture's frame is the model's turned back: ACROSS is the picture's left-to-right, INTO the camera's look
    _ROT = Matrix.Rotation(TURNED, 3, 'Z')
    _UNROT = _ROT.inverted()
    ACROSS, INTO = _ROT @ Vector((1, 0, 0)), _ROT @ Vector((0, 1, 0))
    _slab, _hslab = {}, {}
    for v in rest.verts:
        bz = int(v.co.z * 100)
        vx = (_UNROT @ v.co).x
        lo_, hi_ = _slab.get(bz, (vx, vx)); _slab[bz] = (min(lo_, vx), max(hi_, vx))
        if (v.co - ZONE[0]).length < 1.6 * ZONE[1]:
            lo_, hi_ = _hslab.get(bz, (vx, vx)); _hslab[bz] = (min(lo_, vx), max(hi_, vx))
    PIC = True

    _FRONT_TOL = 0.6 * CUBE_M                # a spot this close behind the front-most surface counts as seen
    _SLOPE_STEP = 0.6 * CUBE_M               # the step either side for the slope
    MAX_SLOPE = 2.5                          # depth change per sideways step: above this (about 68 degrees) the side is too edge-on

    def front_seen(loc):
        """The front camera sees this spot: it lies at (or a hair behind) the first surface a ray from straight in
        front meets at its height and place across. (A ray out of the spot itself failed on TRELLIS.2's lumpy skin:
        many face spots sit in tiny dents that face sideways.)"""
        hit = tree.ray_cast(loc - INTO * 10.0, INTO)[0]
        if hit is None or (loc - hit).dot(INTO) > _FRONT_TOL:
            return False
        # and the surface there faces the front: its slope, from the front depth a step either side, is not steep
        # (a head's side seen edge-on smeared the picture's highlight into pale streaks, 2026-12-15)
        d = _SLOPE_STEP
        # side to side only: brows, noses and chins are steep up and down and must stay
        a_ = tree.ray_cast(loc + ACROSS * d - INTO * 10.0, INTO)[0]
        b_ = tree.ray_cast(loc - ACROSS * d - INTO * 10.0, INTO)[0]
        if a_ is None or b_ is None or abs((a_ - b_).dot(INTO)) / (2 * d) > MAX_SLOPE:
            return False
        return True

    def pic_at(loc, head=False):
        bz = int(loc.z * 100)
        sl = (_hslab if head else _slab).get(bz) or _slab.get(bz)
        if not sl:
            return None
        u = ((_UNROT @ loc).x - sl[0]) / max(1e-6, sl[1] - sl[0])
        y = int(round(_ylo + min(1, max(0, loc.z / HEIGHT)) * (_yhi - _ylo)))
        while y not in _rows and y < _yhi:
            y += 1
        runs = _rows.get(y)
        if not runs:
            return None
        if head:
            l, r = min(runs, key=lambda t: abs((t[0] + t[1]) / 2 - _head_mid))
        else:
            l, r = runs[0][0], runs[-1][1]
        x = int(l + min(1, max(0, u)) * (r - l))
        x, y = _inward(x, y)
        c = _fpx[(y * _fw + x) * 4:(y * _fw + x) * 4 + 3]
        # pale and colourless: the backdrop's light-grey halo round the outline, not the creature (2026-12-15: white
        # blobs at the Withered's feet and a white patch on Withered 4's forehead); the texture paints there instead.
        # The dimmed white signal colour (80 % brightness) stays below this.
        if min(c) >= 250 / 255 or (min(c) > 0.86 and max(c) - min(c) < 0.06):
            return None
        return (c[0], c[1], c[2])

    # does the picture show the model from where we think? Its outline against the model's own outline seen from the
    # picture's side, on a 48 x 48 grid (a beast pictured three-quarter on was turned; its picture does not fit: 0.46)
    G_ = 48
    _ux = [(_UNROT @ v.co).x for v in rest.verts]
    _ux0, _ux1 = min(_ux), max(_ux)
    model_g = {(min(G_ - 1, int((ux - _ux0) / max(1e-6, _ux1 - _ux0) * G_)), min(G_ - 1, int(v.co.z / HEIGHT * G_)))
               for ux, v in zip(_ux, rest.verts)}
    _px0 = min(r_[0][0] for r_ in _rows.values()); _px1 = max(r_[-1][1] for r_ in _rows.values())
    pic_g = set()
    for gy in range(G_):
        y = int(_ylo + (gy + 0.5) / G_ * (_yhi - _ylo))
        for gx in range(G_):
            x = int(_px0 + (gx + 0.5) / G_ * (_px1 - _px0))
            if any(l <= x <= r for l, r in _rows.get(y, [])):
                pic_g.add((gx, gy))
    PIC_MATCH_RAW = len(model_g & pic_g) / max(1, len(model_g | pic_g))
    # one cell of give (2026-12-15): a thin limb, tail or antenna one cell off counted as a full miss, so thin bodies
    # (the Empty at 0.25-0.5) never had their picture colours used and their pale heads came out dark
    def _grow(g):
        return {(x + dx, y + dy) for x, y in g for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    _mg, _pg = _grow(model_g), _grow(pic_g)
    PIC_MATCH = (len(model_g & _pg) + len(pic_g & _mg)) / max(1, len(model_g) + len(pic_g))
    print("outline match raw", round(PIC_MATCH_RAW, 2), "with one cell of give", round(PIC_MATCH, 2))
    # 0.40 (was 0.80): the 13 models below 0.80 built with the picture forced on were equal or better every time
    # (Matango 1 magenta drool, Phantom 2 red eye, Worm 2 open mouth); Tefa 2026-12-15: "all models need to be done
    # this way ... the attention to detail is much better in WITH images". Only a clear misfit falls back.
    PIC_MATCH_MIN = float(opt("--pic-min", "0.40"))
    # the texture brightened to the picture's level, per channel: the picture's object against the whole texture,
    # medians (cube_prop.py's way; spot by spot pairs went wild when the picture did not fit)
    GAIN = [1.0, 1.0, 1.0]
    if TEX:
        _pp = [_fpx[i:i + 3] for i in range(0, len(_fpx), 4 * 53) if min(_fpx[i:i + 3]) < 250 / 255]
        # the picture's brightness from the solid core of the object only, 12 px in from every edge (2026-12-15: soft
        # edges, thin legs and antennae and leftover shadow made a quarter of the black Rad Roach's "object" pale,
        # so the model was brightened 1.6 times into tan and blue-grey)
        _cg, _cr = 4, 3
        _cw, _ch = _fw // _cg, _fh // _cg
        _cmask = [[min(_fpx[((gy * _cg) * _fw + gx * _cg) * 4:((gy * _cg) * _fw + gx * _cg) * 4 + 3]) < 235 / 255
                   for gx in range(_cw)] for gy in range(_ch)]
        _ccore = []
        for gy in range(_cr, _ch - _cr):
            for gx in range(_cr, _cw - _cr):
                if _cmask[gy][gx] and all(_cmask[gy + dy][gx + dx] for dy in (-_cr, -1, 0, 1, _cr) for dx in (-_cr, -1, 0, 1, _cr)):
                    q = ((gy * _cg) * _fw + gx * _cg) * 4
                    _ccore.append(_fpx[q:q + 3])
        if len(_ccore) >= 200:
            _pp = _ccore
        _tt = [c for c in TEX[0][::17] if max(c) > 0.02]
        # one gain for all three channels, from brightness (2026-12-15: per-channel medians of a mostly black or
        # one-colour picture are noise; [1.07, 0.88, 0.7] turned the Destroyer's grey hood tan, [1.08, 1.36, 1.4]
        # bleached the red Pitfiend). Brightening keeps the hue.
        _lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
        a_ = sorted(_lum(c) for c in _pp)[len(_pp) // 2]; b_ = sorted(_lum(c) for c in _tt)[len(_tt) // 2]
        # the texture's brightness where the picture looks: rays from the picture's side onto the model (the whole
        # texture sheet also holds its unused padding and the hidden underside, 2026-12-15)
        _sv = []
        _ac = [v.co.dot(ACROSS) for v in rest.verts]; _a0, _a1 = min(_ac), max(_ac)
        for gz in range(40):
            for ga in range(40):
                o_ = ACROSS * (_a0 + (ga + 0.5) / 40 * (_a1 - _a0)) - INTO * 20 + Vector((0, 0, (gz + 0.5) / 40 * HEIGHT))
                h_ = tree.ray_cast(o_, INTO)
                if h_[0] is not None:
                    _sv.append(_lum(paint(h_[0], h_[2], TEX)))
        if len(_sv) >= 100:
            b2_ = sorted(_sv)[len(_sv) // 2]
            print("texture brightness: whole sheet", round(b_, 3), "seen surface", round(b2_, 3), "picture", round(a_, 3))
            b_ = b2_
        GAIN = [min(1.6, max(0.7, a_ / max(0.02, b_)))] * 3
    # how strong a colour may be: TRELLIS.2 sometimes bakes a colour far stronger than anything in the picture (the
    # Trash Hag's slate cloak came out strong teal, 2026-12-15). Texture colours are capped at the picture's own 95th
    # saturation (dark pixels left out: their hue is noise), so a signal colour the picture shows keeps its strength.
    SAT_CAP = 1.0
    if TEX:
        _ss = sorted(colorsys.rgb_to_hsv(*c)[1] for c in _pp if max(c) > 0.08)
        if len(_ss) > 50:
            SAT_CAP = min(1.0, _ss[int(len(_ss) * 0.95)] + 0.05)
    if PIC_MATCH < PIC_MATCH_MIN:
        PIC = None
    print("colours from the picture", opt("--picture"), "outline match", round(PIC_MATCH, 2),
          "used" if PIC else "NOT used (does not fit)", "texture gain", [round(g, 2) for g in GAIN], "colour strength cap", round(SAT_CAP, 2))

    _paint_tex = paint
    if os.environ.get("PIC_DEBUG"):          # a picture of what the front camera would paint, head and body
        W_, H_ = 160, 320
        dbg = bpy.data.images.new("dbg", W_, H_)
        out_ = [0.0] * (W_ * H_ * 4)
        xs0, xs1 = min(v.co.x for v in rest.verts), max(v.co.x for v in rest.verts)
        for yy in range(H_):
            for xx in range(W_):
                x_ = xs0 + (xs1 - xs0) * xx / W_; z_ = HEIGHT * yy / H_
                hit = tree.ray_cast(Vector((x_, -5, z_)), Vector((0, 1, 0)))
                if hit[0] is not None:
                    c = pic_at(hit[0], (hit[0] - ZONE[0]).length < ZONE[1]) or (1, 0, 1)
                    out_[(yy * W_ + xx) * 4:(yy * W_ + xx) * 4 + 4] = [c[0], c[1], c[2], 1]
        dbg.pixels.foreach_set(out_); dbg.filepath_raw = os.path.join(OUT, NAME + "_picdebug.png"); dbg.file_format = 'PNG'; dbg.save()

    def paint(loc, fi, tex=None, head=False):
        if PIC and front_seen(loc):
            c = pic_at(loc, head)
            if c:
                PIC_STATS["picture"] += 1
                return c
        PIC_STATS["texture"] += 1
        t = _paint_tex(loc, fi, tex)
        t = tuple(min(1.0, t[n_] * GAIN[n_]) for n_ in range(3))
        h_, s_, v_ = colorsys.rgb_to_hsv(*t)
        return colorsys.hsv_to_rgb(h_, s_, v_) if s_ <= SAT_CAP else colorsys.hsv_to_rgb(h_, SAT_CAP, v_)

    FACE_WHY = {}

    def paint_face(loc, fi):
        why = "not seen" if not front_seen(loc) else ("no picture" if pic_at(loc, KIND == 'person') is None else "picture")
        FACE_WHY[why] = FACE_WHY.get(why, 0) + 1
        return paint(loc, fi, None, KIND == 'person')      # a beast's face is its front end: the whole row, not a head run
    # the picture carries its own light and shade: the face pass's strong contrast and hollow shading (made for flat
    # Meshy paint) turned TRELLIS.2's lumpy skin into dark blotches; kept only lightly
    face_pass.CONTRAST, face_pass.AO_K = 1.12, 0.15
else:
    paint_face = paint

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
# a pale floor plate under the feet (2026-12-15: the picture's soft floor shadow, read by TRELLIS.2 as part of the body,
# came out as white slabs at the boots): cells in the bottom FLOOR_LAYERS layers, pale, with nothing of the body in
# the layers just above them, are cut away (dark boot toes stay: they are not pale)
FLOOR_LAYERS, FLOOR_LOOK_UP, PALE, NEAR_WHITE = 2, 5, 150, 185
_k0 = min(c[2] for c in cells)
_above = {(c[0], c[1]) for c in cells if _k0 + FLOOR_LAYERS <= c[2] < _k0 + FLOOR_LAYERS + FLOOR_LOOK_UP}
_cut = [c for c, rgb in cells.items() if c[2] < _k0 + FLOOR_LAYERS and (
        ((c[0], c[1]) not in _above and sum(rgb) / 3 > PALE and max(rgb) - min(rgb) < 60)
        or (sum(rgb) / 3 > NEAR_WHITE and max(rgb) - min(rgb) < 40))]       # near-white: a shadow plate even under the body
# any colour (2026-12-15: Major Meltdown's trucks stood on dark shadow slabs): a flat patch in the bottom layers with
# nothing of the body above it, at least PLATE_MIN columns and PLATE_SHARE of the footprint, is a floor plate; a boot
# toe or a claw tip sticking out is a few columns and stays
PLATE_MIN, PLATE_SHARE = 12, 0.03
# a slab big enough to be nothing but floor (a quarter of the footprint) is cut through four layers: its edge curls up
# (Meltdown 4's rim); smaller plates only through the bottom two, so boot soles and paws stay (four layers took them)
BIG_SLAB_SHARE, BIG_SLAB_LAYERS = 0.25, 4
_cutset = set(_cut)
_foot = len({(c[0], c[1]) for c in cells})
_plates = 0
for _layers, _share in ((FLOOR_LAYERS, PLATE_SHARE), (BIG_SLAB_LAYERS, BIG_SLAB_SHARE)):
    _abv = {(c[0], c[1]) for c in cells if _k0 + _layers <= c[2] < _k0 + _layers + FLOOR_LOOK_UP}
    _flat = {(c[0], c[1]) for c in cells if c[2] < _k0 + _layers and c not in _cutset and (c[0], c[1]) not in _abv}
    _seen = set()
    for st in _flat:
        if st in _seen:
            continue
        comp, todo = [], [st]
        _seen.add(st)
        while todo:
            q = todo.pop(); comp.append(q)
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nq = (q[0] + d[0], q[1] + d[1])
                if nq in _flat and nq not in _seen:
                    _seen.add(nq); todo.append(nq)
        if len(comp) >= max(PLATE_MIN, _share * _foot):
            cs = set(comp); _plates += 1
            add = [c for c in cells if c[2] < _k0 + _layers and (c[0], c[1]) in cs and c not in _cutset]
            _cut += add; _cutset.update(add)
for c in _cut:
    del cells[c]
print("floor plate cells cut", len(_cut), "(flat plates of any colour:", _plates, ")")
# clean-up (Tefa 2026-12-15): loose bits away, openings the reference picture shows as solid and shut-in cavities filled
# (kit/cube_clean.py); --picture <prep_square picture> is the reference; --noclean skips it
ADDED = set()
if "--noclean" not in args:
    import importlib.util as _ilu
    _sp = _ilu.spec_from_file_location("cube_clean", os.path.join(HERE, "..", "kit", "cube_clean.py"))
    cube_clean = _ilu.module_from_spec(_sp); _sp.loader.exec_module(cube_clean)
    _new, ADDED = cube_clean.clean(set(cells), opt("--picture"), name=NAME)
    for c in list(cells):
        if c not in _new:
            del cells[c]
    for c in ADDED:
        cells[c] = body_colour(c, world(c[0] + 0.5, c[1] + 0.5, c[2] + 0.5))

m = sharp_kit.start(NAME)


def inside(x, y, z):
    c = (math.floor(x), math.floor(y), math.floor(z))
    if c not in cells:
        return False
    if c in ADDED:               # filled by the clean-up: solid all through
        return True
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
    def _face_inside(p):          # the body's own test: most rays out of the point meet the skin from inside, or close
        loc, nrm, fi, dist = tree.find_nearest(p)
        return loc is not None and (dist < 0.3 * STEP * CUBE_M or votes(p) >= 4)
    n = face_pass.face_pass(m, world, tree, paint_face, ZONE, step=STEP, cube_m=CUBE_M,
                            inside=_face_inside if "--face-normals" not in args else None)
    print("face pass:", n, "small cubes of", STEP, "in the face zone", PIC_STATS if PIC else "", FACE_WHY if PIC else "")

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
if nsurf > MD3_MAX_SURFACES:                     # F-459: the game reads at most 32; join neighbours, nothing else changes
    sys.path.insert(0, os.path.join(HERE, "..", "tools"))
    import md3_merge
    md3_merge.merge(os.path.join(OUT, NAME + ".md3"), os.path.join(OUT, NAME + ".md3"), MD3_MAX_SURFACES)
    print("md3 merged", nsurf, "->", MD3_MAX_SURFACES, "surfaces at most")
    nsurf = int(open(os.path.join(OUT, NAME + "_surfaces.txt")).read())   # what md3_merge wrote
open(os.path.join(OUT, NAME + "_surfaces.txt"), "w").write(str(nsurf))

# ---- pictures: whole body front, side, three-quarter, and the face close ----
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_WORKBENCH'
except TypeError:
    pass
sc.display.shading.light = 'FLAT'
sc.display.shading.color_type = 'TEXTURE'
# a mid-grey background: dark enemies (the Trash Hag's black rags) vanished on black (2026-12-15)
if sc.world is None:
    sc.world = bpy.data.worlds.new("grey")
sc.world.color = (0.18, 0.18, 0.18)
sc.render.film_transparent = False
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
