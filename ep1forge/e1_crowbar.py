"""The crowbar of the Episode 1 remake (ASH-069): crowbar_master.py's own model in the cube look. Place and length are the
ones Tefa wore (m2_crowbar.py): 0.93 m, the bar 75 main cubes under the sights line, held near the straight tip, the hook
forward and leaning away from the player. Nothing on it moves; the swing is the player's own."""
from e1_kit import load
from m2_anim import Rig
from m2_kit import cut_scratches, set_part
from sharp_settings import CUBE_M

NAME = "e1_crowbar"
LENGTH_M = 0.93
BAR_Z = -75                              # main cubes: where the worn crowbar's bar sits
TOP_OVER_BAR = 0.1402                    # share of the length: the claw's tip over the bar's middle (crowbar_master.py prints it)
GRIP_X = (14, 50)
CLASSES = {"ep1": ("Crowbar.txt", ["Crowbar"])}
RIG = Rig(trigger=None, flashes=[], kick=0.0)


def build():
    g, m = load(NAME, "crowbar", LENGTH_M, top_m=BAR_Z * CUBE_M + TOP_OVER_BAR * LENGTH_M)
    set_part(m, lambda x, y, z: GRIP_X[0] <= x < GRIP_X[1], "grip")
    cut_scratches(m, 41, 18, sides=("+y", "-y", "+z", "-z"))
    return m
