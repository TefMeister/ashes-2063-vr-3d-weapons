"""Points painted far to near: a quick picture of triangles from any side, on the processor (numpy and Pillow only).

    shot([(T, C), ...], toward, up, mid, metres, size) -> a picture; T [n, 3, 3] corners, C [n, 3] colours.
`toward` points from the middle to the eye; `metres` is the picture's height."""
import numpy as np
from PIL import Image, ImageDraw

BACK = (150, 152, 163)
_rng = np.random.default_rng(3)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def shot(things, toward, up, mid, metres, size=(620, 460), title="", n=500000):
    t = unit(toward)
    u = np.asarray(up, float)
    u = unit(u - t * (u @ t))
    r = np.cross(u, t)
    W, H = size
    k = H / metres
    T = np.concatenate([a for a, _ in things])
    C = np.concatenate([c for _, c in things])
    cr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    area = np.linalg.norm(cr, axis=1)
    M = T.mean(1) - mid
    seen = (np.abs(M @ r) * k < W * 0.55) & (np.abs(M @ u) * k < H * 0.55) & (area > 1e-14)
    T, C, cr, area = T[seen], C[seen], cr[seen], area[seen]
    nrm = cr / area[:, None]
    want = np.clip(area * k * k * 1.5, 1, None)                     # so many points as it has pixels, and some
    if want.sum() > 2.5e6:
        want *= 2.5e6 / want.sum()
    cnt = np.floor(want + _rng.random(len(want))).astype(int)
    i = np.repeat(np.arange(len(T)), cnt)
    a, b = _rng.random(len(i)), _rng.random(len(i))
    f = a + b > 1
    a[f], b[f] = 1 - a[f], 1 - b[f]
    P = T[i, 0] + (T[i, 1] - T[i, 0]) * a[:, None] + (T[i, 2] - T[i, 0]) * b[:, None] - mid
    x, y, d = (P @ r * k + W / 2).astype(int), (H / 2 - P @ u * k).astype(int), P @ t
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    x, y, d, i = x[ok], y[ok], d[ok], i[ok]
    o = np.argsort(d)
    im = np.full((H, W, 3), BACK, float)
    light = 0.55 + 0.45 * np.abs(nrm @ unit(t + 0.8 * u + 0.4 * r))
    c = np.clip((C / 255.0) ** 0.7 * 255 * light[:, None], 0, 255)
    im[y[o], x[o]] = c[i[o]]
    im = Image.fromarray(im.astype(np.uint8))
    if title:
        ImageDraw.Draw(im).text((8, 6), title, fill=(20, 20, 24))
    return im


def sheet(rows, path):
    w = max(sum(i.width for i in r) for r in rows)
    out = Image.new("RGB", (w, sum(r[0].height for r in rows)), BACK)
    y = 0
    for r in rows:
        x = 0
        for i in r:
            out.paste(i, (x, y))
            x += i.width
        y += r[0].height
    out.save(path)
    print("LOOK", path)
