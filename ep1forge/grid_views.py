"""A gun master on a grid in the design's own units, to read off its parts (2026-12-23). Processor only:

    PY grid_views.py <model.glb> <length m> <out.png> [--box x0:x1,z0:z1] [--top] [--cut x] [--flip]
        (PY = the 3D maker's Python)

Right side on top, left side under it (seen from the left, so the muzzle points left there); --top adds the view from above;
--cut adds the cross-section at x (y to the gun's left on the right). Units are main cubes, exactly those of a design
(meshy_kit.Meshy with turn_deg 180): x from the butt, y to the gun's left, z with the top at TOP_M. Our masters point the
muzzle down +x and show the camera the gun's right side; --flip for one that points the other way."""
import sys

import numpy as np
import trimesh
from PIL import Image, ImageDraw

CUBE_M, TOP_M = 0.0034, -0.0578


def corners(path, length_m, flip=False, top_m=TOP_M):
    m = trimesh.load(path, force="scene").to_geometry()
    v = np.asarray(m.vertices, float)
    if flip:
        v = v * [-1, 1, -1]
    k = length_m / np.ptp(v[:, 0]) / CUBE_M
    P = np.stack([(v[:, 0] - v[:, 0].min()) * k, -v[:, 2] * k, (v[:, 1] - v[:, 1].max()) * k + top_m / CUBE_M], 1)
    return P, m


def samples(P, m, n=900000):
    t = P[np.asarray(m.faces)]
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    rng = np.random.default_rng(1)
    f = rng.choice(len(t), n, p=area / area.sum())
    a, b = rng.random(n), rng.random(n)
    over = a + b > 1
    a[over], b[over] = 1 - a[over], 1 - b[over]
    w = np.stack([1 - a - b, a, b], 1)
    pts = (t[f] * w[:, :, None]).sum(1)
    uv = (np.asarray(m.visual.uv)[np.asarray(m.faces)[f]] * w[:, :, None]).sum(1)
    mat = m.visual.material
    img = np.asarray((getattr(mat, "baseColorTexture", None) or mat.image).convert("RGB"))
    col = img[((1 - uv[:, 1]) * img.shape[0]).astype(int) % img.shape[0], (uv[:, 0] * img.shape[1]).astype(int) % img.shape[1]]
    nor = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[f]
    nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
    return pts, col, nor


def view(pts, col, nor, across, up, near, box, px, title):
    """near: (axis, sign) of the side the eye is on; across: (axis, sign)."""
    (a0, a1), (u0, u1) = box
    w, h = int((a1 - a0) * px) + 40, int((u1 - u0) * px) + 40
    a = pts[:, across[0]]
    sx = (a - a0 if across[1] > 0 else a1 - a) * px + 36
    sy = (u1 - pts[:, up]) * px + 22
    ok = (sx >= 36) & (sx < w - 4) & (sy >= 22) & (sy < h - 18)
    d = pts[:, near[0]] * near[1]
    o = np.where(ok)[0][np.argsort(d[ok])]
    im = np.full((h, w, 3), 255, np.uint8)
    lit = 0.65 + 0.35 * np.abs(nor[o, near[0]])
    c = np.clip(col[o] * lit[:, None] * 1.25 + 12, 0, 255).astype(np.uint8)
    x, y = sx[o].astype(int), sy[o].astype(int)
    for dx in (0, 1):
        for dy in (0, 1):
            im[np.minimum(y + dy, h - 1), np.minimum(x + dx, w - 1)] = c
    im = Image.fromarray(im)
    g = ImageDraw.Draw(im, "RGBA")
    step = 10 if px >= 4 else 20
    for v in range(int(np.ceil(a0 / step) * step), int(a1) + 1, step):
        X = ((v - a0) if across[1] > 0 else (a1 - v)) * px + 36
        g.line((X, 22, X, h - 18), fill=(0, 90, 255, 150 if v % 50 == 0 else 70))
        g.text((X - 8, h - 14), str(v), fill=(0, 0, 160, 255))
    for v in range(int(np.ceil(u0 / step) * step), int(u1) + 1, step):
        Y = (u1 - v) * px + 22
        g.line((36, Y, w - 4, Y), fill=(255, 60, 0, 150 if v % 50 == 0 else 70))
        g.text((2, Y - 6), str(v), fill=(160, 0, 0, 255))
    g.text((40, 4), title, fill=(0, 0, 0, 255))
    return im


def main():
    a, opt = sys.argv[1:], {"--box": None, "--cut": None}
    top, flip = "--top" in a, "--flip" in a
    a = [s for s in a if s not in ("--top", "--flip")]
    for k in opt:
        if k in a:
            i = a.index(k)
            opt[k] = a[i + 1]
            del a[i:i + 2]
    P, m = corners(a[0], float(a[1]), flip)
    pts, col, nor = samples(P, m)
    lo, hi = P.min(0), P.max(0)
    bx, bz = (lo[0] - 3, hi[0] + 3), (lo[2] - 3, hi[2] + 3)
    if opt["--box"]:
        bx, bz = (tuple(float(v) for v in s.split(":")) for s in opt["--box"].split(","))
        keep = (pts[:, 0] >= bx[0]) & (pts[:, 0] <= bx[1]) & (pts[:, 2] >= bz[0]) & (pts[:, 2] <= bz[1])
        pts, col, nor = pts[keep], col[keep], nor[keep]
    px = min(14.0, 1500.0 / (bx[1] - bx[0]))
    ims = [view(pts, col, nor, (0, 1), 2, (1, -1), (bx, bz), px, "RIGHT side (muzzle right)"),
           view(pts, col, nor, (0, -1), 2, (1, 1), (bx, bz), px, "LEFT side (muzzle left)")]
    if top:
        ims.append(view(pts, col, nor, (0, 1), 1, (2, 1), (bx, (lo[1] - 2, hi[1] + 2)), px, "from above, y up = the gun's left"))
    if opt["--cut"]:
        for x in opt["--cut"].split(","):
            near = np.abs(pts[:, 0] - float(x)) < 0.6
            ims.append(view(pts[near], col[near], nor[near], (1, 1), 2, (0, 1), ((lo[1] - 2, hi[1] + 2), bz), 8.0, "cut at x=" + x))
    W = max(i.width for i in ims)
    S, y = Image.new("RGB", (W, sum(i.height for i in ims) + 6 * len(ims)), (90, 90, 90)), 0
    for i in ims:
        S.paste(i, (0, y))
        y += i.height + 6
    S.save(a[2])
    print("bounds x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), S.size)


if __name__ == "__main__":
    main()
