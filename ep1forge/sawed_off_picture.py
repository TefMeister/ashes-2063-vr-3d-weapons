"""The sawed-off's picture, started from a clean drawing (2026-12-23): from the game's small icon and words like "hammers" the
picture maker drew a revolver six times out of six. The outline here follows the game's icon (icon_SHOTA0): a curved brown grip,
a flat steel break action, one thick barrel seen from the side, a short pale fore-end. The second barrel is built from cubes later.

    python sawed_off_picture.py "<work folder>" [--n 4] [--seed 71]

Writes redraw/sawed_off/ref_drawn.png, d1.png ... and redraw/sawed_off_d_sheet.png."""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

import ep1_pictures as P
from ep1_redraw import workflow

SIZE, SMOOTH = (1344, 768), 3                       # the picture, and how much bigger it is drawn first
STEEL, STEEL_DARK, STEEL_PALE, WOOD, WOOD_PALE = (74, 76, 82), (44, 45, 50), (112, 114, 120), (104, 58, 34), (142, 90, 48)
ASK = ("Turn the flat drawing of image 1 into a photo of one real object: a sawn-off double-barrel hunting shotgun with a break-open "
       "action, short like a pistol. Keep the outline, the proportions, the place of every part and the direction it points exactly as in "
       "image 1. From left to right: one curved walnut pistol grip sawn from a stock; one plain solid steel receiver block with flat "
       "engraved sides, a slim thumb lever on top of it; under it one round trigger guard with two slim curved triggers; then one long "
       "thick smooth gun barrel cut off square at the right end; under the barrel one short slim walnut fore-end. Dark worn steel, "
       "reddish-brown wood, heavily used, bare steel on the worn edges, grime in the corners, small scratches, highly detailed, "
       "realistic, matte. Seen exactly from the side, flat, no perspective, the whole object in the picture with space around it, on a "
       "seamless pure white background, flat even light, no shadow, no hands, no text.")


def draw(path):
    k = SMOOTH
    im = Image.new("RGB", (SIZE[0] * k, SIZE[1] * k), (255, 255, 255))
    d = ImageDraw.Draw(im)

    def poly(points, colour):
        d.polygon([(x * k, y * k) for x, y in points], fill=colour)

    def line(points, colour, width):
        d.line([(x * k, y * k) for x, y in points], fill=colour, width=width * k, joint="curve")

    d.arc([415 * k, 385 * k, 560 * k, 505 * k], 0, 180, fill=STEEL_DARK, width=13 * k)                       # the guard
    line([(455, 425), (452, 452), (466, 476)], STEEL_PALE, 11)
    line([(500, 425), (497, 452), (511, 476)], STEEL_PALE, 11)
    poly([(395, 306), (340, 318), (280, 358), (222, 430), (170, 520), (150, 580), (178, 610), (232, 616), (262, 596), (300, 520),
          (345, 462), (400, 436), (440, 436), (440, 306)], WOOD)                                              # the grip
    poly([(392, 312), (430, 292), (590, 286), (590, 424), (560, 440), (425, 440), (400, 420)], STEEL)          # the receiver
    poly([(586, 372), (640, 372), (640, 418), (586, 424)], STEEL_DARK)                                       # the hinge
    poly([(638, 370), (930, 370), (922, 396), (880, 412), (640, 424)], WOOD_PALE)                            # the fore-end
    poly([(588, 288), (1196, 288), (1196, 372), (588, 372)], STEEL_DARK)                                     # the barrel
    poly([(588, 300), (1196, 300), (1196, 318), (588, 318)], STEEL_PALE)
    poly([(588, 280), (1186, 280), (1186, 290), (588, 290)], STEEL)                                          # its rib
    d.ellipse([1164 * k, 270 * k, 1180 * k, 286 * k], fill=STEEL_PALE)
    poly([(372, 300), (402, 288), (470, 280), (470, 294), (410, 306), (380, 312)], STEEL_PALE)               # the top lever
    im.resize(SIZE, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2)).save(path)


def main():
    a, opt = sys.argv[1:], {"--n": "4", "--seed": "71"}
    for key in opt:
        if key in a:
            i = a.index(key)
            opt[key] = a[i + 1]
            del a[i:i + 2]
    folder, low = os.path.join(a[0], "redraw", "sawed_off"), [99.0, 99.0]
    ref = os.path.join(folder, "ref_drawn.png")
    draw(ref)
    if int(opt["--n"]) == 0:
        return
    up = [P.upload(ref)]
    files = [os.path.join(folder, "d%d.png" % (i + 1)) for i in range(int(opt["--n"]))]
    P.make("sawed_off", [(f, workflow(ASK, int(opt["--seed"]) + i, SIZE[0], SIZE[1], "ep1d_sawed_off", up),
                          dict(made_by="ComfyUI FLUX.2 klein 4B fp8 (Apache 2.0)", tool="sawed_off_picture.py", prompt=ASK,
                               seed=int(opt["--seed"]) + i, references=["ref_drawn.png"])) for i, f in enumerate(files)], low)
    ok, made = P.checked_sheet("sawed_off, from the drawing", "longgun", files, ref,
                               os.path.join(a[0], "redraw", "sawed_off_d_sheet.png"))
    print("DRAWN sawed_off: %d of %d passed, least free %.1f GB" % (ok, made, low[0]), flush=True)


if __name__ == "__main__":
    main()
