"""The body in one file for the game (2026-12-23, ASH-053): the fitted pieces, each with its own paint, on our 53 bones.

    PY build_body.py <out folder> <name> <piece> [<piece> ...]        (PY = the 3D maker's Python)
        piece = <what>:<fitted.npz>:<model.glb the paint is taken from>[:<picture size>]    e.g.  gloveL:hand_L.npz:glove.glb:2048
        or  standin   the box body without its box hands, to try gloves on before there is a real body

Writes <name>.iqm, one picture per paint and <name>.pk3, which draws it as the player's whole body (BodyPart 11; the script is
the stand-in's). Refuses what is off body/STANDARDS.md: a point without a bone, feet off the floor, over the budget."""
import json
import os
import sys
import zipfile

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "tools"), os.path.join(HERE, "bones")]
import build_body_bones as standin  # noqa: E402
from iqm_write import write_iqm  # noqa: E402

BUDGET = {"glove": 10500, "body": 40500, "standin": 40500, "cubes": 90000}         # cubes: body, both gloves and the joints in one
FOLDER = "models/ashes2063/body"


def paint(glb, size):
    m = trimesh.load(glb, force="scene").to_geometry()
    mat = m.visual.material
    img = (getattr(mat, "baseColorTexture", None) or mat.image).convert("RGB")
    return img if img.width <= size else img.resize((size, size))


def piece(path):
    """(verts, tris) for write_iqm; the shading is smooth over seams (points at the same place share it)."""
    z = np.load(path)
    P, F, uv, keep, share = z["points"], z["tris"], z["uv"], z["bones"], z["shares"]
    _, same = np.unique(P.round(5), axis=0, return_inverse=True)
    if "flat" in z.files:                                           # cubes (cube_body.py): every face keeps its own light
        same = np.arange(len(P))
    same = same.ravel()
    face_n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    N = np.zeros((same.max() + 1, 3))
    for k in range(3):
        np.add.at(N, same[F[:, k]], face_n)
    N = N[same]
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    b = np.floor(share * 255).astype(int)
    b[:, 0] += 255 - b.sum(1)
    keep = np.where(b > 0, keep, 0)
    if (b < 0).any() or not np.isfinite(P).all():
        raise SystemExit("REFUSED %s: points without a proper bone" % path)
    verts = [(tuple(p), (u[0], 1.0 - u[1]), tuple(n), tuple(int(i) for i in k), tuple(int(i) for i in w))
             for p, u, n, k, w in zip(P.tolist(), uv.tolist(), N.tolist(), keep, b)]
    return verts, [tuple(t) for t in F.tolist()]


def boxes():
    bones, index = standin.skeleton()
    v, t = standin.geometry(bones, index)
    hand = {i for n, i in index.items() if any(w in n for w in ("Hand", "IndexF", "MiddleF", "RingF", "PinkyF", "Thumb"))}
    return v, [tri for tri in t if v[tri[0]][3][0] not in hand]


def main():
    out, name, todo = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    joints = json.load(open(os.path.join(HERE, "bones", "build", "body_bones_skeleton.json"), encoding="utf-8"))["joints"]
    parts, pics, lowest = [], {}, 9.0
    for what in todo:
        if what == "standin":
            v, t = boxes()
            kind, pic = "standin", "standin.png"
            pics[pic] = os.path.join(HERE, "bones", "build", "body_bones.png")
        else:
            drive = what.replace(":/", "|/").split(":")             # D:/... keeps its colon
            what, npz, glb, size = (drive + ["2048"])[:4] if len(drive) < 5 else drive[:4]
            npz, glb = npz.replace("|/", ":/"), glb.replace("|/", ":/")
            v, t = piece(npz)
            kind = "glove" if "glove" in what else "cubes" if what == "cubes" else "body"
            pic = ("glove" if kind == "glove" else what) + ".png"
            if pic not in pics:
                paint(glb, int(size)).save(os.path.join(out, pic))
                pics[pic] = os.path.join(out, pic)
        if len(t) > BUDGET[kind]:
            raise SystemExit("REFUSED %s: %d triangles, the budget is %d" % (what, len(t), BUDGET[kind]))
        lowest = min(lowest, min(p[0][2] for p in v))
        parts.append((what, pic, v, t))
        print("PIECE %s: %d points, %d triangles" % (what, len(v), len(t)))
    if abs(lowest) > 0.02:
        raise SystemExit("REFUSED: the lowest point is %.3f m from the floor" % lowest)
    iqm = os.path.join(out, name + ".iqm")
    write_iqm(iqm, *parts[0], joints, reach=2.5, parts=parts[1:])
    skins = "\n".join('\tSurfaceSkin 0 %d "%s"' % (i, p[1]) for i, p in enumerate(parts))
    modeldef = standin.MODELDEF.replace(standin.MODEL_PATH, FOLDER).replace("body_bones.iqm", name + ".iqm").replace(
        '\tSkin 0 "body_bones.png"', skins)
    with zipfile.ZipFile(os.path.join(out, name + ".pk3"), "w", zipfile.ZIP_DEFLATED) as z:
        z.write(iqm, "%s/%s.iqm" % (FOLDER, name))
        for pic, path in pics.items():
            z.write(path, "%s/%s" % (FOLDER, pic))
        z.writestr("modeldef.bodybones.txt", modeldef)
        z.writestr("zscript.txt", standin.ZSCRIPT)
        z.writestr("mapinfo.txt", standin.MAPINFO)
    print("BODY %s: %d pieces, %d triangles, %.1f MB packed" % (name, len(parts), sum(len(p[3]) for p in parts),
                                                              os.path.getsize(os.path.join(out, name + ".pk3")) / 1e6))


if __name__ == "__main__":
    main()
