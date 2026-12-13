"""More looks of the game's common props, picked at random (ASH-034, 2026-12-13).
    python pack_props_variety.py <out.pk3>

Tefa: "please make more variants of boxes, garbage bags and trash bins" and "everything has to have variants". The
looks come from the sprite-to-3D loop (world/SPRITE_TO_3D.md): FLUX picture -> TRELLIS.2 -> cube_prop.py --paint
(bins --hollow, the crushed box --trimfloor), and the .45 loose rounds from build_rounds.py.
Each look is its own class that only inherits the game's one; an event handler swaps the game's spawns for them. Where
the game's class already has a cube look (cube props pack, world/cube_free.py) that look stays one of the choices.
These things show a model only while standing (their break states are invisible plus debris pieces).
"""
import os
import sys
import zipfile

V = r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\variety batch"
R = r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\45 loose rounds\cubes"
# game class: (sprite, frames, MODELDEF scale, keep the game's own cube look as a choice?, [(look, folder, model)])
PROPS = {
    "CONTCardbox": ("BOX1", "A", 1 / 0.7, True, [("open", V + r"\box\cubes", "box_a"), ("taped", V + r"\box\cubes", "box_b"),
                                                  ("crushed", V + r"\box\cubes", "box_c2")]),
    "CONTTrashcan": ("TRSC", "A", 1.0, True, [("lid", V + r"\trashcan\cubes", "trashcan_a"),
                                              ("rusty", V + r"\trashcan\cubes", "trashcan_b"),
                                              ("crooked", V + r"\trashcan\cubes", "trashcan_d")]),
    "PropDirtyBin": ("BINS", "A", 1 / 0.8, False, [("teal", V + r"\bin\cubes", "bin_a"), ("rusty", V + r"\bin\cubes", "bin_b"),
                                                   ("green", V + r"\bin\cubes", "bin_d")]),
    "PropRubbishBag": ("RBAG", "A", 1.0, True, [("tied", V + r"\bag\cubes", "bag_a"), ("torn", V + r"\bag\cubes", "bag_b"),
                                                ("grey", V + r"\bag\cubes", "bag_d")]),
    # the rounds are built 10 units long; the game draws LOOS 25 px at the actor's scale (0.6 here, 1 for the cylinder one)
    "fortyfiveLoose": ("LOOS", "A", 2.5, False, [("clean", R, "rounds_clean"), ("old", R, "rounds_old"), ("dusty", R, "rounds_dusty")]),
    "fortyfivecylinder": ("LOOS", "A", 2.5, False, [("clean", R, "rounds_clean"), ("old", R, "rounds_old"), ("dusty", R, "rounds_dusty")]),
}
P = "models/propvariety"
out = sys.argv[1]

decorate = ["// More prop looks (world/pack_props_variety.py, 2026-12-13): classes that only inherit the game's ones."]
modeldef = ["// More prop looks (world/pack_props_variety.py)."]
files, done, branches = [], set(), []
for game, (sprite, frames, scale, keep, looks) in PROPS.items():
    names = []
    for look, folder, model in looks:
        cls = "CubeLook_%s_%s" % (game, look)
        names.append(cls)
        decorate.append("actor %s : %s {}" % (cls, game))
        for L in frames:      # one block per frame (world/SPRITE_TO_3D.md: a block draws all its models on every frame)
            modeldef += ["Model %s" % cls, "{", '   Path "%s"' % P, '   Model 0 "%s.md3"' % model,
                         '   Skin 0 "%s_skin.png"' % model, "   Scale %.4f %.4f %.4f" % (scale, scale, scale),
                         "   FrameIndex %s %s 0 0" % (sprite, L), "}", ""]
        if model not in done:
            done.add(model)
            files += [(os.path.join(folder, model + ".md3"), "%s/%s.md3" % (P, model)),
                      (os.path.join(folder, model + "_skin.png"), "%s/%s_skin.png" % (P, model))]
    n = len(names) + (1 if keep else 0)       # the game's own cube look counts as one more choice
    arr = ", ".join('"%s"' % c for c in names)
    branches.append('''		if (n == '%s')
		{
			static const string looks_%s[] = { %s };
			int k = random(0, %d);
			if (k < %d) { e.Replacement = (class<Actor>)(looks_%s[k]); }
			return;
		}''' % (game, game, arr, n - 1, len(names), game))

zscript = '''version "4.0"

// More prop looks (pack_props_variety.py, 2026-12-13): each of these props becomes one of its looks at random.
class CubePropVarietyHandler : EventHandler
{
	override void CheckReplacement(ReplaceEvent e)
	{
		if (!e.Replacee) return;
		name n = e.Replacee.GetClassName();
%s
	}
}
''' % "\n".join(branches)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("decorate.propvariety", "\n".join(decorate) + "\n")
    z.writestr("modeldef.propvariety", "\n".join(modeldef))
    z.writestr("zscript.txt", zscript)
    z.writestr("mapinfo.txt", 'GameInfo\n{\n\tAddEventHandlers = "CubePropVarietyHandler"\n}\n')
    for src, dst in files:
        z.write(src, dst)
print("pk3", out, len(files), "files;", sum(len(v[4]) for v in PROPS.values()), "looks over", len(PROPS), "classes")
