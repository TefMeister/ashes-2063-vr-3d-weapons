"""Clean-up of a cube model's cells before the cubes are built (Tefa 2026-12-15: "when converting things to Voxels,
please remove all the loose cubes around models, new and previous ones too, and fill in any holes and cavities that
shouldn't be there, based on the reference image").

Works on the set of whole cells (i, j, k) that a cube builder (world/cube_prop.py, enemies/cube_enemy.py) has decided
are solid, with i = x (left-right), j = y (front-back, the front is -y), k = z (up). Plain Python, no bpy.
  1. LOOSE BITS: cells in groups (touching by a face, edge or corner) smaller than LOOSE_SHARE of the biggest group are
     taken away: TRELLIS.2 leaves crumbs round a model, and thin bits that came loose float beside it.
  2. HOLES SEEN FROM THE FRONT, checked against the reference picture: an opening right through the model (empty in the
     front view, closed in on every side by the model) is filled when the picture shows the object there, and left
     open when the picture shows background (the gap between an arm and the body, a trigger guard). The picture is
     only trusted when its outline matches the model's front view (MATCH_MIN, overlap of the two outlines); otherwise
     only small openings (SMALL_HOLE cells) are filled.
  3. HOLES SEEN FROM THE SIDE AND FROM ABOVE: no picture shows those, so only small openings are filled.
  4. CAVITIES: empty cells shut inside the model (no way out to the open air) are filled.
A filled opening takes the depth of the model round it (the median front and back of the columns at its edge).
clean() returns the new cell set and the cells added; the builder colours added cells like any other cell."""

LOOSE_SHARE = 0.03       # a group of cells smaller than this share of the biggest group is a loose bit
SMALL_HOLE = 6           # an opening of at most this many cells (in its view) is filled without the picture's word
BLIND_DEPTH = 4          # ... and only if the model round it is at most this many cells deep there
MATCH_MIN = 0.72         # the picture is trusted when its outline and the model's front outline overlap this much
PIC_OBJECT_SHARE = 0.5   # an opening is filled when at least this share of its picture pixels are the object

N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
N26 = tuple((a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0))
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _groups(cells):
    left, out = set(cells), []
    while left:
        seed = left.pop(); grp = [seed]; stack = [seed]
        while stack:
            c = stack.pop()
            for d in N26:
                n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                if n in left:
                    left.remove(n); grp.append(n); stack.append(n)
        out.append(grp)
    return out


def drop_loose(cells):
    gs = _groups(cells)
    if not gs:
        return set(cells), 0
    big = max(len(g) for g in gs)
    keep = set()
    for g in gs:
        if len(g) >= LOOSE_SHARE * big:
            keep.update(g)
    return keep, len(cells) - len(keep)


def picture_mask(path, cols=None):
    """The reference picture's object pixels (anything not the pure white that prep_square.py floods the background to),
    cropped to the object; returns (rows, w, h) with rows[y][x] True for object, y = 0 at the top."""
    try:
        from PIL import Image
        im = Image.open(path).convert("RGB")
        w, h = im.size
        px = im.load()
        m = [[min(px[x, y]) < 250 for x in range(w)] for y in range(h)]
    except ImportError:          # inside Blender (no PIL): its own image loader, rows bottom-up, values 0..1
        import bpy
        im = bpy.data.images.load(path)
        w, h = im.size
        p = list(im.pixels[:])
        bpy.data.images.remove(im)
        m = [[min(p[((h - 1 - y) * w + x) * 4:((h - 1 - y) * w + x) * 4 + 3]) < 250 / 255 for x in range(w)] for y in range(h)]
    ys = [y for y in range(h) if any(m[y])]
    xs = [x for x in range(w) if any(m[y][x] for y in ys)]
    if not ys:
        return None
    y0, y1, x0, x1 = ys[0], ys[-1], xs[0], xs[-1]
    rows = [r[x0:x1 + 1] for r in m[y0:y1 + 1]]
    return rows, x1 - x0 + 1, y1 - y0 + 1


def _pic_at(mask, u, v):
    """u 0..1 left to right in the picture, v 0..1 bottom to top."""
    rows, w, h = mask
    x = min(w - 1, max(0, int(u * w)))
    y = min(h - 1, max(0, int((1 - v) * h)))
    return rows[y][x]


def _front_match(cells, mask, i0, i1, k0, k1):
    """Overlap of the model's front outline and the picture's outline, both on the model's front grid."""
    proj = {(c[0], c[2]) for c in cells}
    both = either = 0
    for i in range(i0, i1 + 1):
        for k in range(k0, k1 + 1):
            p = _pic_at(mask, (i - i0 + 0.5) / (i1 - i0 + 1), (k - k0 + 0.5) / (k1 - k0 + 1))
            m = (i, k) in proj
            both += p and m
            either += p or m
    return both / max(1, either)


def fill_openings(cells, depth_axis, mask=None):
    """Openings right through the model along depth_axis (0 = x, 1 = y, 2 = z). Returns the cells added."""
    a, b = [ax for ax in (0, 1, 2) if ax != depth_axis]
    cols = {}
    for c in cells:
        key = (c[a], c[b])
        lo, hi = cols.get(key, (c[depth_axis], c[depth_axis]))
        cols[key] = (min(lo, c[depth_axis]), max(hi, c[depth_axis]))
    if not cols:
        return set(), 0, None
    A0, A1 = min(k[0] for k in cols), max(k[0] for k in cols)
    B0, B1 = min(k[1] for k in cols), max(k[1] for k in cols)
    match = None
    if mask is not None and depth_axis == 1:
        match = _front_match(cells, mask, A0, A1, B0, B1)
        if match < MATCH_MIN:
            mask = None
    # empty places in the view that the open air outside the outline cannot reach
    outside, stack = set(), []
    for x in range(A0 - 1, A1 + 2):
        for y in range(B0 - 1, B1 + 2):
            if (x in (A0 - 1, A1 + 1) or y in (B0 - 1, B1 + 1)):
                outside.add((x, y)); stack.append((x, y))
    while stack:
        x, y = stack.pop()
        for dx, dy in N4:
            n = (x + dx, y + dy)
            if A0 - 1 <= n[0] <= A1 + 1 and B0 - 1 <= n[1] <= B1 + 1 and n not in outside and n not in cols:
                outside.add(n); stack.append(n)
    holes = {(x, y) for x in range(A0, A1 + 1) for y in range(B0, B1 + 1) if (x, y) not in cols and (x, y) not in outside}
    added, regions = set(), 0
    while holes:
        seed = holes.pop(); reg = [seed]; stack = [seed]
        while stack:
            x, y = stack.pop()
            for dx, dy in N4:
                n = (x + dx, y + dy)
                if n in holes:
                    holes.remove(n); reg.append(n); stack.append(n)
        if mask is not None:
            obj = sum(_pic_at(mask, (x - A0 + 0.5) / (A1 - A0 + 1), (y - B0 + 0.5) / (B1 - B0 + 1)) for x, y in reg)
            fill = obj >= PIC_OBJECT_SHARE * len(reg)
        else:
            fill = len(reg) <= SMALL_HOLE
        if not fill:
            continue
        rs = set(reg)
        edge = {(x + dx, y + dy) for x, y in reg for dx, dy in N4 if (x + dx, y + dy) not in rs and (x + dx, y + dy) in cols}
        los = sorted(cols[e][0] for e in edge); his = sorted(cols[e][1] for e in edge)
        lo, hi = los[len(los) // 2], his[len(his) // 2]
        if mask is None and hi - lo + 1 > BLIND_DEPTH:
            continue             # without the picture's word only a hole through a thin wall is filled (2026-12-15: a
                                 # gap seen from above on the thin Haunt filled head to foot, a line through the body)
        for x, y in reg:
            for d in range(lo, hi + 1):
                c = [0, 0, 0]; c[a], c[b], c[depth_axis] = x, y, d
                added.add(tuple(c))
        regions += 1
    return added, regions, match


def fill_cavities(cells):
    """Empty cells shut inside the model."""
    if not cells:
        return set()
    lo = [min(c[n] for c in cells) - 1 for n in range(3)]
    hi = [max(c[n] for c in cells) + 1 for n in range(3)]
    start = tuple(lo)
    air, stack = {start}, [start]
    while stack:
        c = stack.pop()
        for d in N6:
            n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if all(lo[t] <= n[t] <= hi[t] for t in range(3)) and n not in air and n not in cells:
                air.add(n); stack.append(n)
    return {(i, j, k) for i in range(lo[0], hi[0] + 1) for j in range(lo[1], hi[1] + 1) for k in range(lo[2], hi[2] + 1)
            if (i, j, k) not in cells and (i, j, k) not in air}


def clean(cells, picture=None, log=print, name=""):
    cells = set(cells)
    n0 = len(cells)
    cells, loose = drop_loose(cells)
    mask = picture_mask(picture) if picture else None
    added = set()
    front, fr, match = fill_openings(cells, 1, mask)
    cells |= front; added |= front
    side, sr, _ = fill_openings(cells, 0, None)
    cells |= side; added |= side
    top, tr, _ = fill_openings(cells, 2, None)
    cells |= top; added |= top
    cav = fill_cavities(cells)
    cells |= cav; added |= cav
    cells, loose2 = drop_loose(cells)
    added &= cells
    log(f"cube_clean {name}: {n0} cells; loose cells taken away {loose + loose2}; openings filled front {fr} "
        f"(picture match {'none' if match is None else round(match, 2)}{', not trusted' if match is not None and match < MATCH_MIN else ''}), "
        f"side {sr}, top {tr}; cavity cells filled {len(cav)}; cells added {len(added)}; now {len(cells)}")
    return cells, added
