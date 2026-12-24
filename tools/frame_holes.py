"""Which pictures of a gun would the game still show flat? Reads the game's weapon scripts and our packs, no game needed.
    python tools/frame_holes.py ep1new|ep1cubes|ep1        a launcher's set (sprite3d/m2_launchers.py)
For every weapon class with a model it lists the frames that stay on screen (longer than 0 tics) and have no model. Left
out: the quick knife (KNIF, the same flat picture for every gun) and the pickup lying on the floor (Spawn).
2026-12-24: the new handgun's idle frame (GLOK A) had none, and only a picture from the running game showed it.
Exit code 1 when anything is missing."""
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "sprite3d")]
import m2_launchers as L  # noqa: E402

SKIP_SPRITES, SKIP_LABELS = {"TNT1", "KNIF", "NULL"}, {"spawn"}
LINE = re.compile(r'\s*(?:\w[\w.]*:\s*)?"?([A-Z0-9]{4})"?\s+"?([A-Z\[\]\\]+)"?\s+(-?\d+|random)', re.I)


def modelled(packs):
    have = {}
    for p in packs:
        z = zipfile.ZipFile(p)
        text = "".join(z.read(n).decode("latin-1") for n in z.namelist() if n.lower().startswith("modeldef"))
        for cls, body in re.findall(r'^Model\s+"?(\w+)"?\s*\{(.*?)^\}', text, re.S | re.M | re.I):
            have.setdefault(cls.lower(), set()).update(
                (s.upper(), f.upper()) for s, f in re.findall(r"FrameIndex\s+(\w+)\s+(\S)", body, re.I))
    return have


def held(z, cls):
    """(sprite, frame) -> the labels it stays on screen in, for one actor of the game."""
    for n in z.namelist():
        if not n.lower().startswith("actors/weapons/"):
            continue
        t = re.sub(r"//[^\n]*|/\*.*?\*/", "", z.read(n).decode("latin-1"), flags=re.S)
        m = re.search(r'\bactor\s+"?%s"?\b[^{]*\{' % re.escape(cls), t, re.I)
        if not m:
            continue
        i, depth = m.end(), 1
        while i < len(t) and depth:
            depth += (t[i] == "{") - (t[i] == "}")
            i += 1
        out, label = {}, ""
        for ln in t[m.end():i].splitlines():
            lab = re.match(r"\s*(\w[\w.]*):", ln)
            label = lab.group(1) if lab else label
            f = LINE.match(ln)
            if f and f.group(3) != "0" and f.group(1).upper() not in SKIP_SPRITES and label.lower() not in SKIP_LABELS:
                for c in f.group(2).upper():
                    out.setdefault((f.group(1).upper(), c), set()).add(label)
        return out
    return None


def main(ep):
    game = zipfile.ZipFile(os.path.join(L.GAME, L.EPISODES[ep]["files"][0].lstrip(".\\")))
    have, bad = modelled(L.packs_of(ep)), 0
    if not have:
        raise SystemExit("no models found for " + ep)
    for cls in sorted(have):
        want = held(game, cls)
        if want is None:
            print("%-14s not in the game's scripts" % cls)
            bad += 1
            continue
        miss = {}
        for (s, f), labels in want.items():
            if (s, f) not in have[cls]:
                miss.setdefault(s, [set(), set()])[0].add(f)
                miss[s][1].update(labels)
        print("%-14s %3d frames on screen, %s" % (cls, len(want), "all modelled" if not miss else "NO MODEL: " + "; ".join(
            "%s %s in %s" % (s, "".join(sorted(a)), ", ".join(sorted(b))) for s, (a, b) in sorted(miss.items()))))
        bad += bool(miss)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
