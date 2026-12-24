"""A packed gun in ITS OWN FRAME, the way the engine draws it (2026-12-24, ASH-069: both hands on every gun).

The gun's frame is the weapon hand's controller tilted by openvr_weaponRotate: x right, y up, z BACK, metres, the
controller at 0. A place in this frame is what the hands' data is written in (handholds.json) and what the engine's
hand_holds.h lays over the gun's transform, two-handed line included. The sum here is the engine's own
(hw_models.cpp PrepareRenderHUDModel): 0.01 m a unit, 5 up, 30 back, the MODELDEF's Offset and Scale, a quarter turn.
No game needed; numpy and Pillow only."""
import io
import os
import re
import struct
import sys
import zipfile

import numpy as np
from PIL import Image

UNIT = 0.01                     # metres a model unit
HOME = (0.0, 5.0, 30.0)         # the engine's own place for a gun: right, up, back


def md3(data):
    """[(texture coords, triangles, vertices [frame, vertex, 3])] of every surface, in the file's own numbers."""
    out, off = [], struct.unpack_from("<i", data, 100)[0]
    for _ in range(struct.unpack_from("<i", data, 84)[0]):
        frames, _, nv, nt, ot, _, ouv, ov, end = struct.unpack_from("<9i", data, off + 72)
        tri = np.frombuffer(data, "<i4", nt * 3, off + ot).reshape(-1, 3)
        uv = np.frombuffer(data, "<f4", nv * 2, off + ouv).reshape(-1, 2)
        v = np.frombuffer(data, "<i2", frames * nv * 4, off + ov).reshape(frames, nv, 4)[:, :, :3] / 64.0
        out.append((uv, tri, v))
        off += end
    return out


class Gun:
    """One pack. tris(sprite, letter) -> (T [n, 3 corners, 3], C [n, 3] colours, M [n] model number) in the gun's frame."""

    def __init__(self, pk3):
        z = zipfile.ZipFile(pk3)
        self.pk3 = pk3
        text = z.read([n for n in z.namelist() if n.lower().startswith("modeldef")][0]).decode("latin-1")
        blocks = re.split(r"(?m)^\s*Model\s+(?=[A-Za-z_]\w*\s*$)", text)[1:]
        self.classes = [b.split()[0] for b in blocks]
        b = blocks[0]
        path = re.search(r'Path "([^"]+)"', b).group(1)
        self.scale = [float(v) for v in re.search(r"(?m)^\s*Scale (\S+) (\S+) (\S+)", b).groups()]
        self.offset = [float(v) for v in re.search(r"(?m)^\s*Offset (\S+) (\S+) (\S+)", b).groups()]
        files = {int(i): f for i, f in re.findall(r'Model (\d+) "([^"]+)"', b)}
        self.index = {}
        for bl in blocks:                                   # a second class may bring frames of its own
            for s, l, m, f in re.findall(r"FrameIndex (\w+) (\S) (\d+) (\d+)", bl):
                self.index.setdefault((s.upper(), l.upper(), int(m)), int(f))
        self.names = {i: os.path.splitext(f)[0].rsplit("_", 1)[-1] for i, f in files.items()}
        self.data = {i: md3(z.read(path + "/" + f)) for i, f in files.items()}
        self.skins = {i: np.asarray(Image.open(io.BytesIO(z.read(path + "/" + f[:-4] + ".png"))).convert("RGB"), float)
                      for i, f in files.items()}

    def frames(self):
        return sorted({k[:2] for k in self.index})

    def place(self, v):
        """The file's numbers to the gun's frame."""
        xs, ys, zs = self.scale
        xo, yo, zo = self.offset
        return UNIT * np.stack([HOME[0] + xo + xs * v[..., 1], HOME[1] + zo + zs * v[..., 2], HOME[2] + yo - ys * v[..., 0]], -1)

    def tris(self, spr, letter, only=None):
        T, C, M = [], [], []
        for i in self.data:
            f = self.index.get((spr, letter, i))
            if f is None or (only and self.names[i] not in only):
                continue
            skin = self.skins[i]
            for uv, tri, v in self.data[i]:
                t = self.place(v[min(f, len(v) - 1)])[tri]
                m = uv[tri].mean(1)
                x = np.clip((m[:, 0] * skin.shape[1]).astype(int), 0, skin.shape[1] - 1)
                y = np.clip((m[:, 1] * skin.shape[0]).astype(int), 0, skin.shape[0] - 1)
                T.append(t)
                C.append(skin[y, x])
                M.append(np.full(len(t), i))
        T, C, M = np.concatenate(T), np.concatenate(C), np.concatenate(M)
        size = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
        k = size > 1e-10                                    # a part put away has no size
        return T[k], C[k], M[k]


if __name__ == "__main__":
    for p in sys.argv[1:]:
        g = Gun(p)
        s, l = g.frames()[0]
        T, _, M = g.tris(s, l)
        P = T.reshape(-1, 3)
        print(os.path.basename(p), g.classes, "scale %.3f offset %s" % (g.scale[0], g.offset), g.names, len(T), "triangles")
        print("   frame %s %s: right %.3f..%.3f  up %.3f..%.3f  back %.3f..%.3f" % (s, l, *np.stack([P.min(0), P.max(0)], 1).ravel()))
