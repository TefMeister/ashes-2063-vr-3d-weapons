"""Every Episode 1 reload, picture by picture, after the game's own pictures (2026-12-24, F-571, ASH-069, ASH-073).

ONE table for two readers, so they cannot drift apart:
  - the packer (m2_anim.pose_fn, through Rig.steps) takes from it where the gun's loose parts are;
  - holds/build_holds.py takes from it which part each hand is on.

Lengths are millimetres in the gun's own frame as it is held: right, up, back. A row is
    row("<sprites>", "<letters>", left=..., right=..., <part>=...)
Parts:  a number      a magazine: how far along its own way out; anything else: its share of the full stroke or swing, 0..1
        (n, (r,u,b))  the same and then that much further (a magazine in the hand)
        None          put away (not drawn)
        left out      at rest in the gun (a round or an empty case: not drawn)
        CARRIED: a part that lies in another one goes along with it, and its shift comes on top
Hands:  None          on its own hold (on the gun's body, or on RIDES' part)
        "mag@mag"     the hold called mag, going along with the part mag: it JUMPS with the part, as the part does
        "mag@mag~"    the same, but the hand is on its way there: it glides
        "hip"         away from the gun, at the hip
        ("port", (r,u,b))   a hold with a shift
To see what a reload draws: holds/reload_sheet.py (stays on this PC). To check a pack against this table: holds/check_reloads.py."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sprite3d")]

LOW = (-60, -70, 25)                # a magazine taken off to the lower left, on its way to the hip
FAR = (-80, -120, 40)

HIPS = {"l": ((-160, -360, 120), (-70, 0, 0)), "r": ((130, -330, 160), (-70, 0, 0))}       # an empty hand at the belt: place, turn


def row(sprites, letters, left=None, right=None, **parts):
    return {s + c: {"parts": parts, "l": left, "r": right} for s in sprites.split() for c in letters.replace(" ", "")}


def table(*rows):
    out = {}
    for r in rows:
        twice = set(out) & set(r)
        assert not twice, twice
        out.update(r)
    return out


def machine_pistol(names, empty, first, rest, knob):
    """The three machine pistols do the same thing; only the letters differ. names: loaded and empty sprites; first: the letters
    of magazine out .. in; empty: the sprite the cocking knob is pulled in; knob: how the hand goes with it."""
    full, bare = names
    a, b, c, low, off, far, mouth, half, home = first
    both = full + " " + bare
    return table(
        row(both, rest[0]),
        row(both, a, left="push@mag~", mag=0),
        row(both, b, left="mag@mag", mag=50),
        row(both, c, left="mag@mag", mag=105),
        row(both, low, left="mag@mag", mag=(105, LOW)),
        row(both, off, left="hip", mag=None),
        row(both, far, left="mag@mag", mag=(130, FAR)),
        row(both, mouth, left="mag@mag", mag=105),
        row(both, half, left="mag@mag", mag=45),
        row(both, home, left="push@mag", mag=0),
        row(full, rest[1]),
        row(bare, rest[1], left=knob(0) if isinstance(knob(0), tuple) else knob(0) + "~"),
        row(empty, "UV", left=knob(0) if isinstance(knob(0), tuple) else knob(0) + "~"),
        row(empty, "W", left=knob(0)),
        row(empty, "X", left=knob(0.5), **PULL(0.5, knob)),
        row(empty, "Y", left=knob(1), **PULL(1, knob)),
        row(empty, "Z", left=knob(0)))


def PULL(share, knob):
    return {"knob": share, "bolt": share} if not isinstance(knob(0), tuple) else {"bolt": share}


def out(mm):
    """A shell this far out of the opened sawed-off's barrel, along the barrel (they hang 38 degrees nose down)."""
    return (0, (0, round(0.616 * mm, 1), round(0.788 * mm, 1)))


def pump_gun(s):
    """Shell by shell from below with the right hand; the first one into an empty chamber goes in at the port on the right."""
    return table(
        row(s, "ABCDE", shell=None),
        row(s, "F", pump=0.6, bolt=0.6, shell=None),
        row(s, "H", pump=1, bolt=1, shell=None, right="hip"),
        row(s, "I", pump=1, bolt=1, shell=(0, (75, -30, 60)), right="shell@shell"),
        row(s, "J", pump=1, bolt=1, shell=(0, (38, 22, 0)), right="shell@shell"),
        row(s, "K", pump=1, bolt=1, shell=(0, (12, 24, 0)), right="shell@shell"),
        row(s, "L", pump=1, bolt=1, shell=None, right=("shell", (22, 24, 0))),
        row(s, "M", pump=1, bolt=1, shell=None, right=("shell", (75, -30, 60))),
        row(s, "N", pump=1, bolt=1, shell=None),
        row(s, "O", pump=0.5, bolt=0.5, shell=None),
        row(s, "PZ", shell=None),
        row(s, "Q", shell=(0, (15, -110, 80)), right="shell@shell"),
        row(s, "R", shell=(0, (6, -60, 30)), right="shell@shell"),
        row(s, "S", shell=(0, (0, -25, 0)), right="shell@shell"),
        row(s, "TU", shell=0, right="shell@shell"),
        row(s, "VW", shell=None, right=("shell", (0, 0, 0))),
        row(s, "X", shell=None, right=("shell", (6, -60, 30))),
        row(s, "Y", shell=None))


GUNS = {
    # Empty: the slide stays back until the new magazine is in. Loaded or empty, the left hand racks it at the end (GLOK Q R S).
    # Done = the slide is home: the pictures of the beginning play once more after it, and the hand must not go back to the magazine.
    "e1_handgun": {"way": (0, -0.94, 0.35), "done": "GLOKT", "steps": table(
        row("GLKE", "DE", slide=1),
        row("GLKE", "FG", left="push@mag~", mag=0, slide=1),
        row("GLKE", "H", left="mag@mag", mag=40, slide=1),
        row("GLKE", "I", left="mag@mag", mag=90, slide=1),
        row("GLKE", "J", left="mag@mag", mag=(90, LOW), slide=1),
        row("GLKE", "K", left="hip", mag=None, slide=1),
        row("GLKE", "L", left="mag@mag", mag=(90, LOW), slide=1),
        row("GLKE", "M", left="mag@mag", mag=90, slide=1),
        row("GLKE", "N", left="mag@mag", mag=45, slide=1),
        row("GLKE", "O", left="push@mag", mag=10, slide=1),
        row("GLKE", "P", left="push@mag", mag=0, slide=1),
        row("GLOK", "E"),
        row("GLOK", "FG", left="push@mag~", mag=0),
        row("GLOK", "H", left="mag@mag", mag=40),
        row("GLOK", "I", left="mag@mag", mag=90),
        row("GLOK", "J", left="mag@mag", mag=(90, LOW)),
        row("GLOK", "K", left="hip", mag=None),
        row("GLOK", "L", left="mag@mag", mag=(90, LOW)),
        row("GLOK", "M", left="mag@mag", mag=90),
        row("GLOK", "N", left="mag@mag", mag=45),
        row("GLOK", "O", left="push@mag", mag=10),
        row("GLOK", "P", left="push@mag", mag=0),
        row("GLOK", "Q", left="slide@slide~", slide=0),
        row("GLOK", "R", left="slide@slide", slide=1),
        row("GLOK", "S", left="slide@slide", slide=0),
        row("GLOK", "T"))},
    # The cylinder swings out to the left, the empties are pushed out from the front, six new ones go in, and it is closed.
    "e1_revolver": {"carried": {"rounds": "cylinder", "empties": "cylinder"}, "steps": table(
        row("REVR", "A", left="cyl@cylinder~", cylinder=0),
        row("REVR", "B", left="cyl@cylinder", cylinder=0.5),
        row("REVR", "C", left="cyl@cylinder", cylinder=1),
        row("REVR", "D", left="eject@cylinder~", cylinder=1, rounds=None, empties=0),
        row("REVR", "E", left="eject@cylinder~", cylinder=1, rounds=None, empties=(0, (0, 0, 16))),
        row("REVR", "F", left="eject@cylinder~", cylinder=1, rounds=None, empties=(0, (0, -4, 34))),
        row("REVR", "G", left="eject@cylinder~", cylinder=1, rounds=None, empties=(0, (0, -45, 58))),
        row("REVR", "H", left="hip", cylinder=1, rounds=None, empties=(0, (0, -150, 85))),
        row("REVR", "IJLM", left="hip", cylinder=1, rounds=None),
        row("REVR", "N", left=("load", (-25, -40, 62)), cylinder=1, rounds=(0, (-25, -40, 62))),
        row("REVR", "O", left=("load", (0, 0, 40)), cylinder=1, rounds=(0, (0, 0, 40))),
        row("REVR", "P", left="load@cylinder~", cylinder=1),
        row("REVR", "QR", left="cyl@cylinder~", cylinder=1),
        row("REVR", "S", left="cyl@cylinder", cylinder=0.6),
        row("REVR", "T", left="cyl@cylinder", cylinder=0),
        row("REVR", "UVWX"),
        row("REVL", "ABC"))},
    "e1_machine_pistol": {"way": (0, -1, 0), "steps": machine_pistol(
        ("INGR", "INGE"), "INGR", ("A", "B", "C", "D", "EFGH", "I", "J", "K", "LMQ"), ("NOP", "RST"),
        lambda s: "knob@knob")},
    "e1_silenced_mp": {"way": (0, -1, 0), "steps": machine_pistol(
        ("ING2", "I2E2"), "I2GR", ("C", "D", "E", "F", "GHI", "J", "K", "L", "MNR"), ("OPQ", "STU"),
        lambda s: "knob@knob")},
    "e1_michonne_ultra": {"way": (0, -1, 0), "steps": machine_pistol(
        ("ING3", "I3E2"), "I3GR", ("C", "D", "E", "F", "GHI", "J", "K", "L", "MNR"), ("OPQ", "STU"),
        lambda s: "knob@knob")},
    # The left hand stays on the fore-end and tips the barrels; the right one brings two shells.
    # SAWR = both barrels, SAWS = only the left one has a shell, SAWH = the left one is changed, the right one keeps its own.
    "e1_sawed_off": {"rides": "barrels", "carried": {"leftshell": "barrels", "rightshell": "barrels"}, "steps": table(
        row("SAWR", "A", barrels=0, leftshell=0, rightshell=0),
        row("SAWR", "B", barrels=0.45, leftshell=0, rightshell=0),
        row("SAWR", "CD", barrels=1, leftshell=0, rightshell=0),
        row("SAWR", "E", barrels=1, leftshell=out(28), rightshell=out(28)),
        row("SAWR", "F", barrels=1, leftshell=(0, (50, 95, 85)), rightshell=(0, (75, 70, 95))),
        row("SAWR", "G", barrels=1, leftshell=(0, (150, 80, 150)), rightshell=(0, (165, 20, 150))),
        row("SAWR", "H", barrels=1, right="hip"),
        row("SAWR", "I", barrels=1, right=("shells", (45, 20, 90)), leftshell=(0, (45, 20, 90)), rightshell=(0, (45, 20, 90))),
        row("SAWR", "J", barrels=1, right=("shells", out(48)[1]), leftshell=out(48), rightshell=out(48)),
        row("SAWR", "KL", barrels=1, right=("shells", (0, 0, 0)), leftshell=0, rightshell=0),
        row("SAWR", "M", barrels=1, right=("shells", (45, -20, 80)), leftshell=0, rightshell=0),
        row("SAWR", "N", barrels=1, leftshell=0, rightshell=0),
        row("SAWS", "CD", barrels=1, leftshell=0),
        row("SAWS", "E", barrels=1, leftshell=out(28)),
        row("SAWS", "F", barrels=1, leftshell=(0, (50, 95, 85))),
        row("SAWS", "G", barrels=1, leftshell=(0, (150, 80, 150))),
        row("SAWS", "N", barrels=1, leftshell=0),
        row("SAWH", "E", barrels=1, leftshell=out(28), rightshell=0),
        row("SAWH", "F", barrels=1, leftshell=(0, (50, 95, 85)), rightshell=0),
        row("SAWH", "G", barrels=1, leftshell=(0, (150, 80, 150)), rightshell=0),
        row("SAWH", "H", barrels=1, right="hip", rightshell=0),
        row("SAWH", "I", barrels=1, right=("shells", (45, 20, 90)), leftshell=(0, (45, 20, 90)), rightshell=0),
        row("SAWH", "J", barrels=1, right=("shells", out(48)[1]), leftshell=out(48), rightshell=0))},
    "e1_pump_shotgun": {"rides": "pump", "steps": pump_gun("GRIR")},
    "e1_classic_shotgun": {"rides": "pump", "steps": pump_gun("GR2R")},
    # K..O (an empty gun) and F..J (a round left) draw the same way out.
    "e1_battle_rifle": {"way": (0, -0.97, -0.26), "steps": table(
        row("FFAR", "AB"),
        row("FFAR", "CD", left="mag@mag~", mag=0),
        row("FFAR", "E", left="mag@mag", mag=30),
        row("FFAR", "FK", left="mag@mag", mag=75),
        row("FFAR", "GL", left="mag@mag", mag=(105, (-15, -10, 5))),
        row("FFAR", "HM", left="mag@mag", mag=(105, (-55, -50, 20))),
        row("FFAR", "IN", left="mag@mag", mag=(105, (-95, -130, 45))),
        row("FFAR", "JOPQ", left="hip", mag=None),
        row("FFAR", "R", left="mag@mag", mag=(105, (-70, -90, 30))),
        row("FFAR", "S", left="mag@mag", mag=(105, (-15, -10, 5))),
        row("FFAR", "T", left="mag@mag", mag=75),
        row("FFAR", "U", left="mag@mag", mag=30),
        row("FFAR", "VWXYZ", left="mag@mag", mag=0))},
    # The right hand works the bone bolt and brings the slug.
    "e1_junker_musket": {"steps": table(
        row("MSKT", "CDEFG", bolt=0),
        row("MSKT", "HIJ", bolt=0, right="bolt@bolt~"),
        row("MSKT", "K", bolt=0.6, right="bolt@bolt"),
        row("MSKT", "L", bolt=1, right="bolt@bolt"),
        row("MSKT", "MNO", bolt=1, right="hip"),
        row("MSKT", "P", bolt=1, right=("port", (60, -45, 80)), slug=(0, (60, -45, 80))),
        row("MSKT", "Q", bolt=1, right=("port", (22, 0, 25)), slug=(0, (22, 0, 25))),
        row("MSKT", "R", bolt=1, right=("port", (0, 0, 0)), slug=0),
        row("MSKT", "S", bolt=1, right="bolt@bolt~", slug=0),
        row("MSKT", "WXY", bolt=0))},
    # The red valve on the left is turned by one spoke of its five, so it ends looking as it began.
    "e1_flamethrower": {"steps": table(
        row("NPLM", "MNO"),
        row("NPLM", "P", left=("valve", (-60, -10, 30))),
        row("NPLM", "Q", left=("valve", (-25, 0, 10))),
        row("NPLM", "R", left="valve@valve", valve=0.2),
        row("NPLM", "S", left="valve@valve", valve=0.6),
        row("NPLM", "T", left="valve@valve", valve=1))},
}


# The longest reload of each gun from start to end, by the names of the game's own states: what the posing window's slider runs
# through (0..60). ALIAS: other pictures that show the same moment (another sprite's same letter, or one picture for another).
ORDER = {
    "e1_handgun": ("Glock.txt", "Glock", ("Work1", "ReloadDone"), {"GLOK": "GLKE"}),
    "e1_revolver": ("Revolver.txt", "revolver", ("Work1", "ReloadDone"), {}),
    "e1_machine_pistol": ("Ingram.txt", "Ingram", ("Workempty", "EmptyDone"), {"INGR": "INGE"}),
    "e1_silenced_mp": ("Ingram.txt", "Ingram2", ("Workempty", "EmptyDone"), {"ING2": "I2E2"}),
    "e1_michonne_ultra": ("Ingram.txt", "Ingram3", ("Workempty", "EmptyDone"), {"ING3": "I3E2"}),
    "e1_sawed_off": ("Sawedoff.txt", "SawedOff", ("work3", "ReloadDone2"), {"SAWS": "SAWR", "SAWH": "SAWR"}),
    "e1_pump_shotgun": ("Shotgun.txt", "pumpaction", ("Reloadpump", "Reloadloop", "ReloadDone"), {}),
    "e1_classic_shotgun": ("Shotgun.txt", "pumpaction2", ("Reloadpump", "Reloadloop", "ReloadDone"), {}),
    "e1_battle_rifle": ("FAL.txt", "FAL", ("Work1", "ReloadDone"), dict(zip(("FFARF", "FFARG", "FFARH", "FFARI", "FFARJ"), ("FFARK", "FFARL", "FFARM", "FFARN", "FFARO")))),
    "e1_junker_musket": ("Musket.txt", "JunkerMusket", ("Work1",), {}),
    "e1_flamethrower": ("MBlaster.txt", "NapalmGun", ("Work1", "ReloadDone"), {}),
}


def order(gun, there):
    """{"pics", "tics", "alias"} for HANDHOLD.json, from the first picture of the table on; `there(pic)`: the pack has it."""
    import m2_anim as A
    wfile, cls, labels, alias = ORDER[gun]
    st = dict((n.lower(), f) for n, f in A.states(A.source("ep1", wfile), cls))
    run = [(f[0] + f[1], f[2]) for n in labels for f in st[n.lower()]]
    first = next(i for i, (p, _) in enumerate(run) if p in GUNS[gun]["steps"])
    pics, tics = [], []
    for p, t in run[first:]:
        if not there(p):
            continue
        if pics and pics[-1] == p:
            tics[-1] += t
        else:
            pics.append(p)
            tics.append(t)
    out = {"pics": pics, "tics": tics, "alias": alias}
    if "done" in GUNS[gun]:
        out["done"] = GUNS[gun]["done"]
    return out


def shift_of(gun, part, value):
    """A magazine's or a shell's shift in millimetres: right, up, back."""
    n, more = value if isinstance(value, tuple) else (value, (0, 0, 0))
    way = GUNS[gun].get("way", (0, 0, 0))
    return tuple(n * w + m for w, m in zip(way, more))


def steps(gun, rig, scale):
    """{picture: {part: pose}} for m2_anim.pose_fn, in its own units. scale = the size the gun is packed at (m2_make)."""
    from m2_anim import CUBE_M, _hinge, bl
    out = {}

    def shifted(mm):
        r, u, b = (v / 1000.0 / scale for v in mm)
        return bl(-b, -r, u)
    for pic, st in GUNS[gun]["steps"].items():
        p, carried = {}, GUNS[gun].get("carried", {})
        for part in list(rig.mags):
            p[part] = [0.0, 0.0, 0.0]
        for part, carrier in carried.items():
            v = st["parts"].get(part, 0 if part in rig.mags else None)
            p.pop(part, None)
            if v is not None:
                deg, h, axis = rig.open_hinge[carrier]
                p[part] = _hinge(deg, h, axis, st["parts"].get(carrier, 0))
                back = bl(rig.park.get(part, 0) * CUBE_M, 0.0, 0.0)
                p[part][:3] = [float(c) + d for c, d in zip(shifted(shift_of(gun, part, v)), back)]
        for part, v in st["parts"].items():
            if part in carried:
                continue
            if part in rig.mags or part in rig.rounds:
                p.pop(part, None)
                if v is not None:
                    p[part] = [float(c) for c in shifted(shift_of(gun, part, v))]
            elif part in rig.open_hinge:
                deg, h, axis = rig.open_hinge[part]
                p[part] = _hinge(deg, h, axis, v)
            elif part in rig.cycle or part in rig.recoil:
                p[part] = bl(-(rig.cycle.get(part) or rig.recoil[part]) * v * CUBE_M, 0.0, 0.0)
            else:
                raise KeyError("%s %s: the gun has no loose part %s" % (gun, pic, part))
        out[pic] = p
    return out
