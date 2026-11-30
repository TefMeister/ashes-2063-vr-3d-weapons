"""Read an Ashes 2063 map out of the game's own pack (read-only) and list what a room is made of.

mapread.py MAP01            -> map format, the player start, every wall and floor picture the map uses
mapread.py MAP01 --room     -> only the pictures of the sector the player starts in and the sectors touching it

Nothing is written into the game folder. Used by the cube-world first look (2026-11-30).
"""
import io
import os
import struct
import sys
import zipfile

GAME = r"C:\NonSteam\Ashes 2063 VR\Resources"
PK3 = os.path.join(GAME, "Ashes2063Enriched2_23.pk3")


def wad_lumps(data):
    ident, n, off = struct.unpack_from("<4sii", data, 0)
    out = []
    for i in range(n):
        lo, sz, name = struct.unpack_from("<ii8s", data, off + 16 * i)
        out.append((name.rstrip(b"\0").decode("ascii", "replace"), data[lo:lo + sz]))
    return out


def name8(b):
    return b.rstrip(b"\0").decode("ascii", "replace").upper()


def udmf_blocks(text):
    import re
    text = re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.S)
    for m in re.finditer(r"(\w+)\s*\{([^}]*)\}", text):
        kv = {}
        for k, v in re.findall(r"(\w+)\s*=\s*(\"[^\"]*\"|[^;]+);", m.group(2)):
            v = v.strip()
            if v.startswith('"'):
                kv[k.lower()] = v[1:-1]
            else:
                try:
                    kv[k.lower()] = float(v) if "." in v else int(v)
                except ValueError:
                    kv[k.lower()] = v
        yield m.group(1).lower(), kv


def read_udmf(text):
    verts, lines, sides, sectors, things = [], [], [], [], []
    for kind, kv in udmf_blocks(text):
        if kind == "vertex":
            verts.append((kv["x"], kv["y"]))
        elif kind == "linedef":
            lines.append((kv["v1"], kv["v2"], 0, kv.get("sidefront", -1), kv.get("sideback", -1)))
        elif kind == "sidedef":
            sides.append((kv.get("texturetop", "-").upper(), kv.get("texturebottom", "-").upper(),
                          kv.get("texturemiddle", "-").upper(), kv["sector"]))
        elif kind == "sector":
            sectors.append((kv.get("heightfloor", 0), kv.get("heightceiling", 0), kv.get("texturefloor", "-").upper(),
                            kv.get("textureceiling", "-").upper(), kv.get("lightlevel", 160)))
        elif kind == "thing":
            things.append((kv["x"], kv["y"], kv.get("angle", 0), kv["type"]))
    return dict(hexen=True, lines=lines, sides=sides, sectors=sectors, verts=verts, things=things)


def read_map(mapname):
    z = zipfile.ZipFile(PK3)
    data = z.read(f"maps/{mapname}.wad")
    lumps = dict(wad_lumps(data))
    if "TEXTMAP" in lumps:
        return read_udmf(lumps["TEXTMAP"].decode("latin-1"))
    hexen = "BEHAVIOR" in lumps
    ls = 16 if hexen else 14
    lines = []
    for i in range(len(lumps["LINEDEFS"]) // ls):
        b = lumps["LINEDEFS"][i * ls:(i + 1) * ls]
        v1, v2, flags = struct.unpack_from("<hhh", b, 0)
        s1, s2 = struct.unpack_from("<hh", b, ls - 4)
        lines.append((v1, v2, flags, s1, s2))
    sides = []
    for i in range(len(lumps["SIDEDEFS"]) // 30):
        b = lumps["SIDEDEFS"][i * 30:(i + 1) * 30]
        xo, yo = struct.unpack_from("<hh", b, 0)
        up, lo, mid = name8(b[4:12]), name8(b[12:20]), name8(b[20:28])
        sec = struct.unpack_from("<h", b, 28)[0]
        sides.append((up, lo, mid, sec))
    sectors = []
    for i in range(len(lumps["SECTORS"]) // 26):
        b = lumps["SECTORS"][i * 26:(i + 1) * 26]
        fh, ch = struct.unpack_from("<hh", b, 0)
        sectors.append((fh, ch, name8(b[4:12]), name8(b[12:20]), struct.unpack_from("<h", b, 20)[0]))
    verts = [struct.unpack_from("<hh", lumps["VERTEXES"], 4 * i) for i in range(len(lumps["VERTEXES"]) // 4)]
    ts = 20 if hexen else 10
    things = []
    for i in range(len(lumps["THINGS"]) // ts):
        b = lumps["THINGS"][i * ts:(i + 1) * ts]
        if hexen:
            x, y, _, ang, typ = struct.unpack_from("<hhhhh", b, 2)
        else:
            x, y, ang, typ = struct.unpack_from("<hhhh", b, 0)
        things.append((x, y, ang, typ))
    return dict(hexen=hexen, lines=lines, sides=sides, sectors=sectors, verts=verts, things=things)


def sector_at(m, x, y):
    """Point-in-sector by ray casting over each sector's lines (good enough for a start spot)."""
    best = None
    for si in range(len(m["sectors"])):
        inside = False
        for v1, v2, _, s1, s2 in m["lines"]:
            secs = {m["sides"][s][3] for s in (s1, s2) if s >= 0}
            if si not in secs or len(secs) == 2:
                continue
            (x1, y1), (x2, y2) = m["verts"][v1], m["verts"][v2]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                inside = not inside
        if inside:
            best = si
    return best


def main():
    mapname = sys.argv[1] if len(sys.argv) > 1 else "MAP01"
    m = read_map(mapname)
    start = next((t for t in m["things"] if t[3] == 1), None)
    print(f"{mapname}: {'Hexen' if m['hexen'] else 'Doom'} format, {len(m['lines'])} lines, "
          f"{len(m['sectors'])} sectors, player start {start}")
    secs = None
    if "--room" in sys.argv and start:
        s0 = sector_at(m, start[0], start[1])
        secs = {s0}
        for v1, v2, _, s1, s2 in m["lines"]:
            ss = {m["sides"][s][3] for s in (s1, s2) if s >= 0}
            if s0 in ss:
                secs |= ss
        print("start sector", s0, "with neighbours", sorted(secs))
    walls, flats = {}, {}
    for v1, v2, _, s1, s2 in m["lines"]:
        for s in (s1, s2):
            if s < 0:
                continue
            up, lo, mid, sec = m["sides"][s]
            if secs is not None and sec not in secs:
                continue
            for t in (up, lo, mid):
                if t and t != "-":
                    walls[t] = walls.get(t, 0) + 1
    for i, (fh, ch, f, c, light) in enumerate(m["sectors"]):
        if secs is not None and i not in secs:
            continue
        for t in (f, c):
            flats[t] = flats.get(t, 0) + 1
    print("walls:", sorted(walls.items(), key=lambda kv: -kv[1]))
    print("floors/ceilings:", sorted(flats.items(), key=lambda kv: -kv[1]))


if __name__ == "__main__":
    main()
