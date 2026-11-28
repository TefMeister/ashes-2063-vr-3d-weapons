"""The pump-action shotgun, Meshy 2026-11-27 (bird's-head grip, short barrel), in the cube look. A forge design
(m2_kit.py). Measured with m2_probe.py and the gridded side views: receiver x 40-100 (14 cubes wide, z -18 to -39),
barrel y -0.5 z -23.5 r 4.5 to the muzzle at 197, magazine tube under it (z -33.5, r 4.5), wooden pump x 121-176.
- Shell port on the RIGHT only (Tefa, every gun): Meshy painted a port window on both sides of a solid receiver; the
  right one becomes a pocket 3 cubes deep with the shell guard set in it, which slides back the port's length as the
  pump comes back (Tefa: "shell guard on the shotgun"); the painted window on the left is painted over with the
  receiver's own colour.
- Dark silver metal with small worn scuffs and 40 cuts (Tefa 2026-11-28); the grip and the pump handle all wood,
  darker and duller than Meshy's, with a clean edge against the metal.
- The barrel is bored right through from the receiver to the muzzle.
- The pump slides back its stroke on the game's Pump states; the magazine tube's core stays on the body.
"""
import math

from forge import FINE, hash01, mul
from m2_anim import Rig
from m2_kit import cut_scratches, dark_silver, drop_specks, fill_box, flashes, load, move_cells, scuff, set_part, bore, cells_in   # noqa: F401
from meshy_kit import orangeness
from meshy_kit import big_shell
from smudge_kit import blocky_steel

NAME = "m2_pump_shotgun"
FILE = "pump action shotgun"
LENGTH_M = 0.67                          # a real short pump gun (Mossberg Shockwave class)
BARREL = (-0.5, -23.5, 4.5)              # y, z, outer radius
BORE_R, BORE_X0, MUZZLE_X = 2.7, 100, 197.2
TUBE = (-0.5, -33.5, 4.6)                # the magazine tube's axis and radius, inside the pump
PUMP_X = (120, 177)
PUMP_TOP_Z = -28.5
PORT = (72, 95, -29, -20)                # x0, x1, z0, z1 of the shell port window (both sides)
WALL_Y = -7                              # the receiver's right wall (cell y); the left wall is +6
POCKET_BACK_Y = -4                       # the pocket's back wall: cells -7, -6, -5 go
GUARD_Y = -6                             # the guard plate's cell (one in from the wall)
STROKE = 23                              # the pump's travel = the port's length, so the guard clears the port
TRIGGER = (46, 50, -2, 1, -48.5, -41)       # the thin blade only (probed 2026-11-28: x 46-49, 3 cubes wide); the wider column behind it is the guard's back post
GRIP = (0, 30, -75, -36)                 # x0, x1, z0, z1: the bird's-head grip (the hand's middle)
SHELL_K = 1.0                            # 12 gauge at real size (big_shell: 5.9 cubes across, 20.5 long)
# Tefa 2026-11-28: "for the pump action shotgun please also redo the colour to dark silver, add scuffs and cuts to it"
METAL_LUM = 64                           # the metal's middle brightness as Meshy gives it (blue-grey, m2_colprobe.py)
SCUFFS = 0.07                            # share of the metal with small worn scuffs
CUTS = 40                                # scratches cut in (was 22)
# Tefa 2026-11-28 in Blender: "the trigger has to sit forward a bit more and the shell guard at the left side still
# look like it's there, needs to be covered more" and "the shell guard frame is way too dark, needs to be more like
# the rest of the gun, maybe just a little darker"
SPECKS = (40, 50, -5, 3, -52, -42)        # the guard's inside behind the moved trigger: loose bits of its tip go
TIP_STUBS = (45.5, 49, -4, 2, -50, -42)   # the gap the blade left, down to the ring's top
TRIGGER_FORWARD = 4                      # main cubes (about 1.4 cm)
CLEAN_X = 68                             # a section just behind the port: its outline is copied over the left window
LEFT_COVER = (70, 98, 0, 8, -31, -18)    # where the left window's dip is filled and painted over
FRAME_DARK = 0.8                         # the right port's frame: a little darker than the receiver (was 0.35)
# Tefa 2026-11-28: "pump handle wood looks like it bleeds into the metal, grip should be all wood, and the wood should
# be darker and duller". Wood is decided by place, not by Meshy's colour: inside the grip and the pump handle every
# cube is wood, outside them none is (Meshy's orange specks along the barrel's underside go silver).
WOOD_X = (121, 175)                      # the pump handle's wood (m2_sidemap.py: both sides x 121-174)
WOOD_MEAN = (95, 61, 40)                 # Meshy's wood on the pump and grip (m2_colprobe.py)
WOOD_DULL = 0.35                         # share of the way to grey: duller
WOOD_DARK = 0.8                          # darker


def grip_edge(cz):
    """The grip's front edge (cube x) in cube row cz, where the receiver's metal starts (m2_sidemap.py, both sides)."""
    if cz > -25:
        return -999
    if cz >= -26:
        return 37
    if cz == -27:
        return 38
    if cz >= -35:
        return 39
    return 41


def in_wood(x, y, z):
    ty, tz, tr = TUBE
    if x < grip_edge(math.floor(z)):
        return True
    return WOOD_X[0] <= x < WOOD_X[1] and z < PUMP_TOP_Z and math.hypot(y - ty, z - tz) >= tr


def dull_wood(x, y, z, rgb):
    """Wood darker and duller; a cube Meshy painted grey inside the wood gets the wood's own colour."""
    if orangeness(rgb) <= 0.3:
        k = 0.92 + 0.16 * hash01(math.floor(x), math.floor(y), math.floor(z), 41)
        rgb = tuple(c * k for c in WOOD_MEAN)
    lum = 0.30 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
    return tuple(int(round((c + (lum - c) * WOOD_DULL) * WOOD_DARK)) for c in rgb)


def tint(x, y, z, rgb):
    """Wood where the grip and the pump handle are, everything else dark silver with scuffs."""
    if in_wood(x, y, z):
        return dull_wood(x, y, z, rgb)
    return scuff(x, y, z, dark_silver(rgb, METAL_LUM), 31, SCUFFS)

CLASSES = {"ep1": ("Shotgun.txt", ["pumpaction"]), "afterglow": ("Shotgun.txt", ["pumpaction"])}
RIG = Rig(cycle={"pump": STROKE, "bolt": STROKE}, trigger="trigger", trigger_back=1.5,
          rounds={"shell": (0.0, 0.0, -14.0)}, cycle_in_reload=True)


def build():
    g, m = load(NAME, FILE, LENGTH_M, tint=tint)
    x0, x1, z0, z1 = PORT

    def clean(x, y, z):                  # the receiver's own colour from behind the port, same height
        return g.col(x - 30, y, z)

    # the left window: Meshy dipped it one cube into the wall as well as painting it, so first fill the dip out to
    # the wall's outline just behind the port (row by row), then paint all of it the receiver's colour
    a0, a1, b0, b1, c0, c1 = LEFT_COVER

    def outline(z):
        ys = [y for y in range(b0, b1) if g.inside(CLEAN_X + 0.5, y + 0.5, z + 0.5)]
        return (b0, max(ys) + 1) if ys else (b0, b0)
    fill_box(m, (a0, a1, b0, b1, c0, c1), clean, rows=outline)
    for c, v in cells_in(m, (a0, a1, 2, b1, c0, c1)):
        v[0] = clean(*c)
    # the right port: a pocket, the guard plate in it
    m.box(x0, x1, WALL_Y - 2, POCKET_BACK_Y, z0, z1, None, size=1.0, carve=True)
    for c, v in cells_in(m, (x0 - 1, x1 + 1, WALL_Y - 2, POCKET_BACK_Y + 1, z0 - 1, z1 + 1)):
        v[0] = mul(clean(*c), FRAME_DARK)
    # the channel between the guard plate and the pocket's back wall was open at the top (Tefa 2026-11-28: "gap on
    # top of the shell guard for shotgun has to be closed"): a lid one cube thick in the receiver's colour over it
    fill_box(m, (x0, x1, GUARD_Y + 1, POCKET_BACK_Y, z1 - 1, z1), clean)
    m.part = "bolt"
    m.box(x0, x1, GUARD_Y, GUARD_Y + 1, z0, z1, blocky_steel(4.0), size=1.0)

    # the barrel, hollow
    bore(m, BORE_X0, MUZZLE_X, BARREL[0], BARREL[1], BORE_R)

    # moving parts
    ty, tz, tr = TUBE
    px0, px1 = PUMP_X
    set_part(m, lambda x, y, z: px0 <= x < px1 and z < PUMP_TOP_Z and math.hypot(y - ty, z - tz) >= tr, "pump")
    a0, a1, b0, b1, c0, c1 = TRIGGER
    set_part(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, "trigger")
    move_cells(m, lambda x, y, z: a0 <= x < a1 and b0 <= y < b1 and c0 <= z < c1, dx=TRIGGER_FORWARD)
    drop_specks(m, SPECKS)
    # the stubs where the blade's tip met the ring's bottom (they touch the ring, so drop_specks keeps them)
    a0, a1, b0, b1, c0, c1 = TIP_STUBS
    for qx in range(math.floor(a0 * FINE), math.ceil(a1 * FINE)):
        for qy in range(math.floor(b0 * FINE), math.ceil(b1 * FINE)):
            for qz in range(math.floor(c0 * FINE), math.ceil(c1 * FINE)):
                v = m.get_q(qx, qy, qz)
                if v is not None and v[2] != "trigger":
                    m.clear_q(qx, qy, qz)
    set_part(m, lambda x, y, z: GRIP[0] <= x < GRIP[1] and GRIP[2] <= z < GRIP[3], "grip")

    cut_scratches(m, 11, CUTS, sides=("+y", "-y", "+z"), parts={"body", "pump", "grip"})

    # the shell pushed up into the loading port under the receiver on a reload (hidden until then; built just under
    # the receiver so it overlaps nothing), and the flashes
    big_shell(m, "shell", 62.0, -0.5, -43.0, SHELL_K)
    flashes(m, MUZZLE_X, BARREL[1], BARREL[0], scale=0.6)
    return m
