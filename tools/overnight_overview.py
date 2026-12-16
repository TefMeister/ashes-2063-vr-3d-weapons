"""Overview pictures of the overnight run (2026-12-15): per episode folder, every made item in a grid: the chosen
picture over its cube model, labelled with the thing, the sheet slot it came from and its three asset IDs (picture,
3D model, cube model), for Tefa's review in the morning ("All 30 pickups - IDs.png" was the model).
Usage: python overnight_overview.py <episode folder> "<title>" [--list: print the ID lines instead]
Writes "<title> - IDs <page>.png" (24 items a page) into the episode folder."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_ids as A     # noqa: E402

folder, title = sys.argv[1], sys.argv[2]
rows = A.load()
byfile = {}
for r in rows:
    if r.get("state") != "gone":
        for p in [r["file"]] + [x for x in r.get("also_at", "").split(";") if x]:
            byfile[os.path.normcase(A.untilde(p))] = r["id"]
try:
    font = ImageFont.truetype("arialbd.ttf", 20)
    small = ImageFont.truetype("arial.ttf", 17)
except Exception:
    font = small = ImageFont.load_default()

items = []
for thing in sorted(os.listdir(folder)):
    d = os.path.join(folder, thing)
    cubes = os.path.join(d, "cubes")
    if not os.path.isdir(cubes) or thing.startswith("old sheets"):
        continue
    for f in sorted(os.listdir(cubes)):
        if not f.endswith(".md3"):
            continue
        n = f[:-4]
        view = next((os.path.join(cubes, n + s) for s in ("_pic_threequarter.png", "_preview_iso.png")
                     if os.path.exists(os.path.join(cubes, n + s))), None)
        pic = os.path.join(d, n + ".png")
        if view and os.path.exists(pic):
            ids = [byfile.get(os.path.normcase(p), "?") for p in (pic, os.path.join(d, n + ".glb"), os.path.join(cubes, f))]
            items.append((thing, n, pic, view, ids))

if "--list" in sys.argv:          # the same items as text lines, for the write-up's ID list (2026-12-15)
    for thing, n, pic, view, ids in items:
        print(f"- {n} (slot {n.rsplit('_', 1)[-1]}): picture {ids[0]}, 3D {ids[1]}, cubes {ids[2]}")
    sys.exit(0)

TW, PH, CH = 330, 250, 330
per = 24
for page in range(0, len(items), per):
    chunk = items[page:page + per]
    cols = 6
    H = PH + CH + 86
    out = Image.new("RGB", (cols * (TW + 8), ((len(chunk) + cols - 1) // cols) * (H + 8) + 50), (210, 210, 210))
    dr = ImageDraw.Draw(out)
    dr.text((8, 10), f"{title} - page {page // per + 1}", fill=(0, 0, 0), font=font)
    for k, (thing, n, pic, view, ids) in enumerate(chunk):
        x, y = (k % cols) * (TW + 8), 50 + (k // cols) * (H + 8)
        tile = Image.new("RGB", (TW, H), "white")
        td = ImageDraw.Draw(tile)
        p = Image.open(pic).convert("RGB"); p.thumbnail((TW, PH))
        tile.paste(p, ((TW - p.width) // 2, 0))
        v = Image.open(view).convert("RGB"); v.thumbnail((TW, CH))
        tile.paste(v, ((TW - v.width) // 2, PH))
        slot = n.rsplit("_", 1)[-1]
        td.text((6, PH + CH + 4), f"{n}  (sheet slot {slot})", fill=(0, 0, 0), font=small)
        td.text((6, PH + CH + 26), f"picture {ids[0]}", fill=(0, 100, 0), font=small)
        td.text((6, PH + CH + 46), f"3D {ids[1]}   cubes {ids[2]}", fill=(150, 0, 0), font=small)
        out.paste(tile, (x, y))
    path = os.path.join(folder, f"{title} - IDs {page // per + 1}.png")
    out.save(path)
    print("SHEET", path, len(chunk), "items")
