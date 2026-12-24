"""Builds the 2026-11-27 Meshy set end to end with no Blender window (Build PC):
    python m2_make.py build <gun> [...]       the .blend and preview pictures (forge_make.py)
    python m2_make.py export <gun> [...]      one pk3 per gun and episode (job from m2_anim, export_pack, pack_models)
    python m2_make.py all <gun> [...]         both
    python m2_make.py pack <gun> [...]        pack the last export again (sizes, shift; the models unchanged)
    python m2_make.py list
<gun> is the design's short name (m2_<gun>.py) or "all". Blends go to OUT/blend, pictures to OUT/renders, pk3s to
OUT/pk3/<episode>/. Every gun is packed at the Meshy shotgun's scale (PACK_SCALE, its grip kept in the hand)."""
import glob
import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "blender-cubekit")]
import m2_anim  # noqa: E402
from sharp_job import build_job  # noqa: E402
from sharp_settings import park_z  # noqa: E402

OUT = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "meshy set 2026-11-27")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
CUBEKIT = os.path.join(HERE, "..", "..", "blender-cubekit")
PACK_SCALE = 0.7                     # make_job_meshy_pump.py: the Meshy shotgun Tefa wore ("the guns felt amazing")
PACK_GRIP = (30, 0, -5)
# 2026-11-28, Tefa after the first headset run: "guns are all too small ... make the handguns 1.7 x the size, all the
# other guns 1.3x bigger and shifted forward 15 cm all of them". A factor on top of PACK_SCALE, grip kept in the hand,
# then the whole gun moved forward along the barrel (100 model units = 1 m). Melee, throwables and the lantern are not
# guns and keep their size and place.
HANDGUNS = ("handgun", "revolver", "police_pistol", "lazer_gun")
NOT_GUNS = ("crowbar", "pipe_bomb", "bowling_ball", "jackhammer", "lantern")
HANDGUN_SIZE, GUN_SIZE = 1.7, 1.3
GUN_FORWARD = 15.0                   # units (cm) forward along the barrel


# Tefa 2026-11-28, the new Machine Pistol: "sized like the pistol, but 1.5x bigger". Read as: its body (receiver to
# muzzle, x 60-162 of 161.8, the wire stock left out) 1.5 times the 9mm's length in the hand (0.186 m at HANDGUN_SIZE).
MACHINE_PISTOL_SIZE = round(HANDGUN_SIZE * 1.5 * 0.186 / (0.55 * (161.8 - 60) / 161.8), 2)    # 1.37


# Tefa 2026-11-28 after wearing Episode 1: "junker musket is way too big, needs to be 25% smaller. uzi 10% smaller.
# 9mm 5% bigger . revolver 15% smaller ... pipe bomb needs to be 5% bigger ... pump shotgun 10% bigger, sawn off 20%
# bigger". On top of the size above, one gun each.
SIZE_TUNE = {"junker_musket": 0.75, "machine_pistol": 0.90, "handgun": 1.05, "revolver": 0.85, "pipe_bomb": 1.05,
             "pump_shotgun": 1.10, "sawn_off": 1.20}


# 2026-12-12: the Machine Pistol's upgrades (Tefa's new Meshy models) are designed at the same real scale as it (the
# silenced one is the very same model with a can on), so they take its size in the hand.
MACHINE_PISTOLS = ("machine_pistol", "silenced_mp", "michonne_ultra")


def pack_size(gun):
    """(scale factor on PACK_SCALE, forward shift in units) for one gun."""
    tune = SIZE_TUNE.get(gun, 1.0)
    if gun in NOT_GUNS:
        return tune, 0.0
    if gun in MACHINE_PISTOLS:
        return MACHINE_PISTOL_SIZE * SIZE_TUNE.get("machine_pistol", 1.0), GUN_FORWARD
    return (HANDGUN_SIZE if gun in HANDGUNS else GUN_SIZE) * tune, GUN_FORWARD


def guns():
    return sorted(os.path.basename(p)[3:-3] for p in glob.glob(os.path.join(HERE, "m2_*.py"))
                  if os.path.basename(p)[3:-3] not in ("kit", "anim", "make", "probe", "lantern_world"))


def _stub_blender():
    """Designs import Blender's modules at the top; out here only their numbers (CLASSES, RIG, NAME) are read, so
    empty stand-ins let them load."""
    import types

    class Stub(types.ModuleType):
        def __getattr__(self, name):
            return Stub(name)

        def __call__(self, *a, **k):
            return Stub("call")
    for name in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"):
        sys.modules.setdefault(name, Stub(name))


def design(gun):
    try:
        import bpy  # noqa: F401
    except ImportError:
        _stub_blender()
    return importlib.import_module("m2_" + gun)


def build(gun):
    env = dict(os.environ, BLENDER=BLENDER)
    subprocess.run([sys.executable, os.path.join(CUBEKIT, "forge_make.py"), os.path.join(OUT, "blend"),
                    os.path.join(OUT, "renders"), os.path.join(HERE, "m2_" + gun + ".py")], check=True, env=env)


def job_for(gun, ep):
    d = design(gun)
    wfile, classes = d.CLASSES[ep]
    src = m2_anim.source(ep, wfile)
    frames, ctx = {}, {}
    foreign = m2_anim.FOREIGN - set(getattr(d, "OWN", ()))
    for c in classes:
        cx = m2_anim.frame_contexts(src, c, foreign)
        frames[c] = sorted(cx)
        ctx.update(cx)
    rig = d.RIG
    pose0, kick = m2_anim.pose_fn(rig, ctx, park_z)
    have_path = os.path.join(OUT, "blend", d.NAME + ".parts.json")
    have = set(json.load(open(have_path))) if os.path.exists(have_path) else None
    moving = [p for p in rig.parts() if have is None or p in have]
    if have is not None and len(moving) < len(rig.parts()):
        print(gun, "has no", sorted(set(rig.parts()) - set(moving)), "- left out of its poses")

    def pose(spr, L):
        return {p: v for p, v in pose0(spr, L).items() if p in moving}
    loose = [p for p in moving if p in rig.loose]
    mech = [p for p in moving if p not in rig.flashes and p not in loose]
    models = {"body": []}
    if mech:
        models["mech"] = mech
    models.update({p: [p] for p in loose})
    if rig.flashes:
        models["flash"] = list(rig.flashes)
    short = d.NAME[3:]
    names = {k: "m2_%s_%s_%s" % (short, ep, k) for k in models}
    hidden = [p for p in rig.hidden() if p in moving]
    return build_job(frames, models, hidden, moving, pose, kick, "models/ashes2063/m2/" + short, names, 1.0)


def export(gun, pack_only=False):
    """pack_only: only pack the last export again (sizes and shift changed, the models did not)."""
    d = design(gun)
    blend = os.path.join(OUT, "blend", d.NAME + ".blend")
    for ep in d.CLASSES:
        work = os.path.join(OUT, "export", d.NAME, ep)
        os.makedirs(work, exist_ok=True)
        jpath = os.path.join(work, "job.json")
        if not pack_only:
            json.dump(job_for(gun, ep), open(jpath, "w"), indent=1)
        pk3dir = os.path.join(OUT, "pk3", ep)
        os.makedirs(pk3dir, exist_ok=True)
        pk3 = os.path.join(pk3dir, "%s.pk3" % d.NAME)
        env = dict(os.environ, BLENDER=BLENDER)
        # export_pack.py, then pack again with the shared scale and grip
        if not pack_only:
            r = subprocess.run([sys.executable, os.path.join(HERE, "export_pack.py"), blend, jpath, work, pk3],
                               env=env, capture_output=True, text=True, errors="replace")
            print(r.stdout[-1500:], r.stderr[-1500:])
            if r.returncode:
                raise SystemExit("export failed: " + gun + " " + ep)
        keys = list(json.load(open(jpath)))
        size, fwd = pack_size(gun)
        subprocess.run([sys.executable, os.path.join(HERE, "pack_models.py"), jpath, pk3]
                       + ["%s=%s" % (k, os.path.join(work, k)) for k in keys]
                       + ["--scale"] + [str(PACK_SCALE * size)] * 3 + ["--grip"] + [str(v) for v in PACK_GRIP]
                       + ["--forward", str(fwd)], check=True)


if __name__ == "__main__":
    what, names = sys.argv[1], sys.argv[2:]
    if what == "list":
        print("\n".join(guns()))
        raise SystemExit
    if names == ["all"]:
        names = guns()
    for gun in names:
        if what in ("build", "all"):
            build(gun)
        if what in ("export", "all"):
            export(gun)
        if what == "pack":
            export(gun, pack_only=True)
