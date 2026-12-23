"""Build the Ashes hand-rules add-on: it tells our engine which weapons are long guns, whatever guns are loaded.

    python build_handrules.py [out.pk3]

A long gun (TwoHandedAim) follows the line between the two hands while the left hand holds it, and sprays when it does
not (vr_onehand_accuracy, ASH-058). The weapons kit's shotgun pk3 says the same for its own launchers; this small file
says it for a launcher that has no 3D guns, such as the whole-body test. The two agree, so loading both is harmless.
It also takes "run" off the left grip where the weapons kit has put it (running is a click of the left stick, ASH-068),
so load it AFTER the 3D guns.
The list of guns is read from kit/gz_shotgun.py, its one home. Needs our engine (TwoHandedAim, OffhandValid).
The two rules themselves are in the engine (engine/HAND-RULES.md); this file holds no rule.
"""
import ast
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "kit", "gz_shotgun.py")

ZSCRIPT = '''version "4.10"
// Ashes hand rules (ashes-2063-weapons/handrules): which weapons are held with two hands. Built by build_handrules.py
// from the weapons kit's list. Matched by class name, so a gun that is not in the loaded episode is simply never held.
class AshesLongGunsHandler : EventHandler
{
	override void WorldTick()
	{
		static const Name longGuns[] = { %s };
		let pl = players[consoleplayer];
		if (!pl || !pl.mo) return;
		bool isLong = false;
		if (pl.ReadyWeapon && pl.mo.OffhandValid)
		{
			Name inHand = pl.ReadyWeapon.GetClassName();
			for (int i = 0; i < longGuns.Size() && !isLong; i++) if (inHand == longGuns[i]) isLong = true;
		}
		pl.mo.TwoHandedAim = isLong;
	}
}
'''


# the kit's own alias does "+speed; +user2" on the left grip; the grip only lets go of the gun now
KEYCONF = '''alias +tefagrip "+user2"
alias -tefagrip "-user2"
'''


def long_guns():
    with open(KIT, encoding="utf-8") as f:
        m = re.search(r"^LONG_GUNS = (\[.*?\])", f.read(), re.M | re.S)
    if not m:
        sys.exit("LONG_GUNS not found in kit/gz_shotgun.py")
    guns = ast.literal_eval(m.group(1))
    if not guns or not all(re.fullmatch(r"\w+", g) for g in guns):
        sys.exit("LONG_GUNS reads wrong: %r" % (guns,))
    return guns


def build(out):
    guns = long_guns()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("zscript.txt", ZSCRIPT % ", ".join("'%s'" % g for g in guns))
        z.writestr("keyconf.asheshandrules", KEYCONF)
        z.writestr("mapinfo.asheshandrules", 'GameInfo { AddEventHandlers = "AshesLongGunsHandler" }\n')
    return guns


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "build", "Ashes2063_hand_rules_test.pk3")
    print("built", os.path.basename(target), "for", ", ".join(build(target)))
