"""Merge an .md3's surfaces so the game can load it (2026-12-15). GZDoom reads at most 32 surfaces per MD3
(MD3_MAX_SURFACES, src/common/models/model.h); more hung the load once (2026-11-29, the mixed-cube thugs). The
overnight Major Meltdown trucks came out with 43, 56 and 76. Neighbouring surfaces are joined into one (they all use
the same skin), so the model looks exactly the same: same triangles, same corners, same frames, nothing rebuilt.
The engine indexes with 32-bit numbers, so a bigger surface is fine (cube_thug.py, MAX_SURFACE_VERTS).

    python md3_merge.py <in.md3> <out.md3> [max surfaces, default 32]
Writes <out>_surfaces.txt (the new count, as cube_enemy.py does) beside the output; copies <in>_skin.png if present."""
import math
import os
import shutil
import struct
import sys

SURF_HDR = "<4s64siiiiiiiiii"          # ident, name, flags, frames, shaders, verts, tris, ofs tris, shaders, st, xyz, end
SURF_HDR_SIZE = struct.calcsize(SURF_HDR)
FILE_HDR = "<4si64s9i"


def read(path):
    d = open(path, "rb").read()
    hdr = list(struct.unpack_from(FILE_HDR, d, 0))
    nsurf, ofs_surf = hdr[6], hdr[10]
    surfs, o = [], ofs_surf
    for _ in range(nsurf):
        _, name, flags, nfr, nsh, nv, nt, ot, osh, ost, oxyz, oend = struct.unpack_from(SURF_HDR, d, o)
        surfs.append(dict(name=name, flags=flags, nfr=nfr, nv=nv, nt=nt,
                          tris=d[o + ot:o + ot + 12 * nt], shaders=d[o + osh:o + osh + 68 * nsh], nsh=nsh,
                          st=d[o + ost:o + ost + 8 * nv], xyz=d[o + oxyz:o + oxyz + 8 * nv * nfr]))
        o += oend
    return d, hdr, surfs


def merge_group(group):
    first = group[0]
    nfr = first["nfr"]
    tris, st, base = bytearray(), bytearray(), 0
    for s in group:
        assert s["nfr"] == nfr
        for i in range(s["nt"]):
            a, b, c = struct.unpack_from("<3i", s["tris"], 12 * i)
            tris += struct.pack("<3i", a + base, b + base, c + base)
        st += s["st"]
        base += s["nv"]
    xyz = bytearray()
    for f in range(nfr):                 # frame by frame: every surface's corners of that frame, in surface order
        for s in group:
            xyz += s["xyz"][8 * s["nv"] * f:8 * s["nv"] * (f + 1)]
    nt = len(tris) // 12
    osh = SURF_HDR_SIZE
    ot = osh + len(first["shaders"])
    ost = ot + len(tris)
    oxyz = ost + len(st)
    oend = oxyz + len(xyz)
    head = struct.pack(SURF_HDR, b"IDP3", first["name"], first["flags"], nfr, first["nsh"], base, nt, ot, osh, ost,
                       oxyz, oend)
    return head + first["shaders"] + bytes(tris) + bytes(st) + bytes(xyz)


def merge(inp, outp, max_surf=32):
    d, hdr, surfs = read(inp)
    if len(surfs) <= max_surf:
        groups = [[s] for s in surfs]
    else:
        k = math.ceil(len(surfs) / max_surf)
        groups = [surfs[i:i + k] for i in range(0, len(surfs), k)]
    body = b"".join(merge_group(g) for g in groups)
    ofs_surf = hdr[10]
    out = bytearray(d[:ofs_surf])         # header, frames, tags: unchanged
    out += body
    hdr[6] = len(groups)
    hdr[11] = len(out)
    struct.pack_into(FILE_HDR, out, 0, *hdr)
    os.makedirs(os.path.dirname(os.path.abspath(outp)), exist_ok=True)
    open(outp, "wb").write(out)
    stem_in, stem_out = inp[:-4], outp[:-4]
    open(stem_out + "_surfaces.txt", "w").write(str(len(groups)))
    if os.path.exists(stem_in + "_skin.png") and not os.path.exists(stem_out + "_skin.png"):
        shutil.copy(stem_in + "_skin.png", stem_out + "_skin.png")
    # check: the same triangles and corners as before
    _, _, again = read(outp)
    assert sum(s["nt"] for s in again) == sum(s["nt"] for s in surfs)
    assert sum(s["nv"] for s in again) == sum(s["nv"] for s in surfs)
    print("md3_merge %s: %d surfaces -> %d, %d triangles, biggest surface %d corners" % (
        os.path.basename(inp), len(surfs), len(groups), sum(s["nt"] for s in surfs), max(s["nv"] for s in again)))


if __name__ == "__main__":
    merge(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 32)
