# Variety: the wasteland picks a look at random each time a thing appears (2026-12-12). Tefa: "if possible just add
# both that the wasteland can have more variety of baddies that do the same thing", and the office chair "picked at
# random from several looks" (ASH-026).
#   python pack_variety.py <out.pk3>
# How: MODELDEF ties a model to a class, so every extra look is its own class that only inherits the game's one
# (DECORATE `actor ScabbieSavageB : ScabbieSavage {}`: same health, moves, sounds, kills), and an event handler swaps
# a share of the game's spawns for the look classes (CheckReplacement, every spawn: map things and spawned ones).
# The first look stays on the game's own class (its pack: pack_still.py savage / fiend, built before this one).
# Office chair: all eight looks of world/chair_variants.py, already in cubes (cube_prop.py); the two wrecks lie on
# their side, so they are lower (Height 14). Only the standing frame (CHAR A) is a model: the chair's break frames
# keep the game's own pictures.
# The look classes are DECORATE, read after ZScript, so the handler names them in strings looked up while the game
# runs: a fixed (class<Actor>)("Name") is checked when ZScript compiles and stopped the game (2026-12-12).
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pack_still import ENEMIES  # noqa: E402

EN = r"D:\Ashes 2063\3D blender\enemies 2026-12-11"
CHAIRS = r"D:\Ashes 2063\3D blender\office chair 2026-12-11\cubes"
CHAIR_LOOKS = ("A_full", "A_noarms", "A_wreck", "B_full", "B_noarms", "B_nowheels", "B_onearm", "B_wreck")
WRECK_HEIGHT = 14             # map units: a chair lying on its side (the standing one is the game's 32)
# (game class, look class, folder, model name, frames from pack_still)
ENEMY_LOOKS = [("ScabbieSavage", "ScabbieSavageB", "Savage Cannibal - second look", "savage2", "savage"),
               ("Pitfiend", "PitfiendB", "Pitfiend - second look", "beast2", "fiend")]
SHARE_ENEMY = 0.5             # half of them the second look
out = sys.argv[1]

decorate = ["// Cube variety (enemies/tools/pack_variety.py, 2026-12-12): extra looks as classes that only inherit."]
modeldef = ["// Cube variety: the extra looks (pack_variety.py)."]
files = []
for game, look, folder, name, kind in ENEMY_LOOKS:
    decorate.append("actor %s : %s {}" % (look, game))
    path = "models/cubevariety/" + name
    nsurf = int(open(os.path.join(EN, folder, name + "_surfaces.txt")).read())
    modeldef += ["Model %s" % look, "{", '   Path "%s"' % path, '   Model 0 "%s.md3"' % name]
    modeldef += ['   SurfaceSkin 0 %d "%s_skin.png"' % (s, name) for s in range(nsurf)]
    modeldef += ["   Scale 1.0 1.0 1.0", "   AngleOffset 0", "   NOINTERPOLATION"]
    for idx, letters in sorted(ENEMIES[kind]["frames"].items()):
        modeldef += ["   FrameIndex %s %s 0 %d" % (ENEMIES[kind]["sprite"], f, idx) for f in letters]
    modeldef += ["}", ""]
    files += [(os.path.join(EN, folder, name + ".md3"), "%s/%s.md3" % (path, name)),
              (os.path.join(EN, folder, name + "_skin.png"), "%s/%s_skin.png" % (path, name))]
chair_classes = []
for look in CHAIR_LOOKS:
    cls = "CubeChair_" + look
    chair_classes.append(cls)
    body = "{ Height %d }" % WRECK_HEIGHT if "wreck" in look else "{}"
    decorate.append("actor %s : PropChairStanding %s" % (cls, body))
    path = "models/cubevariety/chairs"
    modeldef += ["Model %s" % cls, "{", '   Path "%s"' % path, '   Model 0 "chair_%s.md3"' % look,
                 '   Skin 0 "chair_%s_skin.png"' % look, "   Scale 1.0 1.0 1.0", "   FrameIndex CHAR A 0 0", "}", ""]
    files += [(os.path.join(CHAIRS, "chair_%s.md3" % look), "%s/chair_%s.md3" % (path, look)),
              (os.path.join(CHAIRS, "chair_%s_skin.png" % look), "%s/chair_%s_skin.png" % (path, look))]

zscript = '''version "4.0"

// Cube variety (pack_variety.py, 2026-12-12): a share of the game's spawns become one of the extra look classes.
class CubeVarietyHandler : EventHandler
{
	override void CheckReplacement(ReplaceEvent e)
	{
		if (!e.Replacee) return;
		name n = e.Replacee.GetClassName();
%s
		if (n == 'PropChairStanding')
		{
			static const string chairs[] = { %s };
			e.Replacement = (class<Actor>)(chairs[random(0, %d)]);
		}
	}
}
''' % ("\n".join('\t\tif (n == \'%s\' && frandom(0, 1) < %.2f) { string s = "%s"; e.Replacement = (class<Actor>)(s); return; }'
                 % (g, SHARE_ENEMY, lk) for g, lk, *_ in ENEMY_LOOKS),
       ", ".join('"%s"' % c for c in chair_classes), len(chair_classes) - 1)
mapinfo = 'GameInfo\n{\n\tAddEventHandlers = "CubeVarietyHandler"\n}\n'
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("decorate.cubevariety", "\n".join(decorate) + "\n")
    z.writestr("modeldef.cubevariety", "\n".join(modeldef))
    z.writestr("zscript.txt", zscript)
    z.writestr("mapinfo.txt", mapinfo)
    for src, dst in files:
        z.write(src, dst)
print("pk3", out, len(files), "files;", ", ".join(lk for _, lk, *_ in ENEMY_LOOKS), "+", len(chair_classes), "chairs")
