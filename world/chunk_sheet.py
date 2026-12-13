"""A quick picture of cube_chunks.py pieces (no Blender): every piece drawn from above at a slant, painted from its skin.
    python chunk_sheet.py <skin.png> <out.png> <piece.md3> [<piece.md3> ...]
Faces are filled far to near with simple light from the upper left; enough to judge shape and paint, not a render."""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cube_chunks import read_md3, face_normal  # noqa: E402

skin_path, out, parts = sys.argv[1], sys.argv[2], sys.argv[3:]
skin = Image.open(skin_path).convert("RGB")
SW, SH = skin.size
CELL = 260
LIGHT = (-0.4, -0.5, 0.77)
cols = min(5, len(parts))
rows = (len(parts) + cols - 1) // cols
sheet = Image.new("RGB", (CELL * cols, CELL * rows), (70, 70, 74))
for idx, p in enumerate(parts):
    tris = read_md3(p)
    a, e = math.radians(35), math.radians(40)

    def proj(v):
        x, y, z = v
        x2 = x * math.cos(a) - y * math.sin(a)
        y2 = x * math.sin(a) + y * math.cos(a)
        return x2, -(z * math.cos(e) - y2 * math.sin(e)), z * math.sin(e) + y2 * math.cos(e)
    P = [[proj(v[0]) for v in t] for t in tris]
    xs = [q[0] for t in P for q in t]
    ys = [q[1] for t in P for q in t]
    s = (CELL - 30) / max(max(xs) - min(xs), max(ys) - min(ys), 1e-3)
    ox = (idx % cols) * CELL + CELL / 2 - s * (max(xs) + min(xs)) / 2
    oy = (idx // cols) * CELL + CELL / 2 - s * (max(ys) + min(ys)) / 2
    d = ImageDraw.Draw(sheet)
    order = sorted(range(len(tris)), key=lambda i: sum(q[2] for q in P[i]))
    for i in order:
        t = tris[i]
        n = face_normal(t)
        u = sum(v[2][0] for v in t) / 3
        w = sum(v[2][1] for v in t) / 3
        c = skin.getpixel((min(SW - 1, max(0, int(u * SW))), min(SH - 1, max(0, int((1 - w) * SH)))))
        lit = 0.55 + 0.45 * max(0.0, sum(n[k] * LIGHT[k] for k in range(3)))
        d.polygon([(ox + s * q[0], oy + s * q[1]) for q in P[i]], fill=tuple(int(min(255, ch * lit)) for ch in c))
    d.text(((idx % cols) * CELL + 6, (idx // cols) * CELL + 4), os.path.basename(p)[:-4], fill=(230, 230, 230))
sheet.save(out)
print("SHEET", out)
