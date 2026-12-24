"""What the loose parts of a gun do in each picture, found by themselves: the points of the moving model that make the same rigid
move (against the gun's body) are one part - the magazine, the barrels, the cylinder, a pump.

    python segments.py <gun> <PICTURELETTERS,...>        e.g.  segments.py e1_handgun GLKEDEFGH,GLOKQRST

One line a picture: how many points, where the part's middle is at rest, how far it moved and turned; AWAY = put away."""
import sys
import numpy as np
from parts import Moves, move, angle


class Loose:
    def __init__(self, name):
        self.m = Moves(name)
        self.g = self.m.gun
        self.i = self.m.part["mech"]
        self.rng = np.random.default_rng(1)
        self.pics = ["".join(f) for f in self.g.frames()]
        rest = self.raw("".join(self.m.rest))
        self.rest_gone = self.gone(rest)
        # a part that is away at rest (a shell for the reload) is taken from the first picture that shows it
        self.base = rest.copy()
        todo = self.rest_gone.copy()
        for f in self.pics:
            if not todo.any():
                break
            P = self.raw(f)
            if P is None:
                continue
            new = todo & ~self.gone(P)
            self.base[new] = P[new]
            todo &= ~new

    def raw(self, pic):
        f = self.g.index.get((pic[:4], pic[4], self.i))
        return None if f is None else np.concatenate([self.g.place(v[min(f, len(v) - 1)]) for _, _, v in self.g.data[self.i]])

    @staticmethod
    def gone(P):
        _, inv, n = np.unique(np.round(P, 4), axis=0, return_inverse=True, return_counts=True)
        return n[inv.ravel()] > 300

    def picture(self, pic, tol=0.0012, least=150):
        """[(points, R, t)] of what moved against the body, biggest first; and the points put away."""
        P = self.raw(pic)
        if P is None:
            return None
        gone = self.gone(P)
        b = self.m.of("body", (pic[:4], pic[4]))
        if b is not None:
            P = (P - b[1]) @ b[0]                               # take the kick off again
        left = np.flatnonzero(~gone & (np.linalg.norm(P - self.base, axis=1) > tol))
        out = []
        while len(left) > least and len(out) < 6:
            best = None
            for _ in range(60):
                s = left[self.rng.integers(len(left))]
                near = left[np.argsort(np.linalg.norm(self.base[left] - self.base[s], axis=1))[:: max(1, min(len(left), 400) // 40)][:40]]
                R, t, miss = move(self.base[near], P[near])
                if miss > 3:
                    continue
                ok = np.linalg.norm(self.base[left] @ R.T + t - P[left], axis=1) < tol
                if best is None or ok.sum() > best.sum():
                    best = ok
            if best is None or best.sum() < least:
                break
            idx = left[best]
            R, t, miss = move(self.base[idx], P[idx])
            out.append((idx, R, t))
            left = left[~best]
        return out, np.flatnonzero(gone & ~self.rest_gone)


def mm(v):
    return "(%.0f %.0f %.0f)" % tuple(np.asarray(v) * 1000)


if __name__ == "__main__":
    s = Loose(sys.argv[1])
    print("=====", sys.argv[1], "rest", "".join(s.m.rest), len(s.base), "points,", int(s.rest_gone.sum()), "away at rest")
    seen = {}
    for w in sys.argv[2].split(","):
        for pic in [w[:4] + c for c in w[4:]]:
            if pic not in seen:
                r = s.picture(pic)
                if r is None:
                    seen[pic] = "no picture"
                else:
                    seen[pic] = "; ".join("%d at %s by %s%s" % (len(i), mm(s.base[i].mean(0)), mm(R @ s.base[i].mean(0) + t - s.base[i].mean(0)), " %.0f deg" % angle(R) if angle(R) > 0.7 else "") for i, R, t in r[0])
                    if len(r[1]):
                        seen[pic] += "; AWAY %d at %s" % (len(r[1]), mm(s.base[r[1]].mean(0)))
            print("  ", pic, seen[pic] or "at rest")
