"""Cut a finished cube model (.md3 from cube_prop.py) into the pieces it breaks into (2026-12-13).

    python cube_chunks.py <model.md3> <outdir> <name> [pieces=10] [seed=1] [--thick 0.8] [--sheet]

Tefa 2026-12-13: "the little cardboard parts that appear when breaking a cardboard box, also the parts of propane
tanks that fly off when the tanks explode". The pieces are cut from the prop's own cube model, so they carry its paint:
a red cylinder breaks into red shell pieces, a taped box into taped cardboard.

How: the model's faces are grouped round <pieces> seed points spread over the surface (farthest-point picks, so the
pieces come out of similar size, with an uneven Voronoi edge). A cube model is a skin with nothing inside, so each piece
also gets its faces again turned inward, <thick> map units in, to read as a plate from both sides. Each piece is turned
so its average outward side faces up and stood on z = 0: with pitch and roll at 0 it lies flat on the floor, outside up.
Writes <name>_<k>.md3 (k from 0) and <name>_chunks.json: per piece where its middle sat in the whole model (the spawn
offset) and which way it faced out (the throw direction).
"""
import json
import math
import os
import random
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "kit"))
from gz_md3 import write_md3  # noqa: E402


def read_md3(path):
    """Frame 0 of every surface: list of triangles, each [(pos, normal, uv) x 3]."""
    b = open(path, "rb").read()
    nsurf, ofs_surf = struct.unpack("<i", b[84:88])[0], struct.unpack("<i", b[100:104])[0]
    tris, o = [], ofs_surf
    for _ in range(nsurf):
        (nverts, ntris, ofs_tris, _shd, ofs_st, ofs_xyz, end) = struct.unpack("<7i", b[o + 80:o + 108])
        st = [struct.unpack("<2f", b[o + ofs_st + 8 * v:o + ofs_st + 8 * v + 8]) for v in range(nverts)]
        vs = []
        for v in range(nverts):
            x, y, z, n = struct.unpack("<3hH", b[o + ofs_xyz + 8 * v:o + ofs_xyz + 8 * v + 8])
            lat, lng = ((n >> 8) & 255) * 2 * math.pi / 255, (n & 255) * 2 * math.pi / 255
            vs.append(((x / 64, y / 64, z / 64), (math.cos(lat) * math.sin(lng), math.sin(lat) * math.sin(lng), math.cos(lng))))
        for t in range(ntris):
            a = struct.unpack("<3i", b[o + ofs_tris + 12 * t:o + ofs_tris + 12 * t + 12])
            tris.append([(vs[i][0], vs[i][1], (st[i][0], 1.0 - st[i][1])) for i in a])
        o += end
    return tris


def centroid(tri):
    return tuple(sum(p[0][k] for p in tri) / 3 for k in range(3))


def face_normal(tri):
    (a, b, c) = (p[0] for p in tri)
    u = [b[k] - a[k] for k in range(3)]
    v = [c[k] - a[k] for k in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    L = math.sqrt(sum(x * x for x in n)) or 1.0
    return tuple(x / L for x in n)


def rot_to_up(n):
    """3x3 matrix turning direction n onto +z (Rodrigues)."""
    nx, ny, nz = n
    L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    nx, ny, nz = nx / L, ny / L, nz / L
    ax, ay = ny, -nx                       # axis = n x z
    s = math.sqrt(ax * ax + ay * ay)
    c = nz
    if s < 1e-6:
        return [[1, 0, 0], [0, 1, 0], [0, 0, 1]] if c > 0 else [[1, 0, 0], [0, -1, 0], [0, 0, -1]]
    ax, ay = ax / s, ay / s
    C = 1 - c
    return [[c + ax * ax * C, ax * ay * C, ay * s],
            [ay * ax * C, c + ay * ay * C, -ax * s],
            [-ay * s, ax * s, c]]


def apply(m, p):
    return tuple(m[r][0] * p[0] + m[r][1] * p[1] + m[r][2] * p[2] for r in range(3))


def cut(md3, outdir, name, pieces=10, seed=1, thick=0.8):
    tris = read_md3(md3)
    rnd = random.Random(seed)
    # pair the two triangles of each cube face so a face is never split between pieces
    faces, i = [], 0
    while i < len(tris):
        if i + 1 < len(tris) and len({p[0] for p in tris[i]} & {p[0] for p in tris[i + 1]}) == 2:
            faces.append([tris[i], tris[i + 1]]); i += 2
        else:
            faces.append([tris[i]]); i += 1
    cents = [tuple(sum(centroid(t)[k] for t in f) / len(f) for k in range(3)) for f in faces]
    mid = tuple(sum(c[k] for c in cents) / len(cents) for k in range(3))
    # farthest-point seeds, nudged so the cut lines wander
    seeds = [cents[rnd.randrange(len(cents))]]
    d = [sum((c[k] - seeds[0][k]) ** 2 for k in range(3)) for c in cents]
    while len(seeds) < pieces:
        j = max(range(len(cents)), key=lambda q: d[q] * (0.7 + 0.6 * rnd.random()))
        seeds.append(cents[j])
        d = [min(d[q], sum((cents[q][k] - cents[j][k]) ** 2 for k in range(3))) for q in range(len(cents))]
    wob = [(rnd.uniform(0.8, 1.25), rnd.uniform(0.8, 1.25), rnd.uniform(0.8, 1.25)) for _ in seeds]
    groups = [[] for _ in seeds]
    for f, c in zip(faces, cents):
        k = min(range(len(seeds)), key=lambda s: sum(((c[q] - seeds[s][q]) * wob[s][q]) ** 2 for q in range(3)))
        groups[k].append(f)
    os.makedirs(outdir, exist_ok=True)
    info = []
    for k, g in enumerate(gr for gr in groups if gr):
        tl = [t for f in g for t in f]
        c = tuple(sum(centroid(t)[q] for t in tl) / len(tl) for q in range(3))
        n = [sum(face_normal(t)[q] for t in tl) for q in range(3)]
        if math.sqrt(sum(x * x for x in n)) < 1e-3:        # a closed lump: use the way out from the middle
            n = [c[q] - mid[q] for q in range(3)]
        m = rot_to_up(n)
        verts, uvs, out_tris = [], [], []
        for t in tl:
            fn = face_normal(t)
            for side in (1, -1):                           # outside, then the same face turned in, set back by thick
                corners = t if side == 1 else [t[0], t[2], t[1]]
                base = len(verts)
                for p, _nrm, uv in corners:
                    q = [p[a] - c[a] - (0 if side == 1 else thick * fn[a]) for a in range(3)]
                    verts.append((apply(m, q), apply(m, tuple(side * x for x in fn))))
                    uvs.append(uv)
                out_tris.append((base, base + 1, base + 2))
        zmin = min(v[0][2] for v in verts)
        verts = [((p[0], p[1], p[2] - zmin), nr) for p, nr in verts]
        write_md3(os.path.join(outdir, "%s_%d.md3" % (name, k)), "%s_%d" % (name, k), [verts], (out_tris, uvs),
                  "%s_skin.png" % name)
        L = math.sqrt(sum(x * x for x in n)) or 1.0
        info.append({"k": k, "middle": [round(x, 2) for x in c], "out": [round(x / L, 3) for x in n], "faces": len(g)})
    json.dump(info, open(os.path.join(outdir, name + "_chunks.json"), "w"), indent=1)
    return info


if __name__ == "__main__":
    a = sys.argv[1:]
    thick = 0.8
    if "--thick" in a:
        i = a.index("--thick"); thick = float(a[i + 1]); del a[i:i + 2]
    info = cut(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else 10, int(a[4]) if len(a) > 4 else 1, thick)
    print(len(info), "pieces:", [i["faces"] for i in info])


# ---- the game side: one ZScript class per look, its pieces as frames A, B, C ... of one sprite ----------------------
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def game_parts(base, sprite, looks, path, gravity=0.7, bounce=0.4, life=700, hspeed=(4, 9), vspeed=(4, 11)):
    """looks: [(look, chunk dir, chunk name, skin file in the pack)]. Returns (zscript, modeldef lines, files,
    spawn function text). The spawn function, `void Spawn<base>(Actor t, string look)`, goes into an event handler:
    it throws every piece of that look out from where it sat in the whole model, turned with the actor."""
    zs = ["""
// Pieces a prop breaks into (world/cube_chunks.py): they tumble through the air, bounce a few times, then lie flat.
class %s : Actor
{
	int piece;
	double spinp, spinr, spina;
	Default
	{
		Radius 2; Height 2; Speed 0; Damage 0;
		Projectile;
		-NOGRAVITY
		Gravity %.2f;
		BounceType "Doom"; BounceFactor %.2f; WallBounceFactor %.2f; BounceCount 4;
		-BOUNCEAUTOOFF
		+THRUACTORS +DONTSPLASH +NOTELEPORT +BLOODLESSIMPACT +NODAMAGETHRUST
	}
	States
	{
	Spawn:
		%s A 0 NoDelay { spinp = frandom(-24, 24); spinr = frandom(-24, 24); spina = frandom(-14, 14); }
	Fly:
		%s A 1 { frame = piece; pitch += spinp; roll += spinr; angle += spina; }
		Loop;
	Death:     // a piece that stopped against a wall drops to the floor
		%s A 0 { frame = piece; pitch = 0; roll = 0; bMissile = false; vel.x = 0; vel.y = 0; }
		"####" "#" %d;
		"####" "#" 2 A_FadeOut(0.05);
		Wait;
	}
}""" % (base, gravity, bounce, bounce, sprite, sprite, sprite, life)]
    modeldef, files, tables, branches = [], [], [], []
    for look, cdir, name, skin in looks:
        info = json.load(open(os.path.join(cdir, name + "_chunks.json")))
        cls = "%s_%s" % (base, look)
        zs.append("class %s : %s {}" % (cls, base))
        for i in info:
            L = LETTERS[i["k"]]
            modeldef += ["Model %s" % cls, "{", '   Path "%s"' % path, '   Model 0 "%s_%d.md3"' % (name, i["k"]),
                         '   Skin 0 "%s"' % skin, "   Scale 1.0 1.0 1.0", "   USEACTORPITCH", "   USEACTORROLL",
                         "   FrameIndex %s %s 0 0" % (sprite, L), "}", ""]
            files.append((os.path.join(cdir, "%s_%d.md3" % (name, i["k"])), "%s/%s_%d.md3" % (path, name, i["k"])))
        flat = ", ".join("%.2f, %.2f, %.2f" % tuple(i["middle"]) for i in info)
        tables.append("\t\tstatic const double at_%s[] = { %s };" % (look, flat))
        branches.append('\t\tif (look == "%s") { for (int k = 0; k < %d; k++) Throw%s(t, "%s", k, at_%s[3 * k], at_%s[3 * k + 1], at_%s[3 * k + 2]); return; }'
                        % (look, len(info), base, cls, look, look, look))
    spawn = """
	void Throw%s(Actor t, string cls, int k, double x, double y, double z)
	{
		double c = cos(t.angle), s = sin(t.angle);
		vector3 at = t.pos + (x * c - y * s, x * s + y * c, z);
		let p = %s(Actor.Spawn(cls, at, NO_REPLACE));
		if (!p) { Console.Printf("chunk: no %%s", cls); return; }
		p.piece = k;
		p.angle = t.angle + frandom(-40, 40);
		double dir = atan2(x * s + y * c, x * c - y * s) + frandom(-25, 25);
		double h = frandom(%d, %d);
		p.vel = (h * cos(dir), h * sin(dir), frandom(%d, %d));
	}

	void Spawn%s(Actor t, string look)
	{
%s
%s
	}
""" % (base, base, hspeed[0], hspeed[1], vspeed[0], vspeed[1], base, "\n".join(tables), "\n".join(branches))
    return "\n".join(zs) + "\n", modeldef, files, spawn


def tiny_png():
    import zlib

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\x00\x00\x00\x00")) + chunk(b"IEND", b""))
