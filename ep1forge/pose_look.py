"""A packed gun as the game will show it in chosen frames, without starting the game (drawn on the processor):

    PY pose_look.py <gun.pk3> <out.png> REVG:A REVR:D ...        (PY = any Python with numpy and Pillow)

One row per frame: the right side, the left side, from behind and above. It reads the pack's own MODELDEF and
MD3 frames, so a part that swings the wrong way or into another one shows here."""
import io
import re
import struct
import sys
import zipfile

import numpy as np
from PIL import Image, ImageDraw

N, W, H = 700000, 620, 420
BACK = (150, 152, 163)


def md3(data):
    """[(texture coords, triangles, vertices [frame, vertex, 3])] of every surface."""
    out, off = [], struct.unpack_from("<i", data, 100)[0]
    for _ in range(struct.unpack_from("<i", data, 84)[0]):
        frames, _, nv, nt, ot, _, ouv, ov, end = struct.unpack_from("<9i", data, off + 72)
        tri = np.frombuffer(data, "<i4", nt * 3, off + ot).reshape(-1, 3)
        uv = np.frombuffer(data, "<f4", nv * 2, off + ouv).reshape(-1, 2)
        v = np.frombuffer(data, "<i2", frames * nv * 4, off + ov).reshape(frames, nv, 4)[:, :, :3] / 64.0
        v[:, :, 1] *= -1                                    # the exporter mirrors for the engine, which mirrors it back
        out.append((uv, tri, v))
        off += end
    return out


def sample(surfaces, skin, frame, rng, n):
    P, C, NR = [], [], []
    tris = [(s[2][min(frame, len(s[2]) - 1)][s[1]], s[0][s[1]]) for s in surfaces]
    T, U = np.concatenate([t[0] for t in tris]), np.concatenate([t[1] for t in tris])
    cr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    area = np.linalg.norm(cr, axis=1)
    if area.sum() < 1e-6:                                   # a part put away (the muzzle fire) has no size at all
        n, area = 0, area + 1.0
    k = rng.choice(len(T), n, p=area / area.sum())
    a, b = rng.random(n), rng.random(n)
    flip = a + b > 1
    a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
    w = np.stack([1 - a - b, a, b], 1)[:, :, None]
    P, uv = (T[k] * w).sum(1), (U[k] * w).sum(1)
    x = np.clip((uv[:, 0] * skin.shape[1]).astype(int), 0, skin.shape[1] - 1)
    y = np.clip((uv[:, 1] * skin.shape[0]).astype(int), 0, skin.shape[0] - 1)
    return P, skin[y, x], np.abs(cr[k] / np.maximum(area[k], 1e-9)[:, None])


def view(P, C, nrm, right, up, scale, mid):
    right, up = np.asarray(right, float), np.asarray(up, float)
    right /= np.linalg.norm(right)
    up -= right * up.dot(right)
    up /= np.linalg.norm(up)
    to = np.cross(right, up)
    Q = P - mid
    x, y, d = (Q @ right * scale + W / 2).astype(int), (H / 2 - Q @ up * scale).astype(int), Q @ to
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    o = np.argsort(d[ok])
    im = np.full((H, W, 3), BACK, np.uint8)
    light = 0.75 + 0.5 * nrm[:, 2] + 0.25 * nrm[:, 1]
    c = np.clip((C / 255.0) ** 0.75 * 255 * light[:, None], 0, 255)
    im[y[ok][o], x[ok][o]] = c[ok][o]
    return Image.fromarray(im)


def main():
    pk3, out, frames = sys.argv[1], sys.argv[2], sys.argv[3:]
    z = zipfile.ZipFile(pk3)
    text = z.read([n for n in z.namelist() if n.lower().startswith("modeldef")][0]).decode("latin-1")
    path = re.search(r'Path "([^"]+)"', text).group(1)
    models = {int(i): f for i, f in re.findall(r'Model (\d+) "([^"]+)"', text)}
    index = {(s, l, int(m)): int(f) for s, l, m, f in re.findall(r"FrameIndex (\w+) (\S) (\d+) (\d+)", text)}
    data = {i: md3(z.read(path + "/" + f)) for i, f in models.items()}
    skins = {i: np.asarray(Image.open(io.BytesIO(z.read(path + "/" + f[:-4] + ".png"))).convert("RGB"), float)
             for i, f in models.items()}
    rng, sheet = np.random.default_rng(1), Image.new("RGB", (W * 3, H * len(frames)), BACK)
    draw, rows = ImageDraw.Draw(sheet), []
    for name in frames:
        spr, letter = name.split(":")
        if not any((spr, letter, i) in index for i in data):
            raise SystemExit("NO FRAME %s in this pack; it has: %s" % (name, " ".join(sorted({a + ":" + b for a, b, _ in index}))))
        got = [sample(data[i], skins[i], index[(spr, letter, i)], rng, N // (1 + (i > 0))) for i in data
               if (spr, letter, i) in index]
        rows.append((name, [np.concatenate([g[k] for g in got]) for k in range(3)]))
    # every row at one size and place, so that all parts of the first frame fit (a break action's barrels are a moving part)
    lo, hi = rows[0][1][0].min(0), rows[0][1][0].max(0)
    mid, scale = (lo + hi) / 2, 0.8 * min(W / (hi[0] - lo[0]), H / (hi[2] - lo[2]))
    for r, (name, (P, C, nrm)) in enumerate(rows):
        for c, (right, up) in enumerate((((1, 0, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, 1)), ((0.45, -1, 0), (0.6, 0.27, 1)))):
            sheet.paste(view(P, C, nrm, right, up, scale, mid), (c * W, r * H))
        draw.text((8, r * H + 6), name, fill=(20, 20, 24))
    sheet.save(out)
    print("LOOK", out)


if __name__ == "__main__":
    main()
