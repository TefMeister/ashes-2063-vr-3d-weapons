# Vulture Thug (the 9mm enemy) as an animated cube model, from a Meshy .glb. THROWAWAY TEST (2026-11-29, Workshop).
#   blender -b --factory-startup --python cube_thug.py -- <meshy.glb> <out folder> [thug|goon]
# goon = the revolver Vulture Thug from the same body (VARIANTS below; Build PC 2026-11-29).
# The smooth Meshy body is cut into parts (thighs, shins, upper arms, forearms) by where each vertex is, each pose turns
# the parts at measured joints, and every pose is turned into cubes on its own (stop-motion: fresh cubes each frame).
# Shape: a cube is solid if its centre is inside the mesh (6-ray vote) or within NEAR cubes of the surface.
# Colour: from Meshy's own texture when the .glb has one (the "texture" export; 2026-11-29 Build PC, read like the
# guns'); the untextured "generate" export falls back to PLACEHOLDER colours by body region, from the sprite.
# Out: thug_test.pk3 = one MD3 per pose + one skin + MODELDEF on the game's own VUL1 frames.
# --dim <colour[,colour]>: the signal colours made darker (tools/signal_dim.py, Tefa's recipe of 2026-12-15) in the
#   Meshy texture and the picture. --picture <front picture>: the body's front painted from it (tools/front_picture.py,
#   Tefa 2026-12-15: every model WITH its picture); --pic-min <0-1> the outline fit below which it is not used (0.40);
#   --picture-check stops after <variant>_picture_front.png (what the front would paint) and the fit.
import bpy, bmesh, sys, os, math, zipfile
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "..", "kit")         # this repo's weapons kit (gz_md3.py)
CUBEKIT = os.environ.get("CUBEKIT", os.path.join(os.path.expanduser("~"), "github-backups", "blender-cubekit"))
sys.path.insert(0, CUBEKIT)
sys.path.insert(0, os.path.join(HERE, "..", "..", "sprite3d"))
import forge_bl                                     # cubekit: _material (unlit picture material, as every cube model)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import face_pass                                    # the face pass: eyes, nose and mouth that read (2026-12-11)
import front_picture                                # colours from the front picture (2026-12-15)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import signal_dim                                   # the darker signal colours (2026-12-15)
import sharp_kit                                    # the guns' mixed cubes: start, chunky
exec(open(os.path.join(KIT, "gz_md3.py")).read())   # write_md3
# GZDoom reads at most 32 surfaces per MD3 (MD3_MAX_SURFACES, src/common/models/model.h); the mixed-cube thugs at the
# kit's 4000 vertices a surface needed up to 44, and the game hung while loading (2026-11-29). The engine indexes
# with 32-bit numbers, so a surface may be much bigger (tools/gz_left_hand.py uses 60000 too).
MAX_SURFACE_VERTS = 60000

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
             'hair': True, 'cut_thin': True, 'goggles': True},
    # red = the shotgun thug (shotgunthug, sprite VUL3; DeadBandit and GibbedBandit show its death frames). Tefa
    # 2026-12-01: his own Meshy body (red leather jacket, A-pose, rigged and animated by the Meshy app) and "the red one
    # needs a pump action shotgun and some animations like the other thugs". The Meshy pump shotgun is put between his
    # hands in every frame (gun_place).
    'red': {'path': 'models/cubered', 'sprite': 'VUL3', 'body': ('CubeRedBody', 'CTRD'), 'pk3': 'red_test.pk3',
            'classes': ('shotgunthug', 'DeadBandit', 'GibbedBandit'), 'logic': False,
            'gun': os.path.join(HERE, '..', '..', 'sprite3d', 'meshy', 'ashes_shotgun_meshy_2026-11-15.glb')},
}
# the red thug's gun (metres; Meshy guns point the muzzle down -x with the gun's right toward +y: meshy_kit.Meshy)
GUN_LEN = 0.95                    # a pump shotgun, stock to muzzle
GUN_GRIP = (0.30, -0.18)          # where the right hand holds it: this share of the length from the stock end, and this
                                  # share of its height below the middle (the pistol grip behind the trigger); by eye
PALM_M = 0.07                     # from the wrist (the hand bone's start) along the hand to the middle of the palm
TWO_HANDS_M = (0.12, 0.75)        # hands this far apart: both on the gun, it points from the right hand to the left
# --anim: the moments of Meshy's moves that become the game's frames (picked from the move sheet, 2026-11-29; the game
# holds each for its tics and steps to the next: stop-motion). (action, frame at 24 a second).
MESHY_COMMON = {
    'stand': ('Idle', 0),
    'walk1': ('Casual_Walk_inplace', 0), 'walk2': ('Casual_Walk_inplace', 25),
    'walk3': ('Casual_Walk_inplace', 50), 'walk4': ('Casual_Walk_inplace', 75),
    'pain1': ('Gunshot_Reaction', 10), 'pain2': ('Gunshot_Reaction', 21),
    'fall1': ('Shot_and_Fall_Backward', 36), 'fall2': ('Shot_and_Fall_Backward', 48),
    'lying': ('Shot_and_Fall_Backward', 84),
    'thrown': ('Shot_and_Blown_Back', 9),                        # the wall throw: in the air
    'slide': ('dying_backwards', 15), 'sit': ('dying_backwards', 23),   # ... sliding down the wall, sat against it
}
MESHY_AIM = {
    'thug': {'aimhalf': ('Cowboy_Quick_Draw_Shooting', 25), 'aim': ('Walk_Forward_While_Shooting_inplace', 0),
             'fire': ('Walk_Forward_While_Shooting_inplace', 11)},
    'goon': {'aimhalf': ('Cowboy_Quick_Draw_Shooting', 25), 'aim': ('Walk_Forward_While_Shooting_inplace', 0),
             'fire': ('Walk_Forward_While_Shooting_inplace', 11)},   # the quick draw's aim held the gun across the chest
}
# the red thug's own moves (Meshy library, rifle moves for an unseen gun; ordered from the Meshy app 2026-12-01).
# (part of the move's name, share of the way through it): names are matched loosely, whatever the export calls them.
MESHY_RED = {
    'stand': ('Lower_Weapon', 0.0),                       # ready stance, gun held low across the body
    'walk1': ('Slow_Walk_Reload_inplace', 0.0), 'walk2': ('Slow_Walk_Reload_inplace', 0.25),
    'walk3': ('Slow_Walk_Reload_inplace', 0.5), 'walk4': ('Slow_Walk_Reload_inplace', 0.75),
    'aim': ('Walk_Backward_with_Gun', 0.0),
    'fire': ('Run_and_Shoot', 0.35),
    'aimhalf': ('Slow_Walk_Reload', 0.5),                 # W: the pump after each shot (the game plays SHOTGR there)
}
MESHY_FRAMES = {'V': 'stand', 'A': 'walk1', 'B': 'walk2', 'C': 'walk3', 'D': 'walk4', 'W': 'aimhalf', 'E': 'aim',
                'F': 'fire', 'G': 'pain1', 'H': 'pain2', 'I': 'fall1', 'J': 'fall2'}
MESHY_FRAMES.update({f: 'lying' for f in 'KLMNOPQRSTU'})
MESHY_BODY = {'A': 'thrown', 'B': 'pain1', 'C': 'slide', 'D': 'sit', 'E': 'lying'}   # B: slammed flat, arms flung up
MIX_NEAR = 0.25                  # cubes: in the mixed fill a point this close to the surface counts as inside (thin parts)
MIX_THIN_NBRS = 3                 # a cell with this few solid neighbours or fewer is kept whole (thin bars and their bends)
# the goon's goggles, in the standing head's metres (eyes measured from close-up pictures of the smooth body); front_y
# (the face's front at the eyes) is measured from the mesh when the script runs
GOGGLES = {'eye_x': 0.036, 'eye_z': 1.655, 'lens_r': 0.022, 'rim_r': 0.030, 'bridge_h': 0.006,
           'stand_out': 0.016,    # how far the lenses stand in front of the face
           'sink': 0.012,         # and how far they reach back into it (so no gap shows)
           'strap_z': (1.641, 1.669), 'strap_out': 0.014,
           'lens': (26, 32, 30), 'shine': (112, 124, 118), 'rim': (78, 76, 62), 'strap': (74, 70, 40)}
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

_args = sys.argv[sys.argv.index("--") + 1:]
glb, out = _args[:2]
VARIANT = (_args + ['thug'] * 3)[2]
# --anim <animated.glb>: Meshy's rigged and animated hand-over (enemies/README.md, "Real motion from Meshy"). Each game
# frame is then one moment of a Meshy move (MESHY_POSES), turned into cubes on its own: stop-motion, the game steps
# from one to the next with no blending (Tefa 2026-11-29: "enemy movement needs to be framey and not smooth").
ANIM = _args[_args.index('--anim') + 1] if '--anim' in _args else None
DIM = _args[_args.index('--dim') + 1].split(',') if '--dim' in _args else []
for _c in DIM:
    assert _c in signal_dim.COLOURS, "--dim: one of " + ", ".join(signal_dim.COLOURS)
PICTURE = _args[_args.index('--picture') + 1] if '--picture' in _args else None
PIC_MIN = float(_args[_args.index('--pic-min') + 1]) if '--pic-min' in _args else 0.40
V = VARIANTS[VARIANT]
EXTRAS = bool(V.get('hair') or V.get('goggles'))
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def evaluated(ob):
    """The object's mesh as the armature bends it right now, in world space."""
    dg = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(dg)
    bm = bmesh.new(); bm.from_mesh(eo.to_mesh()); bm.transform(ob.matrix_world)
    eo.to_mesh_clear()
    return bm


if ANIM:
    bpy.ops.import_scene.gltf(filepath=ANIM)
    ARM = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    SRC = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.polygons))
    for t in ARM.animation_data.nla_tracks:
        t.mute = True                                  # only the chosen move plays
    ARM.animation_data.action = None
    for pb in ARM.pose.bones:
        pb.matrix_basis.identity()                     # the rest pose: Meshy keeps the model's own stance there
    bpy.context.view_layer.update()
    rest = evaluated(SRC)
    zs = [v.co.z for v in rest.verts]; k = HEIGHT_M / (max(zs) - min(zs)); z0 = min(zs)
    SCALE = Matrix.Translation((0, 0, -z0 * k)) @ Matrix.Scale(k, 4)
    if V.get('slim'):                                  # slim the skin before the skeleton bends it
        to_m = SCALE @ SRC.matrix_world; back = to_m.inverted()
        for v in SRC.data.vertices:
            w = to_m @ v.co
            s = 1.0 if w.z > SLIM_RAMP[1] else (V['slim'] if w.z < SLIM_RAMP[0] else
                                                V['slim'] + (1 - V['slim']) * (w.z - SLIM_RAMP[0]) / (SLIM_RAMP[1] - SLIM_RAMP[0]))
            v.co = back @ Vector((w.x * s, SLIM_Y_MID + (w.y - SLIM_Y_MID) * s, w.z))
        SRC.data.update(); bpy.context.view_layer.update()
        rest.free(); rest = evaluated(SRC)
    rest.transform(SCALE)
    bmesh.ops.triangulate(rest, faces=rest.faces)
    REST_HIPS = SCALE @ ARM.matrix_world @ ARM.pose.bones['Hips'].head
else:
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
    if DIM:
        TEX, _n = signal_dim.dim_list(TEX, DIM)
        print("dim", DIM, "texture", _n, "of", len(TEX), "pixels")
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


if V.get('slim') and not ANIM:    # after the parts are decided, so the cuts stay where they were measured
    for v in rest.verts:
        s = slim_at(v.co.z)
        v.co = Vector((v.co.x * s, SLIM_Y_MID + (v.co.y - SLIM_Y_MID) * s, v.co.z))
    for name, (x, y, z) in list(JOINT.items()):
        s = slim_at(z)
        JOINT[name] = (x * s, SLIM_Y_MID + (y - SLIM_Y_MID) * s, z)
face_rest = [f.calc_center_median() for f in rest.faces]     # where each face sits on the standing body
PIC = None
if PICTURE:
    PIC = front_picture.FrontPicture(PICTURE, rest, HEIGHT_M, DIM)
    REST_TRI = [tuple(lp.vert.co.copy() for lp in f.loops) for f in rest.faces]
    print("picture", os.path.basename(PICTURE), "dimmed", PIC.dimmed, "pixels, outline fit", round(PIC.match, 2),
          "used" if PIC.match >= PIC_MIN else "NOT used (does not fit)")
    PIC.debug_image(os.path.join(out, VARIANT + "_picture_front.png"))
    if PIC.match < PIC_MIN:
        PIC = None
    if '--picture-check' in _args:                     # only the fit and the front picture, no cubes
        sys.exit(0)
# the skull as a round shape for the hair cap, measured from close-up pictures of the smooth body (2026-11-29): forehead
# at y -0.05, back of the head at 0.16, the sides at x +-0.10, the shaved crown at z 1.75. A fit to the head's points
# took in the nose and came out a hat brim.
SKULL = (Vector((0.0, 0.055, SKULL_Z)), Vector((0.10, 0.105, 0.15)))
_ev = [v.co.y for v in rest.verts
       if abs(abs(v.co.x) - GOGGLES['eye_x']) < 0.012 and abs(v.co.z - GOGGLES['eye_z']) < 0.012]
GOGGLES['front_y'] = min(_ev) if _ev else -0.05
print("face front at the eyes, y =", round(GOGGLES['front_y'], 3))


def _byte(c):
    return int(round(255 * min(1.0, max(0.0, c))))


def tex_at(tree, bm, p):
    """Meshy's paint at the surface point nearest p, on the POSED mesh (its faces keep the rest pose's UVs)."""
    from mathutils.geometry import barycentric_transform
    loc, nrm, fi, dist = tree.find_nearest(p)
    a, b, c = (lp.vert.co for lp in bm.faces[fi].loops)
    gun = fi >= NBODY
    if gun and not GUN_TEX:
        return (0.12, 0.11, 0.10)                     # an untextured gun: dark metal
    if PIC and not gun:
        ra, rb, rc = REST_TRI[fi]
        pc = PIC.colour_at(barycentric_transform(loc, a, b, c, ra, rb, rc))
        if pc:
            PIC.stats["picture"] += 1
            return pc
        PIC.stats["texture"] += 1
    ua, ub, uc = GUN_FACE_UV[fi - NBODY] if gun else face_uv[fi]
    u = barycentric_transform(loc, a, b, c, ua, ub, uc)
    s = min(TEX_SIDE - 1, max(0, int((u.x % 1.0) * TEX_SIDE)))
    t = min(TEX_SIDE - 1, max(0, int((u.y % 1.0) * TEX_SIDE)))
    return (GUN_TEX if gun else TEX)[t * TEX_SIDE + s]


# ---- the face pass (tools/face_pass.py; Tefa 2026-12-11: eyes, nose and mouth that still read in cubes): the head's
# cubes rebuilt in half cubes, each painted from the full-size texture with no smudge, contrast up, hollows shaded.
FACE_STEP = 0.5                  # half cubes (quarter cubes turned the face to noise in the first try, 2026-12-11)
FACE_TEX_SIDE = 2048
FACE_TOP_SHARE = 0.11            # the face zone: the top 11 % of the standing body ...
FACE_RADIUS_SHARE = 0.085        # ... a ball this share of the height round its middle, pushed forward to the face
FACE_EYE_SHARE = 0.925           # but no higher than eye level: a mohawk lifted the middle onto the scalp and the mouth
                                 # fell outside the ball (first try, 2026-12-11)
FTEX = None
if _img is not None:
    _f = _img.copy(); _f.scale(FACE_TEX_SIDE, FACE_TEX_SIDE)
    _fp = _f.pixels[:]
    FTEX = [(_fp[i], _fp[i + 1], _fp[i + 2]) for i in range(0, len(_fp), 4)]
    if DIM:
        FTEX, _n = signal_dim.dim_list(FTEX, DIM)
        print("dim", DIM, "face texture", _n, "of", len(FTEX), "pixels")
    _pts = [v.co for v in rest.verts if v.co.z > HEIGHT_M * (1 - FACE_TOP_SHARE)]
    _c = sum(_pts, Vector()) / len(_pts)
    FACE_REST = (Vector((_c.x, (_c.y + min(p.y for p in _pts)) / 2, min(_c.z, FACE_EYE_SHARE * HEIGHT_M))),
                 FACE_RADIUS_SHARE * HEIGHT_M)
    print("face zone", tuple(round(v, 3) for v in FACE_REST[0]), round(FACE_REST[1], 3))


def mohawk(c, fi):
    """The green mohawk (goon_cells' own test, on 0-1 colours): the goon has a ginger cap instead."""
    return fi < NBODY and face_rest[fi].z > 1.50 and c[1] > 1.25 * c[0] and c[1] > 1.25 * c[2]


def face_paint(bm, tree, loc, fi):
    """The full-size texture at a surface point of the posed body (the gun keeps its own paint)."""
    from mathutils.geometry import barycentric_transform
    if fi >= NBODY:
        return tex_at(tree, bm, loc)
    a, b, c = (lp.vert.co for lp in bm.faces[fi].loops)
    ua, ub, uc = face_uv[fi]
    u = barycentric_transform(loc, a, b, c, ua, ub, uc)
    s = min(FACE_TEX_SIDE - 1, max(0, int((u.x % 1.0) * FACE_TEX_SIDE)))
    t = min(FACE_TEX_SIDE - 1, max(0, int((u.y % 1.0) * FACE_TEX_SIDE)))
    return FTEX[t * FACE_TEX_SIDE + s]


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


def find_action(key):
    """An action by name, or the shortest whose name holds key (case, spaces and underscores ignored)."""
    if key in bpy.data.actions:
        return bpy.data.actions[key]
    norm = lambda t: ''.join(ch for ch in t.lower() if ch.isalnum())
    k = norm(key)
    hits = sorted((a for a in bpy.data.actions if k in norm(a.name)), key=lambda a: (len(a.name), a.name))
    if not hits:
        raise SystemExit("no Meshy move named like %r; the moves in the file: %s" % (key, [a.name for a in bpy.data.actions]))
    return hits[0]


GUN = None
if V.get('gun'):
    # the gun in its own place: origin at the grip, +x to the muzzle, +y its left, +z its top, GUN_LEN long
    _before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=V['gun'])
    _gobs = [o for o in bpy.data.objects if o not in _before and o.type == 'MESH']
    GUN = bmesh.new()
    for o in _gobs:
        _me = o.data.copy(); _me.transform(o.matrix_world); GUN.from_mesh(_me); bpy.data.meshes.remove(_me)
    _gimg = base_colour_image([sl.material for o in _gobs for sl in o.material_slots])
    for o in [o for o in bpy.data.objects if o not in _before]:
        bpy.data.objects.remove(o)
    bmesh.ops.remove_doubles(GUN, verts=GUN.verts, dist=WELD_M)
    bmesh.ops.triangulate(GUN, faces=GUN.faces)
    GUN.transform(Matrix.Rotation(math.pi, 4, 'Z'))           # muzzle to +x, the gun's left to +y
    _gx = [v.co.x for v in GUN.verts]; _gz = [v.co.z for v in GUN.verts]; _gy = [v.co.y for v in GUN.verts]
    _gk = GUN_LEN / (max(_gx) - min(_gx))
    _grip = Vector((min(_gx) + GUN_GRIP[0] * (max(_gx) - min(_gx)), (min(_gy) + max(_gy)) / 2,
                    (min(_gz) + max(_gz)) / 2 + GUN_GRIP[1] * (max(_gz) - min(_gz))))
    GUN.transform(Matrix.Scale(_gk, 4) @ Matrix.Translation(-_grip))
    GUN.faces.ensure_lookup_table()
    _guv = GUN.loops.layers.uv.active
    GUN_FACE_UV = [tuple(lp[_guv].uv.copy().to_3d() for lp in f.loops) for f in GUN.faces]
    GUN_TEX = None
    if _gimg is not None:
        _gs = _gimg.copy(); _gs.scale(TEX_SIDE, TEX_SIDE); _gp = _gs.pixels[:]
        GUN_TEX = [(_gp[i], _gp[i + 1], _gp[i + 2]) for i in range(0, len(_gp), 4)]
    print("gun:", len(GUN.faces), "faces,", "textured" if GUN_TEX else "untextured", ", scale", round(_gk, 3))
NBODY = len(rest.faces)           # faces past this in a posed mesh are the gun's


def gun_place(D):
    """Where the gun sits in this frame: grip in the right palm; pointing at the left palm when both hands are on it,
    else along the right forearm; its top toward up."""
    def at(name, tail=False):
        pb = ARM.pose.bones[name]
        return D @ SCALE @ ARM.matrix_world @ (pb.tail if tail else pb.head)
    rh, rt, lh, re = at('RightHand'), at('RightHand', True), at('LeftHand'), at('RightForeArm')
    palm = rh + (rt - rh).normalized() * PALM_M
    lpalm = lh + (at('LeftHand', True) - lh).normalized() * PALM_M
    f = lpalm - palm
    if not (TWO_HANDS_M[0] < f.length < TWO_HANDS_M[1]):
        f = rh - re
    f.normalize()
    up = Vector((0, 0, 1)) - f * f.z
    if up.length < 1e-3:
        up = Vector((0, -1, 0))
    up.normalize()
    left = up.cross(f)
    M = Matrix((f, left, up)).transposed().to_4x4()
    return Matrix.Translation(palm) @ M


def posed_meshy(spec):
    """One moment of a Meshy move: (action name, frame). The skin as the skeleton bends it, scaled like the rest pose,
    slid back over the spot (the game moves the enemy itself, so a move's own travel is taken out at the hips), and
    the head's transform for the variant's added shapes (hair, goggles)."""
    action, frame = spec
    act = find_action(action)
    ARM.animation_data.action = act
    if isinstance(frame, float):                      # a share of the way through the move
        f0, f1 = act.frame_range
        frame = int(round(f0 + frame * (f1 - f0)))
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    bm = evaluated(SRC); bm.transform(SCALE)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    hips = SCALE @ ARM.matrix_world @ ARM.pose.bones['Hips'].head
    D = Matrix.Translation((REST_HIPS.x - hips.x, REST_HIPS.y - hips.y, 0))
    bm.transform(D)
    pb = ARM.pose.bones['Head']
    head = D @ SCALE @ ARM.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ ARM.matrix_world.inverted() \
        @ SCALE.inverted()
    if GUN is not None:                                # the shotgun, after the body's faces (index NBODY on)
        g = GUN.copy(); g.transform(gun_place(D))
        _tmp = bpy.data.meshes.new("gun_tmp"); g.to_mesh(_tmp); g.free()
        bm.from_mesh(_tmp); bpy.data.meshes.remove(_tmp)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.normal_update()
    return BVHTree.FromBMesh(bm), bm, head


def posed_tree(pose):
    if ANIM:
        return posed_meshy(pose)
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


CORNERS9 = [(0.5, 0.5, 0.5)] + [(a, b, c) for a in (0.05, 0.95) for b in (0.05, 0.95) for c in (0.05, 0.95)]


def hair_at(q):
    """The goon's hair cap at a point of the standing head (q), or None: a round cap one HAIR_PAD outside the skull,
    down to the hairline; ginger-brown in half-cube flecks."""
    centre, radii = SKULL
    pad = HAIR_PAD * CUBE_M
    e = ((q.x - centre.x) / (radii.x + pad)) ** 2 + ((q.y - centre.y) / (radii.y + pad)) ** 2 \
        + ((q.z - centre.z) / (radii.z + pad)) ** 2
    f0, f1, b0, b1 = HAIRLINE
    t = min(1.0, max(0.0, (q.y - b0) / (b1 - b0)))
    if e > 1.0 or q.z <= f0 + (f1 - f0) * t:
        return None
    hx, hy, hz = (int(math.floor(v / (CUBE_M * 0.5))) for v in q)
    h = 0.55 * _hash01(hx // 2, hy // 2, hz // 2, 3) + 0.45 * _hash01(hx, hy, hz, 7)
    return tuple(int(HAIR[0][a] + (HAIR[1][a] - HAIR[0][a]) * h) for a in range(3))


def goggles_at(q):
    """The goon's basic goggles at a point of the standing head (q), or None (Tefa 2026-11-29: "the revolver thug needs
    basic goggles", as the game's VUL2 wears): two round dark lenses in rims over the eyes, a bridge, a strap round
    the head."""
    g = GOGGLES
    y0, y1 = g['front_y'] - g['stand_out'], g['front_y'] + g['sink']
    if y0 <= q.y <= y1:
        for sx in (-1, 1):
            d = math.hypot(q.x - sx * g['eye_x'], q.z - g['eye_z'])
            if d < g['lens_r']:
                shine = (q.x - sx * g['eye_x']) * sx > g['lens_r'] * 0.3 and q.z - g['eye_z'] > g['lens_r'] * 0.3
                return g['shine'] if shine and q.y < y0 + g['stand_out'] * 0.5 else g['lens']
            if d < g['rim_r']:
                return g['rim']
        if abs(q.x) < g['eye_x'] and abs(q.z - g['eye_z']) < g['bridge_h']:
            return g['rim']
    if g['strap_z'][0] < q.z < g['strap_z'][1] and q.y > y0 + g['stand_out']:
        centre, radii = SKULL
        pad = g['strap_out']
        e = ((q.x - centre.x) / (radii.x + pad)) ** 2 + ((q.y - centre.y) / (radii.y + pad)) ** 2
        if 0.70 <= e <= 1.0:
            return g['strap']
    return None


def extra_at(q):
    """What the variant adds at a point of the standing body: goggles over hair, else None."""
    if V.get('goggles'):
        c = goggles_at(q)
        if c:
            return c
    if V.get('hair'):
        return hair_at(q)
    return None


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
    if V.get('hair'):
        for c in [c for c, (col, fi) in cells.items()
                  if face_rest[fi].z > 1.50 and col[1] > 1.25 * col[0] and col[1] > 1.25 * col[2]]:
            del cells[c]                                  # the green mohawk
    if EXTRAS:                                            # hair cap and goggles: cells they reach become solid
        inv = head.inverted()
        hp = head @ SKULL[0]; r = (max(SKULL[1]) + (HAIR_PAD + 1) * CUBE_M) / CUBE_M + 1
        ci, cj, ck = int((hp.x - LO.x) / CUBE_M), int((hp.y - LO.y) / CUBE_M), int((hp.z - LO.z) / CUBE_M)
        n = 0
        for i in range(int(ci - r), int(ci + r) + 1):
            for j in range(int(cj - r), int(cj + r) + 1):
                for k in range(max(0, int(ck - r)), int(ck + r) + 1):
                    if (i, j, k) in cells:
                        continue
                    for a, b, c in CORNERS9:
                        col = extra_at(inv @ (LO + Vector(((i + a) * CUBE_M, (j + b) * CUBE_M, (k + c) * CUBE_M))))
                        if col:
                            cells[(i, j, k)] = (col, -1); n += 1
                            break
        print("   hair and goggle cubes added:", n)
    if V.get('boots_z'):
        for c, (col, fi) in list(cells.items()):
            if fi >= 0 and face_rest[fi].z < V['boots_z']:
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
    if VARIANT != 'thug':
        goon_cells(cells, head)
    m = mixed(pose_name, cells, tree, head)
    if FTEX and '--no-face' not in _args:
        inv = head.inverted()
        n = face_pass.face_pass(m, lambda x, y, z: LO + Vector((x * CUBE_M, y * CUBE_M, z * CUBE_M)), tree,
                                lambda loc, fi: face_paint(bm, tree, loc, fi), (head @ FACE_REST[0], FACE_REST[1]),
                                step=FACE_STEP, cube_m=CUBE_M,
                                extra=(lambda p: extra_at(inv @ p)) if EXTRAS else None,
                                drop=mohawk if V.get('hair') else None)
        print("pose", pose_name, "face pass", n, "small cubes, face at", tuple(round(v, 3) for v in head @ FACE_REST[0]))
    bm.free()
    print("pose", pose_name, "cells", len(cells), "cubes by size", m.counts())
    return m


def mixed(pose_name, cells, tree, head):
    """The pose in the guns' mixed cubes (sprite3d/sharp_kit.chunky; Tefa 2026-11-29: "when we mod these older games
    and create assets like these, i always mean different size cubes"): double cubes inside and on flat parts, whole
    cubes on flat surfaces, half cubes on curves. Forge units are this grid's cells: x = i, y = j, z = k.
    The shape is the cells (after the variant's cuts) refined by the posed mesh and the variant's added shapes."""
    m = sharp_kit.start(VARIANT + "_" + pose_name)
    inv = head.inverted()

    def world(x, y, z):
        return LO + Vector((x * CUBE_M, y * CUBE_M, z * CUBE_M))

    def inside(x, y, z):
        c = (math.floor(x), math.floor(y), math.floor(z))
        if c not in cells:
            return False
        nbrs = sum(1 for d in NB6 if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) in cells)
        if nbrs == 6:
            return True
        if nbrs <= MIX_THIN_NBRS:                         # a thin bit (the crowbar's bar): the cell stays whole
            return True
        p = world(x, y, z)
        if EXTRAS and extra_at(inv @ p):
            return True
        loc, nrm, fi, dist = tree.find_nearest(p)
        if loc is None:
            return False
        if dist < MIX_NEAR * CUBE_M:
            return True
        return sum(1 for d in DIRS if (lambda h: h[0] is not None and h[1].dot(d) > 0)(tree.ray_cast(p, d))) >= 4

    def col(x, y, z):
        if EXTRAS:
            e = extra_at(inv @ world(x, y, z))
            if e:
                return e
        c = (math.floor(x), math.floor(y), math.floor(z))
        return cells[c][0] if c in cells else (60, 60, 60)

    ks = list(cells)
    lo = [min(c[a] for c in ks) - 1 for a in range(3)]
    hi = [max(c[a] for c in ks) + 2 for a in range(3)]
    sharp_kit.chunky(m, inside, (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), col, part='body')
    return m


def to_objects(models):
    """Every pose's model as one Blender object, all on one palette picture (the skin), like forge_bl.build."""
    faces = {n: m.faces() for n, m in models.items()}
    pal = {}
    for fs in faces.values():
        for _, _, _, rgb in fs:
            pal.setdefault(tuple(int(round(c)) for c in rgb), len(pal))
    side = max(1, math.ceil(math.sqrt(len(pal))))
    img = bpy.data.images.new(VARIANT + "_palette", side, side, alpha=False)
    px = [0.0] * (side * side * 4)
    for rgb, i in pal.items():
        px[i * 4:i * 4 + 4] = [rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0, 1.0]
    img.pixels.foreach_set(px)
    img.filepath_raw = os.path.join(out, SKIN); img.file_format = 'PNG'; img.save()
    mat = forge_bl._material(VARIANT + "_cubes", img)
    objs = {}
    for n, fs in faces.items():
        verts, polys, uvs = [], [], []
        for _, corners, d, rgb in fs:
            i = pal[tuple(int(round(c)) for c in rgb)]
            uv = ((i % side) + 0.5) / side, ((i // side) + 0.5) / side
            pts = [Vector(c) * CUBE_M for c in corners]
            if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(Vector(d)) < 0:
                pts.reverse()
            polys.append([len(verts) + t for t in range(4)]); verts += pts; uvs += [uv] * 4
        me = bpy.data.meshes.new(VARIANT + "_" + n)
        me.from_pydata([tuple(p) for p in verts], [], polys); me.update()
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for uv in uvs for c in uv])
        me.materials.append(mat)
        ob = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(ob)
        objs[n] = ob
    print("palette colours", len(pal), "skin", side, "x", side)
    return objs


SKIN = VARIANT + "_skin.png"
if ANIM:
    # --test-moves: the red thug's body and gun on another rig's moves (the Vulture Thug's), to check the gun early
    POSES = dict(MESHY_COMMON, **(MESHY_RED if VARIANT == 'red' and '--test-moves' not in _args
                                  else MESHY_AIM.get(VARIANT, MESHY_AIM['thug'])))
    TIPS = {'stand': 0}
objs = to_objects({name: cubes(name) for name in POSES})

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
if ANIM:
    FRAMES = {f: (n, None) for f, n in MESHY_FRAMES.items()}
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
if ANIM:
    BODY = {f: (n, 0) for f, n in MESHY_BODY.items()}
else:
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
if PIC:
    print("picture paint: picture", PIC.stats["picture"], "texture", PIC.stats["texture"])
