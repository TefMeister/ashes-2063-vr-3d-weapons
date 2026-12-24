"""Where the hands close round each Episode 1 gun (2026-12-24, ASH-069). Read off grid.py's pictures, in the gun's own frame:
x right, y up, z BACK, metres.

A hand's line: `at` a point on it (under the middle finger), `lean` how far its thumb end leans forward from straight up (0 = an
upright grip, 90 = a bar along the barrel), `side` its thumb end to the right (degrees-ish), `roll` how far the hand is turned round
the line (0 = palm flat against the side; a long gun's fore-end from below = 70 to 90), `cant` the fingers turned toward the thumb.
`trigger` = the middle of the trigger's front face. `thumb`: over = round to the far side, side = along the near side."""
PACKS = r"D:\Ashes 2063\3D blender\ep1 forge 2026-12-23\pk3\ep1"

ROLLS, REACHES = (0, -14, 14), (0, -0.012)
RIGHT = {"roll": -38, "reach": 0.074, "rolls": (0, 12, 24), "reaches": REACHES, "slides": (0, 0.014, 0.028)}
LEFT_PISTOL = {"roll": 2, "reach": 0.080, "rolls": ROLLS, "reaches": REACHES}      # over the right hand's fingers
UNDER = {"lean": 88, "roll": 62, "cant": 40, "reach": 0.085, "rolls": ROLLS, "reaches": REACHES, "thumb": {"kind": "side"}}     # a long gun's fore-end
AROUND = {"reach": 0.078, "rolls": ROLLS, "reaches": REACHES}                        # a bar or a handle


def hand(kind, at, **more):
    return dict(kind, at=at, **more)


def ahead(x, y, z):
    """A thumb that lies along the gun's side, pointing ahead."""
    return {"kind": "point", "to": (x, y, z), "way": (0, 0.1, -1)}


GUNS = {
    "e1_handgun": {"frame": ("GLKE", "D"), "keep": 1,
                   "r": hand(RIGHT, (0, -0.128, -0.032), lean=17, trigger=(0.008, -0.103, -0.093), slides=(0, 0.012)),
                   "l": hand(LEFT_PISTOL, (0, -0.137, -0.045), lean=40, thumb=ahead(-0.034, -0.088, -0.075))},
    "e1_revolver": {"frame": ("REVF", "A"),
                    "r": hand(RIGHT, (0, -0.116, -0.044), lean=18, trigger=(0.008, -0.090, -0.128)),
                    "l": hand(LEFT_PISTOL, (0, -0.124, -0.058), lean=40, thumb=ahead(-0.030, -0.076, -0.092))},
    "e1_machine_pistol": {"frame": ("INGE", "A"), "keep": 1,
                          "r": hand(RIGHT, (0, -0.100, -0.070), lean=4, trigger=(0.008, -0.054, -0.114)),
                          "l": hand(AROUND, (0, -0.082, -0.182), lean=8, roll=0)},                     # the strap under the muzzle
    "e1_silenced_mp": {"frame": ("I2E2", "C"), "keep": 1,
                       "r": hand(RIGHT, (0, -0.100, -0.070), lean=4, trigger=(0.008, -0.054, -0.114)),
                       "l": hand(UNDER, (0, 0.000, -0.275))},
    "e1_michonne_ultra": {"frame": ("I3E2", "C"), "keep": 1,
                          "r": hand(RIGHT, (0, -0.100, -0.060), lean=9, trigger=(0.008, -0.050, -0.113)),
                          "l": hand(UNDER, (0, 0.005, -0.300))},
    "e1_sawed_off": {"frame": ("SAWD", "A"), "keep": 1,
                     "r": hand(RIGHT, (0, -0.092, -0.044), lean=32, cant=8, cants=(0, 12), trigger=(0.006, -0.084, -0.134)),
                     "l": hand(UNDER, (0, -0.045, -0.262), lean=86)},
    "e1_pump_shotgun": {"frame": ("GRIF", "A"), "rides": ((-0.06, -0.09, -0.62), (0.06, 0.0, -0.42)),       # the pump
                        "r": hand(RIGHT, (0, -0.092, -0.048), lean=48, cant=14, cants=(0, 14), trigger=(0.006, -0.090, -0.146)),
                        "l": hand(UNDER, (0, -0.040, -0.500))},
    "e1_classic_shotgun": {"frame": ("GR2F", "A"), "rides": ((-0.06, -0.09, -0.57), (0.06, 0.0, -0.38)),
                           "r": hand(RIGHT, (0, -0.090, -0.046), lean=50, cant=14, cants=(0, 14), trigger=(0.006, -0.094, -0.146)),
                           "l": hand(UNDER, (0, -0.045, -0.475))},
    "e1_battle_rifle": {"frame": ("FFAF", "A"),
                        "r": hand(RIGHT, (0, -0.104, -0.050), lean=25, trigger=(0.006, -0.062, -0.115)),
                        "l": hand(UNDER, (0, 0.003, -0.365))},
    "e1_junker_musket": {"frame": ("MSKF", "A"),
                         "r": hand(RIGHT, (0, -0.074, -0.068), lean=62, cant=20, cants=(0, 14), trigger=(0.006, -0.070, -0.152)),
                         "l": hand(UNDER, (0, -0.025, -0.360))},
    "e1_flamethrower": {"frame": ("NPL2", "A"),
                        "r": hand(RIGHT, (0, -0.112, -0.055), lean=25, trigger=(0.006, -0.080, -0.122)),
                        "l": hand(AROUND, (0, -0.102, -0.518), lean=0, roll=10)},
    "e1_jackhammer": {"frame": ("HAMM", "A"), "bores": False, "bars": [((-0.097, 0.029, -0.149), (0.018, 0.029, -0.112), 0.0115)],
                      "r": hand(AROUND, (0, -0.084, 0.055), lean=63, roll=-10, cant=28, thumb={"ups": (0.034, 0.044)}),                          # the rear handle, the red trigger under it
                      "l": hand(AROUND, (-0.045, 0.028, -0.130), lean=0, bar=((1, 0, 0), (0, -1, 0.15)), rolls=(0,))},
    "e1_crowbar": {"frame": ("CRO2", "A"),
                   "r": hand(AROUND, (0, -0.078, -0.020), lean=90, roll=10, cant=45, thumb={"ups": (0.018, 0.028)}),
                   "l": hand(AROUND, (0, -0.078, 0.085), lean=90, roll=10, cant=45, thumb={"ups": (0.018, 0.028)})},
    "e1_pipe_bomb": {"frame": ("PEMT", "A"),
                     "r": hand(AROUND, (0, -0.081, 0.095), lean=90, roll=12, cant=40),
                     "l": hand(UNDER, (0, -0.082, -0.005), lean=90)},
}

# The holds a reload needs besides the two on the gun (ep1forge/e1_reloads.py names them). `pic` = the picture it is laid on: the
# part is where that picture has it, and the hold goes along with the part from there. `only` = nothing but that part is felt
# for (a magazine out of the gun). `pinch` = not fitted: where thumb and first finger meet, the turn, the bends. `parts` = the boxes at rest that pick
# a loose part out of the moving model.
UP, DOWN = ((-1, 0, 0), (0, 1, 0)), ((0, 0, 1), (0, -1, 0))                    # a left palm looking up, fingers ahead; looking down, fingers right
PINCH = [[20, 0, 0], [22, 0, 0], [18, 0, 0]] + [[38, 0, 0], [48, 0, 0], [22, 0, 0]] * 2 + [[52, 0, 0], [62, 0, 0], [34, 0, 0]] * 2
FLAT = [[6, 0, 0], [8, 0, 0], [6, 0, 0]] + [[14, 0, 0], [18, 0, 0], [10, 0, 0]] * 4


def magazine(at, lean, **more):
    return dict(hand(AROUND, at, lean=lean), side_="L", part="mag", only=True, **more)


def plate(at, up=(0, 1, 0), **more):
    return dict(hand({"reach": 0.075, "rolls": (0,), "reaches": (0, -0.012), "bar": ((-1, 0, 0), up)}, at, lean=0), side_="L", part="mag", **more)


PISTOL_KNOB = dict(hand({"reach": 0.105, "rolls": (0,), "reaches": (0, -0.012), "bar": DOWN}, (0, 0.036, -0.022), lean=0), side_="L", part="knob")
PISTOL_PARTS = {"mag": ((-0.05, -0.25, -0.105), (0.05, -0.0625, -0.03)), "knob": ((-0.012, 0.022, -0.036), (0.014, 0.05, -0.008))}
EXTRA = {
    "e1_handgun": {
        "parts": {"mag": ((-0.05, -0.25, -0.07), (0.05, -0.1045, 0.03)), "slide": ((-0.05, -0.0705, -0.25), (0.05, 0.0, 0.03))},
        "mag": magazine((0, -0.176, -0.026), 20, pic="GLOKE"),
        "push": plate((0, -0.190, -0.010), (0, 0.94, -0.35), pic="GLOKE"),
        "slide": dict(hand({"reach": 0.085, "rolls": (0,), "reaches": (0, -0.012), "bar": DOWN}, (0, -0.030, -0.010), lean=0), side_="L", part="slide", pic="GLOKE")},
    "e1_revolver": {
        "parts": {"cylinder": ((-0.03, -0.064, -0.154), (0.03, -0.01, -0.0985))},
        "cyl": dict(hand(AROUND, (0, -0.036, -0.127), lean=0), side_="L", part="cylinder", pic="REVRA"),
        "eject": dict(hand({"reach": 0.075, "rolls": (0,), "reaches": (0, -0.012), "bar": ((0, 1, 0), (0, 0, 1))}, (-0.032, -0.043, -0.151), lean=0), side_="L", part="cylinder", pic="REVRD"),
        "load": {"side_": "L", "part": "cylinder", "pic": "REVRD", "pinch": (-0.032, -0.043, -0.090), "rot": [10, -35, -15], "bends": PINCH}},
    "e1_machine_pistol": {
        "parts": PISTOL_PARTS, "mag": magazine((0, -0.172, -0.071), 0, pic="INGRN"), "push": plate((0, -0.187, -0.071), pic="INGRN"),
        "knob": dict(PISTOL_KNOB, pic="INGRN")},
    "e1_silenced_mp": {
        "parts": PISTOL_PARTS, "mag": magazine((0, -0.172, -0.071), 0, pic="ING2A"), "push": plate((0, -0.187, -0.071), pic="ING2A"),
        "knob": dict(PISTOL_KNOB, pic="ING2A")},
    "e1_michonne_ultra": {
        "parts": {"mag": PISTOL_PARTS["mag"], "knob": ((-0.012, 0.030, -0.150), (0.012, 0.050, -0.128))}, "mag": magazine((0, -0.165, -0.065), 0, pic="ING3A"), "push": plate((0, -0.178, -0.065), pic="ING3A"),
        "knob": dict(PISTOL_KNOB, pic="ING3A", at=(0, 0.038, -0.139))},
    "e1_sawed_off": {
        "parts": {"barrels": ((-0.05, -0.08, -0.45), (0.05, 0.03, -0.183))},
        "shells": {"side_": "R", "part": None, "pinch": (0.004, -0.052, -0.190), "rot": [-30, 18, 30], "bends": PINCH}},
    "e1_pump_shotgun": {
        "parts": {"pump": GUNS["e1_pump_shotgun"]["rides"], "shell": ((-0.02, -0.125, -0.275), (0.02, -0.09, -0.19))},
        "shell": dict(hand({"reach": 0.115, "rolls": (0, 14), "reaches": (0, -0.012), "bar": ((0.8, 0, -0.6), (0, 1, 0))}, (0, -0.109, -0.235), lean=0), side_="R", part="shell", only=True, pic="GRIRS")},
    "e1_classic_shotgun": {
        "parts": {"pump": GUNS["e1_classic_shotgun"]["rides"], "shell": ((-0.02, -0.129, -0.275), (0.02, -0.094, -0.19))},
        "shell": dict(hand({"reach": 0.115, "rolls": (0, 14), "reaches": (0, -0.012), "bar": ((0.8, 0, -0.6), (0, 1, 0))}, (0, -0.113, -0.235), lean=0), side_="R", part="shell", only=True, pic="GR2RS")},
    "e1_battle_rifle": {
        "parts": {"mag": ((-0.05, -0.25, -0.26), (0.05, -0.045, -0.14))},
        "mag": dict(hand(AROUND, (0, -0.128, -0.202), lean=-15), side_="L", part="mag", pic="FFARA")},
    "e1_junker_musket": {
        "parts": {"bolt": ((0.012, -0.04, -0.28), (0.07, 0.0, -0.195))},
        "bolt": {"side_": "R", "part": "bolt", "pic": "MSKTC", "pinch": (0.048, -0.027, -0.245), "rot": [5, 35, 20], "bends": PINCH},
        "port": {"side_": "R", "part": None, "pinch": (0.022, -0.018, -0.272), "rot": [-5, 28, 30], "bends": PINCH}},
    "e1_flamethrower": {
        "parts": {"valve": ((-0.075, -0.07, -0.42), (-0.03, 0.05, -0.28))},
        "valve": dict(hand({"reach": 0.095, "rolls": (0, 12), "reaches": (0, -0.012)}, (-0.055, -0.015, -0.348), lean=0), side_="L", part="valve", pic="NPLMA")},
}
