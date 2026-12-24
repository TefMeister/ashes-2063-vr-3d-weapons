"""The 9mm Autoloader (the game's Glock), remade from the game's own pictures (ASH-069): a stubby slide with big rust
patches and finger grooves, a trigger guard with a hook in front, a pale worn grip panel. The November one (tuned with Tefa)
is a cleaner black pistol; it stays beside this one. Master: 3D try 1 (the port cut on the RIGHT only). Measured on
grid_views.py, main cubes, 0.186 m: slide z above -27.7, x 0-53, y -5..5; barrel round z -23, radius 2.1, to x 54.7;
trigger x 22-29, z -33.5..-39; grip z -33..-53.5, leaning; magazine plate below z -53.2.
Tefa's rules for the handgun are kept (2026-11-28): the slide dark silver and rusty, the frame hardly, the trigger guard not at
all. New: the barrel stays where it is when the slide goes back, and the magazine leans like the grip."""
import math

from forge import hash01, mul
from e1_kit import load, shade
from m2_anim import Rig
from m2_kit import bore, cells_in, cut_scratches, dark_silver, flashes, rust_tint, scuff, set_part
from sharp_kit import noise

NAME = "e1_handgun"
LENGTH_M = 0.186
SLIDE_Z = -27.7
BARREL_Z, BARREL_R, BORE_R, BARREL_X0, MUZZLE_X = -23.0, 2.1, 1.35, 33, 54.7
GROOVES = (4.5, 14.0, -27.2, -19.8, 3.4)            # x0, x1, z0, z1, farther out than y
GUARD = (18.5, 36, -41.5, -33.3)                    # x0, x1, z0, z1: no rust here
TRIGGER = (21.8, 29.5, -1.6, 1.6, -39.1, -33.4)
GRIP = (0, 20.5, -53.2, -34)
PLATE_Z = -53.2
MAG = (4.0, 9.0, 0.30, 2.6, -36)                    # rear edge at the bottom, length, lean, half width, top
PANEL = (6.3, 9.2, 0.30, -50.5, -39.5)              # the pale panel: rear edge at the bottom, length, lean, z0, z1
SLIDE_LUM, FRAME_LUM = 52, 44
FRAME, PANEL_RGB, PANEL_RED, RUST = (58, 55, 51), (100, 95, 89), (104, 66, 58), (96, 36, 22)
SLIDE_RUST, SCUFFS, CUTS = 0.20, 0.04, 8

CLASSES = {"ep1": ("Glock.txt", ["Glock"])}
OWN = ("GLOK",)                          # its own frames; other guns only borrow them (m2_anim.FOREIGN)
RIG = Rig(recoil={"slide": 7}, mags={"mag": 25}, trigger="trigger", trigger_back=1.0, kick=0.6)
_rust = rust_tint(221, SLIDE_RUST)


def leaning(x, z, rear, length, lean):
    x0 = rear + (z - PLATE_Z) * lean
    return x0 <= x < x0 + length


def tint(x, y, z, rgb):
    red = rgb[0] > 1.45 * rgb[1] and rgb[0] > 38                    # a rust patch of the maker's
    if z > SLIDE_Z:
        if red:
            return mul(RUST, 0.8 + 0.4 * hash01(math.floor(x), math.floor(y), math.floor(z), 223))
        return _rust(x, y, z, scuff(x, y, z, dark_silver(rgb, SLIDE_LUM), 225, SCUFFS))
    if PANEL[3] <= z < PANEL[4] and leaning(x, z, *PANEL[:3]) and abs(y) > MAG[3]:
        grain = 0.88 + 0.24 * hash01(math.floor(x), math.floor(y), math.floor(z), 227)
        return mul(PANEL_RED if noise(x, y, z, 231, 4.5) > 0.66 else PANEL_RGB, grain)
    if red and not (GUARD[0] <= x < GUARD[1] and GUARD[2] <= z < GUARD[3]):
        return mul(RUST, 0.75)
    return shade(rgb, FRAME, FRAME_LUM, 0.6, 1.35)


def is_barrel(x, y, z):
    return x >= BARREL_X0 and math.hypot(y, z - BARREL_Z) < BARREL_R


def build():
    g, m = load(NAME, "handgun", LENGTH_M, tint=tint)
    x0, x1, z0, z1, out = GROOVES
    for c, v in cells_in(m, (x0, x1, -8, 8, z0, z1)):
        if abs(c[1]) > out and math.floor(c[0]) % 2 == 0:
            v[0] = mul(v[0], 0.45)
    set_part(m, lambda x, y, z: z > SLIDE_Z and not is_barrel(x, y, z), "slide")
    for c, v in cells_in(m, (BARREL_X0, MUZZLE_X + 1, -3, 3, BARREL_Z - 3, BARREL_Z + 3)):
        if is_barrel(*c):
            v[0] = dark_silver((78, 78, 82), SLIDE_LUM)
    bore(m, BARREL_X0, MUZZLE_X, 0.0, BARREL_Z, BORE_R)
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")
    set_part(m, lambda x, y, z: z < PLATE_Z or abs(y) < MAG[3] and z < MAG[4] and leaning(x, z, *MAG[:3]), "mag")
    cut_scratches(m, 229, CUTS, parts={"body", "slide", "grip"})
    flashes(m, MUZZLE_X, BARREL_Z, 0.0, scale=0.4)
    return m
