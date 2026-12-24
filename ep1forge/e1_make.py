"""Builds the Episode 1 remake set (2026-12-23, board row ASH-069) end to end with no Blender window, with the maker of the
2026-11-27 set (sprite3d/m2_make.py) and its sizes, but its own folder and its own designs:
    python e1_make.py build <gun> [...]     the .blend and the preview pictures
    python e1_make.py export <gun> [...]    one pk3 per gun (Episode 1 only)
    python e1_make.py all <gun> [...]       both
    python e1_make.py pack <gun> [...]      pack the last export again (sizes only)
<gun> is the short name of ep1forge/e1_<gun>.py. Masters are read from SET/masters/<gun>/<gun>_master.glb."""
import glob
import importlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPRITE3D = os.path.join(HERE, "..", "sprite3d")
SET = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "ep1 forge 2026-12-23")
os.environ["ASHES_PARTS_DIR"] = os.path.join(SET, "blend")
sys.path[:0] = [HERE, SPRITE3D]
import e1_reloads  # noqa: E402
import m2_make as M  # noqa: E402

M.OUT = SET
M.SIZE_TUNE["classic_shotgun"] = M.SIZE_TUNE["pump_shotgun"]      # the same gun with a better pump: the same size in the hand


def design(gun):
    M._stub_blender()
    d = importlib.import_module("e1_" + gun)
    if "e1_" + gun in e1_reloads.GUNS:                                   # the reload, picture by picture
        d.RIG.steps = e1_reloads.steps("e1_" + gun, d.RIG, M.PACK_SCALE * M.pack_size(gun)[0])
    return d


def build(gun):
    path = os.pathsep.join([HERE, SPRITE3D, os.environ.get("PYTHONPATH", "")])
    subprocess.run([sys.executable, os.path.join(M.CUBEKIT, "forge_make.py"), os.path.join(SET, "blend"),
                    os.path.join(SET, "renders"), os.path.join(HERE, "e1_" + gun + ".py")], check=True,
                   env=dict(os.environ, BLENDER=M.BLENDER, PYTHONPATH=path))


M.design = design


if __name__ == "__main__":
    what, names = sys.argv[1], sys.argv[2:]
    for gun in names if names != ["all"] else sorted(os.path.basename(p)[3:-3] for p in glob.glob(os.path.join(HERE, "e1_*.py"))
                                                     if not p.endswith(("e1_make.py", "e1_kit.py", "e1_reloads.py"))):
        if what in ("build", "all"):
            build(gun)
        if what in ("export", "all", "pack"):
            M.export(gun, pack_only=what == "pack")
