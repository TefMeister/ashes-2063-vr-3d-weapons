"""Cut a soft floor shadow out of a prep_square.py picture (2026-12-15, the rad roach: its grey shadow, closed in by the
legs and greyer than prep_square's white flood takes, became a slab under the 3D model).
Usage: python cut_shadow.py <in_sq.png> <out.png>
From the pure white background, the cut spreads to neighbouring pixels that are grey (no colour), light, and only a
little different from the pixel it came from: a shadow fades smoothly, an object's edge is a sharp step, so the spread
stops at the object. Prints how many pixels were cut."""
import os, sys
from collections import deque
import numpy as np
from PIL import Image

GREY = 40          # most a channel may differ from the others for a pixel to count as grey (24 kept the warm shadow under a yellow can)
LIGHT = 110        # darkest a shadow pixel may be (0-255)
STEP = 16          # most the brightness may change from one shadow pixel to the next (9 stopped at a crisp shadow edge)
DARK, NEAR = 90, 3  # pixels darker than DARK are the object; the cut stays NEAR pixels away from them
FLOOR_FROM = 0.4   # the cut works only below this share of the object's height, counted from its top
HALO_GREY, HALO_LIGHT, HALO_STEP, HALO_NEAR = 16, 200, 60, 1  # the backdrop halo pass (grey-cornered pictures only)

src, dst = sys.argv[1], sys.argv[2]
a = np.array(Image.open(src).convert("RGB")).astype(int)
h, w, _ = a.shape
lum = a.mean(axis=2)
grey = (a.max(axis=2) - a.min(axis=2)) <= GREY
# never right beside a dark part of the object: a highlight on a black shell is light grey too (the roach's shell lost
# a patch in the first try); a shadow keeps a thin rim there, which the 3D step's edge trim takes
dark = lum < DARK
near_dark = dark.copy()
for dy in range(-NEAR, NEAR + 1):
    for dx in range(-NEAR, NEAR + 1):
        near_dark |= np.roll(np.roll(dark, dy, axis=0), dx, axis=1)
grey &= ~near_dark
bg = (a.min(axis=2) >= 254)
# a floor shadow lies under the thing: only the rows below FLOOR_FROM of the object's height (from its top) are cut
# (a highlight on the roach's shell, on the outline at the top, went with the shadow in the second try)
rows_obj = np.nonzero((~bg).any(axis=1))[0]
first_row = rows_obj[0] + FLOOR_FROM * (rows_obj[-1] - rows_obj[0]) if len(rows_obj) else 0
grey[:int(first_row), :] = False
# and in each column only below the lowest pixel that is clearly the object (dark or coloured): light grey metal (the
# silver padlock of the keys) looks like shadow, but a shadow lies on the floor under the thing, not inside it
sure = (lum < 140) | ((a.max(axis=2) - a.min(axis=2)) > 60)
for x in range(w):
    ys = np.nonzero(sure[:, x])[0]
    if len(ys):
        grey[:ys[-1] + 1, x] = False
cut = bg.copy()
q = deque(zip(*np.nonzero(bg)))
n = 0
while q:
    y, x = q.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy, xx = y + dy, x + dx
        if 0 <= yy < h and 0 <= xx < w and not cut[yy, xx] and grey[yy, xx] and lum[yy, xx] >= LIGHT \
                and abs(lum[yy, xx] - lum[y, x]) <= STEP:
            cut[yy, xx] = True
            q.append((yy, xx))
            n += 1
# a grey studio backdrop (FLUX often draws one): its halo round the figure is closed in by arms and legs, so the white
# flood cannot reach it, and TRELLIS.2 built it as a pale sheet behind the Warlord and the Haunt (2026-12-15). Only when
# the picture's corners are grey, not white: pale, colourless, smoothly changing pixels joined to the background are cut
# at any height, never within HALO_NEAR pixels of a dark one (white clothes keep their dark outline and folds).
src0 = np.array(Image.open(sys.argv[1].replace("_sq.png", ".png") if os.path.exists(sys.argv[1].replace("_sq.png", ".png")) else src).convert("RGB")).astype(int)
cn = [src0[:40, :40], src0[:40, -40:], src0[-40:, :40], src0[-40:, -40:]]
backdrop = np.mean([c.mean() for c in cn]) < 246
halo_n = 0
if backdrop:
    hdark = lum < 120
    hnear = hdark.copy()
    for dy in range(-HALO_NEAR, HALO_NEAR + 1):
        for dx in range(-HALO_NEAR, HALO_NEAR + 1):
            hnear |= np.roll(np.roll(hdark, dy, axis=0), dx, axis=1)
    halo_ok = ((a.max(axis=2) - a.min(axis=2)) <= HALO_GREY) & (lum >= HALO_LIGHT) & ~hnear
    q = deque(zip(*np.nonzero(cut)))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and not cut[yy, xx] and halo_ok[yy, xx] \
                    and abs(lum[yy, xx] - lum[y, x]) <= HALO_STEP:
                cut[yy, xx] = True
                q.append((yy, xx))
                halo_n += 1
# a cut patch the object closes in on every side is part of the object (a highlight): put it back
# (cut pixels the picture's edge cannot reach through other cut pixels)
reach = np.zeros_like(cut)
q = deque()
for y in range(h):
    for x in (0, w - 1):
        if cut[y, x] and not reach[y, x]:
            reach[y, x] = True; q.append((y, x))
for x in range(w):
    for y in (0, h - 1):
        if cut[y, x] and not reach[y, x]:
            reach[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy, xx = y + dy, x + dx
        if 0 <= yy < h and 0 <= xx < w and cut[yy, xx] and not reach[yy, xx]:
            reach[yy, xx] = True; q.append((yy, xx))
cut = reach
out = a.copy()
out[cut] = 255
Image.fromarray(out.astype(np.uint8)).save(dst)
print("cut_shadow", n, "shadow pixels,", halo_n, "backdrop halo pixels" if backdrop else "(white corners: no halo pass)", "->", dst)
