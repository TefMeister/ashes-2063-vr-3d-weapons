"""3D models beside the game's own picture of the gun, drawn on the processor (for when a game has the graphics card):

    PY model_views_cpu.py <out.png> <game picture or -> <model.glb> [<game picture or -> <model.glb> ...]
        (PY = the 3D maker's Python; model_views.py is the Blender version, with six sides)

    PY model_views_cpu.py --one <out.png> <model.glb> [1|2]      one clean side view on white (the sheet's first or second side)

One row per model: the game's picture, both sides, from above. Length along the picture whichever way the file has it."""
import os
import sys
import time

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFilter

W, H, N = 620, 330, 900000
GREY = (176, 178, 186)


def points(path):
    m = trimesh.load(path, force="scene").to_geometry()
    P, fi = trimesh.sample.sample_surface(m, N, seed=1)
    T, F = m.triangles[fi], m.faces[fi]
    bary = trimesh.triangles.points_to_barycentric(T, P)
    n = m.face_normals[fi]
    col = np.full((N, 3), 150.0)
    uv = getattr(m.visual, "uv", None)
    mat = getattr(m.visual, "material", None)
    img = getattr(mat, "baseColorTexture", None) or getattr(mat, "image", None)
    if uv is not None and img is not None:
        t = np.einsum("nk,nkj->nj", bary, np.asarray(uv)[F])
        a = np.asarray(img.convert("RGB"), float)
        col = a[((1 - t[:, 1]) * a.shape[0]).astype(int) % a.shape[0], (t[:, 0] * a.shape[1]).astype(int) % a.shape[1]]
    size = np.ptp(P, 0)
    long_axis = int(np.argmax(size[[0, 2]])) * 2                # y is up in a glb; the gun lies along x or z
    order = [long_axis, 1, 2 - long_axis]
    return P[:, order], n[:, order], col, len(m.faces), size[order]


def cell(P, n, col, across, up, toward, W=W, H=H, back=GREY):
    im = np.full((H, W, 3), back, float)
    u, v = P[:, across[0]] * across[1], P[:, up[0]] * up[1]
    s = min((W - 24) / max(np.ptp(P[:, 0]), 1e-9), (H - 24) / max(np.ptp(v), 1e-9))
    x = ((u - (u.min() + u.max()) / 2) * s + W / 2).astype(int)
    y = (H / 2 - (v - (v.min() + v.max()) / 2) * s).astype(int)
    d = P[:, toward[0]] * toward[1]
    light = 0.62 + 0.38 * np.clip(n[:, toward[0]] * toward[1], 0, 1) + 0.15 * np.clip(n[:, 1], 0, 1)
    c = np.clip((col / 255) ** 0.8 * light[:, None] * 255, 0, 255)      # a little brighter: dark guns must show their parts
    o = np.argsort(d)
    im[y[o], x[o]] = c[o]
    return Image.fromarray(im.astype(np.uint8))


def one(out, path, which):
    P, n, col, _, _ = points(path)
    s = 1 if which == "1" else -1
    big = cell(P, n, col, (0, s), (1, 1), (2, s), 680, 384, (255, 255, 255))      # small enough that no gaps show between points
    big.filter(ImageFilter.MedianFilter(3)).resize((1360, 768), Image.LANCZOS).save(out)
    print("ONE", os.path.basename(out))


def main():
    if sys.argv[1] == "--one":
        return one(sys.argv[2], sys.argv[3], (sys.argv[4:] or ["2"])[0])
    out, rest, t0 = sys.argv[1], sys.argv[2:], time.time()
    rows = []
    for pic, path in zip(rest[::2], rest[1::2]):
        P, n, col, faces, size = points(path)
        row = Image.new("RGB", (W * 3 + 330, H + 4), (90, 92, 100))
        if pic != "-":
            p = Image.open(pic).convert("RGBA")
            p = p.crop(p.getchannel("A").getbbox() or (0, 0) + p.size)
            k = min(310 / p.width, (H - 20) / p.height)
            p = p.resize((max(1, int(p.width * k)), max(1, int(p.height * k))), Image.NEAREST)
            row.paste(Image.new("RGB", (326, H), GREY), (0, 0))
            row.paste(p, (165 - p.width // 2, H // 2 - p.height // 2), p)
        for i, (a, u, t) in enumerate((((0, 1), (1, 1), (2, 1)), ((0, -1), (1, 1), (2, -1)), ((0, 1), (2, -1), (1, 1)))):
            row.paste(cell(P, n, col, a, u, t), (330 + i * W, 0))
        name = os.path.splitext(os.path.basename(path))[0]
        ImageDraw.Draw(row).text((6, 4), "%s  %d faces  %.2f x %.2f x %.2f" % ((name, faces) + tuple(size / size[0])), fill=(20, 20, 60))
        rows.append(row)
    pic = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)))
    for i, r in enumerate(rows):
        pic.paste(r, (0, i * r.height))
    pic.save(out)
    print("VIEWS %s: %d models, %.0f s" % (os.path.basename(out), len(rows), time.time() - t0))


if __name__ == "__main__":
    main()
