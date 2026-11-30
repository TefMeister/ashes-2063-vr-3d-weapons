"""Cube world: turn Ashes 2063 wall and floor pictures into mixed-size cube versions (first look, 2026-11-30).

The game's own pictures are READ from the player's install and the cube versions are written to a test pack in
this repo's world/build/ folder (never into the game folder, never committed: they are made from the game's art,
so a shipped version would have to build them on the player's PC from their own copy).

The cube rule is the guns' rule (Tefa 2026-11-29): mixed sizes. Big cubes where the picture is flat in colour,
smaller ones where it has detail. Each cube gets one colour (the average under it) and a small bevel: a slightly
lighter top-left edge and a slightly darker bottom-right edge, so it reads as a block and not a flat mosaic.

    python cube_world.py room            -> the first room of MAP01 (the pictures mapread.py --room lists)
    python cube_world.py NAME [NAME ...] -> those pictures
    options: --sheet  also writes a before/after picture sheet to world/build/sheet.png
             --pixel  ONE cube size: every pixel of the game's own picture is a cube, in its exact colour, with a soft
                      light and dark edge (Tefa 2026-11-30, after the mixed look: "original looks so much better ...
                      the cube sizes the game uses ... so not different cubes"). The picture is blown up so the edge
                      fits inside each pixel and goes in the pack's hires/ folder, which the game draws at the
                      original's size.

Output: world/build/cubeworld_test.pk3 (load it after the Ashes packs), world/build/png/<NAME>.png.
"""
import io
import os
import struct
import sys
import zipfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RES = r"C:\NonSteam\Ashes 2063 VR\Resources"
PK3 = os.path.join(RES, "Ashes2063Enriched2_23.pk3")
IWAD = os.path.join(RES, "freedoom-0.12.1", "freedoom2.wad")
BUILD = os.path.join(HERE, "build")

# every wall and floor picture within 350 units of MAP01's start (mapread.py, 2026-11-30), see-through ones left out
ROOM = ["RROCK19", "HOUS31", "CEIL5_1", "BRIK31", "STEP05", "CONC11", "CONC31", "BRIK21", "IRON71", "SUPPORT",
        "ROCK11", "RUST21", "RROCK16", "CONC41", "RUST11", "OFIC71", "OFIC72", "CEIL1_1", "ROCK31"]

# --- settings (one table; all by eye, first guesses) ---
SETTINGS = dict(
    big=16,           # largest cube, in picture pixels (1 pixel = 1 map unit; 16 units is about half a metre)
    small=4,          # smallest cube
    split_share=0.45, # at each size, the busiest share of cubes (most colour detail) is cut into four smaller ones,
                      # so every picture gets a mix of sizes whatever its detail
    split_floor=7.0,  # ...but a cube this flat in colour (spread on a 0-255 scale) is never cut
    bevel_light=0.06, # top-left edge lighter by this share
    bevel_dark=0.09,  # bottom-right edge darker by this share
    cube_shade=0.07,  # each cube a little lighter or darker than its neighbours (fixed per spot), so a flat floor
                      # reads as separate blocks and not as thin grid lines (first look, 2026-11-30)
    min_bevel=4,      # cubes smaller than this get no bevel (it would eat them)
    detail_keep=0.35, # share of the original picture that still shows inside each cube (0 = flat cubes)
)


def palette():
    data = open(IWAD, "rb").read()
    _, n, off = struct.unpack_from("<4sii", data, 0)
    for i in range(n):
        lo, sz, name = struct.unpack_from("<ii8s", data, off + 16 * i)
        if name.rstrip(b"\0") == b"PLAYPAL":
            return np.frombuffer(data[lo:lo + 768], np.uint8).reshape(256, 3)
    raise SystemExit("no PLAYPAL in the IWAD")


def find_entry(z, name):
    for n in z.namelist():
        base = n.split("/")[-1].split(".")[0].upper()
        top = n.split("/")[0].lower()
        if base == name and top in ("textures", "flats", "patches"):
            return n
    raise SystemExit(f"{name} not found in the Ashes pack")


def load(z, name, pal):
    entry = find_entry(z, name)
    raw = z.read(entry)
    if raw[:8] == b"\x89PNG\r\n\x1a\n":
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
    elif len(raw) == 4096:  # a classic 64x64 flat in the game palette
        idx = np.frombuffer(raw, np.uint8).reshape(64, 64)
        rgb = pal[idx]
        img = Image.fromarray(np.dstack([rgb, np.full((64, 64), 255, np.uint8)]), "RGBA")
    else:
        raise SystemExit(f"{name}: format not handled yet ({entry})")
    return entry, img


def cube(img, s=SETTINGS):
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    out = np.zeros_like(a)
    blocks = []

    def spread(x, y, size):
        tile = a[y:y + size, x:x + size]
        alpha = tile[..., 3]
        if alpha.min() < 128 <= alpha.max():
            return 1e9  # half see-through: always cut, so bars keep their gaps
        return float(tile[..., :3].reshape(-1, 3).std(axis=0).max())

    level = [(x, y) for y in range(0, h, s["big"]) for x in range(0, w, s["big"])]
    size = s["big"]
    while level:
        sp = [spread(x, y, size) for x, y in level]
        cut_at = max(float(np.quantile(sp, 1 - s["split_share"])), s["split_floor"]) if size > s["small"] else 1e18
        nxt = []
        for (x, y), v in zip(level, sp):
            if v > cut_at or (v >= 1e9 and size > s["small"]):
                half = size // 2
                nxt += [(x + dx, y + dy) for dy in (0, half) for dx in (0, half)]
            else:
                blocks.append((x, y, size))
        level, size = nxt, size // 2

    for x, y, size in blocks:
        tile = a[y:y + size, x:x + size]
        th, tw = tile.shape[:2]
        solid = tile[..., 3] >= 128
        if not solid.any():
            continue  # see-through cube (bars, fences): stays see-through
        col = tile[..., :3][solid].mean(axis=0)
        blk = np.empty((th, tw, 4), np.float32)
        shade = 1 + s["cube_shade"] * (((x * 7919 + y * 104729 + size * 31) % 1000) / 500.0 - 1)
        blk[..., :3] = (col * (1 - s["detail_keep"]) + tile[..., :3] * s["detail_keep"]) * shade
        blk[..., 3] = 255.0 if solid.mean() >= 0.5 else 0.0
        if size >= s["min_bevel"] and blk[0, 0, 3] > 0:
            blk[0, :, :3] = np.minimum(blk[0, :, :3] * (1 + s["bevel_light"]) + 4, 255)
            blk[1:, 0, :3] = np.minimum(blk[1:, 0, :3] * (1 + s["bevel_light"]) + 4, 255)
            blk[-1, 1:, :3] *= (1 - s["bevel_dark"])
            blk[:-1, -1, :3] *= (1 - s["bevel_dark"])
        out[y:y + th, x:x + tw] = blk
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA"), blocks


def pixel_cubes(img, s=SETTINGS):
    """Every source pixel becomes a k x k block of its own colour with a soft bevel; k so the result is at most 1024."""
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    k = max(4, min(8, 1024 // max(w, h)))
    big = np.repeat(np.repeat(a, k, axis=0), k, axis=1)
    rgb = big[..., :3]
    yy, xx = np.mgrid[0:h * k, 0:w * k]
    ly, lx = yy % k, xx % k
    light = (ly == 0) | (lx == 0)
    dark = ((ly == k - 1) | (lx == k - 1)) & ~light
    rgb[light] = np.minimum(rgb[light] * (1 + s["bevel_light"]) + 3, 255)
    rgb[dark] = rgb[dark] * (1 - s["bevel_dark"])
    return Image.fromarray(np.clip(big, 0, 255).astype(np.uint8), "RGBA"), k


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    names = ROOM if (not args or args == ["room"]) else [n.upper() for n in args]
    pal = palette()
    z = zipfile.ZipFile(PK3)
    os.makedirs(os.path.join(BUILD, "png"), exist_ok=True)
    pk3 = os.path.join(BUILD, "cubeworld_test.pk3")
    pairs = []
    with zipfile.ZipFile(pk3, "w", zipfile.ZIP_DEFLATED) as out:
        for n in names:
            entry, img = load(z, n, pal)
            if np.asarray(img)[..., 3].min() < 128:
                print(f"{n:8s} has see-through parts: left as the game has it")
                continue
            if "--pixel" in sys.argv:
                cubed, k = pixel_cubes(img)
                blocks = [(0, 0, 1)] * (img.size[0] * img.size[1])
                folder = "hires"
            else:
                cubed, blocks = cube(img)
                folder = entry.split("/")[0]
            buf = io.BytesIO()
            cubed.save(buf, "PNG")
            out.writestr(f"{folder}/{n}.png", buf.getvalue())
            cubed.save(os.path.join(BUILD, "png", f"{n}.png"))
            sizes = {}
            for _, _, s in blocks:
                sizes[s] = sizes.get(s, 0) + 1
            print(f"{n:8s} {img.size[0]}x{img.size[1]}  {folder:8s} cubes by size {dict(sorted(sizes.items(), reverse=True))}")
            pairs.append((n, img, cubed))
    print("pack:", pk3)
    if "--sheet" in sys.argv:
        sheet(pairs)


def sheet(pairs, scale=4, crop=128):
    pairs = [(n, a.crop((0, 0, min(a.size[0], crop), min(a.size[1], crop))), b.crop((0, 0, min(b.size[0], crop), min(b.size[1], crop)))) for n, a, b in pairs]
    cell = max(max(i.size) for _, i, _ in pairs) * scale
    W, H = cell * 2 + 30, (cell + 10) * len(pairs)
    S = Image.new("RGB", (W, H), (30, 30, 30))
    for row, (n, a, b) in enumerate(pairs):
        for col, im in enumerate((a, b)):
            big = im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST)
            bg = Image.new("RGBA", big.size, (60, 60, 60, 255))
            bg.alpha_composite(big)
            S.paste(bg.convert("RGB"), (col * (cell + 30), row * (cell + 10)))
    p = os.path.join(BUILD, "sheet.png")
    S.save(p)
    print("sheet:", p)


if __name__ == "__main__":
    main()
