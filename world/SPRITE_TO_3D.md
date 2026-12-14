# Ashes 2063: how a sprite thing becomes 3D (Tefa's rules, 2026-12-13)

The to-do list by episode, with a prompt for each thing, is the Desktop file
"Ashes 2063 - done, to do and Meshy prompts.txt". This page is the method.

## The loop, one thing at a time

1. FLUX (local ComfyUI) makes four picture choices on one numbered sheet:
   `D:\ComfyUI models\pick_sheet.py <outdir> <name> "<prompt>" [count] [first seed]`.
   Prompt shape: the thing, then "studio product photo, three-quarter view from slightly above, plain white
   background, soft even lighting, whole object in frame".
2. Tefa picks a number or says "again" (and what to change). Nothing moves on until Tefa has picked.
3. `prep_square.py` (white background, square), then TRELLIS.2 (`D:\TRELLIS2\trellis2_direct.py`, run from
   `D:\TRELLIS2\ComfyUI`) makes the .glb. Free ComfyUI's graphics memory first (POST :8188/free).
4. Voxel CubeKit, mixed cube sizes (never one size), at the size the game draws the sprite (`cube_free.py` gives the
   size; `cube_prop.py <glb> <out> <name> <length> --preview --paint <the _sq picture>`). **Paint from the picture:**
   TRELLIS.2 bakes its colours darker and more saturated than the picture (gas cylinder: green 1,41,27 against the
   picture's 39,67,47) and mangles print such as a warning label, so `--paint` colours the cubes from the chosen picture,
   laid on the front and mirrored on the back (`--paint-front` if the model faces another way); the model's own colours
   only where the picture shows background. `D:\TRELLIS2\match_colours.py` (colour match of the texture itself) was
   tried first and is not enough on its own.
5. MODELDEF for **every state** of the thing, then a flat look, then Tefa wears it.

Files: `D:\Ashes 2063\3D blender\trellis props 2026-12-13\<thing>\`.
Order (Tefa "ok"): gas cylinder, then ammo and pickups, Episode 1 enemies, props, gore.

## The rules

- **Every made item has an asset ID** (Tefa 2026-12-14): pictures `ASH-IMG-`, 3D models before cubes `ASH-MDL-`, cube
  models `ASH-CUB-`, sounds `ASH-SND-`, moves `ASH-ANM-`, each linked to what it was made from, the picture with its
  prompt and seed, so any cube prop can be traced back and remade at the picture. `tools/asset_ids.py`;
  `assets/README.md`. pick_sheet.py and pics_to_cubes.py write a `.recipe.json` beside what they make and run the scan
  themselves; anything made another way: run `python tools/asset_ids.py scan` before the save.

- **Every state gets the model** (ASH-030). Only the Spawn pictures were ever pointed at the cube models, so anything
  with a wound, leak, death or break state falls back to the flat sprite. Example: the gas cylinder
  (`PROPExplosiveCylinder`): `Wound` = BAR1 C-E (cylinder + flame jet), `Death` = BEXP A-K (fireball with the old
  cylinder in the first frames, then cylinder shards). The explosion is real (A_Explode 100 damage, radius 192,
  NapalmDebris and firesmoke thrown); only its look is flat.
- **Fire and explosions in cubes** (ASH-031): 3D fireballs, sparks, hot bits flying off, some bouncing on the ground.
  No flat fireball pictures left.
- **Burning enemies in 3D** (ASH-032): enemies set on fire burn with cube fire that matches their voxel body.
- **Enemy variety, weapon colour sticks out** (ASH-033). Every human enemy with a given weapon wears one signal colour
  clearly, across several different looks, so the player reads the threat at once:
  - shotgun Vulture (Vulture Outlaw): RED. One red jacket, one red bandana, one red boots and goggles, one red
    mohawk, and so on.
  - revolver Vulture Thug: GREEN, with clothes, boots and haircut different from the shotgun men.
  - the same blueprint for every human enemy; a weapon type with no colour yet gets one from Tefa.
  Tefa: keep the feel of Ashes as a boomer shooter, and make it "more".
- **Everything has variants** (Tefa 2026-12-13, part of ASH-034): ammo too. Ammo boxes differ in weathering and not
  all have bullets out of the case.
- **Round things: `cube_prop.py --break <degrees>`** (Tefa 2026-12-13 on the yellow cylinder: *"long rows of cubes
  that run perfectly from top to bottom, can you disrupt these so the 3d prop actually looks more round and not like a
  cuboid with smoothed out edges"*): each 2-cube band is sampled turned by a random few degrees, so the stair steps do
  not line up into seams; only the shape turns, the colour is read from the true position.
- **Three slightly different looks of every prop** (ASH-034): boxes, chairs, scrap, armour, health pills, med kits,
  gas cylinders and the rest, one picked at random when it appears (as the office chair does, ASH-026).

## Done so far

- Gas cylinder (ASH-030, 2026-12-13): six looks at random: green (FLUX pick 2), red (the Poly Haven one), yellow,
  blue-grey, orange, white (Tefa took all four of the third sheet). `world/pack_cylfire.py` builds the pack; flat test
  `world/look.py cylfire`. Fire for every blast in the game (ASH-031): `world/cube_fire.py`.
- Pieces a prop breaks into (2026-12-13, Tefa: "the little cardboard parts that appear when breaking a cardboard box,
  also the parts of propane tanks that fly off when the tanks explode"): `world/cube_chunks.py` cuts the prop's own cube
  model into pieces (Voronoi round seed points spread over the surface, each piece given an inner face so it reads as a
  plate, turned to lie flat outside up), so the pieces carry the prop's paint. `game_parts()` writes the ZScript piece
  class (tumbles with pitch and roll, bounces four times, lies flat, fades) and the spawn code for an event handler's
  WorldThingDied. Gas cylinders burst into 10 shell pieces of their own colour (pack_cylfire.py); every cardboard box
  look, the game's own cube box included, falls apart in 10 cardboard pieces instead of the game's four brown splinters
  (pack_props_variety.py). Quick picture of pieces without Blender: `world/chunk_sheet.py`. Flat test: `look.py chunks`.
- Junk pickups (2026-12-13): gear, nuts, cable, pipe, spares, tools in three looks each, Claude's picks from the sheets
  (Tefa: no per-item check, judged from the pictures; not headset tests). Flat things shot from above (the gears) are
  cubed with `pics_to_cubes.py --nopaint`: the picture would only paint their rims, speckled white.
- Ten Episode 1 pickups (2026-12-14), three looks each, Claude's picks (Tefa away: "another 10 props, so 30 models"):
  shotgun shells, box of shells, 9mm ammo, fuel canister (napalm ammo), slugs, .308 (FAL) ammo, ammo pack, armour
  scrap, leather armour, painkillers. Files `D:\Ashes 2063\3D blender\trellis props 2026-12-14\<thing>\`, each with
  `IDs sheet.png`; wired in `pack_props_variety.py`; flat test `look.py pickups`. Leather armour pictures came with a
  shop mannequin inside: asked again for "empty ... standing on its own" and "lying flat" (two of the three are flat).
- Second batch 2026-12-14: REGEN, BRUTE and PURGE stims, combat armour, the three pass cards and the three keys, three
  looks each, colours kept. **Things carried in the inventory bar (the stims) keep their own class**: a look class
  would sit in the bar as a separate item, so `pack_props_variety.py` (INVBAR) gives the class its first look in MODELDEF
  and swaps the model on each one as it appears (`A_ChangeModel` in WorldThingSpawned). Flat test `look.py pickups2`.
  Pass cards are as big as the game draws them (25 units, about 80 cm): Tefa to say if they shrink.
- Batch helper: `D:\ComfyUI models\pics_to_cubes.py <folder> <length> <name> ...` (picture -> TRELLIS.2 -> painted
  cubes, one sheet of all).

## Lessons from the 3D step

- The picture paints only faces turned toward or away from it; tops and side ends take the model's own colour,
  brightened to the picture's level (striped box lids and can tops otherwise).
- Soft floor shadows become a slab: `pics_to_cubes.py --tol 50` wipes them first.
- TRELLIS.2 melts small things standing close together (the .45 rounds) and scattered rubbish into lumps or slabs:
  cartridges are built from simple shapes (`world/build_rounds.py`); pictures with spilled rubbish, a knocked-over can
  or two bags together are skipped.
- Small pickups get fewer cubes (`--cells 32-40`; 56 on a 10-unit pickup made 62,000 triangles).

## Lessons from the game

- MODELDEF: one block per sprite frame when frames use different models (one block draws all its models on every
  frame: eleven blast frames over every standing cylinder).
- The game draws much of its fire glowing (RenderStyle Add); cube fire drawn that way turns white, so those classes are
  swapped for solid-drawn copies.
- A test scene that spawns things must pass ALLOW_REPLACE, or the random-look swap never happens.
- A 3D blast against a wall is cut by the wall.
