"""Colours from a front reference picture onto a rigged body's REST pose (cube_thug.py; 2026-12-15).

Tefa 2026-12-15, after the with/without-picture test sheets: "all models need to be done this way ... the attention to
detail is much better in WITH images". cube_enemy.py paints TRELLIS.2 models from the very picture they were made
from, stretching each picture row over the model's width at that height. The Vulture thugs are Meshy bodies in an
A-pose, and their pictures (the game's own sprites) show them holding a gun across the chest, so a row stretch would
squeeze the torso between the outstretched arms. Here the picture is laid on with ONE scale (from the height; the
game's sprites are drawn for pixels 1.2 times taller than wide, ASPECT) and centred on the head: what the picture
shows where the body is, the body takes; where it shows background (arms held out in the A-pose), the texture paints.

Used on a posed surface point by mapping it back to the rest pose (the same face, the same barycentric spot), so the
paint sticks to the body through every move. Needs bpy/mathutils (runs inside Blender)."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASPECT = 1.2              # a Doom sprite's pixel is shown 1.2 times taller than wide: across, more pixels per metre
EDGE_IN = 4               # outline pixels are half background: read this many pixels inside
FRONT_TOL_M = 0.02        # a spot this close behind the front-most surface counts as seen
SLOPE_STEP_M = 0.02       # sideways step for the slope test
MAX_SLOPE = 2.5           # depth change per sideways step above this: the side is too edge-on for a front picture
HEAD_TOP_SHARE = 0.10     # the top 10 % of the body (and of the picture's object) is the head, for centring
GRID = 48                 # the outline fit, on a 48 x 48 grid


class FrontPicture:
    def __init__(self, path, rest_bm, height_m, dim=None):
        im = bpy.data.images.load(path)
        self.w, self.h = im.size
        px = list(im.pixels[:])
        bpy.data.images.remove(im)
        self.px = [tuple(px[i:i + 3]) for i in range(0, len(px), 4)]          # Blender rows: y = 0 at the bottom
        self.dimmed = 0
        if dim:
            import signal_dim
            self.px, self.dimmed = signal_dim.dim_list(self.px, dim)
        self.height = height_m
        obj = [[self._is_obj_raw(x, y) for x in range(self.w)] for y in range(self.h)]
        self.obj = obj
        ys = [y for y in range(self.h) if any(obj[y])]
        self.ylo, self.yhi = min(ys), max(ys)
        self.ppm_v = (self.yhi - self.ylo) / height_m                      # picture pixels per metre, up
        self.ppm_h = self.ppm_v * ASPECT                                    # and across
        top = [y for y in ys if y > self.yhi - HEAD_TOP_SHARE * (self.yhi - self.ylo)]
        mids = []
        for y in top:
            xs = [x for x in range(self.w) if obj[y][x]]
            mids.append((xs[0] + xs[-1]) / 2)
        self.pic_mid = sum(mids) / len(mids)
        rest_bm.verts.ensure_lookup_table(); rest_bm.faces.ensure_lookup_table()
        self.rest = rest_bm
        self.tree = BVHTree.FromBMesh(rest_bm)
        hv = [v.co.x for v in rest_bm.verts if v.co.z > height_m * (1 - HEAD_TOP_SHARE)]
        self.head_x = sum(hv) / len(hv)
        self.match = self._fit()
        self.stats = {"picture": 0, "texture": 0}

    def _is_obj_raw(self, x, y):
        return min(self.px[y * self.w + x]) < 250 / 255

    def _obj(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.obj[y][x]

    def to_pixel(self, loc):
        return (int(round(self.pic_mid + (loc.x - self.head_x) * self.ppm_h)),
                int(round(self.ylo + loc.z * self.ppm_v)))

    def _fit(self):
        """The rest body's front outline against the picture's object, on a grid, one cell of give (cube_enemy's
        measure). A-pose arms held out where the picture holds a gun count against it."""
        cw, ch = max(1, self.w // GRID), max(1, self.h // GRID)
        model = set()
        for v in self.rest.verts:
            x, y = self.to_pixel(v.co)
            model.add((x // cw, y // ch))
        pic = {(x // cw, y // ch) for y in range(0, self.h, 2) for x in range(0, self.w, 2) if self.obj[y][x]}
        grow = lambda g: {(a + dx, b + dy) for a, b in g for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        mg, pg = grow(model), grow(pic)
        return (len(model & pg) + len(pic & mg)) / max(1, len(model) + len(pic))

    def front_seen(self, loc):
        """The front camera (from -y, looking +y) sees this REST-pose spot, and the surface faces it."""
        Y = Vector((0, 1, 0)); X = Vector((1, 0, 0))
        hit = self.tree.ray_cast(loc - Y * 10.0, Y)[0]
        if hit is None or (loc - hit).dot(Y) > FRONT_TOL_M:
            return False
        a = self.tree.ray_cast(loc + X * SLOPE_STEP_M - Y * 10.0, Y)[0]
        b = self.tree.ray_cast(loc - X * SLOPE_STEP_M - Y * 10.0, Y)[0]
        return not (a is None or b is None or abs((a - b).dot(Y)) / (2 * SLOPE_STEP_M) > MAX_SLOPE)

    def colour_at(self, loc):
        """The picture's colour at a REST-pose spot, or None (background, halo, or not seen from the front)."""
        if not self.front_seen(loc):
            return None
        x, y = self.to_pixel(loc)
        if not self._obj(x, y):
            return None
        for _ in range(EDGE_IN):                                  # step away from a nearby outline
            dx = (not self._obj(x + EDGE_IN, y)) - (not self._obj(x - EDGE_IN, y))
            dy = (not self._obj(x, y + EDGE_IN)) - (not self._obj(x, y - EDGE_IN))
            if not dx and not dy:
                break
            x, y = x - dx, y - dy
        if not self._obj(x, y):
            return None
        c = self.px[y * self.w + x]
        if min(c) > 0.86 and max(c) - min(c) < 0.06:              # the backdrop's pale halo, not the body
            return None
        return c

    def debug_image(self, out_png, size=(200, 400)):
        """What the front camera would paint on the rest pose: picture colour, texture (grey) or nothing (white)."""
        W, H = size
        xs = [v.co.x for v in self.rest.verts]
        x0, x1 = min(xs), max(xs)
        span = max(x1 - x0, self.height / 2)
        img = bpy.data.images.new("front_debug", W, H)
        out = [1.0] * (W * H * 4)
        for yy in range(H):
            for xx in range(W):
                p = Vector((x0 + span * xx / W, -10, self.height * yy / H))
                hit = self.tree.ray_cast(p, Vector((0, 1, 0)))[0]
                if hit is None:
                    continue
                c = self.colour_at(hit) or (0.55, 0.55, 0.55)
                out[(yy * W + xx) * 4:(yy * W + xx) * 4 + 4] = [c[0], c[1], c[2], 1.0]
        img.pixels.foreach_set(out); img.filepath_raw = out_png; img.file_format = 'PNG'; img.save()
        bpy.data.images.remove(img)
