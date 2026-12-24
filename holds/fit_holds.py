"""Both hands laid on every Episode 1 gun, without the game (2026-12-24, ASH-069). A STARTING hold: the finger poses are Tefa's
to make in the Enhanced VR Presence window; this only gives him a hand that sits on the gun with its fingers round it.

    python fit_holds.py <out folder> [gun ...]        writes <gun>.hold.json (and with --picture a picture)

How: specs.py says for each hand which line of the gun it closes round (a point, how far that line leans, how far the hand is
turned round it). The palm is moved in until it touches, then every finger closes joint by joint until it touches too (the same
way a robot hand grasps); the trigger finger and the thumb are led to a point. The gun is a solid in 1.5 mm cells; for a second
hand on the same grip the first hand is part of the solid."""
import json
import os
import sys
import time

import numpy as np
from scipy import ndimage, optimize

import specs
from gun_frame import Gun
from hand_model import FINGERS, Body, Hand, euler, rot, to_euler
from look import shot, sheet

CELL = 0.0015
SINK = 0.0018                   # how deep a glove may press into what it touches
SPEED = (1.0, 1.15, 0.75)       # how fast the three joints of a finger close against each other
LIMIT = (88, 100, 65)
THUMB = {0: (-25, 60), 1: (-55, 55), 2: (-60, 60), 3: (-5, 60), 6: (-10, 75)}      # curl, spread, twist at the root; curl at the two others


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


class Solid:
    """How far a point is from the surface (metres, negative inside)."""

    def __init__(self, tris, lo, hi, bores=True, bars=()):
        self.lo = np.asarray(lo) - 0.01
        n = np.ceil((np.asarray(hi) + 0.01 - self.lo) / CELL).astype(int)
        full = np.zeros(n, bool)
        for T in tris:
            c = T.mean(1)
            T = T[((c > self.lo - 0.02) & (c < self.lo + n * CELL + 0.02)).all(1)]
            e = np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 0], axis=1))
            for k in np.unique(np.ceil(e / (CELL * 0.6)).astype(int)):
                t = T[np.ceil(e / (CELL * 0.6)).astype(int) == k]
                k = min(max(k, 1), 160)
                a, b = np.meshgrid(np.arange(k + 1) / k, np.arange(k + 1) / k)
                ok = a + b <= 1.0001
                a, b = a[ok], b[ok]
                for part in np.array_split(t, max(1, len(t) * len(a) // 3000000)):
                    P = part[:, None, 0] + (part[:, None, 1] - part[:, None, 0]) * a[None, :, None] + (part[:, None, 2] - part[:, None, 0]) * b[None, :, None]
                    i = np.floor((P.reshape(-1, 3) - self.lo) / CELL).astype(int)
                    i = i[((i >= 0) & (i < n)).all(1)]
                    full[i[:, 0], i[:, 1], i[:, 2]] = True
        for a, b, rad in bars:                                                  # a hollow bar, given by hand: from, to, how thick
            a, b = np.asarray(a, float), np.asarray(b, float)
            G = np.stack(np.meshgrid(*[self.lo[k] + (np.arange(n[k]) + 0.5) * CELL for k in range(3)], indexing="ij"), -1)
            t = np.clip((G - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            full |= np.linalg.norm(G - a - t[..., None] * (b - a), axis=-1) < rad
        full = ndimage.binary_closing(full, iterations=2) | full                # small gaps between cubes: else a bar counts as hollow
        for ax in range(3):                                                     # what the cut goes through is closed there
            for end in (0, -1):
                cut = [slice(None)] * 3
                cut[ax] = end
                full[tuple(cut)] = ndimage.binary_fill_holes(full[tuple(cut)])
        if bores:                                                               # a barrel is hollow to its end: solid for a hand
            for k in range(full.shape[2]):
                full[:, :, k] = ndimage.binary_fill_holes(full[:, :, k])
        full = ndimage.binary_fill_holes(full)
        self.d = (ndimage.distance_transform_edt(~full) - ndimage.distance_transform_edt(full)).astype(np.float32) * CELL

    def __call__(self, P):
        c = ((P - self.lo) / CELL - 0.5).T
        return ndimage.map_coordinates(self.d, c, order=1, mode="nearest")


class Grasp:
    def __init__(self, hand, solid, spec):
        self.h, self.s, self.spec = hand, solid, spec
        R = hand.side == "R"
        lean, roll, cant = np.radians([spec["lean"], spec.get("roll", 0), spec.get("cant", 0)])
        A = np.array([np.sin(np.radians(spec.get("side", 0))), np.cos(lean), -np.sin(lean)])
        A = unit(A)
        N = np.array([-1.0 if R else 1.0, 0, 0])
        N = unit(N - A * (N @ A))
        t = roll if R else -roll
        N = N * np.cos(t) + np.cross(A, N) * np.sin(t)
        if "bar" in spec:                                                       # a bar any way round: (thumb end, where the palm looks)
            A = unit(spec["bar"][0])
            N = unit(np.asarray(spec["bar"][1], float) - A * (A @ np.asarray(spec["bar"][1], float)))
        x = -N if R else N
        f = -np.cross(x, A)
        f, y = f * np.cos(cant) + A * np.sin(cant), A * np.cos(cant) - f * np.sin(cant)
        self.A, self.N, self.f, self.y = A, N, f, y
        self.R = np.stack([x, y, np.cross(x, y)], 1)
        self.at = np.asarray(spec["at"], float)
        own = np.array([hand.b.names[i] for i in hand.own])
        self.link = {(f_, j): np.flatnonzero(own == "%s_%s%d" % (hand.side, "Thumb" if f_ == 0 else FINGERS[f_] + "F", j + 1)) for f_ in range(5) for j in range(3)}
        self.palm = np.flatnonzero(own == hand.side + "_Hand")
        self.bends = [[0.0, 0.0, 0.0] for _ in range(15)]
        self.wrist = None

    def world(self, P):
        return P @ self.R.T + self.wrist

    def points(self):
        return self.world(self.h.posed(self.bends))

    def deepest(self, idx, P=None):
        P = self.points() if P is None else P
        return -self.s(P[idx]).min()

    def place(self):
        """The palm in along its own normal until it touches."""
        reach, along = self.spec.get("reach", 0.078), self.spec.get("along", 0.0)
        base = self.at - self.f * reach - self.y * along
        H = self.h.posed(self.bends) @ self.R.T
        idx = np.concatenate([self.palm] + [self.link[(f, 0)] for f in range(1, 5)])
        P0 = self.h.posed(self.bends)
        idx = idx[(P0[idx, 2] < -0.035) & (P0[idx, 1] < 0.032)]                # the palm: not the wrist, not the thumb's root
        root = self.link[(0, 0)]                                               # the thumb's root may not end up inside either
        for s in np.arange(-0.10, 0.03, 0.001):
            if (-self.s(H[root] + base + self.N * s)).max() > 0.008:
                break
            deep = -self.s(H[idx] + base + self.N * s)                          # flesh gives: a few points may sink in
            if np.quantile(deep, 0.97) > self.spec.get("press", 0.002) or deep.max() > 0.006:
                break
        self.wrist = base + self.N * s
        self.gap = s

    def close(self, f):
        """One finger round what is there: all joints together, each stopping when its own bone (or one before it) touches."""
        a, stop = [0.0, 0.0, 0.0], [False] * 3
        lim = self.spec.get("limit", {}).get(FINGERS[f], LIMIT)
        spread = self.spec.get("spread", {}).get(FINGERS[f], 0.0)
        step = 2.0
        base = self.spec.get("start", {}).get(FINGERS[f], (0, 0, 0))
        a = list(map(float, base))
        self.set(f, a, spread)
        if self.touch(f, 0, self.points_of(f)):                                 # it starts inside: opened until it is free, or as far as it gets
            deep = []
            for open_ in range(0, 32, 4):
                self.set(f, [a[0] - open_, a[1], a[2]], spread)
                P = self.points_of(f)
                deep.append((max(self.deepest(self.link[(f, k)], P) for k in range(3)), open_))
                if deep[-1][0] < SINK:
                    break
            a[0] -= min(deep)[1]
        while not all(stop):
            for j in range(3):
                if stop[j]:
                    continue
                was = a[j]
                a[j] = min(lim[j], a[j] + step * SPEED[j])
                self.set(f, a, spread)
                P = self.points_of(f)
                if self.touch(f, j, P):
                    a[j] = was
                    self.set(f, a, spread)
                    stop[j] = True
                elif a[j] >= lim[j]:
                    stop[j] = True
            # a joint further out may push the whole finger off: once the last bone lies on it, all is still
            if stop[2] and not stop[1] and self.touch(f, 2, self.points_of(f), 0.0):
                stop = [True] * 3

    def set(self, f, a, spread=0.0, twist=0.0):
        for j in range(3):
            self.bends[f * 3 + j] = [a[j], spread if j == 0 else 0.0, twist if j == 0 else 0.0]

    def chain(self, f):
        """The three joints of one finger in the hand's frame, nothing else worked out (fast)."""
        h, G = self.h, None
        if not hasattr(self, "_root"):
            self._root = h.A @ h.b.G[h.b.at[h.side + "_Hand"]]
        G, out = self._root, []
        for j in range(3):
            i = h.b.at["%s_%s%d" % (h.side, "Thumb" if f == 0 else FINGERS[f] + "F", j + 1)]
            c, s, t = self.bends[f * 3 + j]
            m = h.b.local[i].copy()
            m[:3, :3] = m[:3, :3] @ rot(2, s) @ rot(1, t) @ rot(0, c)
            G = G @ m
            out.append(G)
        return out

    def points_of(self, f):
        """Only this finger's points (fast), each finger's bones and the hand's."""
        h = self.h
        if not hasattr(self, "_all"):
            self._all, self._tip = {}, {}
        if f not in self._all:
            idx = np.concatenate([self.link[(f, j)] for j in range(3)])
            ids = [h.b.at[h.side + "_Hand"]] + [h.b.at["%s_%s%d" % (h.side, "Thumb" if f == 0 else FINGERS[f] + "F", j + 1)] for j in range(3)]
            w = np.stack([np.where(h.bi[idx] == i, h.bw[idx], 0).sum(1) for i in ids], 1)
            w[:, 0] += 1 - w.sum(1)
            P = np.hstack([h.P[idx], np.ones((len(idx), 1))])
            self._all[f] = idx, w, [P @ h.inv[i].T for i in ids]
        idx, w, L = self._all[f]
        G = [self._root if hasattr(self, "_root") else None] + self.chain(f)
        G[0] = self._root
        out = np.full((len(h.P), 3), 9.0)
        out[idx] = self.world(sum((L[k] @ G[k].T)[:, :3] * w[:, k:k + 1] for k in range(4)))
        return out

    def end(self, f):
        """(the last bone's middle, its direction) in the gun's frame."""
        G = self.chain(f)[2]
        if f not in getattr(self, "_tip", {}):
            self.points_of(f)
            i = self.h.b.at["%s_%s3" % (self.h.side, "Thumb" if f == 0 else FINGERS[f] + "F")]
            P = self.h.P[self.link[(f, 2)]]
            self._tip[f] = ((P - self.h.b.G[i][:3, 3]) @ self.h.b.G[i][:3, 1]).max()
        y = G[:3, 1]
        return self.world((G[:3, 3] + y * self._tip[f] / 2)[None])[0], self.R @ y

    def touch(self, f, j, P, sink=SINK):
        for k in range(j, 3):
            if -self.s(P[self.link[(f, k)]]).min() > sink:
                return True
        return False

    def lead(self, f, target, way, free, rest, tol=9.0, tries=400, quick=False):
        """A finger led to a point: the middle of its last bone to `target`, that bone pointing `way`, not into anything.
        free: {number in the finger's nine: (least, most)}; rest: where it would lie by itself. First many guesses with the
        bones alone, then the best few settled against the solid."""
        target, way = np.asarray(target, float), unit(way)
        keys, idx = list(free), [self.link[(f, j)] for j in range(3)]
        lo, hi = np.array([free[k][0] for k in keys], float), np.array([free[k][1] for k in keys], float)
        r0 = np.array([rest[k] for k in keys], float)

        def put(v):
            full = list(rest)
            for k, n in enumerate(keys):
                full[n] = v[k]
            for j in range(3):
                self.bends[f * 3 + j] = [float(x) for x in full[j * 3:j * 3 + 3]]

        def cheap(v):
            put(v)
            mid, d = self.end(f)
            out = np.clip(lo - v, 0, None).sum() + np.clip(v - hi, 0, None).sum()
            off = np.linalg.norm(mid - target) * 1000 / tol
            return (off ** 2 if off < 1.5 else 3 * off - 2.25) + (1 - d @ way) * 5 + (((v - r0) / (hi - lo)) ** 2).sum() * 1.5 + out * 2

        def full(v):
            c = cheap(v)
            P = self.points_of(f)
            for i in idx:
                d = -self.s(P[i])
                c += np.clip(d - 0.001, 0, None).mean() * 12000 + max(0.0, d.max() - SINK) * 5000
            return c
        rng = np.random.default_rng(5)
        guess = [r0] + [lo + (hi - lo) * rng.random(len(keys)) for _ in range(tries)]
        guess = sorted(sorted(guess, key=cheap)[:40 if not quick else 16], key=full)
        if quick:
            put(guess[0])
            self.cost = full(guess[0])
            return float(np.linalg.norm(self.end(f)[0] - target) * 1000)
        best = None
        for g in guess[:3]:
            r = optimize.minimize(full, g, method="Powell", options={"maxiter": 6, "xtol": 0.5, "ftol": 0.02})
            if best is None or r.fun < best.fun:
                best = r
        put(best.x)
        self.cost = best.fun
        return float(np.linalg.norm(self.end(f)[0] - target) * 1000)

    def run(self, quick=False):
        sp = self.spec
        self.bends = [[0.0, 0.0, 0.0] for _ in range(15)]
        self.place()
        note = "palm in %.0f mm" % (self.gap * 1000)
        fingers = [f for f in range(1, 5) if not (f == 1 and "trigger" in sp)]
        for f in fingers:
            self.close(f)
        if "trigger" in sp:
            # the pad on the trigger's front: the last bone 8 mm ahead of it, pointing across the gun
            t = np.asarray(sp["trigger"], float) + [0, 0, -0.009]
            way = [-1, 0, 0] if self.h.side == "R" else [1, 0, 0]
            self.off_trigger = self.lead(1, t, np.asarray(way) + [0, 0, -0.5], {0: (0, 80), 1: (-14, 14), 3: (0, 95), 6: (0, 60)},
                                                         sp.get("trigger rest", [30, 0, 0, 45, 0, 0, 25, 0, 0]), 4.0, quick=quick)
            note += ", trigger off %.0f mm" % self.off_trigger
        th = sp.get("thumb", {})
        kind = th.get("kind", "over")
        fwd = {"over": self.f, "side": self.y, "point": unit(th.get("way", (0, 0, -1)))}[kind]
        spots = []
        if "to" in th:
            spots.append((np.asarray(th["to"], float), fwd))
        else:
            for kind_, up in [(kind, u) for u in (th.get("ups") or ((0.034, 0.048, 0.062) if kind == "over" else (0.034,)))] + ([("near", 0.045)] if kind == "over" else []):
                d = {"over": self.N, "side": -self.f, "near": -self.N}[kind_]    # round to the far side, or along the side the palm is on
                p0 = self.at + self.y * up + self.f * th.get("on", 0.0)
                r = 0.0
                while r < 0.09 and self.s((p0 + d * r)[None])[0] < 0.0085:
                    r += 0.001
                spots.append((p0 + d * r, unit(self.f + self.y * (0.5 if kind_ == "over" else 1.0)) if kind_ != "side" else fwd))
        rest, best = th.get("rest", [15, 0, 0, 20, 0, 0, 20, 0, 0]), None
        for k, (target, way) in enumerate(spots):
            off = self.lead(0, target, way, THUMB, rest, quick=quick)
            if best is None or self.cost + 6 * (k == 3) < best[0]:
                best = self.cost + 6 * (k == 3), off, [list(b) for b in self.bends[:3]], k
        self.off_thumb, self.bends[:3] = best[1], best[2]
        note += ", thumb place %d" % best[3]
        note += ", thumb off %.0f mm" % self.off_thumb
        P = self.points()
        deep = max(self.deepest(i, P) for i in self.link.values()) * 1000
        note += ", deepest %.1f mm" % deep
        # how good: the trigger first, then the thumb, bones not in the gun, the fingers' pads near it, near to what was asked
        loose = sum(max(0.0, self.s(P[self.link[(f, 2)]]).min() * 1000) for f in fingers)
        flat = sum(max(0.0, 110 - sum(self.bends[f * 3 + j][0] for j in range(3))) for f in fingers)      # a finger that lies straight holds nothing
        self.score = 0.25 * flat + 2.0 * getattr(self, "off_trigger", 0.0) + self.off_thumb + 3 * max(0.0, deep - 3) + 0.6 * loose
        return note

    def hold(self):
        return {"pos": [round(float(v), 4) for v in self.wrist], "rot": [round(v, 2) for v in to_euler(self.R)],
                "bends": [[round(float(v), 1) for v in b] for b in self.bends]}

    def tris(self):
        return self.points()[self.h.tri], self.h.col


def pose(hand, hold):
    """(T, C) of a hand for a hold as written in the file."""
    P = hand.posed(hold["bends"]) @ euler(hold["rot"]).T + np.asarray(hold["pos"])
    return P[hand.tri], hand.col


VIEWS = (("right", (1, 0, 0), (0, 1, 0)), ("left", (-1, 0, 0), (0, 1, 0)), ("front, above", (0.25, 0.55, -1), (0, 1, 0)), ("wearer", (-0.12, 0.62, 1), (0, 1, 0)))


def picture(T, C, hands, out, title, metres=None):
    rows = [[], []]
    for i, (name, to, up) in enumerate(VIEWS):
        R = [h[0] for h in hands]
        mid = np.concatenate([r.reshape(-1, 3) for r in R]).mean(0) if metres is None else metres[0]
        m = metres[1] if metres else 0.34
        rows[i // 2].append(shot([(T, C)] + list(hands), to, up, mid, m, (760, 560), "%s, %s" % (title, name)))
    sheet(rows, out)


def search(h, solid, spec, side):
    """The best of a few ways round the line: (score, grasp, text)."""
    tries = []

    def cost(g, roll, reach):
        return g.score + abs(roll) * 0.12 + abs(reach) * 200 + (abs(g.wrist[0]) * 400 if "trigger" in spec else 0)
    for slide in spec.get("slides", (0,)):                                      # up the grip, toward the trigger
        for roll in spec.get("rolls", (0,)):                                    # a few ways round it, the best two done with care
            for reach in spec.get("reaches", (0,)):
                for cant in spec.get("cants", (0,)):
                    g = Grasp(h, solid, dict(spec, roll=spec.get("roll", 0) + roll, reach=spec.get("reach", 0.075) + reach, cant=spec.get("cant", 0) + cant))
                    g.at = g.at + g.A * slide
                    g.run(quick=True)
                    tries.append((cost(g, roll, reach), len(tries), g, roll, reach, "%s: slide %.0f roll %+d reach %+.0f cant %+d" % (side, slide * 1000, roll, reach * 1000, cant)))
    fine = []
    for _, k, g, roll, reach, text in sorted(tries, key=lambda t: t[:2])[:2]:
        text += ", " + g.run()
        fine.append((cost(g, roll, reach), k, g, text))
    score, _, g, text = min(fine, key=lambda t: t[:2])
    return score, g, text


def pinched(h, bends, gap=0.017):
    """The bends changed as little as it takes for the tips of the thumb and the first two fingers to meet round something `gap` thick."""
    start = np.asarray(bends, float)
    free = [(0, a) for a in range(3)] + [(1, 0), (2, 0), (3, 0), (4, 0), (6, 0), (7, 0)]        # thumb: all of its root, then curls; first and middle finger
    lo, hi = np.array([-20, -45, -45, 0, 0, 5, 10, 10, 10]), np.array([60, 45, 45, 60, 70, 75, 80, 75, 80])
    x0 = np.array([start[i] for i in free])

    def full(x):
        b = start.copy()
        for i, v in zip(free, x):
            b[i] = v
        return b

    def cost(x):
        b = full(x)
        t, i, m = (h.joint(b, f, 3)[0] for f in (0, 1, 2))
        return np.concatenate([[(np.linalg.norm(t - i) - gap) * 1000, (np.linalg.norm(t - m) - gap * 1.35) * 1000], (x - x0) * 0.06])
    r = optimize.least_squares(cost, np.clip(x0, lo + 0.1, hi - 0.1), bounds=(lo, hi))
    return [[round(float(v), 1) for v in row] for row in full(r.x)]


def extra(name, body, out):
    """The holds a reload needs (specs.EXTRA), written as data's <gun>.extra.json: {name: {hold, "pic", "part", "side"}}."""
    t0, gun, ex, res = time.time(), Gun(os.path.join(specs.PACKS, name + ".pk3")), specs.EXTRA[name], {}
    base = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", name + ".hold.json")))
    hands = {s: Hand(body, s) for s in "RL"}
    for key, sp in ex.items():
        if key == "parts":
            continue
        side, pic = sp["side_"], sp.get("pic")
        if "pinch" in sp:                                     # thumb and first finger meet here; the wrist follows from the turn
            h, turn = hands[side], euler(sp["rot"])
            bends = pinched(h, sp["bends"])
            tips = [h.joint(bends, f, 3)[0] for f in (0, 1)]
            print("%s %s: placed, thumb and finger %.0f mm apart" % (name, key, np.linalg.norm(tips[0] - tips[1]) * 1000), flush=True)
            hold = {"pos": [round(float(v), 4) for v in np.asarray(sp["pinch"]) - turn @ ((tips[0] + tips[1]) / 2)], "rot": list(sp["rot"]), "bends": bends}
        else:
            T, C, M = gun.tris(pic[:4], pic[4])
            keep = np.array([gun.names[i] != "flash" for i in M])
            T = T[keep]
            if sp.get("only"):
                lo, hi = (np.asarray(v) for v in ex["parts"][sp["part"]])
                M = M[keep]
                c = T.mean(1)
                T = T[((c > lo) & (c < hi)).all(1) & np.array([gun.names[i] == "mech" for i in M])]
                assert len(T) > 50, (name, key, "nothing of the part there")
            at = np.asarray(sp["at"], float)
            other = "R" if side == "L" else "L"
            others = [] if sp.get("only") else [pose(hands[other], base[other.lower()])[0]]
            solid = Solid([T] + others, at - 0.13, at + 0.13, True, ())
            score, g, text = search(hands[side], solid, sp, side)
            print("%s %s: %s = %.0f" % (name, key, text, score), flush=True)
            hold = g.hold()
        res[key] = dict(hold, side=side.lower(), pic=pic, part=sp.get("part"))
    json.dump(res, open(os.path.join(out, name + ".extra.json"), "w"), indent=1)
    print("%s extras: %.0f s" % (name, time.time() - t0), flush=True)


def fit(name, body, out):
    t0 = time.time()
    sp = specs.GUNS[name]
    gun = Gun(os.path.join(specs.PACKS, name + ".pk3"))
    s, l = sp["frame"]
    T, C, M = gun.tris(s, l)
    keep = np.array([gun.names[i] != "flash" for i in M])
    T, C = T[keep], C[keep]
    holds, done, notes = {}, [], []
    for side in "RL":
        if side.lower() not in sp:
            continue
        h, spec = Hand(body, side), sp[side.lower()]
        at = np.asarray(spec["at"], float)
        others = [d[0] for d in done if np.linalg.norm(d[2] - at) < 0.16]
        solid = Solid([T] + others, at - 0.13, at + 0.13, sp.get("bores", True), sp.get("bars", ()))
        score, g, text = search(h, solid, spec, side)
        notes.append("%s = %.0f" % (text, score))
        holds[side.lower()] = g.hold()
        P, col = g.tris()
        done.append((P, col, at))
    json.dump(holds, open(os.path.join(out, name + ".hold.json"), "w"), indent=1)
    if "--picture" in sys.argv:
        picture(T, C, [d[:2] for d in done], os.path.join(out, name + ".png"), name, sp.get("look"))
    print("%s: %s (%.0f s)" % (name, "; ".join(notes), time.time() - t0), flush=True)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    b = Body()
    for n in [a for a in sys.argv[2:] if a[0] != "-"] or specs.GUNS:
        (extra if "--extra" in sys.argv else fit)(n, b, out)
