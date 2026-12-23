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


def load(name, gun, length_m, tint=None, tilt_deg=0.0, top_m=TOP_M, shape=None):
    """The master in the kit's mixed cubes; returns (meshy, model). Our masters point the front down +x: turned round.
    shape(meshy) may change what is solid and its colours (meshy.inside, meshy.col) before the cubes are filled."""
    g = Meshy(master(gun), length_m, top_m=top_m, tilt_deg=tilt_deg, turn_deg=180.0)
    if tint:
        g.tint = tint
    if shape:
        shape(g)
    m = g.model(name)
    _manifest_at_exit(m)
    return g, m


def shade(rgb, colour, ref, low=0.45, high=1.3):
    """A chosen colour with the light and dark of the maker's paint: ref is that paint's middle brightness there."""
    lum = 0.30 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
    k = max(low, min(high, lum / ref))
    return tuple(int(round(max(0, min(255, c * k)))) for c in colour)
