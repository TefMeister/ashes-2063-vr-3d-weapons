"""Check a picture BEFORE it goes to 3D (2026-12-16, Tefa: the Blackwater battle rifle 2 came out as two rifles side by
side; "is there a way to refine this whole image and model creation on our end"). The picked picture was a 3/4 view
with perspective: TRELLIS.2 read the near/far size difference as depth and built a double gun. A gun picture must be a
flat, level side view, whole, in one piece.
Usage: python pic_check.py <kind> <picture.png> [more pictures ...]     kind = longgun | handgun | prop | person
Prints one line per picture: PASS or FAIL with the reasons and the numbers; exit code 0 when at least one passed.
Measures, on the object's outline (everything that differs from the background colour read at the picture's border):
  cut    the object touches the picture's edge (cropped)                                     every kind
  (tilt  is only printed: a gun turned flat in the picture does no harm; one turned TOWARD the camera does, and
         that shows as "thick")
  thick  the outline is too fat for its length (a gun seen from an angle shows its top)       longgun
  bits   more than one sizeable separate piece (floating junk)                                every kind
  soft   blurred, no real detail (a smeared redraw)                                          every kind
What this cannot see: parts that make no sense (a grip stuck on sideways, two front sights). That still needs eyes on
the picture sheet before picking.
"""
import sys
import numpy as np
from PIL import Image
import cv2

DIFF = 45          # how far (0-255, largest channel) a pixel must differ from the background to be the object
SPECK = 0.004      # pieces smaller than this share of the object are specks, not pieces
PIECE = 0.03       # a second piece this big (share of the object) counts as a separate part
EDGE = 3           # pixels from the border that count as touching it
LONG = 2.6         # least length / height of a long gun's fitted box: a rifle seen flat from the side is long and thin;
                   # seen from an angle it shows its top and gets fat (battle rifle 2 tests: flat 2.67-3.8 with a long
                   # magazine hanging down, angled 1.9-2.4)
SHARP = 20         # least detail (variance of the Laplacian inside the object): a picture-to-picture redraw at low
                   # strength stays a blurred sprite at ~4, real pictures are 700-1600; plain smooth things (a white mug)
                   # score 30-95 and are sharp, so the line sits at 20 (2026-12-16; it was 100)


STEP = 28          # the background flood: most a pixel may differ from the border point the flood started at (0-255),
                   # the same as prep_square.py (a neighbour-to-neighbour creep of 4 leaked into smooth white mugs and
                   # silver cans, 2026-12-16); many start points along the border follow a backdrop that darkens


def outline(path):
    """The object = what a flood from the picture's border cannot reach, the way the 3D prep step (prep_square.py)
    cuts the background (2026-12-16): one fixed background colour called a grey backdrop's darker corners "object"."""
    a = np.asarray(Image.open(path).convert("RGB"))
    h, w = a.shape[:2]
    blur = cv2.GaussianBlur(a, (5, 5), 0)
    flood = np.zeros((h + 2, w + 2), np.uint8)
    flags = 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8)
    for x in list(range(0, w, max(1, w // 60))) + [w - 1]:
        for y in (0, h - 1):
            if not flood[y + 1, x + 1]:
                cv2.floodFill(blur, flood, (x, y), 0, (STEP,) * 3, (STEP,) * 3, flags)
    for y in list(range(0, h, max(1, h // 60))) + [h - 1]:
        for x in (0, w - 1):
            if not flood[y + 1, x + 1]:
                cv2.floodFill(blur, flood, (x, y), 0, (STEP,) * 3, (STEP,) * 3, flags)
    m = (flood[1:-1, 1:-1] == 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    sizes = stats[1:, cv2.CC_STAT_AREA]
    total = sizes.sum() if len(sizes) else 0
    keep = [i + 1 for i, s in enumerate(sizes) if s >= SPECK * total]
    m = np.isin(lab, keep)
    pieces = sum(1 for s in sizes if s >= PIECE * total)
    return m, pieces


def check(kind, path):
    m, pieces = outline(path)
    h, w = m.shape
    why, nums = [], {}
    if m.sum() == 0:
        return False, ["empty"], {}
    if m[:EDGE].any() or m[-EDGE:].any() or m[:, :EDGE].any() or m[:, -EDGE:].any():
        why.append("cut")
    nums["pieces"] = pieces
    if kind == "parts":
        # parts apart in one picture (2026-12-16): several pieces are the point; count every part, small ones too
        # (a trigger, a bullet), so a layout where parts touch shows as fewer parts than asked for
        nlab, _, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        nums["parts"] = int(sum(1 for s in st[1:, cv2.CC_STAT_AREA] if s >= 0.004 * m.sum()))
    elif pieces > 1:
        why.append("bits")
    g = cv2.cvtColor(np.asarray(Image.open(path).convert("RGB")), cv2.COLOR_RGB2GRAY)
    # detail inside the object. Tried the outline instead (2026-12-16): smeared redraws still have crisp-ish edges on
    # white and passed, so back to the inside. A plain WHITE object on a white background also reads as soft and in
    # bits: that picture is unusable for the 3D step too (no edge to cut along); ask for a grey background instead.
    inner = cv2.erode(m.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    nums["sharp"] = round(float(cv2.Laplacian(g, cv2.CV_64F)[inner].var()), 0) if inner.any() else 0
    if nums["sharp"] < SHARP:
        why.append("soft")
    if kind in ("longgun", "handgun"):
        ys, xs = np.nonzero(m)
        (cx, cy), (rw, rh), ang = cv2.minAreaRect(np.stack([xs, ys], 1).astype(np.float32))
        if rw < rh:
            rw, rh, ang = rh, rw, ang + 90
        ang = (ang + 90) % 180 - 90
        nums["tilt"] = round(float(ang), 1)
        nums["long"] = round(float(rw / max(rh, 1)), 2)
        nums["fill"] = round(float(m.sum() / max(rw * rh, 1)), 2)
        if kind == "longgun" and nums["long"] < LONG:
            why.append("thick")
    return not why, why, nums


if __name__ == "__main__":
    kind, files = sys.argv[1], sys.argv[2:]
    ok_any = False
    for f in files:
        ok, why, nums = check(kind, f)
        ok_any |= ok
        print("%s %s  %s  %s" % ("PASS" if ok else "FAIL", f, ",".join(why) or "-",
                                 " ".join("%s=%s" % kv for kv in nums.items())), flush=True)
    sys.exit(0 if ok_any else 1)
