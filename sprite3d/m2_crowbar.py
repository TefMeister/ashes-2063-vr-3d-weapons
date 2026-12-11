"""The crowbar, Meshy 2026-11-27, in the cube look. A forge design (m2_kit.py). Meshy laid it on a slant (the straight
shaft falls about 27 degrees from the chisel end to the hook); it is turned level first, so the shaft runs along the
controller. Held near the chisel end, the hook forward. Nothing on it moves; in VR the swing is the player's own, so it
has no kick either. All three episodes.
Tefa 2026-11-28 after wearing it: "crowbar extended in the middle straight bit and it's too fat - also the pointy part
is facing the player and needs to be rotated 180 degrees to face outwarde away from the player" (the pointy part: the
hook's tip, Tefa's pick of the two readings). So the cubes are read from the Meshy file through a map (meshy_kit
transplant's idea), new place -> place in the Meshy:
- the straight middle (x 55-140, measured from the side) stretched by STRETCH;
- the hook's arm stands straight up from the U's bottom (x 204-220) to z -64 and leans back toward the player above
  that; the leaning part is turned about the upright line through the arm's middle (x 212), so it leans forward and
  its tip points away from the player (turning the whole arm left a step at the U, 2026-11-28);
- thinner: only points at least THIN inside the Meshy's skin count (every side, the hook and the tips too).
"""
import sharp_kit
from m2_anim import Rig
from m2_kit import _manifest_at_exit, cut_scratches, glb, set_part
from meshy_kit import Meshy

NAME = "m2_crowbar"
FILE = "Crow-bar"
LENGTH_M = 0.75
TILT = -26.6                             # nose up: lifts the hook end so the shaft is level
GRIP_X = (14, 50)
MIDDLE = (55, 140)                       # the straight middle stretched (Meshy x after the tilt)
STRETCH = 40                             # main cubes added there (about 14 cm on the real 75 cm bar)
ARM_FOOT_X = 212                         # the hook's arm stands on x 204-220; turned about this line ...
ARM_CUT_Z = -64                          # ... above this height (below it the arm is upright)
THIN = 2.5                               # main cubes taken off every side (the shaft was 16 wide, 12 tall)


def in_arm(x, z):
    """The hook's leaning arm in the Meshy (a side outline: nothing else is above z -64 past x 165)."""
    return z > ARM_CUT_Z and x > 165


def to_src(x, y, z):
    """Where a point of the new crowbar is in the Meshy one, or None for nothing."""
    a, b = MIDDLE
    if x >= b + STRETCH:
        x -= STRETCH
    elif x >= a:
        x = a + (x - a) * (b - a) / (b - a + STRETCH)
    if x >= ARM_FOOT_X - 10 and z > ARM_CUT_Z:           # the arm's new side: the old arm turned round
        sx = 2 * ARM_FOOT_X - x
        return (sx, y, z) if in_arm(sx, z) else None
    if in_arm(x, z):                                     # where the arm was: now empty
        return None
    return (x, y, z)


CLASSES = {"ep1": ("Crowbar.txt", ["Crowbar"]), "afterglow": ("Crowbar.txt", ["Crowbar"]),
           "hardreset": ("Crowbar.txt", ["Crowbar"])}
RIG = Rig(trigger=None, flashes=[], kick=0.0)


def build():
    g = Meshy(glb(FILE), LENGTH_M, tilt_deg=TILT)
    m = sharp_kit.start(NAME)
    m.part = "body"
    _manifest_at_exit(m)

    def inside(x, y, z):
        s = to_src(x, y, z)
        if s is None or not g.inside(*s):
            return False
        return g.bvh.find_nearest(s)[3] >= THIN

    def col(x, y, z):
        s = to_src(x, y, z)
        return g.col(*s) if s else (90, 90, 90)
    lo, hi = g.lo, g.hi
    reach = 2 * ARM_FOOT_X - 165 + STRETCH               # the turned arm's far end
    m.fill(inside, (lo.x - 1, max(hi.x, reach) + 1, lo.y - 1, hi.y + 1, lo.z - 1, hi.z + 1), col, size=1.0,
           edge=sharp_kit.SURF)
    set_part(m, lambda x, y, z: GRIP_X[0] <= x < GRIP_X[1], "grip")
    cut_scratches(m, 41, 18, sides=("+y", "-y", "+z", "-z"))
    return m
