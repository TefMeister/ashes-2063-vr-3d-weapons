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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cube_chunks as cc  # noqa: E402

V = r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\variety batch"
J = r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\junk"
R = r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\45 loose rounds\cubes"
N = r"D:\Ashes 2063\3D blender\trellis props 2026-12-14"
# game class: (sprite, frames, MODELDEF scale, keep the game's own cube look as a choice?, [(look, folder, model)])
PROPS = {
    # the game's own cube look is a class of its own here too (not kept as the plain class), so every box breaks into
    # its own cardboard pieces
    "CONTCardbox": ("BOX1", "A", 1 / 0.7, False, [("open", V + r"\box\cubes", "box_a"), ("taped", V + r"\box\cubes", "box_b"),
                                                   ("crushed", V + r"\box\cubes", "box_c2"),
                                                   ("game", os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "props"), "free_004")]),
    "CONTTrashcan": ("TRSC", "A", 1.0, True, [("lid", V + r"\trashcan\cubes", "trashcan_a"),
                                              ("rusty", V + r"\trashcan\cubes", "trashcan_b"),
                                              ("crooked", V + r"\trashcan\cubes", "trashcan_d")]),
    "PropDirtyBin": ("BINS", "A", 1 / 0.8, False, [("teal", V + r"\bin\cubes", "bin_a"), ("rusty", V + r"\bin\cubes", "bin_b"),
                                                   ("green", V + r"\bin\cubes", "bin_d")]),
    "PropRubbishBag": ("RBAG", "A", 1.0, True, [("tied", V + r"\bag\cubes", "bag_a"), ("torn", V + r"\bag\cubes", "bag_b"),
                                                ("grey", V + r"\bag\cubes", "bag_d")]),
    # Junk pickups (2026-12-13, Tefa: "the junk items - these don't really count towards adding up to the test queue"):
    # three looks each, picked by Claude from the picture sheets; the game draws SEL1 26 px at scale 0.4 (10.4 units).
    # Junk tools keeps its free-model cube look as a fourth choice.
    "JUNKtools": ("SEL1", "A", 2.5, True, [("green", J + r"\tools\cubes", "tools_2"), ("leather", J + r"\tools\cubes", "tools_3"),
                                          ("toolbox", J + r"\tools\cubes", "tools_4")]),
    "JUNKspares": ("SEL1", "B", 2.5, False, [("box", J + r"\spares\cubes", "spares_1"), ("crate", J + r"\spares\cubes", "spares_2"),
                                            ("tin", J + r"\spares\cubes", "spares_3")]),
    "JUNKgear": ("SEL1", "C", 2.5, False, [("rusty", J + r"\gear\cubes", "gear_1"), ("dark", J + r"\gear\cubes", "gear_2"),
                                          ("spoked", J + r"\gear\cubes", "gear_3")]),
    "JUNKnuts": ("SEL1", "D", 2.5, False, [("rusty", J + r"\nuts\cubes", "nuts_1"), ("upright", J + r"\nuts\cubes", "nuts_2"),
                                          ("washer", J + r"\nuts\cubes", "nuts_3")]),
    "JUNKcable": ("SEL1", "E", 2.5, False, [("blue", J + r"\cable\cubes", "cable_1"), ("orange", J + r"\cable\cubes", "cable_3"),
                                           ("tangled", J + r"\cable\cubes", "cable_4")]),
    "JUNKpipe": ("SEL1", "F", 2.5, False, [("bent", J + r"\pipe\cubes", "pipe_1"), ("grey", J + r"\pipe\cubes", "pipe_3"),
                                          ("copper", J + r"\pipe\cubes", "pipe_4")]),
    # the rounds are built 10 units long; the game draws LOOS 25 px at the actor's scale (0.6 here, 1 for the cylinder one)
    "fortyfiveLoose": ("LOOS", "A", 2.5, False, [("clean", R, "rounds_clean"), ("old", R, "rounds_old"), ("dusty", R, "rounds_dusty")]),
    "fortyfivecylinder": ("LOOS", "A", 2.5, False, [("clean", R, "rounds_clean"), ("old", R, "rounds_old"), ("dusty", R, "rounds_dusty")]),
    # Ten Episode 1 pickups (2026-12-14, Tefa: "another 10 props, so 30 models"), three looks each, Claude's picks from
    # the sheets; built at the size the game draws the sprite, the MODELDEF scale undoes the actor's scale.
    "Shotgunammo": ("SHEL", "A", 2.5, False, [("taped", N + r"\shells\cubes", "shells_1"), ("green", N + r"\shells\cubes", "shells_2"),
                                             ("tray", N + r"\shells\cubes", "shells_4")]),
    "Shotgunbox": ("SBOX", "A", 1 / 0.7, False, [("open", N + r"\shellbox\cubes", "shellbox_1"), ("closed", N + r"\shellbox\cubes", "shellbox_2"),
                                                ("crate", N + r"\shellbox\cubes", "shellbox_4")]),
    "NineMilAmmo": ("AMMO", "A", 2.0, False, [("mags", N + r"\ninemm\cubes", "ninemm_1"), ("can", N + r"\ninemm\cubes", "ninemm_2"),
                                             ("box", N + r"\ninemm\cubes", "ninemm_3")]),
    "Napalmammo": ("BROK", "A", 1.25, False, [("copper", N + r"\fuelcan\cubes", "fuelcan_1"), ("red", N + r"\fuelcan\cubes", "fuelcan_2"),
                                             ("yellow", N + r"\fuelcan\cubes", "fuelcan_4")]),
    "Slugammo": ("CELL", "A", 1 / 0.6, False, [("box", N + r"\slugs\cubes", "slugs_1"), ("case", N + r"\slugs\cubes", "slugs_3"),
                                              ("bandolier", N + r"\slugs\cubes", "slugs_4")]),
    "Falammo": ("FAMO", "A", 1 / 0.6, False, [("mag", N + r"\fal308\cubes", "fal308_1"), ("clip", N + r"\fal308\cubes", "fal308_2"),
                                             ("can", N + r"\fal308\cubes", "fal308_3")]),
    "AmmoPack": ("BPAK", "A", 1 / 0.9, False, [("olive", N + r"\ammopack\cubes", "ammopack_1"), ("pouches", N + r"\ammopack\cubes", "ammopack_3"),
                                              ("tan", N + r"\ammopack\cubes", "ammopack_4")]),
    "ArmorScrap": ("BON2", "A", 2.0, False, [("mixed", N + r"\armorscrap\cubes", "armorscrap_1"), ("plate", N + r"\armorscrap\cubes", "armorscrap_2"),
                                            ("leather", N + r"\armorscrap\cubes", "armorscrap_3")]),
    "ArmorLeather": ("ARM1", "A", 1.0, False, [("open", N + r"\leatherarmor\cubes", "leatherarmor2_2"),
                                              ("redshoulders", N + r"\leatherarmor\cubes", "leatherarmor2_4"),
                                              ("plated", N + r"\leatherarmor\cubes", "leatherarmor3_4")]),
    "Painkillers": ("STIM", "A", 2.5, False, [("blue", N + r"\painkillers\cubes", "painkillers_1"), ("amber", N + r"\painkillers\cubes", "painkillers_2"),
                                             ("glass", N + r"\painkillers\cubes", "painkillers_4")]),
    # Second batch 2026-12-14 (Tefa: "keep going with the next batch of 10 things, 3 versions each"): combat armour, the
    # pass cards and the keys. Cards and keys only hand over the game's key and are gone, so a look class is safe; they
    # keep their colour in every look.
    "ArmorCombat": ("ARM2", "A", 1.0, False, [("spiked", N + r"\combatarmor\cubes", "combatarmor_1"),
                                             ("ridged", N + r"\combatarmor\cubes", "combatarmor_3"),
                                             ("studded", N + r"\combatarmor\cubes", "combatarmor_4")]),
    "BluePassCard": ("BKEY", "A", 1 / 0.6, False, [("logo", N + r"\cardblue\cubes", "cardblue_1"), ("holder", N + r"\cardblue\cubes", "cardblue_2"),
                                                  ("cracked", N + r"\cardblue\cubes", "cardblue_3")]),
    "YellowPassCard": ("YKEY", "A", 1 / 0.6, False, [("logo", N + r"\cardyellow\cubes", "cardyellow_1"), ("holder", N + r"\cardyellow\cubes", "cardyellow_2"),
                                                    ("stripe", N + r"\cardyellow\cubes", "cardyellow_3")]),
    "RedPassCard": ("RKEY", "A", 1 / 0.6, False, [("logo", N + r"\cardred\cubes", "cardred_1"), ("holder", N + r"\cardred\cubes", "cardred_2"),
                                                 ("cracked", N + r"\cardred\cubes", "cardred_3")]),
    "AshesSilverKey": ("BSKU", "A", 1 / 0.6, False, [("padlock", N + r"\keysilver\cubes", "keysilver_1"), ("square", N + r"\keysilver\cubes", "keysilver_3"),
                                                    ("tag", N + r"\keysilver\cubes", "keysilver_4")]),
    "AshesBronzeKey": ("RSKU", "A", 1 / 0.6, False, [("redtag", N + r"\keybronze\cubes", "keybronze_1"), ("oval", N + r"\keybronze\cubes", "keybronze_2"),
                                                    ("padlock", N + r"\keybronze\cubes", "keybronze_4")]),
    "AshesGoldKey": ("YSKU", "A", 1 / 0.6, False, [("cord", N + r"\keygold\cubes", "keygold_1"), ("leather", N + r"\keygold\cubes", "keygold_2"),
                                                  ("ornate", N + r"\keygold\cubes", "keygold_3")]),
}
# Things the player carries in the inventory bar (the stims): a look class would sit in the bar as a separate item, so
# these keep their own class and only the model is swapped on each one as it appears (A_ChangeModel), first look = the
# class's own model.
INVBAR = {
    "RegenStimpack": ("SOUL", "A", 1 / 0.75, [("gun", N + r"\regen\cubes", "regen_1"), ("vial", N + r"\regen\cubes", "regen_3"),
                                             ("chunky", N + r"\regen\cubes", "regen_4")]),
    "Powerrage": ("PSTR", "A", 1 / 0.75, [("syringe", N + r"\brute\cubes", "brute_1"), ("holder", N + r"\brute\cubes", "brute_3"),
                                         ("taped", N + r"\brute\cubes", "brute_4")]),
    "PurgeStimpack": ("SUIT", "A", 1.25, [("jar", N + r"\purge\cubes", "purge_1"), ("striped", N + r"\purge\cubes", "purge_3"),
                                         ("tagged", N + r"\purge\cubes", "purge_4")]),
}
P = "models/propvariety"
# Cardboard pieces (Tefa 2026-12-13: "the little cardboard parts that appear when breaking a cardboard box"): each box
# look breaks into ten pieces cut from its own cube model (cube_chunks.py), instead of the game's four brown splinters.
CARD = r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\chunks\card"
CARD_PIECES = 10
out = sys.argv[1]
# asset IDs (tools/asset_ids.py, Tefa 2026-12-14): each model block names the cube model's ID
_IDS = {}
_tsv = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "ASSET_IDS.tsv")
if os.path.exists(_tsv):
    import csv
    for _r in csv.DictReader(open(_tsv, encoding="utf-8"), delimiter="\t"):
        if _r.get("state") != "gone":
            for _p in [_r["file"]] + [x for x in _r.get("also_at", "").split(";") if x]:
                _IDS[os.path.normcase(os.path.expanduser(_p))] = _r["id"]

decorate = ["// More prop looks (world/pack_props_variety.py, 2026-12-13): classes that only inherit the game's ones."]
modeldef = ["// More prop looks (world/pack_props_variety.py)."]
files, done, branches = [], set(), []
for game, (sprite, frames, scale, keep, looks) in PROPS.items():
    names = []
    for look, folder, model in looks:
        cls = "CubeLook_%s_%s" % (game, look)
        names.append(cls)
        if game == "CONTCardbox":      # breaks without the game's splinters; the handler throws the cardboard pieces
            decorate.append("actor %s : %s { States { Death: NULL A 0 A_Scream NULL A 0 A_NoBlocking Stop } }" % (cls, game))
        else:
            decorate.append("actor %s : %s {}" % (cls, game))
        for L in frames:      # one block per frame (world/SPRITE_TO_3D.md: a block draws all its models on every frame)
            modeldef += ["// %s" % _IDS.get(os.path.normcase(os.path.join(folder, model + ".md3")), "no asset ID yet"),
                         "Model %s" % cls, "{", '   Path "%s"' % P, '   Model 0 "%s.md3"' % model,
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

swaps = []
for game, (sprite, frames, scale, looks) in INVBAR.items():
    look0 = looks[0]
    for L in frames:
        modeldef += ["// %s (first look; the others swapped in at spawn)" % _IDS.get(os.path.normcase(os.path.join(look0[1], look0[2] + ".md3")), "no asset ID yet"),
                     "Model %s" % game, "{", '   Path "%s"' % P, '   Model 0 "%s.md3"' % look0[2],
                     '   Skin 0 "%s_skin.png"' % look0[2], "   Scale %.4f %.4f %.4f" % (scale, scale, scale),
                     "   FrameIndex %s %s 0 0" % (sprite, L), "}", ""]
    for look, folder, model in looks:
        modeldef.append("// %s look %s = %s" % (game, look, _IDS.get(os.path.normcase(os.path.join(folder, model + ".md3")), "no asset ID yet")))
        if model not in done:
            done.add(model)
            files += [(os.path.join(folder, model + ".md3"), "%s/%s.md3" % (P, model)),
                      (os.path.join(folder, model + "_skin.png"), "%s/%s_skin.png" % (P, model))]
    arr = ", ".join('"%s"' % m for _, _, m in looks)
    swaps.append('''		if (n == '%s')
		{
			static const string models_%s[] = { %s };
			int k = random(0, %d);
			if (k > 0) e.Thing.A_ChangeModel("", 0, "%s", (name)(models_%s[k] .. ".md3"), 0, "%s", (name)(models_%s[k] .. "_skin.png"));
			return;
		}''' % (game, game, arr, len(looks) - 1, P, game, P, game))

card_looks = []
for look, folder, model in PROPS["CONTCardbox"][4]:
    if not os.path.exists(os.path.join(CARD, "card_%s_chunks.json" % look)):
        cc.cut(os.path.join(folder, model + ".md3"), CARD, "card_" + look, CARD_PIECES, 3, thick=0.5)
    card_looks.append((look, CARD, "card_" + look, "%s_skin.png" % model))
card_zs, card_md, card_files, card_spawn = cc.game_parts("CubeCardChunk", "CCRD", card_looks, P, gravity=0.45, bounce=0.25,
                                                         life=1050, hspeed=(1, 4), vspeed=(2, 6))
modeldef += card_md
files += card_files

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

	// the stims keep their class (inventory bar); each one gets one of its looks here
	override void WorldThingSpawned(WorldEvent e)
	{
		if (!e.Thing) return;
		name n = e.Thing.GetClassName();
%s
	}

	override void WorldThingDied(WorldEvent e)
	{
		if (e.Thing && e.Thing is "CONTCardbox")
		{
			string n = e.Thing.GetClassName();
			if (n.Left(20) == "CubeLook_CONTCardbox") SpawnCubeCardChunk(e.Thing, n.Mid(21));
		}
	}
%s
}
%s
''' % ("\n".join(branches), "\n".join(swaps), card_spawn, card_zs)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("decorate.propvariety", "\n".join(decorate) + "\n")
    z.writestr("modeldef.propvariety", "\n".join(modeldef))
    z.writestr("zscript.txt", zscript)
    z.writestr("mapinfo.txt", 'GameInfo\n{\n\tAddEventHandlers = "CubePropVarietyHandler"\n}\n')
    for L in cc.LETTERS[:CARD_PIECES]:
        z.writestr("sprites/CCRD%s0.png" % L, cc.tiny_png())
    for src, dst in files:
        z.write(src, dst)
print("pk3", out, len(files), "files;", sum(len(v[4]) for v in PROPS.values()) + sum(len(v[3]) for v in INVBAR.values()), "looks over", len(PROPS) + len(INVBAR), "classes")
