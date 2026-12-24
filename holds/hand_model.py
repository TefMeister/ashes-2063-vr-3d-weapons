"""The Scavenger's gloves (and sleeves) in the HAND'S OWN FRAME, bent the way the engine bends them (2026-12-24, ASH-053).

The hand's frame is body_bones.h's rest_hand_frame: the wrist at 0, -z along the fingers, +y the thumb's side, +x where the
LEFT palm faces (the right palm faces -x), metres. A hold in handholds.json is a place and a turn of this frame in the
gun's frame plus three bends per finger joint: curl (about the bone's own x, + = closing), spread (about its z) and
twist (about its y). `Hand.posed` gives the glove's triangles for any such bends. No game needed; numpy only."""
import io
import math
import os
import struct
import zipfile

import numpy as np
from PIL import Image

PACK = r"D:\Ashes 2063\3D blender\ep1 forge 2026-12-23\body\pack\scavenger.pk3"
FINGERS = ("Thumb", "Index", "Middle", "Ring", "Pinky")            # the engine's order: finger 0 = the thumb


def bone(side, f, j):
    return "%s_%s%d" % (side, "Thumb" if f == 0 else FINGERS[f] + "F", j + 1)


def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    i, j = ((1, 2), (2, 0), (0, 1))[axis]
    m = np.eye(3)
    m[i, i] = m[j, j] = c
    m[i, j], m[j, i] = -s, s
    return m


def euler(r):
    """A hold's turn: degrees about x, then y, then z (the matrix Rz Ry Rx), as hand_holds.h."""
    return rot(2, r[2]) @ rot(1, r[1]) @ rot(0, r[0])


def to_euler(m):
    y = math.asin(max(-1.0, min(1.0, -m[2, 0])))
    if abs(m[2, 0]) < 0.99999:
        x, z = math.atan2(m[2, 1], m[2, 2]), math.atan2(m[1, 0], m[0, 0])
    else:
        x, z = math.atan2(-m[1, 2], m[1, 1]), 0.0
    return [math.degrees(v) for v in (x, y, z)]


def quat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Body:
    """scavenger.iqm: joints (file space: +X ahead, +Y left, +Z up), points, shares and pictures."""

    def __init__(self, pack=PACK):
        z = zipfile.ZipFile(pack)
        names = z.namelist()
        d = z.read([n for n in names if n.endswith(".iqm")][0])
        h = struct.unpack_from("<16s27I", d, 0)
        (_, ver, _, _, _, o_text, n_mesh, o_mesh, n_va, n_v, o_va, n_tri, o_tri, _, n_j, o_j) = h[:16]
        assert ver == 2

        def text(o):
            return d[o_text + o:d.index(b"\0", o_text + o)].decode()
        va = {}
        for i in range(n_va):
            kind, _, fmt, size, off = struct.unpack_from("<5I", d, o_va + 20 * i)
            t = {1: "u1", 7: "<f4"}[fmt]
            va[kind] = np.frombuffer(d, t, n_v * size, off).reshape(n_v, size)
        self.P, self.uv, self.bi, self.bw = va[0].astype(float), va[1].astype(float), va[4].astype(int), va[5] / 255.0
        self.F = np.frombuffer(d, "<u4", n_tri * 3, o_tri).reshape(-1, 3).astype(int)
        self.mesh = []
        for i in range(n_mesh):
            nm, mat, _, _, ft, nt = struct.unpack_from("<6I", d, o_mesh + 24 * i)
            self.mesh.append((text(nm), text(mat), ft, nt))
        self.names, self.parent, self.local, self.G = [], [], [], []
        for i in range(n_j):
            nm, par = struct.unpack_from("<Ii", d, o_j + 48 * i)
            f = struct.unpack_from("<10f", d, o_j + 48 * i + 8)
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = quat(f[3:7]), f[:3]
            self.names.append(text(nm))
            self.parent.append(par)
            self.local.append(m)
            self.G.append(m if par < 0 else self.G[par] @ m)
        self.at = {n: i for i, n in enumerate(self.names)}
        self.pics = {}
        for n in names:
            if n.endswith(".png"):
                im = Image.open(io.BytesIO(z.read(n))).convert("RGB")
                self.pics[os.path.basename(n)] = np.asarray(im.resize((1024, 1024)), float)


class Hand:
    """One glove with a piece of its forearm, in the hand's own frame."""

    def __init__(self, body, side, sleeve=0.16):
        self.b, self.side = body, side
        b, at = body, body.at
        pos = [g[:3, 3] for g in b.G]
        w = pos[at[side + "_Hand"]]
        fingers = pos[at[bone(side, 2, 0)]] - w
        fingers /= np.linalg.norm(fingers)
        palm = np.cross(fingers, pos[at[bone(side, 1, 0)]] - pos[at[bone(side, 4, 0)]])
        if side == "R":
            palm = -palm

        def m2b(m):                                             # the file's axes to the rig's: x right, y up, z back
            return np.array([-m[1], m[2], -m[0]])
        z = -m2b(fingers)
        x = m2b(palm) * (-1 if side == "R" else 1)
        x -= z * (x @ z)
        x /= np.linalg.norm(x)
        frame = np.stack([x, np.cross(z, x), z], 1)             # the hand's axes in body space
        B = np.stack([m2b(e) for e in np.eye(3)], 1)            # body = B @ file
        self.A = np.eye(4)                                      # file space -> the hand's frame
        self.A[:3, :3] = frame.T @ B
        self.A[:3, 3] = -self.A[:3, :3] @ w
        hand = {i for n, i in at.items() if n.startswith(side + "_") and any(k in n for k in ("Hand", "Thumb", "IndexF", "MiddleF", "RingF", "PinkyF"))}
        arm = at[side + "_Forearm"]
        own = b.bi[np.arange(len(b.P)), b.bw.argmax(1)]
        keep = np.isin(own, list(hand))
        H = (self.A[:3, :3] @ b.P.T).T + self.A[:3, 3]
        near = (own == arm) & (H[:, 2] < sleeve)
        ok = keep | near
        self.tri, self.col = [], []
        for name, mat, ft, nt in b.mesh:
            F = b.F[ft:ft + nt]
            F = F[ok[F].all(1)]
            if not len(F):
                continue
            pic = b.pics[mat]
            uv = b.uv[F].mean(1)
            px = np.clip((uv[:, 0] % 1.0 * pic.shape[1]).astype(int), 0, pic.shape[1] - 1)
            py = np.clip((uv[:, 1] % 1.0 * pic.shape[0]).astype(int), 0, pic.shape[0] - 1)
            self.tri.append(F)
            self.col.append(pic[py, px])
        self.tri, self.col = np.concatenate(self.tri), np.concatenate(self.col)
        used = np.unique(self.tri)
        back = np.full(len(b.P), -1)
        back[used] = np.arange(len(used))
        self.tri = back[self.tri]
        self.P, self.bi, self.bw = b.P[used], b.bi[used], b.bw[used]
        self.own = own[used]
        self.inv = [np.linalg.inv(g) for g in b.G]

    def bones(self, bends):
        """The bones' places in the hand's frame. bends: {(finger, joint): (curl, spread, twist)} or [15][3] thumb first."""
        b, G = self.b, list(self.b.G)
        if not isinstance(bends, dict):
            bends = {(i // 3, i % 3): v for i, v in enumerate(bends)}
        turn = {b.at[bone(self.side, f, j)]: rot(2, v[1]) @ rot(1, v[2]) @ rot(0, v[0]) for (f, j), v in bends.items()}
        for i in range(len(G)):
            p = b.parent[i]
            m = b.local[i]
            if i in turn:
                m = m.copy()
                m[:3, :3] = m[:3, :3] @ turn[i]
            G[i] = m if p < 0 else G[p] @ m
        return G

    def posed(self, bends):
        """The points in the hand's frame."""
        G = self.bones(bends)
        M = np.stack([self.A @ G[i] @ self.inv[i] for i in range(len(G))])
        H = np.hstack([self.P, np.ones((len(self.P), 1))])
        return np.einsum("nk,nkij,nj->ni", self.bw, M[self.bi], H)[:, :3]

    def joint(self, bends, f, j):
        """(place, axes) of a finger joint in the hand's frame; j 3 = the fingertip."""
        G = self.bones(bends)
        i = self.b.at[bone(self.side, f, min(j, 2))]
        m = self.A @ G[i]
        if j == 3:
            tip = self.P[self.own == i]
            local = (self.inv[i][:3, :3] @ tip.T).T + self.inv[i][:3, 3]
            return m[:3, 3] + m[:3, 1] * local[:, 1].max(), m[:3, :3]
        return m[:3, 3], m[:3, :3]
