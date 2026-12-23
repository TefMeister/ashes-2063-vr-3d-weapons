"""Change ONE thing on a picture that is right otherwise (2026-12-23), with FLUX.2 klein 4B:

    python ep1_fix.py "<work folder>" <gun> <picture, e.g. k2> "<the change, in words>" [--n 3] [--seed 51] [--as x]

Writes redraw/<gun>/<as><n>.png beside the others (as = f unless told) and a sheet redraw/<gun>_<as>_sheet.png. Say what
IS there after the change, not what is gone: the maker does not hear "no"."""
import os
import sys

from PIL import Image

import ep1_pictures as P
from ep1_redraw import workflow
from picture_specs import GUNS

KEEP = ("Image 1 is a product photo of a video game weapon model. Show the very same weapon in the same photo: the same exact side "
        "view, size, place, shape, materials and wear, on the same seamless pure white background with flat even light, with one "
        "change: ")


def main():
    a, opt = sys.argv[1:], {"--n": "3", "--seed": "51", "--as": "f"}
    for k in opt:
        if k in a:
            i = a.index(k)
            opt[k] = a[i + 1]
            del a[i:i + 2]
    out, gun, pic, change = a
    folder, low = os.path.join(out, "redraw", gun), [99.0, 99.0]
    src = os.path.join(folder, pic + ".png")
    w, h = Image.open(src).size
    up, ask = [P.upload(src)], KEEP + change
    files = [os.path.join(folder, "%s%d.png" % (opt["--as"], i + 1)) for i in range(int(opt["--n"]))]
    P.make(gun, [(f, workflow(ask, int(opt["--seed"]) + i, w, h, "ep1f_" + gun, up),
                  dict(made_by="ComfyUI FLUX.2 klein 4B fp8 (Apache 2.0)", tool="ep1_fix.py", prompt=ask, seed=int(opt["--seed"]) + i,
                       references=[pic + ".png"])) for i, f in enumerate(files)], low)
    ok, made = P.checked_sheet("%s, from %s" % (gun, pic), GUNS[gun]["kind"], files, src,
                               os.path.join(out, "redraw", "%s_%s_sheet.png" % (gun, opt["--as"])))
    print("FIXED %s from %s: %d of %d passed, least free %.1f GB" % (gun, pic, ok, made, low[0]), flush=True)


if __name__ == "__main__":
    main()
