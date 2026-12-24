"""The game's own weapon pictures laid out in the order they play, to see what each reload really does:

    python reload_sheet.py <out folder> <name>=<PIC><LETTERS>,<PIC><LETTERS>...      e.g.  glock=GLKEDEFGH,GLOKQRST

Many weapon pictures are put together by the pack's TEXTURES file (patches at places, some flipped); this does the same.
THE SHEETS HOLD THE GAME'S ART: they stay on this PC, never on GitHub."""
import io
import os
import re
import struct
import sys
import zipfile

from PIL import Image, ImageDraw

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sprite3d")]
import m2_anim as A  # noqa: E402


class Pictures:
    def __init__(self, ep="ep1"):
        self.z = zipfile.ZipFile(os.path.join(A.GAME, A.EPISODES[ep]))
        self.files, self.made = {}, {}
        for n in self.z.namelist():
            low = n.lower()
            if low.endswith((".png", ".lmp", ".jpg")):
                self.files[low] = n
                self.files.setdefault(os.path.splitext(os.path.basename(low))[0], n)
                if low.startswith("sprites/"):
                    self.files["sprite:" + os.path.basename(low)[:5]] = n
            elif os.path.basename(low).startswith("textures"):
                text = re.sub(r"//[^\n]*", "", self.z.read(n).decode("latin-1"))
                for m in re.finditer(r'(?is)\b(?:sprite|texture|graphic)\s+(?:optional\s+)?"?([^",\s]+)"?\s*,\s*(\d+)\s*,\s*(\d+)\s*\{((?:[^{}]|\{[^{}]*\})*)\}', text):
                    self.made[m.group(1).upper()[:5]] = (int(m.group(2)), int(m.group(3)), m.group(4))

    def load(self, name):
        low = name.lower()
        n = self.files.get(low) or self.files.get(os.path.splitext(os.path.basename(low))[0])
        if n is None:
            return None
        try:
            return Image.open(io.BytesIO(self.z.read(n))).convert("RGBA")
        except Exception:
            return None

    def get(self, key):
        """(picture, its offsets) of a sprite like GLKED, or None."""
        if key in self.made:
            w, h, body = self.made[key]
            out, missing = Image.new("RGBA", (w, h)), []
            o = re.search(r"(?i)\boffset\s+(-?\d+)\s*,\s*(-?\d+)", re.sub(r"\{[^{}]*\}", "", body))
            for m in re.finditer(r'(?is)\bpatch\s+"?([^",\s]+)"?\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*(\{[^{}]*\})?', body):
                im = self.load(m.group(1))
                if im is None:
                    missing.append(m.group(1))
                    continue
                opt = (m.group(4) or "").lower()
                if "flipx" in opt:
                    im = im.transpose(Image.FLIP_LEFT_RIGHT)
                if "flipy" in opt:
                    im = im.transpose(Image.FLIP_TOP_BOTTOM)
                r = re.search(r"rotate\s+(-?\d+)", opt)
                if r:
                    im = im.rotate(-int(r.group(1)), expand=True)
                out.alpha_composite(im, (max(0, int(m.group(2))), max(0, int(m.group(3)))),
                                    (max(0, -int(m.group(2))), max(0, -int(m.group(3)))))
            return out, (int(o.group(1)), int(o.group(2))) if o else (0, 0), missing
        n = self.files.get("sprite:" + key.lower())
        if n is None:
            return None
        d = self.z.read(n)
        i = d.find(b"grAb")
        return Image.open(io.BytesIO(d)).convert("RGBA"), struct.unpack(">ii", d[i + 4:i + 12]) if i > 0 else (0, 0), []


def sheet(P, keys, out, cols=7, W=270):
    H = int(W * 200 / 320)
    rows = (len(keys) + cols - 1) // cols
    sh = Image.new("RGB", (cols * W, rows * H), (90, 90, 100))
    d = ImageDraw.Draw(sh)
    none, holes = [], set()
    for i, k in enumerate(keys):
        x, y = i % cols * W, i // cols * H
        g = P.get(k)
        if g is None:
            none.append(k)
        else:
            im, (ox, oy), miss = g
            holes.update(miss)
            c = Image.new("RGBA", (320, 200), (70, 70, 80, 255))
            c.paste(im, (-ox, -oy), im)
            sh.paste(c.convert("RGB").resize((W - 4, H - 4)), (x, y))
        d.text((x + 4, y + 4), "%d %s" % (i, k), fill="yellow" if g else "red")
    sh.save(out)
    print(os.path.basename(out), len(keys), "pictures; not found:", none or "none", "; pieces not found:", sorted(holes) or "none")


if __name__ == "__main__":
    P = Pictures()
    for a in sys.argv[2:]:
        name, seq = a.split("=")
        sheet(P, [s[:4] + c for s in seq.split(",") for c in s[4:]], os.path.join(sys.argv[1], "seq_%s.png" % name))
