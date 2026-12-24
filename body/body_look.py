"""Pictures of the whole body in a few poses, with its paint, without the game (2026-12-23, ASH-053):

    PY body_look.py <out.png> <piece> [<piece> ...]        (PY = the 3D maker's Python; pieces as in build_body.py)

Standing from the front, side and back; both hands up in front as if holding a gun, from the side and turned; and what the wearer
sees looking down. The bones are turned here the way the engine turns them (fit_body.turned); hand poses are only examples."""
import math
import os
import subprocess
import sys
import tempfile

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
FINGERS = {"%s_%sF%d" % (s, f, k + 1): ("x", d) for s in "LR" for f in ("Index", "Middle", "Ring", "Pinky")
           for k, d in enumerate((40, 50, 30))}
HOLD = dict({"L_UpperArm": ("x", 42), "R_UpperArm": ("x", 42), "L_Forearm": ("x", 62), "R_Forearm": ("x", 62)}, **FINGERS)
SHOTS = (("rest", (1, 0, 0), 0), ("rest", (0, 1, 0), 0), ("rest", (-1, 0, 0), 0), ("hold", (0.75, 0.65, 0.1), 0),
         ("hold", (0, -1, 0), 0), ("hold", None, 40), ("hold", None, 75))     # where the camera stands; None = the wearer's eyes, so far down
NECK, EYE = (0, 0, 1.53), (0.08, 0.12)      # the engine's own numbers (engine/body_rig.h): the eyes this far ahead of and above the neck joint


def build(todo, folder):
    import json
    import numpy as np
    import trimesh
    import build_body
    import fit_body as B
    skel = json.load(open(B.SKELETON, encoding="utf-8"))
    for pose, turns in (("rest", {}), ("hold", HOLD)):
        sc, Ms = trimesh.Scene(), np.array(B.turned(skel, turns))
        for what in todo:
            name, npz, glb = [p.replace("|/", ":/") for p in what.replace(":/", "|/").split(":")[:3]]
            z = np.load(npz)
            P, H = z["points"], np.hstack([z["points"], np.ones((len(z["points"]), 1))])
            Q = np.einsum("nk,nkij,nj->ni", z["shares"], Ms[z["bones"]], H)[:, :3] if turns else P
            mat = trimesh.visual.material.PBRMaterial(baseColorTexture=build_body.paint(glb, 2048), roughnessFactor=0.9, metallicFactor=0)
            m = trimesh.Trimesh(Q[:, [1, 2, 0]], z["tris"], process=False, visual=trimesh.visual.TextureVisuals(uv=z["uv"], material=mat))
            same = np.unique(P.round(5), axis=0, return_inverse=True)[1].ravel()       # smooth over the paint's cuts
            if "flat" in z.files:
                same = np.arange(len(P))
            n = np.zeros((same.max() + 1, 3))
            for k in range(3):
                np.add.at(n, same[z["tris"][:, k]], m.face_normals * m.area_faces[:, None])
            m.vertex_normals = n[same] / np.maximum(np.linalg.norm(n[same], axis=1, keepdims=True), 1e-12)
            sc.add_geometry(m, node_name=name)
        sc.export(os.path.join(folder, pose + ".glb"))


def render(folder, out):
    import bpy
    import numpy as np
    from mathutils import Vector
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_specular_highlight = "STUDIO", "TEXTURE", True, False
    sh.background_type, sh.background_color = "VIEWPORT", (0.42, 0.43, 0.47)
    sc.view_settings.view_transform = "Standard"
    w, h = 760, 900
    sc.render.resolution_x, sc.render.resolution_y = w, h
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera, cells, now = cam, [], None
    for pose, at, eyes in SHOTS:
        if pose != now:
            for o in [o for o in bpy.data.objects if o is not cam]:
                bpy.data.objects.remove(o)
            bpy.ops.import_scene.gltf(filepath=os.path.join(folder, pose + ".glb"))
            now = pose

        def place(p):                                               # file axes (ahead, left, up) to Blender after the .glb: x left, -y ahead
            return Vector((p[1], -p[0], p[2]))
        if eyes:
            cam.data.type, cam.data.angle, cam.data.clip_start = "PERSP", 1.6, 0.03
            a = math.radians(eyes)                                  # the head nods about the neck joint, as a real one does
            cam.location = place((NECK[0] + EYE[0] * math.cos(a) + EYE[1] * math.sin(a), 0,
                                  NECK[2] + EYE[1] * math.cos(a) - EYE[0] * math.sin(a)))
            look = place((math.cos(a), 0, -math.sin(a)))
            cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
        else:
            d = place(at).normalized()
            cam.data.type, cam.data.ortho_scale = "ORTHO", 1.85
            cam.location, cam.rotation_euler = Vector((0, 0, 0.86)) + d * 8, (-d).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(folder, "shot.png")
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(sc.render.filepath)
        a = np.empty(w * h * 4, "f")
        im.pixels.foreach_get(a)
        bpy.data.images.remove(im)
        cells.append(a.reshape(h, w, 4))
    pic = np.concatenate(cells, 1)
    im = bpy.data.images.new("sheet", pic.shape[1], pic.shape[0])
    im.pixels.foreach_set(pic.ravel())
    im.filepath_raw, im.file_format = out, "PNG"
    im.save()


if "--" in sys.argv and "--render" in sys.argv:
    render(*sys.argv[sys.argv.index("--render") + 1:][:2])
elif __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        build(sys.argv[2:], tmp)
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", os.path.abspath(__file__), "--", "--render", tmp,
                            os.path.abspath(sys.argv[1])], capture_output=True, text=True)
        if not os.path.exists(sys.argv[1]) or "Error" in r.stdout + r.stderr:
            raise SystemExit("STOPPED: " + (r.stdout + r.stderr)[-1500:])
    print("LOOK", os.path.basename(sys.argv[1]))
