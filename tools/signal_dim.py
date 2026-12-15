"""The signal colours made darker: one recipe for every maker (overnight_make.py on pictures, cube_thug.py on Meshy
textures). Plain Python, no PIL or bpy, so Blender's own Python can import it too.

Signal colours by weapon (Tefa 2026-12-13 / 12-15): shotgun RED, revolver GREEN, 9mm YELLOW, machine pistol ORANGE,
rifle BLUE, crossbow PURPLE, flamethrower WHITE; all darker, settled 2026-12-15 on swatches (Tefa).
Only strong, saturated pixels of that hue (or, for white, bright colourless ones) are toned down; skin and dull parts
stay."""
import colorsys

DIM_HUES = {"yellow": (30, 72), "orange": (12, 34), "blue": (175, 250), "purple": (255, 315), "red": (345, 14), "green": (60, 160)}   # green from 60: lime tops (Ripper Private 2) are green signals
# how much colour strength and brightness each signal colour keeps (2026-12-15 afternoon, Tefa on the swatches: red,
# white, blue, purple and green "darker" (the first 0.55 / 0.80 made pastels: red came out pink); yellow and orange
# darker "looks almost brown, needs to look like dark yellow, same with orange": full strength, more brightness)
# yellow and orange: Tefa picked D from the second swatch (2026-12-15): full strength, brightness 0.78, the hue turned
# 4 degrees towards red (dark yellow 187,144,15; dark orange 191,81,15)
DIM_RECIPE = {"red": (0.9, 0.55, 0), "green": (0.9, 0.55, 0), "blue": (0.9, 0.55, 0), "purple": (0.9, 0.55, 0),
              "yellow": (1.0, 0.78, -4), "orange": (1.0, 0.78, -4)}
DIM_WHITE = 0.62                       # white: brightness only
COLOURS = tuple(DIM_RECIPE) + ("white",)


def dim_rgb(r, g, b, colour):
    """One pixel, 0-1 floats. The darker colour, or None when the pixel is not a strong signal of that colour."""
    if min(r, g, b) >= 254 / 255:
        return None
    hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
    if colour == "white":
        if not (ss < 0.12 and vv > 0.82):
            return None
        vv *= DIM_WHITE
    else:
        lo, hi = DIM_HUES[colour]
        deg = hh * 360
        inside = (lo <= deg <= hi) if lo < hi else (deg >= lo or deg <= hi)
        if not (inside and ss > 0.55 and vv > 0.45):
            return None
        ss = min(1.0, ss * DIM_RECIPE[colour][0]); vv *= DIM_RECIPE[colour][1]
        hh = (hh + DIM_RECIPE[colour][2] / 360.0) % 1.0
    return colorsys.hsv_to_rgb(hh, ss, vv)


def dim_list(pixels, colours):
    """A list of (r, g, b) 0-1 tuples, each signal colour of `colours` made darker. Returns (new list, pixels changed)."""
    out, n = [], 0
    for c in pixels:
        for col in colours:
            d = dim_rgb(c[0], c[1], c[2], col)
            if d is not None:
                c = d; n += 1
                break
        out.append(c)
    return out, n
