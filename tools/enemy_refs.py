"""The game's own pictures of named enemy classes, front / side / back, on one sheet each (2026-12-15).
thing_refs.py made reference folders for Episode 1 only; Afterglow and Hard Reset have their own packs. For the overnight
3D run every enemy picture prompt is checked against the game's own sprite first (Tefa: "prioritize accuracy").
Usage: python enemy_refs.py <pack.pk3> <out folder> <Class> [<Class> ...]
Writes <out>/<Class>.png (the standing frame from the front, side and back, 6x, on grey) and prints the game's size
(height in map units and scale). Pictures come from the installed game and stay on this PC: nothing is committed."""
import os, sys, zipfile
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weapon_refs as W           # noqa: E402
import thing_refs as T            # noqa: E402

pk3, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(out, exist_ok=True)
res = os.path.dirname(os.path.abspath(pk3))
gz = zipfile.ZipFile(pk3)
ez = zipfile.ZipFile(os.path.join(res, "..", "gzdoomvr", "gzdoom.pk3"))
pal = W.palette(ez) or None
table = T.class_table(gz, ez)
idx = W.sprite_index(gz)
BIG = 6
for name in names:
    cls = name.lower()
    if cls not in table:
        print(name, "NOT FOUND"); continue
    sf = T.spawn_frame(table, cls)
    if not sf:
        print(name, "no spawn frame"); continue
    spr, letter = sf
    ims = []
    p0, _ = T.rotation_lump(idx, spr, letter, 0)
    views = [(p0, False)] if p0 else []
    if not p0:
        for rot in (1, 3, 5):
            p, mir = T.rotation_lump(idx, spr, letter, rot)
            if not p and rot == 3:
                p, mir = T.rotation_lump(idx, spr, letter, 7); mir = not mir
            if p:
                views.append((p, mir))
    for path, mir in views:
        im = W.picture(gz, path, pal)
        if im is None:
            continue
        box = im.getbbox()
        im = im.crop(box) if box else im
        if mir:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        ims.append(im.resize((im.width * BIG, im.height * BIG), Image.NEAREST))
    if not ims:
        print(name, "no pictures"); continue
    W_ = sum(i.width for i in ims) + 20 * len(ims)
    H_ = max(i.height for i in ims)
    sheet = Image.new("RGB", (W_, H_), (90, 90, 95))
    x = 0
    for i in ims:
        sheet.paste(i, (x, H_ - i.height), i); x += i.width + 20
    sheet.save(os.path.join(out, name + ".png"))
    print(name, spr + letter, "height", T.field(table, cls, "height"), "scale", T.field(table, cls, "scale"),
          "radius", T.field(table, cls, "radius"))
