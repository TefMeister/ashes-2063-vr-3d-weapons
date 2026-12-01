# Cube world (first look, 2026-11-30)

Tefa's idea: the whole Ashes world made of cubes, like the weapons. Filed in mod-ideas (Ashes page, Visuals).

- `mapread.py MAP01 [--room]`: what a level's walls and floors are made of (reads the game's pack, read-only).
- `cube_world.py room [--sheet]`: mixed-size cube versions of the pictures near MAP01's start, into
  `build/cubeworld_test.pk3` (made from the game's art, so never committed or shipped; a real version would build them
  on the player's PC). See-through pictures (bars, supports) are left alone: cubes turned the bars into mush.
- `viewtest/` + `look.py cubes|plain`: flat run in a window, five views of the start room, game closed by its own
  window close. State-o-matiC said "gameplay" before the first picture each run.

## What the first look showed [verified-live 2026-11-30, n=2 runs, flat only, judged by Claude, not yet by Tefa]

- Painted cubes (one colour per cube, a light and a dark edge, 35% of the old picture kept) do NOT read as cubes in the
  game: from playing distance the walls look like a blurrier, lower-resolution copy of themselves. The floor reads as
  a grid of lines. The level's shapes are unchanged, so nothing looks built from blocks.
- So the look has to come from LIGHT on the cube edges (bump maps the engine lights, GLDEFS materials) or real depth
  (a height trick in a material shader, or real cube geometry for props). Paint alone is a dead end at these settings.
- Not checked: whether our GZDoomVR 4.13.2.2 build draws bump maps; what any of it costs in the headset.

## Second look: one cube per game pixel (`cube_world.py room --pixel`) [verified-live 2026-11-30, n=1, flat]

Tefa, after the first look: *"original looks so much better, can we try the same with the cube sizes the game uses for
walls and floor in this starting area? so not different cubes"*. Every pixel of the game's own picture is now one cube
in its exact colour with a soft light and dark edge (picture blown up 4-8x, in the pack's `hires/` folder so the game
draws it at the original size). Result: the room keeps its original look; close to a wall the pixels show as small
raised squares, from a few steps away it looks like the original. Not yet seen by Tefa in the game or in the headset;
in the headset it is still paint on a flat wall.

## Decision (Tefa 2026-11-30)

The world stays the game's own. Every sprite thing (props, bins, junk, garbage bags, characters) becomes a cube model instead.
These tools stay for reference; nothing here is to be shipped.

## Free models instead of Meshy (2026-11-30)

Tefa: Meshy turned the game-sprite references into blobs ("gotta do them by hand"); asked for as many things as possible matched to free models, every author credited. `free_models.json` (27 matches, 22 Poly Haven models, CC0), `free_models.py sheet|credits|get`, credits in `FREE_MODELS_CREDITS.md`. Downloads go into each thing's refs folder (`free_<id>/`). Next: cube them (mixed sizes) and MODELDEF them in place of the sprites.

## First cube prop in the game: the .45 box (2026-12-01) [verified-live 2026-12-01, n=1, flat]

Tefa's Meshy model (`010 pickup - 45 ammo box/model.glb`) -> `cube_prop.py` (56 whole cubes long, mixed sizes,
built at the game's drawn size, 13 map units) -> `modeldef.cubeprops.txt` (`fortyfiveAmmo` and `fortyfiveBox`, Scale 2
to undo the actor's 0.5) -> `build/cubeprops_test.pk3`; `look.py props` puts three on the floor in the corridor.
Fixed on the way: a hollow model is filled where closed in on 5 of 6 sides; colour read from the outer skin; double
cubes only where the colour is plain; the skin picture must have NO alpha (see-through texels made the boxes ghostly,
then a half-applied change made the picture unreadable and the colours rainbow noise). Result: solid boxes, green band
visible, the print softens to smudges (lines about one cube thick), the two loose rounds hard to see on brown floor.
Tefa on the Blender preview: "the cube box looks great!". Not yet worn in the headset.

## 21 cube props in the game (2026-12-01) [verified-live 2026-12-01, n=1, flat]

`cube_free.py build` cubes every matched free model at the size the game draws the thing (sprite pixels x actor scale,
from the refs' prompt.txt); `cube_free.py pack` writes `modeldef.cubeprops.txt` (each class, every picture of its Spawn
state, Scale undoing the actor's) and `build/cubeprops_test.pk3`. `look.py allprops` (+ `propall/`) stands all of them
in two rows down the first corridor: all drawn solid in their own colours (gas cylinder, extinguisher, box, trash can,
cans, first-aid kit, bag, pot, jerrycan, guitar seen; the rows run down the stairs, so a few are out of view).
Left out: burning drum (flames in the sprite), tyre pile (one tyre), bottles 19/20 and small can 36 (wrong piece of a
set: white bottle, juice carton). Stand-ins as approved: red gas cylinder (game's green), both tin cans one rusty paint
can. Fixed on the way: a colour of 255 rounded to 256 broke five skins; the free trash can was two cans (--largest);
the tyre and the lying bottle laid flat (--up y). Not worn in the headset.

## Shadows in the start area: what the map is made of (2026-12-01, static read, no game run)

Tefa asked about player, enemy and world shadows, and a grate with broken bars in the start area throwing its
pattern from the light outside. Read from MAP01 (`mapread.py MAP01 --room` + a line listing) `[measured 2026-12-01,
static]`:
- The player starts OUTDOORS: sector 483 (floor 88, sky above, light 190), facing north.
- Straight ahead, 208 units north, two barred openings (lines 958 and 961, x -96..-32 and 32..96 at y 144) and a
  third at line 894 (x 208): the bars are the wall picture BAR1 drawn as a see-through MIDDLE picture on a line, in
  low slots 120 to 152 high (sectors 29, 66, 67, 144; light 140). They are not solid geometry.
- So the shadow maps we use (`gl_light_shadowmap 1`) cannot cast them: those shadows come only from solid walls, seen
  from above, and only for the dynamic lights; see-through middle pictures, sprites and models (players, enemies, our
  cube props and thugs) cast none `[inferred-static: how the engine's shadow maps work; not tested on this grate]`.
- The "light from outside" is the sector's light level (190 outside, 140 in the slots); there is no sun in the map.
  Baked lightmaps (ZDRay, supported by our engine) can add a sun with real 3D shadows from the level `[reported]`;
  whether they respect a see-through middle picture's holes is unchecked.
- Ways open (talked through with Tefa 2026-12-01, none chosen): a painted bar-shadow picture on the floor and wall
  matched to a fixed light angle (cheap, static, exact for a light that never moves); fake shadows for the cube
  enemies as a flattened dark copy of the current cube pose pointed away from the nearest light; real shadows from
  everything would be an engine change in gzdoomvr-tefa (large, costly in VR).
