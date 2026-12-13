"""Gas cylinders in six looks with cube fire, and every fireball of the game in cubes (ASH-030, ASH-031; 2026-12-13).
    python pack_cylfire.py <out.pk3>

- Six looks of PROPExplosiveCylinder (Tefa: "we'll use all of these props in the game at random"): each its own class
  that only inherits the game's one (as pack_variety.py does for the chairs), picked at random by an event handler.
- Every state shows the cube model (ASH-030): standing (BAR1 A B), leaking (BAR1 C-E: the cylinder plus a cube flame
  jet out of its valve, three flickering shapes), bursting (BEXP A-K: the cube blast of cube_fire.py; the cylinder is
  gone). On bursting it also throws cube sparks and hot bits that bounce on the floor (Tefa: "sparks flying and hot
  bits flying off and bouncing on the ground some of them").
- The game's other fire in cubes: FireSmoke and DarkSmoke (HIEX), HEExplode and HEMISFIRE (SPLO: grenades, pipebombs,
  suicide blasts), NapalmDebris and BoltSpark (FSPK: burning bits). A share of the burning bits become bouncing ones.
Models: the looks from D:/Ashes 2063/3D blender/trellis props 2026-12-13/gas cylinder/cubes (picture -> TRELLIS.2 ->
cube_prop.py --paint) and the red Poly Haven one (world/build/props/free_006); fire from cube_fire.py.
"""
import os
import struct
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cube_fire as cf  # noqa: E402
import cube_chunks as cc  # noqa: E402

CYL = r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\gas cylinder\cubes"
RED = os.path.join(HERE, "build", "props")
FIRE = r"D:\Ashes 2063\3D blender\cube fire 2026-12-13"
LOOKS = [("green", CYL, "gascyl_green"), ("red", RED, "free_006"), ("yellow", CYL, "gascyl3_1"),
         ("bluegrey", CYL, "gascyl3_2"), ("orange", CYL, "gascyl3_3"), ("white", CYL, "gascyl3_4")]
CHUNKS = r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\chunks\cylinder"
PIECES = 10             # shell pieces a cylinder bursts into (cube_chunks.py, cut from its own painted model)
SPARKS = 24             # cube sparks per burst
HOT_BITS = 10           # bouncing hot bits per burst
BOUNCY_SHARE = 0.4      # share of the game's burning bits (NapalmDebris) that bounce instead
# game class: (fire set, sprite, Scale undoing the actor's)
FIRE_CLASSES = {"FireSmoke": ("hiex", 1.0), "DarkSmoke": ("hiexdark", 1.0), "HEExplode": ("splo", 0.5),
                "HEMISFIRE": ("splo", 0.5), "NapalmDebris": ("bits", 2.5), "BoltSpark": ("bits", 2.0),
                "CubeFireSmoke": ("hiex", 1.0), "CubeHEExplode": ("splo", 0.5), "CubeHEMISFIRE": ("splo", 0.5)}
# The game draws these glowing (RenderStyle Add): many cube layers added up to a white blob in the first flat look
# (2026-12-13). The handler swaps them for copies drawn as solid see-through cubes.
SOLID_FIRE = {"FireSmoke": "CubeFireSmoke", "HEExplode": "CubeHEExplode", "HEMISFIRE": "CubeHEMISFIRE"}

out = sys.argv[1]
os.makedirs(FIRE, exist_ok=True)


def md3_points(path):
    """Every vertex of an MD3's first frame, in map units."""
    b = open(path, "rb").read()
    nsurf, ofs_surf = struct.unpack("<i", b[84:88])[0], struct.unpack("<i", b[100:104])[0]
    pts, o = [], ofs_surf
    for _ in range(nsurf):
        nverts = struct.unpack("<i", b[o + 80:o + 84])[0]
        ofs_xyz = struct.unpack("<i", b[o + 100:o + 104])[0]
        end = struct.unpack("<i", b[o + 104:o + 108])[0]
        for v in range(nverts):
            x, y, z = struct.unpack("<hhh", b[o + ofs_xyz + v * 8:o + ofs_xyz + v * 8 + 6])
            pts.append((x / 64, y / 64, z / 64))
        o += end
    return pts


def write_faces(path, name, faces, skin):
    side = 1
    while side * side < cf.RAMP_STEPS:
        side *= 2
    uv_of = [(((c % side) + 0.5) / side, 1.0 - ((c // side) + 0.5) / side) for c in range(cf.RAMP_STEPS)]
    verts, uvs, tris = [], [], []
    for pi, corners, nrm in faces:
        base = len(verts)
        for q in range(4):
            verts.append((corners[q], nrm))
            uvs.append(uv_of[pi])
        tris += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    cf.write_md3(path, name, [verts], (tris, uvs), skin)


def blocks(cls, frames, scale=1.0):
    """MODELDEF for one class, ONE BLOCK PER SPRITE FRAME: the game draws every model of a block on every frame of it,
    so one block with all eleven blast models drew them all at once over every standing cylinder (first flat look,
    2026-12-13). frames: [(sprite, letter, [(md3, skin), ...])]."""
    out = []
    for sprite, letter, models in frames:
        out += ["Model %s" % cls, "{", '   Path "%s"' % P.rstrip("/")]
        for n, (m, sk) in enumerate(models):
            out += ['   Model %d "%s"' % (n, m), '   Skin %d "%s"' % (n, sk)]
        out += ["   Scale %.2f %.2f %.2f" % (scale, scale, scale)]
        out += ["   FrameIndex %s %s %d 0" % (sprite, letter, n) for n in range(len(models))]
        out += ["}", ""]
    return out


files = []              # (source, path in pack)
P = "models/cubefire/"
# fire sets (cube_fire.py writes them; built here if missing)
for s in ("bexp", "splo", "hiex", "hiexdark"):
    if not os.path.exists(os.path.join(FIRE, "%s_%s.md3" % (s, cf.SETS[s]["letters"][-1]))):
        cf.build(s, cf.SETS[s], FIRE)
    files += [(os.path.join(FIRE, "%s_%s.md3" % (s, L)), P + "%s_%s.md3" % (s, L)) for L in cf.SETS[s]["letters"]]
files.append((os.path.join(FIRE, "bexp_skin.png"), P + "fire_skin.png"))
for L, seed in zip("ABCDE", (101, 102, 103, 104, 105)):
    write_faces(os.path.join(FIRE, "bits_%s.md3" % L), "bits", cf.bit_faces(seed), "fire_skin.png")
    files.append((os.path.join(FIRE, "bits_%s.md3" % L), P + "bits_%s.md3" % L))
write_faces(os.path.join(FIRE, "spark.md3"), "spark", cf.spark_faces(), "fire_skin.png")
files.append((os.path.join(FIRE, "spark.md3"), P + "spark.md3"))

decorate = ["// Gas cylinders and cube fire (world/pack_cylfire.py, 2026-12-13)."]
modeldef = ["// Gas cylinders and cube fire (world/pack_cylfire.py)."]

# the cylinder looks
cls_names = []
for look, folder, model in LOOKS:
    pts = md3_points(os.path.join(folder, model + ".md3"))
    top = max(p[2] for p in pts)
    near = [p for p in pts if p[2] > top - 1.5]
    vx, vy = sum(p[0] for p in near) / len(near), sum(p[1] for p in near) / len(near)
    for L, seed in zip("CDE", (11, 12, 13)):
        f = os.path.join(FIRE, "jet_%s_%s.md3" % (look, L))
        write_faces(f, "jet", cf.jet_faces(seed, (vx, vy, top - 1.0)), "fire_skin.png")
        files.append((f, P + "jet_%s_%s.md3" % (look, L)))
    files += [(os.path.join(folder, model + ".md3"), P + "cyl_%s.md3" % look),
              (os.path.join(folder, model + "_skin.png"), P + "cyl_%s_skin.png" % look)]
    cls = "CubeGasCyl_" + look
    cls_names.append(cls)
    decorate.append("actor %s : CubeGasCylBase {}" % cls)
    cyl = ("cyl_%s.md3" % look, "cyl_%s_skin.png" % look)
    fr = [("BAR1", L, [cyl]) for L in "AB"]
    fr += [("BAR1", L, [cyl, ("jet_%s_%s.md3" % (look, L), "fire_skin.png")]) for L in "CDE"]
    fr += [("BEXP", L, [("bexp_%s.md3" % L, "fire_skin.png")]) for L in cf.SETS["bexp"]["letters"]]
    modeldef += blocks(cls, fr)
    print(f"{look}: valve top at {vx:.1f} {vy:.1f} {top:.1f}")

# the shell pieces each look bursts into (Tefa 2026-12-13: "the parts of propane tanks that fly off when the tanks explode")
chunk_looks = []
for look, folder, model in LOOKS:
    if not os.path.exists(os.path.join(CHUNKS, "cyl_%s_chunks.json" % look)):
        cc.cut(os.path.join(folder, model + ".md3"), CHUNKS, "cyl_" + look, PIECES, 7)
    chunk_looks.append((look, CHUNKS, "cyl_" + look, "cyl_%s_skin.png" % look))
chunk_zs, chunk_md, chunk_files, chunk_spawn = cc.game_parts("CubeCylChunk", "CCYL", chunk_looks, P.rstrip("/"),
                                                            gravity=0.8, bounce=0.4, life=700, hspeed=(5, 11), vspeed=(5, 12))
modeldef += chunk_md
files += chunk_files

spawn_sparks = 'BEXP %s 0 A_SpawnItemEx("CubeSpark", 0, 0, frandom(12, 38), frandom(6, 18), 0, frandom(2, 13), random(0, 359), SXF_NOCHECKPOSITION)' % ("A" * SPARKS)
spawn_bits = 'BEXP %s 0 A_SpawnItemEx("CubeHotBit", 0, 0, frandom(15, 35), frandom(3, 9), 0, frandom(4, 11), random(0, 359), SXF_NOCHECKPOSITION)' % ("A" * HOT_BITS)
decorate.insert(1, """
// The game's cylinder with its blast as before (the same damage, burning bits and smoke), plus cube sparks and hot bits.
actor CubeGasCylBase : PROPExplosiveCylinder
{
	States
	{
	Death:
		BEXP A 0 BRIGHT A_PlaySound("explode/large", CHAN_BODY)
		%s
		%s
		BEXP A 5 BRIGHT
		BEXP B 0 A_SetDamageType("Fire")
		BEXP B 2 BRIGHT
		BEXP C 2 BRIGHT
		BFE1 AAAAAAAAAAAAA 0 A_CustomMissile("NapalmDebris", 0, 0, random(0,360), 2, random(0,90))
		BFE1 AAAAAA 0 A_CustomMissile("firesmoke", 0, 0, random(0,360), 2, random(0,30))
		BEXP D 3 BRIGHT A_Explode(100,192)
		BEXP E 3 BRIGHT
		BEXP F 3 BRIGHT A_FadeOut(0.1)
		BEXP G 4 BRIGHT A_FadeOut(0.1)
		BEXP H 4 BRIGHT A_FadeOut(0.1)
		BEXP I 4 BRIGHT A_FadeOut(0.1)
		BEXP J 4 BRIGHT A_FadeOut(0.1)
		BEXP K 8 BRIGHT A_FadeOut(0.1)
		TNT1 A 1050 BRIGHT A_BarrelDestroy
		TNT1 A 0 A_FadeIn(1.0)
		TNT1 A 5 A_Respawn
		Wait
	}
}

// A spark: a thin bright streak flying along its own heading, falling a little, gone in about half a second.
actor CubeSpark
{
	Radius 1
	Height 1
	Gravity 0.5
	RenderStyle Add
	+NOBLOCKMAP +NOTELEPORT +DONTSPLASH +NOTONAUTOMAP +THRUACTORS +CORPSE
	States
	{
	Spawn:
		CSPK A 1 BRIGHT A_FadeOut(0.06)
		Loop
	}
}

// A hot bit: a glowing cube chunk that tumbles, bounces on the floor a few times, then lies there and cools.
actor CubeHotBit
{
	Radius 2
	Height 2
	Speed 0
	Damage 0
	Projectile
	-NOGRAVITY
	Gravity 0.7
	BounceType "Doom"
	BounceFactor 0.45
	WallBounceFactor 0.5
	BounceCount 5
	-BOUNCEAUTOOFF
	+THRUACTORS +DONTSPLASH +NOTELEPORT +NODAMAGETHRUST +BLOODLESSIMPACT
	RenderStyle Translucent
	Alpha 1.0
	States
	{
	Spawn:
		FSPK A 0 NoDelay A_Jump(256, "B1", "B2", "B3", "B4", "B5")
	B1:
		FSPK A 2 BRIGHT A_SetAngle(angle + 23)
		Loop
	B2:
		FSPK B 2 BRIGHT A_SetAngle(angle + 23)
		Loop
	B3:
		FSPK C 2 BRIGHT A_SetAngle(angle + 23)
		Loop
	B4:
		FSPK D 2 BRIGHT A_SetAngle(angle + 23)
		Loop
	B5:
		FSPK E 2 BRIGHT A_SetAngle(angle + 23)
		Loop
	Death:
		"####" "#" 70 BRIGHT
		"####" "#" 2 A_FadeOut(0.04)
		Wait
	}
}
""" % (spawn_sparks, spawn_bits))
decorate += ["actor %s : %s { RenderStyle Translucent }" % (new, old) for old, new in SOLID_FIRE.items()]
modeldef += blocks("CubeSpark", [("CSPK", "A", [("spark.md3", "fire_skin.png")])])
modeldef += blocks("CubeHotBit", [("FSPK", L, [("bits_%s.md3" % L, "fire_skin.png")]) for L in "ABCDE"])

# the game's own fire
for cls, (s, scale) in FIRE_CLASSES.items():
    letters = "ABCDE" if s == "bits" else cf.SETS[s]["letters"]
    sprite = "FSPK" if s == "bits" else cf.SETS[s]["sprite"]
    modeldef += blocks(cls, [(sprite, L, [("%s_%s.md3" % (s, L), "fire_skin.png")]) for L in letters], scale)

zscript = '''version "4.0"

// Gas cylinders (pack_cylfire.py, 2026-12-13): every cylinder is one of six looks, picked at random; a share of the
// game's burning bits bounce.
class CubeCylFireHandler : EventHandler
{
	override void CheckReplacement(ReplaceEvent e)
	{
		if (!e.Replacee) return;
		name n = e.Replacee.GetClassName();
		if (n == 'PROPExplosiveCylinder')
		{
			static const string looks[] = { %s };
			e.Replacement = (class<Actor>)(looks[random(0, %d)]);
		}
%s
		else if (n == 'NapalmDebris' && frandom(0, 1) < %.2f)
		{
			string s = "CubeHotBit";
			e.Replacement = (class<Actor>)(s);
		}
	}

	override void WorldThingDied(WorldEvent e)
	{
		if (e.Thing && e.Thing is "CubeGasCylBase")
		{
			string n = e.Thing.GetClassName();
			SpawnCubeCylChunk(e.Thing, n.Mid(11));
		}
	}
%s
}
%s
''' % (", ".join('"%s"' % c for c in cls_names), len(cls_names) - 1,
   "\n".join('\t\telse if (n == \'%s\') { string s = "%s"; e.Replacement = (class<Actor>)(s); }' % (o, w)
             for o, w in SOLID_FIRE.items()), BOUNCY_SHARE, chunk_spawn, chunk_zs)

# a one-pixel picture for the spark's sprite name (a model needs its sprite name to exist)
def tiny_png():
    import zlib
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\x00\x00\x00\x00")) + chunk(b"IEND", b""))


with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("decorate.cubecylfire", "\n".join(decorate) + "\n")
    z.writestr("modeldef.cubecylfire", "\n".join(modeldef))
    z.writestr("zscript.txt", zscript)
    z.writestr("mapinfo.txt", 'GameInfo\n{\n\tAddEventHandlers = "CubeCylFireHandler"\n}\n')
    z.writestr("sprites/CSPKA0.png", tiny_png())
    for L in cc.LETTERS[:PIECES]:
        z.writestr("sprites/CCYL%s0.png" % L, tiny_png())
    for src, dst in files:
        z.write(src, dst)
print("pk3", out, len(files), "files;", len(cls_names), "cylinder looks")
