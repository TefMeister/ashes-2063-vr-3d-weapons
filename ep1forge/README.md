# Episode 1 weapons, remade (ASH-069, started 2026-12-23)

From the game's own sprites to a cube model in the hand. Work folder (pictures, 3D masters, packs; never on GitHub because
the reference pictures are the game's): `D:/Ashes 2063/3D blender/ep1 forge 2026-12-23`.

| Step | Script | What comes out |
| --- | --- | --- |
| 1. what each gun is | `picture_specs.py` | every gun in words, read off the game's frames, and its best in-hand frame |
| 2. pictures | `comfy_lean.sh`, then `ep1_redraw.py` (guns), `ep1_people.py` (the Scavenger: front, hood, back, side) | choices beside the game's own picture |
| 2a. one change | `ep1_fix.py <gun> <picture> "<the change>"` | the picked picture with one thing altered; the picks go in `picks.json` |
| 3. 3D master | `ep1_models.py` (three tries a gun, each checked), `model_views.py` (six sides in one picture) | `models/<gun>/try1..3.glb` |
| 3a. new or old | `model_views_cpu.py` (no graphics card) | each model beside the game's own picture |
| 3b. outer skin | `skin_master.py <try.glb> <master.glb>` | the model turned like its picture, its hidden insides gone |
| 3c. measure | `grid_views.py <master.glb> <metres> <out.png> --top --cut x,x` | both sides, above and slices on a grid in main cubes: the design's numbers are read off this |
| 3d. crowbar | `crowbar_master.py` | built by code: picture makers cannot draw one |
| 4. cubes | `e1_make.py all <gun>` with a design `e1_<gun>.py` (`e1_kit.py` loads the master) | one pack per gun, the same smudge look as the November set |
| 4a. look inside | `slice_cubes.py <gun> <x> <y0:y1> <z0:z1>` | one slice of the finished cubes in letters and in brightness |
| 4b. look at it moving | `pose_look.py <gun.pk3> <out.png> REVG:A REVR:D` | the packed gun in the game's own frames, no game needed: a part that moves wrong shows here (it caught the jackhammer's upright handle going along with the hammer) |
| other way: Forge2 | `f2_jackhammer.py` (the model, in Blender), `f2_paint.py` (its wear, ordinary Python), `f2_to_glb.py` (a master for the cubes), `f2_kit.py` (cubes from a gun of closed solids) | a smooth, detailed gun with its moving parts apart. Forge2 is presidentkoopa's workshop, on this PC only; nothing of it is in here |
| second set | `ck_make.py all <gun>` (`ck_design.py`, `ck_blocky.py`) | the same guns in visibly mixed cubes, in a folder of their own (ASH-071) |
| body | `../tools/iqm_export.py` | a body with bones, from Blender to the game's file, checked against `../body/STANDARDS.md` |

## Found out so far

- **First run in the game** `[verified-live 2026-12-24, flat, n=1]`: all fourteen of the first set show in the hand. A gun whose own
  frames carry a sprite name other guns borrow (`m2_anim.FOREIGN`) must name it in `OWN`, or the game shows its flat picture: run
  `../tools/frame_holes.py ep1new` after every export. The game itself hides a gun for up to 8 ticks inside a reload (TNT1 frames).

- **The second, blockier set** (ASH-071) `[compile-verified 2026-12-24]`: all fourteen guns packed as `ck_<gun>`, not run, not worn.
  Every gun has the same frames as the first set and its parts travel the same way (outline within 1.1 % of the gun's length); 25 to 74 % fewer
  triangles there `[measured 2026-12-24]`. Launcher "Episode 1 guns in mixed cubes" (`../sprite3d/m2_launchers.py ep1cubes`).
  Main lessons: a cube's colour must come from the skin that is SEEN (a barrel's dark lining made black "holes" in its top);
  27 mm cubes wreck a gun's shape, 13.6 mm is the biggest that keeps it; big cubes stay out of a barrel and the bore is cut
  again afterwards; scratches are cut last, fine, into the big cubes. A gun fills in seconds once its fine model is kept.
- **The Scavenger in cubes** (`../body/cube_body.py`) `[compile-verified 2026-12-24]`: 84,178 triangles with both gloves (the smooth one: 59,800).
  His smooth body is a thin skin, open at collar and cuffs, so it is filled slice by slice. Fill first, give each whole cube its
  bone after: filling bone by bone made a seam of crumbs at every joint and three times the triangles.

- **The game's jackhammer (Tefa's Stun Ram) with Forge2** (ASH-070) `[measured 2026-12-24, pictures from six angles]`: 249 closed pieces,
  60,108 triangles, shape read off Tefa's own model on the grid. The piston is one piece with the head and starts 20 cubes
  inside the collar, so a strike of 16 cubes leaves no gap; the present one opens 10 to 16 cubes. Chips and scratches show
  dulled steel (0.40 of clean), or they read as white lines. Forge2's own hand-finding step found no hold on the raw model:
  it wants marked places. Inside Blender it needs pillow, scipy and shapely, fetched to a folder of their own.
- **The red jackhammer of 2026-12-23 is dropped** (Tefa 2026-12-24); its design is in `archive/`, its pack out of the set.
- **FLUX.1 schnell ignores the game's picture** `[measured 2026-12-23, 10 guns]`: the sawed-off came out as a pump gun, the
  machine pistol as rifles, the crowbar as axes. Usable from that batch: revolver, handgun, pump and classic shotgun.
  `ep1_pictures.py` is that old step; its memory guard and picture sheet are still used. **FLUX.2 klein 4B** (Apache 2.0)
  redraws from the game's icon and its in-hand frame instead and keeps the gun `[measured 2026-12-23, 12 guns]`: 25 to 60 s
  a gun, 13.6 GB of memory left at the least. It reads "no ..." badly: say what IS there. Three things it could not do: the
  battle rifle's open sight (painted out with `../tools/erase_parts.py`, to be built from cubes), the sawed-off (it drew a
  revolver's cylinder; the November one stays), the machine pistol with its stock folded away.
- **TRELLIS.2 builds real insides** `[measured, 5 models]`: a receiver is a shell with a cavity, a magazine tube runs inside the
  pump. The cube kit then sees hollow metal and builds a skeleton. `skin_master.py` counts for every spot in how many of 26
  directions the gun is in the way; 22 or more = inside, and what only faces the inside goes. Holes in the skin do not matter,
  trigger guards and windows stay open `[measured 2026-12-23, 10 tries of 4 guns]`. (Closing cracks by their width, the first
  way, ate real recesses.)
- **Classic shotgun** `[compile-verified 2026-12-23]`: built from try 1 (port on the right only, open muzzle), packed, not run,
  not worn. A bore as wide as 3.6 cubes in a barrel of 5.2 darkened its outside in two lines; 2.9 is clean.
- **Michonne Ultra** (try 2, 0.50 m), **battle rifle** (try 2, 1.00 m) and **jackhammer** (try 3, 0.85 m) `[compile-verified
  2026-12-23]`: packed, look like the game's guns beside its pictures, not run, not worn. Built from cubes because the 3D maker
  or the cube step lost them: the Ultra's strap (too thin for cubes), the rifle's open sight, the jackhammer's cover slots and
  its plate with the two yellow marks. The jackhammer's hammer shoots 16 cubes out of its collar. The older jackhammer
  (`m2_jackhammer`) is Tefa's own Stun Ram and stays; Tefa chooses.
- **.45 revolver** (try 1, 0.26 m) `[compile-verified 2026-12-23]`: replaces the November one, which has a long barrel and light
  metal where the game has a short dark one. The cylinder swings out to the left with six brass rims, the hammer drops on a shot.
- **Machine pistol** (try 2, 0.36 m) and its **silenced** version `[compile-verified 2026-12-23]`: stock folded, short magazine, slanted
  ribs and the leather strap as the game draws them; the strap, the ribs' paint and the two-stage silencer are built from cubes.
  They stand BESIDE the November ones, which Tefa picked and tuned while wearing them: Tefa chooses.
- **Flamethrower** (try 2 through `flamethrower_master.py`, 0.88 m) `[compile-verified 2026-12-23]`: the red wheel on the left and the
  gauge on the right facing the player, as in the game's in-hand frame; the November one had neither. The maker's body was 11 cm
  wide, its tank pink and its wheel loose: slimmed, recoloured, pulled in; the gauge is built from cubes.
- **Pump shotgun** (try 2, 0.67 m) `[compile-verified 2026-12-23]`: the game's blue cloth wrap and brass band at the wrist, which the
  November one does not have. The pump leaves the core of the magazine tube behind; what was hidden under it is painted steel, or
  wood-coloured streaks show when it slides back (`pose_look.py` found them).
- **Handgun** (try 1, 0.186 m) `[compile-verified 2026-12-23]`: the game's rust patches, hooked trigger guard and pale grip panel; the barrel
  stays put when the slide goes back; the magazine leans like the grip.
- **Junker musket** (try 1, 1.10 m) `[compile-verified 2026-12-23]`: replaces the November one (another gun). Skulls scratched into the
  scope, red strap, yellow cloth, dark glass in the scope; the bone handle is a bolt that uncovers a port on the right; the maker's trigger was
  a second hoop in the guard, so the blade is built from cubes.
- **Pipe bomb** (try 1, 0.30 m) `[compile-verified 2026-12-23]`: replaces the November one, which has no hook and no lamp. Grey-green pipe,
  taped bands with thin red rings, red lamp, knob, hook; a red and a yellow wire from the tape to the lamp's foot.
- **Sawed-off** (try 1, 0.48 m) `[compile-verified 2026-12-23]`: replaces the November one (patchy pale grip). From the game's small icon and
  words the picture maker drew a revolver six times out of six; from a clean flat drawing of the icon's outline (`sawed_off_picture.py`) it drew
  the right gun four times out of four. The maker's gun has one barrel: the design copies it to both sides and stretches the block and the
  fore-end to carry two (`e1_kit.load(shape=...)` changes what is solid before the cubes are filled). Breaks open, two brass shells inside.
- **In the game:** `sprite3d/m2_launchers.py ep1new` writes the launcher with all fourteen; `tools/m2_flatcheck.py ep1new` starts the game flat, takes
  every gun in hand once, photographs it and lists load problems (not run yet: Tefa is asked before every start of the game).
- **What is painted twice in a row shows as a pattern:** filling a hole with the colours of a five-cube patch gave rows of dots; use
  `noise` at the real spot instead.
- **Weight** `[measured 2026-12-23]`, triangles in the hand, new against November:

  | gun | new | November | | gun | new | November |
  | --- | --- | --- | --- | --- | --- | --- |
  | battle rifle | 158,140 | 312,420 | | revolver | 39,710 | 46,766 |
  | classic shotgun | 150,882 | 244,038 | | pipe bomb | 45,192 | 63,422 |
  | junker musket | 240,270 | 384,024 | | pump shotgun | 181,510 | 141,792 |
  | Michonne Ultra | 107,042 | 181,202 | | machine pistol | 110,046 | 97,580 |
  | jackhammer | 355,974 | 371,888 | | silenced | 132,312 | 111,810 |
  | flamethrower | 361,974 | 366,172 | | handgun | 36,584 | 32,382 |
  | crowbar | 59,650 | 65,382 | | sawed-off | 100,682 | 114,508 |

  Four are a little heavier (pump shotgun, handgun, both machine pistols), the other ten lighter.
- **Where a gun sits in the hand:** the exporter puts the middle of the part named `"grip"` at the controller, so every gun lines
  up by itself. That part must be only the grip the hand holds, never the stock with it.
- **`METAL_LUM` is measured on the master that is used**, not on another try: too low a number makes every shade the same and the
  gun looks flat (the Ultra: 46 instead of 68).
- **Memory:** the picture maker with its normal settings held 28.7 GB and left the PC 2.0 GB `[measured 2026-12-23, n=1]`.
  `comfy_lean.sh` left 12.6 GB free. Every batch now reads free memory and stops itself; the picture maker and the 3D maker
  never run together.
- **Crowbar in cubes** `[compile-verified]`: 31,043 cubes in three sizes, packed, 0.93 m, hook forward and leaning away from
  the player (Tefa 2026-11-28). Not run in the game, not worn.
- **Two switches in `../sprite3d/`**, off unless asked for, so the November guns build as before: `turn_deg` (a master whose
  muzzle points the other way) and `ASHES_PARTS_DIR` (another masters folder).
- **Forge2** (presidentkoopa's kit, used locally with his permission): its cube step is the same code as our Voxel CubeKit,
  so the cube look is ours either way. What it adds is hands on a finished model: `python -m forge2.model <out> <model>
  --size <metres>` runs here (57 s on the older revolver); with no marks it found one good hold and refused one (a wrist bent
  40 degrees, its limit is 35). For a proper grip the model needs marks: empties named `hold_<name>_<type>`, `.L` for left.
- **The export tool** `[compile-verified, 7 of 7 checks]`: the stand-in body that already works in the game goes through
  Blender and comes out with the same corners on the same bones; positive turns close the fist; it refuses points without a
  bone and sizes left on an object. No game has loaded a file from it yet.

## The November masters beside the game's own pictures (2026-12-23, by eye, `model_views_cpu.py`)

| Weapon | The November master | So |
| --- | --- | --- |
| classic shotgun | wrong gun: rifle stock, white muzzle (the game: a bird's-head grip, no stock) | new one needed, first |
| Michonne Ultra | wrong gun: another submachine gun, no silencer (the game: the machine pistol with plates and a long silencer) | new one needed, first |
| battle rifle | wrong gun: a scoped M16 with rags (the game: a FAL, plain wood fore-end and stock) | new one needed, first |
| jackhammer | loosely right, the engine and barrel sit differently | new one, first |
| revolver, handgun, machine pistol, pump, sawed-off, flamethrower, musket, pipe bomb | the right gun, very sharp | a new one replaces it only if it is better beside the game's picture |

## Keep in mind

- A new long gun's class name goes on `LONG_GUNS` in `../kit/gz_shotgun.py`, or it will not be held in two hands.
- `../handrules/` loads AFTER any 3D-gun pack (`../engine/STICK-RUN.md`).
- The Scavenger's body is built (2026-12-23, `../body/SCAVENGER-PLAN.md`, last section); not in the game yet.
- **Several pictures into one model (`views_to_3d.py`, 2026-12-23):** a pick in `picks.json` may be `{"front": .., "back": .., "left": ..}` and
  `ep1_models.py` then blends the views. The installed ComfyUI-Trellis2 add-on has this built in, but its directions do not fit this
  model: it takes the up axis for left and right. Real axes inside the maker: x = left-right (the figure's own left is +), y =
  front-back (front is -), z = up. The script puts the right directions in while it runs; the add-on itself is not changed. The
  chest then listens 95 % to the front picture and the back 95 % to the back picture `[verified-numerically 2026-12-23]`. About 210 s a
  try with two views, 265 s with three. Worth it for anything whose back matters: with one picture the back is made up.

## Loose parts of their own (2026-12-24)

The revolver has six drilled chambers with rounds and empty cases, the sawed-off two shells, the junker musket its slug, the flamethrower its valve, the Michonne
Ultra its knob. `Rig.loose` in the gun's own file names the parts that get a model of their own; `e1_reloads.py` says where each is in every picture, and which part
carries it (`"carried"`). A cube cell holds one part only, so the empty cases are built 90 cubes ahead of the muzzle (`Rig.park`) and the table brings them back.
All parts within 0.1 mm of the table `[measured, holds/build_holds.py]`. The packs from before are in `pk3/before loose shells 2026-12-24`.
