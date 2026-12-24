"""The second, blockier Episode 1 set (ASH-071), end to end with no Blender window. Every gun is built by its own design
(e1_<gun>.py) and then filled again in visibly mixed cubes (ck_blocky.py). Its own folder; the first set is never touched.
    python ck_make.py build <gun> [...]     the .blend and the preview pictures
    python ck_make.py export <gun> [...]    one pk3 per gun
    python ck_make.py all <gun> [...]       both
    python ck_make.py pack <gun> [...]      pack the last export again
<gun> as in e1_make.py, or "all". The guns keep the first set's model names, so never load both sets at once."""
import glob
import os
import subprocess
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
import e1_make  # noqa: E402  (sets the paths and the shared maker)
from e1_make import M, SPRITE3D  # noqa: E402

SET = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "ep1 cubekit 2026-12-24")
DESIGNS = os.path.join(SET, "designs")
os.environ["ASHES_PARTS_DIR"] = os.path.join(SET, "blend")
M.OUT = SET
BUILDER = '''"""Written by ep1forge/ck_make.py: the %(gun)s of the first set, in the blockier cubes."""
import os
import sys

sys.path[:0] = os.environ["CK_PATH"].split(os.pathsep)        # Blender does not read PYTHONPATH
import ck_design


def build():
    return ck_design.build("%(gun)s")
'''


def guns():
    return sorted(os.path.basename(p)[3:-3] for p in glob.glob(os.path.join(HERE, "e1_*.py")) if not p.endswith(("e1_make.py", "e1_kit.py")))


def design(gun):
    d = e1_make.design(gun)
    return types.SimpleNamespace(NAME="ck_" + gun, CLASSES=d.CLASSES, RIG=d.RIG, OWN=getattr(d, "OWN", ()))


def build(gun):
    os.makedirs(DESIGNS, exist_ok=True)
    path = os.path.join(DESIGNS, "ck_%s.py" % gun)
    open(path, "w", encoding="utf-8").write(BUILDER % {"gun": gun})
    subprocess.run([sys.executable, os.path.join(M.CUBEKIT, "forge_make.py"), os.path.join(SET, "blend"), os.path.join(SET, "renders"), path],
                   check=True, env=dict(os.environ, BLENDER=M.BLENDER, CK_PATH=os.pathsep.join([HERE, os.path.abspath(SPRITE3D)])))


M.design = design


if __name__ == "__main__":
    what, names = sys.argv[1], sys.argv[2:]
    for gun in guns() if names == ["all"] else names:
        if what in ("build", "all"):
            build(gun)
        if what in ("export", "all", "pack"):
            M.export(gun, pack_only=what == "pack")
