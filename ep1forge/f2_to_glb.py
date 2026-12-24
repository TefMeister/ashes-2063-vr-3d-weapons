"""A gun made in Forge2's shop (f2_<gun>.py) as a master the cube designs can load:

    PY f2_to_glb.py <folder>/jackhammer.npz <out.glb> [--struck cubes]        (PY = the 3D maker's Python)

<out> is one skin, as meshy_kit reads it; <out>_parts.glb has a node per moving part. The picture is inside. It lies as our masters do (e1_kit): the muzzle down +x, y up, the gun's right to
+z, in metres. --struck also writes <out>_struck.glb with the "chisel" that many main cubes forward, to look at a strike."""
import json
import os
import sys

import numpy as np
import trimesh
from PIL import Image


def scene(z, picture, move=None):
    sc = trimesh.Scene()
    mat = trimesh.visual.material.PBRMaterial(baseColorTexture=picture, roughnessFactor=0.75, metallicFactor=0.0)
    for part in sorted(k[:-2] for k in z.files if k.endswith("_v")):
        v, n, uv, t = (z[part + "_" + k] for k in ("v", "n", "uv", "t"))
        if move and part in move:
            v = v + [move[part], 0, 0]
        turn = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
        m = trimesh.Trimesh(turn(v) / 100.0, t, vertex_normals=turn(n), process=False,
                            visual=trimesh.visual.TextureVisuals(uv=np.stack([uv[:, 0], 1 - uv[:, 1]], 1), material=mat))
        sc.add_geometry(m, node_name=part, geom_name=part)
    return sc


def main():
    npz, out = sys.argv[1:3]
    base = os.path.splitext(npz)[0]
    z, pic = np.load(npz), Image.open(base + ".png").convert("RGB")
    sc = scene(z, pic)
    sc.export(os.path.splitext(out)[0] + "_parts.glb")
    all_ = list(sc.geometry.values())
    v, t = np.concatenate([m.vertices for m in all_]), []
    for m in all_:
        t.append(m.faces + sum(len(k.vertices) for k in all_[:len(t)]))
    uv, n = np.concatenate([m.visual.uv for m in all_]), np.concatenate([m.vertex_normals for m in all_])
    trimesh.Trimesh(v, np.concatenate(t), vertex_normals=n, process=False,
                    visual=trimesh.visual.TextureVisuals(uv=uv, material=all_[0].visual.material)).export(out)
    if "--struck" in sys.argv:
        k = float(sys.argv[sys.argv.index("--struck") + 1]) * json.load(open(base + ".json"))["cube_cm"]
        scene(z, pic, {"chisel": k}).export(os.path.splitext(out)[0] + "_struck.glb")
    print("GLB", os.path.basename(out), sum(len(z[k]) for k in z.files if k.endswith("_t")), "triangles")


if __name__ == "__main__":
    main()
