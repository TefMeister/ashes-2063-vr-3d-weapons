"""The Episode 1 crowbar's detailed master, built straight from the game's in-hand frames (2026-12-23): the local picture
maker drew axes and hooks whatever the words were. Our own shape and paint, nothing taken from the game's files.

    blender -b --factory-startup --python crowbar_master.py -- <out.glb> [preview.png]

What the frames show (CROWA0, CROWE0, CROWR0, CRO2A0, the pickup icon CBARA0): a six-sided bar; the hook end dips and
bends up, its tip flattened and split into two tines; the other end flattened, bent a little and split by a shorter nail
slot; the straight middle in chipped dark red paint, both ends bare dark steel.
Tefa, 2026-11-28, after wearing the first one: a longer straight middle, not so fat, and the hook's tip "needs to be
rotated 180 degrees to face outwarde away from the player". So the hook is the icon's: up, and leaning forward.
Axes: x along the bar (held near the straight tip at -x, the hook forward at +x), z up, metres."""
import math
import sys

import bmesh
import bpy
import numpy as np

LENGTH = 0.89                       # m, end to end: the 0.75 m bar with Tefa's longer straight middle (m2_crowbar.py)
R = 0.0138                          # m, the bar's half width across its corners (28 mm: a real 20 mm bar at VR size)
DIP = math.radians(20)              # the hook end first bends down this much ...
DIP_R = 0.070
HOOK_R = 0.034                      # m, ... then up, round this bend
HOOK_TURN = math.radians(118)       # from the dip to nearly upright
CLAW_BACK = math.radians(-34)       # the claw leans forward again, away from the player
CLAW = 0.105                        # m, the flattened claw
CLAW_SLOT = 0.052                   # m, how deep its split goes
TIP = 0.090                         # m, the flattened straight end
TIP_BEND = math.radians(12)
TIP_SLOT = 0.028
CLAW_W, TIP_W = 0.024, 0.021        # m, half width at the flattened ends
THIN = 0.0030                       # m, half thickness at the very edges
SLOT_W = 0.0100                     # m, half width of the split at the edge (it closes to a point)
PAINT = (0.13, 0.76)                # where the red paint starts and ends, share of the whole way
NU, NV = 1400, 96                   # points along and round
TEX_W, TEX_H = 4096, 512
RED, RED_DARK = (0.200, 0.015, 0.014), (0.085, 0.008, 0.008)          # the frames' deep red, not a fire engine's
# dark silver, Tefa's metal for every gun (m2_kit.DARK_SILVER), as linear light
STEEL, STEEL_DARK, BRIGHT, RUST = (0.042, 0.046, 0.054), (0.016, 0.017, 0.020), (0.19, 0.19, 0.20), (0.085, 0.036, 0.018)


def noise2(u, v, seed, octaves=5, start=(8, 2)):
    """Smooth random patches over the unrolled bar, 0..1; v wraps round."""
    rng, out, amp, total = np.random.default_rng(seed), 0.0, 1.0, 0.0
    fu, fv = start
    for _ in range(octaves):
        g = rng.random((int(fu) + 2, int(fv)))
        x, y = u * fu, (v % 1.0) * fv
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        a, b = x - i, y - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        i = np.clip(i, 0, g.shape[0] - 2)
        j0, j1 = j % g.shape[1], (j + 1) % g.shape[1]
        out = out + amp * ((g[i, j0] * (1 - a) + g[i + 1, j0] * a) * (1 - b) + (g[i, j1] * (1 - a) + g[i + 1, j1] * a) * b)
        total, amp, fu, fv = total + amp, amp * 0.55, fu * 2, fv * 2
    return out / total


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def path():
    """The bar's middle line from the straight tip to the claw's edge: points, headings, and the way travelled."""
    ds = 0.0005
    bends = DIP_R * DIP * math.cos(DIP / 2) + HOOK_R * 1.0
    straight = LENGTH - TIP - bends - 0.035
    pieces = [(TIP * 0.55, 0.0), (TIP * 0.45, -TIP_BEND), (straight, 0.0), (DIP_R * DIP, -DIP), (0.012, 0.0),
              (HOOK_R * HOOK_TURN, HOOK_TURN), (CLAW * 0.45, CLAW_BACK), (CLAW * 0.55, 0.0)]
    heads, h = [], TIP_BEND                         # built so that the straight middle runs along +x
    for length, turn in pieces:
        n = max(2, int(round(length / ds)))
        heads += list(h + turn * (np.arange(n) + 0.5) / n)
        h += turn
    heads = np.array(heads)
    k = np.ones(31) / 31                            # soften where one piece meets the next
    heads = np.convolve(np.pad(heads, 15, mode="edge"), k, "valid")
    P = np.zeros((len(heads) + 1, 2))
    P[1:, 0], P[1:, 1] = np.cumsum(np.cos(heads) * ds), np.cumsum(np.sin(heads) * ds)
    return P[1:], heads, (np.arange(len(heads)) + 0.5) * ds


def rounded_hex(theta):
    """The six-sided bar's radius at an angle, its corners eased."""
    a = (theta % (math.pi / 3)) - math.pi / 6
    flat = math.cos(math.pi / 6) / np.cos(a)
    return np.minimum(flat, 0.972)


def build():
    P, H, S = path()
    total = S[-1]
    s = np.linspace(0, total, NU)
    px, pz, hd = np.interp(s, S, P[:, 0]), np.interp(s, S, P[:, 1]), np.interp(s, S, H)
    claw = smooth(total - CLAW * 1.15, total, s)    # 1 at the claw's edge, 0 on the bar
    tip = 1 - smooth(0.0, TIP * 1.05, s)
    flat = np.maximum(claw, tip)
    half_w = R * (1 - flat) + np.where(claw > tip, CLAW_W, TIP_W) * flat
    half_t = R * (1 - flat) ** 1.15 + THIN * (1 - (1 - flat) ** 1.15)
    th = np.linspace(0, 2 * math.pi, NV, endpoint=False)
    hexr = rounded_hex(th)[None, :]
    c, d = np.cos(th)[None, :], np.sin(th)[None, :]
    square = np.maximum(np.abs(c), np.abs(d)) ** -1.0
    f = flat[:, None]
    shape = hexr * (1 - f) + np.minimum(square, 1.28) * f
    side, up = half_w[:, None] * c * shape, half_t[:, None] * d * shape          # across the bar, and through it
    dent = (noise2(np.repeat((s / total)[:, None], NV, 1), np.repeat(th[None] / (2 * math.pi), NU, 0), 5, 4, (60, 6)) - 0.5)
    k = 1 + 0.035 * dent * (1 - 0.6 * f)            # hammered, never quite even
    side, up = side * k, up * k
    nx, nz = -np.sin(hd), np.cos(hd)
    V = np.stack([px[:, None] + nx[:, None] * up, side, pz[:, None] + nz[:, None] * up], -1)
    return V, s / total, th


def picture():
    """Paint for the unrolled bar: chipped red on the middle, dark steel at the ends, wear on the six corners."""
    u, v = np.meshgrid((np.arange(TEX_W) + 0.5) / TEX_W, (np.arange(TEX_H) + 0.5) / TEX_H)
    big, fine = noise2(u, v, 1, 6, (14, 2)), noise2(u, v, 2, 5, (220, 16))
    corner = np.abs(((v * 6 + 0.5) % 1.0) - 0.5) * 2                              # 1 on a corner of the six sides
    corner = smooth(0.72, 1.0, corner)
    steel = np.array(STEEL)[None, None] * (0.6 + 0.8 * big[..., None])
    steel = steel * (0.85 + 0.3 * fine[..., None])
    steel = steel + (np.array(BRIGHT) - steel) * (0.55 * corner * smooth(0.45, 0.7, big))[..., None]
    rust = smooth(0.60, 0.72, noise2(u, v, 3, 6, (30, 3)))
    steel = steel + (np.array(RUST) - steel) * (0.5 * rust)[..., None]
    red = np.array(RED_DARK) + (np.array(RED) - np.array(RED_DARK)) * big[..., None]
    red = red * (0.85 + 0.3 * fine[..., None])
    edge = 0.05 * (noise2(u, v, 4, 6, (40, 4)) - 0.5)                             # the paint's ends are ragged
    on = smooth(PAINT[0] - 0.012, PAINT[0] + 0.012, u + edge) * (1 - smooth(PAINT[1] - 0.012, PAINT[1] + 0.012, u + edge))
    chips = smooth(0.565, 0.585, noise2(u, v, 7, 6, (70, 5)) + 0.10 * corner)
    on = on * (1 - chips)
    rgb = steel * (1 - on[..., None]) + red * on[..., None]
    rng = np.random.default_rng(11)
    for _ in range(260):                                                          # fine scratches, mostly along the bar
        x, y, n, slope = rng.random() * TEX_W, rng.random() * TEX_H, int(rng.integers(40, 420)), rng.normal(0, 0.10)
        xs = (x + np.arange(n)).astype(int)
        ys = (y + slope * np.arange(n) + 1.5 * np.sin(np.arange(n) / 40.0)).astype(int) % TEX_H
        ok = xs < TEX_W
        rgb[ys[ok], xs[ok]] += (np.array(BRIGHT) - rgb[ys[ok], xs[ok]]) * 0.45
    return np.clip(rgb, 0, 1)


def slot(depth, half, V, total, at_start):
    """A closed wedge that cuts one split: from the flattened edge inward, closing to a point."""
    i0, i1 = (0, int(depth / total * NU)) if at_start else (NU - 1, NU - 1 - int(depth / total * NU))
    mid = V.mean(1)
    a, b = mid[i0], mid[i1]
    along = (b - a) / np.linalg.norm(b - a)
    a = a - along * 0.004
    nrm = np.cross(along, (0, 1, 0))
    t = 0.03
    pts = [a + np.array((0, half, 0)) + nrm * t, a - np.array((0, half, 0)) + nrm * t, b + nrm * t,
           a + np.array((0, half, 0)) - nrm * t, a - np.array((0, half, 0)) - nrm * t, b - nrm * t]
    me = bpy.data.meshes.new("slot")
    me.from_pydata([tuple(p) for p in pts], [], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("slot", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    V, u, th = build()
    total = path()[2][-1]
    verts = V.reshape(-1, 3)
    faces, uvs = [], []
    for i in range(NU - 1):
        for j in range(NV):
            k = (j + 1) % NV
            faces.append((i * NV + j, i * NV + k, (i + 1) * NV + k, (i + 1) * NV + j))
            v0, v1 = j / NV, (j + 1) / NV
            uvs += [(u[i], v0), (u[i], v1), (u[i + 1], v1), (u[i + 1], v0)]
    for ring, row in ((range(NV - 1, -1, -1), 0), (range(NV), NU - 1)):
        faces.append(tuple(row * NV + j for j in ring))
        uvs += [(u[row], j / NV) for j in ring]
    me = bpy.data.meshes.new("crowbar")
    me.from_pydata([tuple(p) for p in verts], [], faces)
    layer = me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.array(uvs, "f").ravel())
    ob = bpy.data.objects.new("crowbar", me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    rgb = picture()
    im = bpy.data.images.new("crowbar_colour", TEX_W, TEX_H)
    srgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * np.maximum(rgb, 1e-6) ** (1 / 2.4) - 0.055)
    im.pixels.foreach_set(np.concatenate([srgb, np.ones(srgb.shape[:2] + (1,))], -1).astype("f").ravel())
    im.pack()
    mat = bpy.data.materials.new("crowbar")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = im
    nt.links.new(tex.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value, bsdf.inputs["Roughness"].default_value = 0.35, 0.55
    me.materials.append(mat)
    bpy.context.view_layer.objects.active = ob
    cutters = [slot(CLAW_SLOT, SLOT_W, V, total, False), slot(TIP_SLOT, SLOT_W * 0.8, V, total, True)]
    before = len(me.polygons)
    for c in cutters:
        m = ob.modifiers.new("cut", "BOOLEAN")
        m.object, m.operation, m.solver = c, "DIFFERENCE", "EXACT"
        bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(c)
    for p in ob.data.polygons:
        p.use_smooth = True
    dims = tuple(round(x, 3) for x in ob.dimensions)
    zs, bar = V[..., 2], V[NU // 2, :, 2].mean()
    print("BAR: the claw's tip is %.4f of the length over the bar's middle" % (
        (zs.max() - bar) / (V[..., 0].max() - V[..., 0].min())))
    print("MASTER crowbar: %d faces before the splits, %d after, size %s m" % (before, len(ob.data.polygons), dims))
    bpy.ops.export_scene.gltf(filepath=args[0], export_format="GLB", export_yup=True)
    if len(args) > 1:
        preview(ob, args[1])


def preview(ob, path_out):
    """Two views on one picture: the whole bar from the side, and the gooseneck from the front."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light, sc.display.shading.color_type = "STUDIO", "TEXTURE"
    sc.display.shading.show_cavity = True
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = 1600, 700
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    bb = np.array([ob.matrix_world @ __import__("mathutils").Vector(c) for c in ob.bound_box])
    mid = (bb.min(0) + bb.max(0)) / 2
    for tag, loc, rot, scale in (("side", (mid[0], mid[1] - 2, mid[2]), (math.pi / 2, 0, 0), 1.0),
                                 ("claw", (bb[:, 0].max() - 0.45, mid[1] - 0.9, mid[2] + 0.55),
                                  (math.radians(58), 0, math.radians(-34)), 0.30)):
        cam.location, cam.rotation_euler, cam.data.ortho_scale = loc, rot, scale
        if tag == "claw":
            v = __import__("mathutils").Vector((bb[:, 0].max() - 0.09, 0, mid[2] + 0.01)) - cam.location
            cam.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = path_out.replace(".png", "_" + tag + ".png")
        bpy.ops.render.render(write_still=True)


main()
