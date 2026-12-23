"""What every Episode 1 remake design (e1_<gun>.py) shares: where the masters are, and loading one into the cubes."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "sprite3d")]
from meshy_kit import TOP_M, Meshy                       # noqa: E402
from m2_kit import _manifest_at_exit                     # noqa: E402

MASTERS = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "ep1 forge 2026-12-23", "masters")


def master(gun):
    return os.path.join(MASTERS, gun, gun + "_master.glb")


def load(name, gun, length_m, tint=None, tilt_deg=0.0, top_m=TOP_M):
    """The master in the kit's mixed cubes; returns (meshy, model). Our masters point the front down +x: turned round."""
    g = Meshy(master(gun), length_m, top_m=top_m, tilt_deg=tilt_deg, turn_deg=180.0)
    if tint:
        g.tint = tint
    m = g.model(name)
    _manifest_at_exit(m)
    return g, m
