# Episode 1 weapons, remade (ASH-069, started 2026-12-23)

From the game's own sprites to a cube model in the hand. Work folder (pictures, 3D masters, packs; never on GitHub because
the reference pictures are the game's): `D:/Ashes 2063/3D blender/ep1 forge 2026-12-23`.

| Step | Script | What comes out |
| --- | --- | --- |
| 1. what each gun is | `picture_specs.py` | every gun in words, read off the game's frames, and its best in-hand frame |
| 2. pictures | `comfy_lean.sh`, then `ep1_redraw.py` (guns), `ep1_people.py` (the Scavenger) | choices beside the game's own picture |
| 3. 3D master | `ep1_models.py` (three tries a gun, each checked), `model_views.py` (six sides in one picture) | `models/<gun>/try1..3.glb` |
| 3a. new or old | `model_views_cpu.py` (no graphics card) | each model beside the game's own picture |
| 3b. crowbar | `crowbar_master.py` | built by code: picture makers cannot draw one |
| 4. cubes | `e1_make.py all <gun>` with a design `e1_<gun>.py` (`e1_kit.py` loads the master) | one pack per gun, the same smudge look as the November set |
| body | `../tools/iqm_export.py` | a body with bones, from Blender to the game's file, checked against `../body/STANDARDS.md` |

## Found out so far

- **FLUX.1 schnell ignores the game's picture** `[measured 2026-12-23, 10 guns]`: the sawed-off came out as a pump gun, the
  machine pistol as rifles, the crowbar as axes. Usable from that batch: revolver, handgun, pump and classic shotgun.
  `ep1_pictures.py` is that old step; its memory guard and picture sheet are still used. **FLUX.2 klein 4B** (Apache 2.0)
  redraws from reference pictures instead; downloaded, checksums the official ones, not run yet `[hypothesis]` that it holds
  the layout better.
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
- The Scavenger's pictures go to Tefa before any 3D (`../body/SCAVENGER-PLAN.md`).
