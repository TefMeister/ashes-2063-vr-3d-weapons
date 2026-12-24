"""How every part of a gun moves over the weapon's pictures, read from the packed model itself:  python parts.py <gun> [part ...]
Rigid moves only (a part's points, frame against rest): (turn 3x3, shift 3) in the gun's frame, None = not drawn."""
import os, sys
import numpy as np
import specs
from gun_frame import Gun


def move(P, Q):
    """The rigid move that takes points P to Q (Kabsch): R, t with Q = P R^T + t, and the worst miss in mm."""
    a, b = P.mean(0), Q.mean(0)
    u, _, vt = np.linalg.svd((P - a).T @ (Q - b))
    d = np.sign(np.linalg.det(vt.T @ u.T))
    R = vt.T @ np.diag([1, 1, d]) @ u.T
    t = b - R @ a
    return R, t, float(np.linalg.norm(P @ R.T + t - Q, axis=1).max() * 1000)


class Moves:
    def __init__(self, name):
        self.gun = Gun(os.path.join(specs.PACKS, name + ".pk3"))
        self.rest = specs.GUNS[name]["frame"]
        self.part = {v: k for k, v in self.gun.names.items()}
        self.seen, self.moved = {}, {}

    def box(self, name, lo, hi, model="mech", at=None):
        """A part of its own out of the moving model: its points between two corners in picture `at` (else at rest)."""
        i = self.part[model]
        s, l = (at[:4], at[4]) if at else self.rest
        P = np.concatenate([self.gun.place(v[self.gun.index[(s, l, i)]]) for _, _, v in self.gun.data[i]])
        self.part[name] = i
        self.only = getattr(self, "only", {})
        self.seen, self.moved = {}, {}
        self.only[name] = np.flatnonzero(((P > np.asarray(lo)) & (P < np.asarray(hi))).all(1))
        return len(self.only[name])

    def points(self, part, frame):
        key = (part, frame[0], frame[1])
        if key not in self.seen:
            self.seen[key] = self._points(part, frame)
        return self.seen[key]

    def _points(self, part, frame):
        i = self.part[part]
        f = self.gun.index.get((frame[0], frame[1], i))
        if f is None:
            return None
        P = np.concatenate([self.gun.place(v[min(f, len(v) - 1)]) for _, _, v in self.gun.data[i]])
        P = P[getattr(self, "only", {}).get(part, slice(None))]
        return None if np.ptp(P, 0).max() < 1e-4 else P

    def built(self, part):
        """The part as drawn in the rest picture, or in the first picture that has it."""
        P = self.points(part, self.rest)
        if P is not None:
            return P
        for fr in self.gun.frames():
            P = self.points(part, fr)
            if P is not None:
                return P

    def of(self, part, frame):
        """None = not drawn. Worked out once per different shape of the part: most pictures share one."""
        i = self.part[part]
        f = self.gun.index.get((frame[0], frame[1], i))
        if f is None:
            return None
        key = (part, f)
        if key not in self.moved:
            Q = self.points(part, frame)
            self.moved[key] = None if Q is None else move(self.built(part), Q)
        return self.moved[key]


def angle(R):
    return float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))


if __name__ == "__main__":
    for n in ([a for a in sys.argv[1:] if a.startswith("e1_")] or specs.GUNS):
        m = Moves(n)
        want = [a for a in sys.argv[1:] if not a.startswith("e1_")]
        print(n, m.gun.classes, "rest", m.rest, "parts", {p: (0 if m.points(p, m.rest) is None else 1) for p in m.part})
        for fr in m.gun.frames():
            out = []
            for p in m.part:
                if p.startswith("flash") or (want and p not in want):
                    continue
                r = m.of(p, fr)
                if r is None:
                    out.append(p + " -")
                elif angle(r[0]) > 0.1 or np.linalg.norm(r[1]) > 2e-4:
                    c = m.built(p).mean(0)
                    d = (r[0] @ c + r[1] - c) * 1000
                    out.append("%s (%.0f %.0f %.0f mm, %.0f deg%s)" % (p, *d, angle(r[0]), "" if r[2] < 1 else ", bends %.0f" % r[2]))
            print("  ", "".join(fr), "; ".join(out) or "at rest")
