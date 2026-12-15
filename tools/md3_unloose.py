"""Take the loose cubes off a finished cube model (.md3), without rebuilding it (Tefa 2026-12-15: "remove all the loose
cubes around models, new and previous ones too"). For older cube models whose build options were never written down
(the 2026-12-13 props, the cube enemies with moves): a rebuild could not be made the same, so the file itself is
cleaned. Holes and cavities need the 3D model and the picture: those wait for a rebuild (kit/cube_clean.py).
How: the triangles are grouped by shared corners on the FIRST frame (corners welded by position, across surfaces);
groups smaller than LOOSE_SHARE of the biggest are dropped from every frame (the same triangles, so moving models do
not flicker). Vertices stay; only the triangle lists shrink.
Usage: python md3_unloose.py <in.md3> <out.md3>        prints "md3_unloose <name>: <dropped> of <n> triangles in <k> loose groups"
       python md3_unloose.py --tree <folder> <outname>  every .md3 in every folder below, into <folder>/<outname>/ beside it"""
import os, sys, struct

LOOSE_SHARE = 0.03
LOOSE_MAX_TRIS = 600     # and never a group this big (about 50 cubes): a real separate part, a held gun, stays


def read(path):
    d = open(path, "rb").read()
    hdr = struct.unpack_from("<4si64s9i", d, 0)   # magic, version, name, flags, frames, tags, surfaces, skins, ofs frames, ofs tags, ofs surfaces, ofs end
    nsurf, ofs_surf = hdr[6], hdr[10]
    surfs, o = [], ofs_surf
    for _ in range(nsurf):
        s = struct.unpack_from("<4s64siiiiiiiiii", d, o)
        _, name, flags, nfr, nsh, nv, nt, ot, osh, ost, oxyz, oend = s
        tris = [struct.unpack_from("<3i", d, o + ot + 12 * i) for i in range(nt)]
        surfs.append(dict(start=o, nv=nv, nt=nt, nfr=nfr, ot=ot, oend=oend, tris=tris, oxyz=oxyz))
        o += oend
    return d, hdr, surfs


def frame0_pos(d, s, v):
    x, y, z, _ = struct.unpack_from("<4h", d, s["start"] + s["oxyz"] + 8 * v)
    return (x, y, z)


def clean(inp, outp):
    d, hdr, surfs = read(inp)
    # union-find over (surface, triangle) through welded corner positions
    parent = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    owner = {}
    for si, s in enumerate(surfs):
        for ti, t in enumerate(s["tris"]):
            key = (si, ti)
            parent[key] = key
            for v in t:
                p = frame0_pos(d, s, v)
                if p in owner:
                    union(key, owner[p])
                else:
                    owner[p] = key
    size = {}
    for k in parent:
        r = find(k)
        size[r] = size.get(r, 0) + 1
    big = max(size.values()) if size else 0
    drop = {r for r, n in size.items() if n < LOOSE_SHARE * big and n < LOOSE_MAX_TRIS}
    out = bytearray(d[:hdr[10]])
    dropped = 0
    for si, s in enumerate(surfs):
        keep = [t for ti, t in enumerate(s["tris"]) if find((si, ti)) not in drop]
        dropped += s["nt"] - len(keep)
        blk = bytearray(d[s["start"]:s["start"] + s["oend"]])
        hdr_s = list(struct.unpack_from("<4s64siiiiiiiiii", blk, 0))
        old_tri_bytes = 12 * s["nt"]
        new_tri = b"".join(struct.pack("<3i", *t) for t in keep)
        delta = len(new_tri) - old_tri_bytes
        ot = s["ot"]
        blk = blk[:ot] + new_tri + blk[ot + old_tri_bytes:]
        # offsets after the triangle block move by delta
        _, name, flags, nfr, nsh, nv, nt, ot_, osh, ost, oxyz, oend = hdr_s
        fix = lambda off: off + delta if off > ot_ else off
        struct.pack_into("<4s64siiiiiiiiii", blk, 0, b"IDP3", name, flags, nfr, nsh, nv, len(keep), ot_, fix(osh),
                         fix(ost), fix(oxyz), oend + delta)
        out += blk
    # file header: eof offset
    h = list(hdr)
    h[11] = len(out)
    struct.pack_into("<4si64s9i", out, 0, *h)
    os.makedirs(os.path.dirname(os.path.abspath(outp)), exist_ok=True)
    open(outp, "wb").write(out)
    total = sum(s["nt"] for s in surfs)
    print(f"md3_unloose {os.path.basename(inp)}: {dropped} of {total} triangles in {len(drop)} loose groups", flush=True)
    return dropped


if __name__ == "__main__":
    if sys.argv[1] == "--tree":
        root, outname = sys.argv[2], sys.argv[3]
        for dpath, dirs, fs in os.walk(root):
            if outname in dpath or "old" in os.path.basename(dpath).lower():
                continue
            for f in fs:
                if f.lower().endswith(".md3"):
                    o = os.path.join(dpath, outname, f)
                    if not os.path.exists(o):
                        clean(os.path.join(dpath, f), o)
    else:
        clean(sys.argv[1], sys.argv[2])
