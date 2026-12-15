"""A TEST pack for the frame-rate cost of the huge cube enemies (2026-12-15; Tefa: bigger cubes on the huge enemies
"yes, if the framerate impact is noticable", measured "on the pretend headset").

Stands still cube models of the overnight Major Meltdown trucks and Cannibal Warlords in front of the player a few
tics into the map, facing him. How many is the server setting `perfbig` (0 none, 1 one truck + one Warlord,
2 two of each, 3 three of each, every look in turn), so runs with and without them load exactly the same files.
Use with -nomonsters for a still scene.

    python perf_big_pack.py <out.pk3> <truck.md3> [<truck.md3> ...] --warlord <warlord.md3> [...]
Each .md3 needs its <name>_skin.png and <name>_surfaces.txt beside it (cube_enemy.py writes both)."""
import os
import sys
import zipfile
import struct
import zlib

argv = sys.argv[1:]
out = argv[0]
wi = argv.index("--warlord")
trucks, warlords = argv[1:wi], argv[wi + 1:]
FORWARD = {"truck": 240, "warlord": 110}     # map units ahead of the player
SIDE = {"truck": 200, "warlord": 90}         # between neighbours across


def png1():
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(5))) + chunk(b"IEND", b""))


models = [("truck", i, p) for i, p in enumerate(trucks)] + [("warlord", i, p) for i, p in enumerate(warlords)]
zs = ['version "4.10"', "", "class PerfBigThing : Actor", "{", "  Default { Radius 16; Height 56; Scale 0.8; +NOINTERACTION; +NOBLOCKMAP; }", "}"]
modeldef = ["// perf_big_pack.py test (2026-12-15)"]
names = {"truck": [], "warlord": []}
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for kind, i, md3 in models:
        cls = "Perf%s%d" % (kind.capitalize(), i)
        spr = ("PT%s%d" % ("K" if kind == "truck" else "W", i))[:4]
        names[kind].append(cls)
        base = os.path.splitext(os.path.basename(md3))[0]
        folder = os.path.dirname(md3)
        nsurf = int(open(os.path.join(folder, base + "_surfaces.txt")).read())
        path = "models/perfbig/%s" % base
        zs += ["class %s : PerfBigThing" % cls, "{", "  States { Spawn: %s A -1; Stop; }" % spr, "}"]
        modeldef += ["Model %s" % cls, "{", '   Path "%s"' % path, '   Model 0 "%s.md3"' % base]
        modeldef += ['   SurfaceSkin 0 %d "%s_skin.png"' % (s, base) for s in range(nsurf)]
        modeldef += ["   Scale 1.0 1.0 1.0", "   AngleOffset 0", "   FrameIndex %s A 0 0" % spr, "}", ""]
        z.write(md3, "%s/%s.md3" % (path, base))
        z.write(os.path.join(folder, base + "_skin.png"), "%s/%s_skin.png" % (path, base))
        z.writestr("sprites/%sA0.png" % spr, png1())
    zs += ["", "class PerfBigHandler : EventHandler", "{",
           "  override void WorldTick()", "  {",
           "    if (level.maptime != 5) return;",
           "    int n = CVar.FindCVar('perfbig').GetInt();",
           "    let p = players[consoleplayer].mo;",
           "    if (n <= 0 || !p) return;",
           "    static const string TRUCKS[] = { %s };" % ", ".join('"%s"' % c for c in names["truck"]),
           "    static const string WARLORDS[] = { %s };" % ", ".join('"%s"' % c for c in names["warlord"]),
           "    for (int i = 0; i < n; i++)", "    {",
           "      double side = (i - (n - 1) / 2.0);",
           "      Put(p, TRUCKS[i %% %d], %d, side * %d);" % (len(names["truck"]), FORWARD["truck"], SIDE["truck"]),
           "      Put(p, WARLORDS[i %% %d], %d, side * %d);" % (len(names["warlord"]), FORWARD["warlord"], SIDE["warlord"]),
           "    }",
           "    Console.Printf(\"perfbig: %d trucks and %d warlords placed\", n, n);",
           "  }", "",
           "  void Put(Actor p, string cls, double ahead, double across)", "  {",
           "    Vector2 fw = Actor.AngleToVector(p.angle, ahead);",
           "    Vector2 rt = Actor.AngleToVector(p.angle - 90, across);",
           "    let a = Actor.Spawn(cls, (p.pos.xy + fw + rt, p.pos.z));",
           "    if (!a) return;",
           "    a.SetZ(a.floorz);",
           "    a.angle = a.AngleTo(p);",
           "  }", "}"]
    z.writestr("zscript.txt", "\n".join(zs))
    z.writestr("modeldef.perfbig", "\n".join(modeldef))
    z.writestr("cvarinfo.txt", "server int perfbig = 0;\n")
    z.writestr("mapinfo.txt", 'GameInfo { AddEventHandlers = "PerfBigHandler" }\n')
print("pk3", out, "trucks", names["truck"], "warlords", names["warlord"])
