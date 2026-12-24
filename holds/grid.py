"""Every gun from its right side and from above with a 2 cm grid in its own frame, to read the hands' places off:
    python grid.py <out.png> <gun.pk3>:<SPRITE>:<LETTER> [...]"""
import sys

import numpy as np
from PIL import ImageDraw

from gun_frame import Gun
from look import shot, sheet

W, H = 1180, 520


def grid(im, mid, metres, upaxis):
    d, k = ImageDraw.Draw(im), im.height / metres
    for i in range(-60, 40):
        c = i * 0.02
        x, y = im.width / 2 - (c - mid[2]) * k, im.height / 2 - (c - mid[upaxis]) * k * (1 if upaxis == 1 else -1)
        col = (200, 60, 40) if i == 0 else (90, 96, 120) if i % 5 == 0 else (128, 131, 145)
        if 0 <= x < im.width:
            d.line((x, 0, x, im.height), col)
            if i % 5 == 0:
                d.text((x + 2, im.height - 14), "%.2f" % c, (0, 0, 60))
        if 0 <= y < im.height:
            d.line((0, y, im.width, y), col)
            if i % 5 == 0 or upaxis == 0:
                d.text((2, y + 1), "%.2f" % c, (0, 0, 60))
    return im


if __name__ == "__main__":
    rows = []
    for what in sys.argv[2:]:
        pk3, s, l = what.rsplit(":", 2)
        T, C, _ = Gun(pk3).tris(s, l)
        P = T.reshape(-1, 3)
        lo, hi = P.min(0), P.max(0)
        mid = (lo + hi) / 2
        m = max((hi[2] - lo[2]) * H / W, hi[1] - lo[1]) * 1.12
        rows.append([grid(shot([(T, C)], (1, 0, 0), (0, 1, 0), mid, m, (W, H), pk3.rsplit("/", 1)[-1] + " " + s + l), mid, m, 1)])
    sheet(rows, sys.argv[1])
