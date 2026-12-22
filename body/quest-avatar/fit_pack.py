"""Fit a QuestZDoom body pack to our GZDoomVR, on this PC only (ASH row: see the board).

A pack written for QuestZDoom 17.3 asks for script version 4.14; our engine is 4.13 and refuses it at the first
line. This makes a LOCAL copy with that one line lowered. Nothing else is changed: what the scripts need from the
engine (the head's place, PlayInVR, the off-hand weapon's names) is added to OUR engine instead (engine/QUEST-COMPAT.md).

    python fit_pack.py body <source checkout> <out folder>    the body alone, from the checkout's Avatar folder
    python fit_pack.py full <source checkout> <out folder>    the pack as it ships (the holster rig built in)

The source and the result are someone else's work, used with permission on this PC: they are never copied into a repo.
"""
import os
import re
import sys
import zipfile

OUR_VERSION = "4.13"
BODY_LIST = ("zscript.txt", "MAPINFO.txt", "CVARINFO.txt", "MENUDEF.txt", "MODELDEF.txt", "CREDITS.txt",
             "language.rstips", "zscript", "sprites", "models/rsqav")
VERSION_LINE = re.compile(rb'^(\s*version\s+")(\d+\.\d+(?:\.\d+)?)(")', re.M)


def fit(name, data):
    """The version line of a script lump, lowered to ours when it asks for more. Returns (data, changed)."""
    if not name.lower().endswith((".txt", ".zs", ".zc")):
        return data, False
    m = VERSION_LINE.search(data[:2000])
    if not m:
        return data, False
    asked = tuple(int(x) for x in m.group(2).decode().split("."))
    ours = tuple(int(x) for x in OUR_VERSION.split("."))
    if asked[:2] <= ours:
        return data, False
    return data[:m.start(2)] + OUR_VERSION.encode() + data[m.end(2):], True


def body(src, out):
    root = os.path.join(src, "Avatar")
    target = os.path.join(out, "QuestAvatar_body_fit.pk3")
    changed = []
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for item in BODY_LIST:
            path = os.path.join(root, item)
            if os.path.isfile(path):
                files = [path]
            else:
                files = [os.path.join(d, f) for d, _, fs in os.walk(path) for f in sorted(fs)]
            for f in sorted(files):
                rel = os.path.relpath(f, root).replace("\\", "/")
                with open(f, "rb") as h:
                    data, ch = fit(rel, h.read())
                if ch:
                    changed.append(rel)
                z.writestr(rel, data)
    return target, changed


def full(src, out):
    source = os.path.join(src, "pk3", "RSQ_Avatar.pk3")
    target = os.path.join(out, "QuestAvatar_full_fit.pk3")
    changed = []
    with zipfile.ZipFile(source) as zin, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for info in zin.infolist():
            if info.is_dir():
                continue
            data, ch = fit(info.filename, zin.read(info.filename))
            if ch:
                changed.append(info.filename)
            z.writestr(info.filename, data)
    return target, changed


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("body", "full"):
        sys.exit(__doc__)
    mode, src, out = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    target, changed = (body if mode == "body" else full)(src, out)
    with zipfile.ZipFile(target) as z:
        count = len(z.namelist())
    print("%s: %d files, version line lowered in: %s" % (os.path.basename(target), count, ", ".join(changed) or "none"))


if __name__ == "__main__":
    main()
