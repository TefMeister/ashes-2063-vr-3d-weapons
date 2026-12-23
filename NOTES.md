# Ashes 2063 EP1 weapons: first rough models and animations (2026-09-17, home PC)

Our own models, built from scratch in Blender 5.2. Nothing is taken from the game files. The look is
the same as the lantern (`lantern/`, moved into this repo 2026-09-17): low-poly, flat-shaded, blocky
procedural pixel textures, EEVEE at 320×240, 35 fps. Repo: github.com/TefMeister/ashes-2063-weapons (created 2026-09-17).

## Layout: one Blender file per job (Tefa's request)
| Folder | File | What |
| --- | --- | --- |
| `handgun/` | `Ashes_2063_EP1_handgun_model.blend` | the gun on its own |
| `handgun/` | `Ashes_2063_EP1_handgun_shoot1.blend` | one shot, 7 frames, game timing |
| `handgun/` | `Ashes_2063_EP1_handgun_reload.blend` | magazine swap, 47 frames, game timing |
| `jackhammer/` | `Ashes_2063_EP1_jackhammer_model.blend` | the machine on its own |
| `jackhammer/` | `Ashes_2063_EP1_jackhammer_shoot1.blend` | hammering loop, 5 frames, game timing |
| `crowbar/` | `Ashes_2063_EP1_crowbar_model.blend` | the bar on its own |
| `crowbar/` | `Ashes_2063_EP1_crowbar_shoot1.blend` | one swing, 30 frames, game timing |
| `handgun/` | `Ashes_2063_EP1_handgun_shoot1_static.blend` | shot with the gun held still |
| `handgun/` | `Ashes_2063_EP1_handgun_reload_static.blend` | magazine out and in, gun held still |
| `revolver/` | `Ashes_2063_EP1_revolver_model.blend` | the .45 revolver on its own |
| `revolver/` | `Ashes_2063_EP1_revolver_shoot1.blend` | one shot, 14 frames, game timing |
| `revolver/` | `Ashes_2063_EP1_revolver_reload.blend` | cases out, speedloader in, 68 frames, game timing |
| `revolver/` | `Ashes_2063_EP1_revolver_shoot1_static.blend` | shot with the gun held still |
| `revolver/` | `Ashes_2063_EP1_revolver_reload_static.blend` | cylinder out, cases out, rounds in, gun held still |
| `jackhammer/` | `Ashes_2063_EP1_jackhammer_shoot1_static.blend` | bit and smoke only, machine held still |
| `shotgun/` | `Ashes_2063_EP1_shotgun_model.blend` | the pump-action shotgun on its own |
| `shotgun/` | `Ashes_2063_EP1_shotgun_shoot1.blend` | one shot and the pump stroke, 30 frames, game timing |
| `shotgun/` | `Ashes_2063_EP1_shotgun_reload.blend` | fired dry: action cycled, six shells in, 164 frames, game timing |
| `shotgun/` | `Ashes_2063_EP1_shotgun_reload_partial.blend` | shells still in it: three more go in, 76 frames, game timing |

**Rule (Tefa, 2026-09-17, all weapons, all games):** every animation comes in two files. The normal
one is the game's own movement. The `_static` one keeps the weapon itself fixed in its rest pose and
moves only its parts (flash, slide, casing, magazine, bit), so hands can be added later. The static
files use the same frame numbers as the normal ones and open looking through `SideCam`, which shows
the whole weapon (`ViewCam`, the player's view, is still there). The crowbar has no static file: it
has no moving parts, so it would be a still bar.

The animation files **link** their model file (Library Override), so fixing a model updates every
animation of it. Future alternate fires go in `..._shoot2.blend` and so on.

Everything is rebuilt from the scripts in `kit/` (run inside Blender with `exec(open(path).read())`):
`pixel_kit.py` (materials, mesh helpers), `anim_kit.py` (linking, first-person camera, constant keys),
`build_<weapon>.py`, `anim_<weapon>_<action>.py`, `handgun_settings.py`.
**Background mode (no window, never takes focus, safe beside /pd and /lm):**
`blender.exe -b --factory-startup --python kit/run_background.py -- anim_handgun_reload.py static`
(add `render:1,12,22` for test pictures). Skip test renders during a live VR test: they load the GPU. ⚠️ Running a build script
overwrites its `.blend`, so hand edits made in Blender are lost unless copied into the script.

## Stop-motion
Every key is CONSTANT: the pose jumps, nothing slides in between. Poses are held 1 to 4 frames.

## What is guessed `[hypothesis]` (all by eye from Tefa's screenshots, n=1 per view)
- **Handgun** (`Handgun/shoot 1`, `Handgun/reload`): chunky steel pistol with worn red paint, rear
  serrations, round ring hammer, rubber grip. The left side, underside, muzzle face and magazine are
  invented. Shot: flash + kick up + slide back + brass casing flies right. Reload: gun turns on its
  side and tips up, magazine drops out, new one rises from below and slaps in (small jolt), gun
  comes back. There is no slide pull, because the screenshots do not show one.
- **Jackhammer** (`jackhammer/`): red ribbed body, white hood with vents, black band with two blocky
  yellow "R" glyphs, black handle loop with a brown wrapped grip, black fuel tank with a silver cap on
  the left. The bit, the underside and the far side are invented. Firing: body jolts, the bit
  punches down, blocky grey exhaust puffs.
- **Crowbar** (`crowbar/`): hex bar, worn red paint, dark steel chisel end and claw. There were no
  crowbar attack screenshots, so "shoot 1" is a guessed swing: wind up right, strike across,
  follow through low left.
- First-person placement and lens are set by eye, not measured against the game.

## Shotgun (2026-09-18, home PC) `[hypothesis]`

Built by eye from Tefa's screenshots in `Ashes 2063/shotgun/` (three sets: `shoot 1`,
`reload when not fully out of ammo`, `reload when fully out of ammo`, plus `shotgun model.png`).
Every shot is a heavy zoom on the first-person view, so **the length and proportions are guessed**;
only the parts that appear on screen are drawn from evidence.

**What the screenshots actually show** (n=1 per view, by eye):
- A long dark barrel with a magazine tube under it, a chunky pale barrel band part-way along, and a
  blocky pale front sight on a ramp at the muzzle.
- A **deeply ribbed warm brown wooden pump**, the only warm colour on the gun.
- A dark green-grey receiver with a large rectangular **port showing a red shell with a brass head**,
  a big round pin head, a stamped row of marks, and a swept trigger guard below.
- A **near-black stock** with a strong sheen and a dark pad.

**Deliberate choices, both Tefa-directed (2026-09-18):**
- **Darker than the revolver and the lantern.** Those read "light grey and even white". Every ramp
  here is narrow and low, and the shared weathering colours (scratch, rust, grime) are overridden
  darker at the top of `build_shotgun.py` — the toolkit's bright scratch colour reads as white cracks
  on a dark gun.
- **The port is on the gun's LEFT.** That is the side the game's own sprite shows it on, because the
  player sees the left flank. Real 12-gauges eject to the right. `PORT_X` in `build_shotgun.py` flips
  it if we ever want the real side.

**Invented, with no evidence at all:** the right-hand side, the underside, the butt pad, the sling
stud, the receiver's internals, and the whole length of the gun.

**Moving parts:** `SG_Pump` (racks back along -Y, `PUMP_BACK`), `SG_Trigger`, `SG_PortShell`, and
hidden `SG_MuzzleFlash`, `SG_Casing`, `SG_LoadShell`. Numbers live in `kit/shotgun_settings.py`.

### Animations (2026-09-18) — timing is the game's own `[inferred-static 2026-09-18]`

Read straight out of `Actors/Weapons/Shotgun.txt` in `Ashes2063Enriched2_23.pk3`, actor `pumpaction`
(the wooden-pump one in Tefa's screenshots; `pumpaction2`, the "Classic shotgun", is a separate upgrade
and is NOT modelled). One frame = one tic.

| File | Game states | Tics |
| --- | --- | --- |
| `shoot1` | `FireReal` (GRIF A 1, B 1, C 1, GRIP C 4, B 2) then `Pump` (GRIP A-G 1 each, H 3, I-M 2 each, GRIZ A 1) | **30** |
| `reload` | `Reloadpump` in full: cycle the action (26), first shell and the action closing on it (47), then `Reloadloop` 15 × 5, `ReloadDone` 15 | **164** |
| `reload_partial` | `ReloadStart` (16), `Reloadloop` 15 × 3, `ReloadDone` 15 | **76** |

The 164 matches Tefa's `reload when fully out of ammo` folder (162 screenshots) almost exactly, which is
the best confirmation we have that one frame really is one tic.

The spent shell leaves on tic 17 of the shot, right where the game throws its `grizzlySpawner`, and it
travels in **world** space — turning the gun cannot bend its path (the rule set for the handgun on
2026-09-17).

⚠️ **The first-person pose (`REST_LOC` / `REST_ROT`) is by eye and is the weakest part** `[hypothesis]`.
It was pushed around until the framing resembled Tefa's screenshots, but nothing is measured against the
game, and in VR the controller decides where the gun is anyway. The revolver's took seven wears to settle.
The `_static` files open through `SideCam`, which is where the motion is actually readable.

## Shotgun in the game (2026-09-19, home PC) `[verified-live 2026-09-19, n=3 launches]`

Exported the same way as the revolver (`kit/gz_shotgun.py` + `kit/gz_export.py`), flat and VR builds,
and checked unattended with `tools/shotgun_test.py`. It replaces the sprite, fires, throws the shell
right, works the pump and plays the dry reload. Details, evidence and the VR checklist:
[`shotgun/gzdoom/TEST.md`](shotgun/gzdoom/TEST.md).

**Three things learned that apply to every weapon after this one:**
- **`Model <name>` in MODELDEF names the ACTOR CLASS, not the file.** It matched the file for the
  revolver only because Ashes calls that actor `revolver`. The shotgun's is `pumpaction`, and getting
  it wrong shows the flat sprite with **no error at all**. `ACTOR_CLASS` now exists for this.
- **The Blender first-person camera must match the game's field of view.** The kit's 32 mm is about
  61°; GZDoom plays at about 90°. On a gun as long as this one the butt sits outside the Blender
  frame while the game still draws it, filling half the screen. `VIEW_LENS_SG = 18` fixes it, and
  every long gun from here should do the same.
- **Export only the frames a sprite letter names.** `ANIMS` now takes an explicit frame list, and the
  exporter fails loudly if a sprite points at a frame that was left out. The shotgun ships 42 frames
  instead of 194, which is a 1.2 MB model instead of tens of megabytes.

## Next
- Tefa's feedback on shapes, colours and the animation poses.
- Check real game animation timing (the 35 fps = one tic assumption comes from the lantern and is
  unchecked).

## Changes 2026-09-17 (from Tefa's `CHANGES and questions.txt`)
- Handgun casing now leaves fast and far: at the port on the shot frame, 0.3 m out the next frame,
  0.8 m the frame after, then gone. It travels in world space, so turning the gun does not bend its path.
  (Rule for every weapon.)
- Reload: the old magazine falls 0.6 m before vanishing. The new one starts at the player's left hip
  (world -0.28, 0.10, -0.50 from the eye), swings to the bottom of the grip over frames 21–26, then pushes in.

## What the game actually is (read from `C:/NonSteam/Ashes 2063 VR`, 2026-09-17) `[inferred-static]`
- Installed by Mr. N!ce's PCVR hub. The engine is **GZDoomVR 4.13.2.2** (OpenVR), with `WeaponsForVR.pk3`
  (3D MD3 models for the *original Doom* weapons only) and `laser-sight.pk3` (the red dot). The mod is
  `Ashes2063Enriched2_23.pk3` on Freedoom 2.
- Ashes weapons are **DECORATE** sprite weapons (`Actors/Weapons/*.txt`): Glock ("9mm Autoloader", the
  magazine pistol this model is), Revolver, Crowbar (replaces Fist), JACKHAMMER (replaces Chainsaw),
  Shotgun (pumpaction), SawedOff, Ingram, FAL, Musket, pipebomb, NapalmGun. The lantern is a hotkey (+zoom).
- **Casings are already real world objects** (`pistolCasing` etc. in `Actors/Effects/Effects.txt`, thrown
  with Speed 6 by a spawner). Faster in-game casings = raise those speeds; the casing inside our Blender
  animation would then be dropped when models go in-game.
- The engine tells mods where the **weapon hand** is and where it points (`AttackPos`, `AttackAngle`,
  `AttackPitch`, `AttackRoll`, `OverrideAttackPosDir` in `gzdoom.pk3` `actor.zs`). **Nothing about the off
  hand** reaches mods (it is only used for "movement follows off hand").
- Verdicts from that `[inferred-static]`, none tried in game:
  - Left-hand lantern following the controller: not possible for a mod as-is; needs a change inside
    GZDoomVR itself (open source). Hip lantern on a button: easy.
  - Real crowbar swings: plausible, since the weapon hand position is readable each tic, so hand speed can be worked out.
  - Manual reload / racking by button press and release: plausible (weapon states + ZScript button checks).
  - Sprites to 3D via MODELDEF: supported by the engine, which is exactly what `WeaponsForVR.pk3` does. Big job.

## Revolver (2026-09-17)
**Timing is the game's own, one Blender frame per tic** (new rule, Tefa 2026-09-17: every weapon, every game).
Source: `Actors/Weapons/Revolver.txt` in `Ashes2063Enriched2_23.pk3` `[inferred-static]`.
- Shoot (`FireReal`): REVF A 2, B 1, D 1, E 2, F 2, G 2, H 1, then REVG A 1+1 → frames 2–13, rest at 1 and 13–14.
- Reload (`Work1` + `ReloadDone`): REVR A B 3 each; C C C D E F 2; G G H I J L L L L 2; M N O P 2;
  P P P Q R S 2; T U V W X 1; REVL C B A 2 → 67 tics, frames 1–67. The game spawns one casing per
  round loaded (`pistolCasingspawner`) during the zero-tic `ReloadLoop`.
- Poses are by eye from `revolver/shoot 1` (17 shots) and `revolver/reload` (55 shots) `[hypothesis]`;
  which sprite letter each screenshot shows is matched by order, not checked.

Model `[hypothesis]`: stainless six-shot .45 with full underlug and vented rib, red front sight insert, black
rubber finger-groove grip. Parts: `RV_Crane` (swings out left) > `RV_Cylinder` (turns 60° per shot) >
`RV_Ejector`, `RV_Casings` (spent), `RV_Rounds` (loaded); `RV_Hammer`, `RV_Trigger`, `RV_MuzzleFlash`,
`RV_FlashLight`, `RV_Speedloader` (+ `RV_SpeedloaderBody`). Numbers in `kit/revolver_settings.py`.
- Shoot: hammer already down on the shot tic (the game has no cocking frame), cylinder turns 60°, big flash,
  kick up and right, settles over F–H.
- Reload: cylinder swings out; gun tips muzzle-up; ejector pushes the cases out and they drop 0.8 m in the
  world in 3 frames, then vanish; gun tips down so the cylinder's back faces you; speedloader comes from the
  left hip (same spot as the handgun magazine), seats the rounds on tic R and disappears; flick closes it.

## Re-timed from the game (2026-09-17)
The handgun, jackhammer and crowbar were first timed by eye. They now use the game's own tics too
(sources in `Ashes2063Enriched2_23.pk3` → `Actors/Weapons/`) `[inferred-static]`; poses are unchanged apart from
being moved onto the new frames.
- **Handgun shoot 1** (`Glock.txt`, `FireReal`): GLKF A 1, GLKF B 1, GLOK B 2, GLOK C 1, GLOK A 1 → 7 frames incl. the ready frame.
- **Handgun reload** (`Glock.txt`, `Work2` + `ReloadDone`, the reload with a round still chambered): 46 tics → 47 frames.
  The game hides the gun for 1 tic and later 3 tics (`TNT1`); the 3D gun holds its pose there. The empty-gun
  reload (`Work1`, slide locked back) is not made yet.
- **Jackhammer shoot 1** (`Hammer.txt`, `FIREGAS`): E F G H E, 1 tic each, hit on F → 5-frame loop.
  Not made yet: the wind-down when you let go (HIHEABCDCB, 2 tics each) and the overcharge alt-fire.
- **Crowbar shoot 1** (`Crowbar.txt`, `Fire` + `Downswing`, one click): 29 tics → 30 frames; hit on tic 13.
  Where the game hides the bar the 3D bar is swung out of view. Not made yet: the held-button return
  swing (`Upswing`) and the heavy alt-fire strike.

## Fire rates, worked out from the game files (2026-09-17) `[inferred-static]`
No recording is needed: each weapon's state list says how many tics (1/35 s) pass between shots.
"Held" = fire button held down; the game re-fires by itself at the end of the cycle.

| Weapon | Tics per shot (held) | Shots per second | Per minute | Notes |
| --- | --- | --- | --- | --- |
| 9mm handgun | 6 | 5.8 | 350 | |
| .45 revolver | 12 | 2.9 | 175 | quick re-clicking can fire after 8 tics (NOAUTOFIRE + fire allowed on sprite G) |
| Pump shotgun | 30 (9 shot + 21 pump) | 1.2 | 70 | second shotgun actor `pumpaction2` pumps faster: 24 tics, 87/min |
| Sawed-off | 10 between the two barrels | | | then reload; alt-fire shoots both barrels in the same tic |
| Ingram (plain) | 3 shots every 8 tics | 13.1 | 790 | bursts of 3-2-3 tic gaps; aimed alt-fire: 2 tics, 1050/min |
| Ingram (suppressed) | 3 every 8 | 13.1 | 790 | aimed alt-fire 2 tics |
| Ingram (third version) | 3 every 6 | 17.5 | 1050 | aimed alt-fire 2 tics |
| FAL | 7 | 5.0 | 300 | scoped: 8 tics, 262/min |
| Musket | single shot | | | 15 tics of recoil animation, then reload |
| Napalm gun | 22 | 1.6 | 95 | flamethrower alt-fire: 8 flame puffs per 14-tic ammo cycle |
| Jackhammer | 5 | 7 | 420 | |
| Crowbar | 15-16 per hit (held, alternating swings) | 2.3 | 135 | one click = 29-tic swing |
| Pipe bomb | thrown | | | cook time up to about 21 × 5 tics |

Caveat: counted by hand from the DECORATE states (a state's action runs when it is entered, `A_ReFire`
jumps at once while fire is held). Worth one check in game with a stopwatch on the handgun if exact numbers matter.

## Getting a model into the game (2026-09-17) `[compile-verified]`-level only: built and read back, not run
GZDoomVR shows 3D weapons through MODELDEF (the bundled `WeaponsForVR.pk3` does this for Doom's guns: MD3 files,
+X forward, origin at the top rear, about 50 units long). Our pipeline, all in `kit/`:
- `gz_bake.py`: one shared UV atlas for every part, base colours baked to a 512×512 PNG (runs at the end of `build_revolver.py`).
- `gz_md3.py`: small MD3 writer. Hidden parts are collapsed to a point per frame; every triangle is written twice
  (both windings) so the face-winding convention cannot hide the gun.
- `gz_export.py -- gz_<weapon>.py`: reads every frame of the animation files, writes the MD3, the MODELDEF and a test `.pk3`.
- The MD3 was read back and drawn from its own data (frames 0, 1, 20, 77): gun, flash and reload poses are correct.
Test plan and what each outcome means: `revolver/gzdoom/TEST.md`.

## First in-game test: the revolver works in flat mode (2026-09-17, `/lm`) `[verified-live 2026-09-17, n=4 launches]`
The 3D revolver shows up in place of the sprite, fires (flash, kick) and plays the whole reload in the game.
Two fixes came out of it, both explained by the engine source (hh79/gzdoomvr tag gvr4.13.2.2, read by the session's reader):
- Flat mode puts the MD3 origin at the player's eye, so the flat build is exported in Blender camera space.
- MD3 +Y is the viewer's RIGHT; our first export mirrored the gun. Cross-checked against `Fist.md3` / `FistLeft.md3`.
Also from the source `[inferred-static]`: VR hangs the model off the controller in centimetres (hand at MD3 30, 0, -5);
`openvr_weaponScale` does not touch models; HUD models are not back-face culled; `Skin` overrides `SurfaceSkin`;
unmapped weapon frames fall back to the flat sprite. A VR build exists and is untested. Details: `revolver/gzdoom/TEST.md`.
Test harness: `tools/gzdrive.py` (window capture, scancode input, focus fix) and `tools/revolver_test.py`.

## First headset wear of the revolver (2026-09-17) `[reported 2026-09-17, n=1 wear]`
Shows up in the hand and *"feels awesome already and works really well"*, but sat 8-10 cm too high. So the engine's hand
point (MD3 30, 0, -5) is not mid-palm on Quest 3 controllers through Virtual Desktop; the VR build now puts the grip centre
9 cm lower (MD3 Z -14), close to where the bundled VR pistol has its grip (about -12). The lowered build is not worn yet.

## ✅ The revolver works in VR (2026-09-17) `[reported 2026-09-17, n=1 wearer]`
After seven headset rounds Tefa: *"it's pointing straight now. mission accomplished isn't it!! it works"*. Final VR setup:
grip about 7 cm below the engine's hand point, nudged 5 cm back toward the player overall (right/left cancelled out), reload
whole-gun movement cut to 40% (the player tilts the controller anyway), and `openvr_weaponRotate=-50` (was -40) in the test
config. Lesson: `+openvr_weaponRotate` on the command line does not apply; set it in the ini. The desktop shortcut
"Ashes 2063 VR - 3D revolver test" runs the test build with its own config copy.

## Our own GZDoomVR build: left hand for mods + stop-motion weapon hand (2026-09-17)
See `engine/README.md` (patch, build recipe). Test mod: `lantern/gzdoom/Ashes2063_lefthand_lantern_test.pk3`, built by
`kit/gz_lantern.py`: our Blender lantern as a world model, moved to the off hand every tic by a small ZScript event handler,
with a flickering dynamic light. Desktop shortcut on the home PC: "Ashes 2063 VR - Tefa engine test". Headset test pending.

## ✅ The left hand works: lantern in the off hand, lighting the world (2026-09-17) `[reported 2026-09-17, n=1 wear]`
First headset wear of our GZDoomVR build. The lantern follows the left controller and its dynamic light moves with it.
Fixes after that wear (not worn yet): light radius halved (55/62), light colour blue-white, and the lamp no longer bakes grey:
its glow materials are plain Emission nodes, which the first bake ignored. The glow now flickers in the game's own three
brightness steps and measured 66-tic order (`lantern/NOTES.md`), as three skins on sprite frames LHLN A/B/C.
Stop-motion hand at 12 updates a second felt bad; now a frames-to-skip setting starting at 1. See `engine/README.md`.

## Lantern, second wear (2026-09-17) `[reported 2026-09-17, n=1]` and what changed (not worn yet)
Tefa, with two headset screenshots: glows blue now, but the glass is a solid blue tube (no inner tube, no sparks), the keypad
is mirrored, the lid screen should not flicker, and the lantern rubber-bands instead of being fixed to the hand. Stop-motion dropped.
- **Three actors instead of one** (`kit/gz_lantern.py`): body (opaque), glass (`RenderStyle Add`, alpha 0.35, so the inner tube
  shows), sparks (additive; one model frame per distinct lightning picture, 12 of them, played with the Blender timeline:
  610 tics, rare 1-2 tic strikes).
- **Mirror:** world models in this engine want MD3 +Y = LEFT; held-weapon (HUD) models want +Y = RIGHT `[verified-live 2026-09-17, n=1 each]`.
- **Flicker mask** is now only materials named `...Glow`; the lid screen and LEDs stay steady.
- **Rubber-banding:** fixed in the engine with `FollowOffhand` (see `engine/README.md`).

## Lantern, third wear (2026-09-17): locked to the hand, but flat textures `[reported 2026-09-17, n=1]`
Tefa's screenshots: see-through glass and keypad now right, but the body, lid and core were flat colours. Two causes, both in
`kit/gz_lantern.py`: (1) Blender's `smart_project` / `pack_islands` silently did nothing in background mode, and the bake went to
the lamp's original UV layer, where every face covers the whole 16x16 pixel texture; (2) glow materials were reduced to one flat colour.
Now: our own UV layout written in Python (each face flat at true size, shelf-packed, about 890 texels per metre in a 1024 atlas)
on a new layer that is both active and the render layer; glow materials are baked as they are (cloudy glass, white-hot core).
Checked by looking at the atlas: weathering, rust specks and the glass pattern are there. Not worn yet.
⚠️ The Blender file itself was never changed (export only reads it). Grey in Blender = the viewport is in Solid mode: press Z.

## Everything is unlit from now on (2026-09-17, Tefa's rule)
*"can we from now, not have the light source or anything shining on whatever is being made, so i know exactly what it will look like?"*
- `kit/pixel_kit.py`: every material is now a plain Emission shader at strength 1 (node `GameColor`); `metal`, `rough` and `emit`
  are ignored. `studio()` and `fp_view()` no longer add lights. `gz_bake.py` bakes the materials as they are.
- All weapon files rebuilt; new pictures `progress/2026-09-17-*-unlit-v1.png`. The muzzle-flash point lights still exist as objects
  (the animations key them) but light nothing.
- Lantern (hand-built file): converted by `kit/unlit_lantern.py`: non-glow materials show their base colour flat, lights and the
  studio floor removed. The lit version is kept as `lantern/Ashes_2063_EP1_lantern_v07_lit_backup.blend`.
- Consequence: highlights, shadows and chrome shine no longer exist anywhere; if we want them, they get painted into the texture.

## Gloved hands on the shotgun (2026-09-20)

Tefa's brief, with a Duke-style screenshot as the reference: *"add hands to the gun ... black
gloves, the line where the wrist should start, make that black leather as well and fingers showing
so like half-gloves"*, and *"make a new blender file, one with all the animation"*.

**Files**
- `kit/shotgun_hands.py` — the hands. Fingerless leather gloves: glove over the back of the hand,
  the palm and the first knuckle; middle and tip segments bare; a raised leather **cuff** at the
  wrist, with a dark sleeve past it so the cuff reads as a *line* rather than black-on-black.
- `kit/anim_shotgun_hands_all.py` — builds **one** file holding the gun, the hands and **every**
  animation on one timeline, with markers: `SHOOT` 1–30, `RELOAD_FULL` 43–206,
  `RELOAD_PARTIAL` 219–294.
- `shotgun/Ashes_2063_EP1_shotgun_hands_all.blend` and its `_static` twin.

**⚠️ The left hand is parented to `SG_Pump`, not to `SG_Root`.** A support hand parented to the gun
slides through the wood every time the action is racked. Checked both ways in
`shotgun/progress/hands-2026-09-20/` (`pump-forward.png` vs `pump-racked-back.png`).

**Why the driver re-runs the existing animation scripts instead of re-typing them.** The timing in
`anim_shotgun_shoot1.py` and `anim_shotgun_reload.py` was read tic-for-tic from the mod's own
`Actors/Weapons/Shotgun.txt`, and the 164-tic dry reload matches Tefa's 162-screenshot recording.
That is the expensive part and it is already right, so the driver runs those files with four of
their helpers replaced and keys everything into one scene at an offset. Neither file is edited, so
a timing fix there is a fix here.

**⚠️ Three traps this hit, all recorded because they will recur:**
1. **The sub-scripts re-import the kit at their top**, which re-defines `key()`, `finish()` and
   `link_model()` and throws away the replacements. The first run therefore **saved over all three
   real per-animation `.blend` files** (restored from git). The driver now strips those
   `exec(open(...))` lines, and makes `save_as_mainfile` raise while a sub-script is running.
2. **Fingers cannot be chained by stepping and rotating each segment in turn** — the drift
   compounds and every fingertip ends up standing off the wood like a row of bricks. They are
   placed on an arc around the grip's cross-section instead.
3. **Tan skin on the warm-brown pump is invisible**, which is exactly where the support hand sits.
   The skin tone is pulled pinker and flatter to separate it from both the wood and the steel.

**Everything about the hands' size, pose and colour is by eye** `[hypothesis]` — the reference is a
screenshot of a different game. Tefa judges it.

### Second pass on the hands (2026-09-20, after Tefa's four screenshots)

**Both hands went through the gun, and both for the same kind of reason: I placed the fingers
against a shape I had imagined rather than against the shape that is actually there.**

- **Left hand — fingers were wrapped OVER the forend.** There is no room over the top of a
  pump-action's forend: the barrel and the magazine tube sit on it. Every fingertip came out
  through the barrel. They now wrap **under**, which is also how a support hand really holds a
  pump gun. Angles run 196° → 262° → 328° (left, bottom, right).
- **Right hand — the radius cleared the stock's WRIST but not its BELLY**, which hangs a further
  35 mm below, so the fingertips went straight through it and showed on the far side. The radius
  is now derived from the belly's actual bottom rather than guessed.
- **The index finger and the thumb both crossed to the wrong side of the gun**, ending up inside
  the receiver and inside the stock. Both are now pinned outside their own side, measured off
  `REC_HALF_W` and the stock's half-width.

⭐ **The habit worth keeping:** every one of these was a number that could have been read off
`build_shotgun.py` in two minutes. The kit already names `REC_W`, `MAG_Z`, `BARREL_R` and the rest
— the fix was to *use* them instead of eyeballing a clearance.

### The trigger hand feeds the shells (2026-09-20)

Tefa: *"the right hand needs to come off the weapon while left hand holds the front, so right hand
can insert shells into the gun"*. It now does: it lets go of the grip as the gun tips over, makes
one trip per shell — down out of sight, up with a round, push it into the port — and takes the grip
back at the end. Six trips on a dry reload, three on a top-up.

`anim_shotgun_reload.py` gained one thing only: a `LOAD_WINDOWS` list recording each shell's
(first frame, length). Nothing there uses it. It exists so a file that HAS hands can send the hand
to meet each shell **without re-deriving the reload's timing**, which is the one part of this that
was expensive to get right and must not end up written down twice.

Evidence: `shotgun/progress/hands-2026-09-20/reload-1..4-*.png`.

### The hands go into the game (2026-09-20)

**⚠️ The hands could not be exported while they were built straight into the animation file, and
the reason is worth knowing before anyone tries it again.** GZDoom cannot read Blender node
materials, so every part of a weapon shares ONE UV layout and the colours are baked into a single
PNG. Unwrapping needs real, local mesh data — and an animation file only *links* its model, so its
meshes are library data and cannot be unwrapped. The hands therefore had no UVs and no place in
the atlas.

So the shape of it changed, and it now matches every other weapon here:

| File | What it is |
| --- | --- |
| `kit/build_shotgun_hands_model.py` | **appends** the gun (a real copy, not a link), adds the hands, unwraps and bakes them together → `Ashes_2063_EP1_shotgun_hands_model.blend` + `gzdoom/shotgun_hands.png` |
| `kit/anim_shotgun_hands_all.py` | now just *links* that model, like every other animation file |
| `kit/gz_shotgun_hands.py` | the export profile. **Reads `gz_shotgun.py` rather than copying it** — the sprite sheet (which game letter shows which Blender frame) was read letter by letter out of the mod's own `Shotgun.txt` and must never exist twice |

The export profile changes exactly three things: the model is called `shotgun_hands` so the
hand-free build stays installable; every animation comes from the one all-in-one file; and reload
frames are shifted by `RELOAD_OFFSET` (42), where `RELOAD_FULL` starts on the shared timeline.
⚠️ That offset is the one number that can silently drift out of step with
`anim_shotgun_hands_all.py`, so there is an assert at the foot of the profile that catches it.

**In the game, flat** `[verified-live 2026-09-20, n=1 launch]`: 42 frames, 4,878 verts, 1,626
tris; it loads, idles, fires and reloads with no fallback to the flat sprite
(`_renders/live/hands-in-game/`). ⚠️ **In the flat view you barely see the hands** — the camera
sits to the gun's left, so the trigger hand is behind the gun and the support hand is underneath.
That is not a fault; the flat build exists to prove the model loads. **VR is where this gets
judged.**

Launcher: **`Play Ashes 2063 VR (shotgun + HANDS test).bat`**, beside the hand-free one so the two
can be compared. ⚠️ The revolver is deliberately left out of it — it has no hands yet, and mixing
them would read as the hands breaking when you change weapon.

## 2026-10-08 — the cube gun catches the game's real lights (flat, proven)

Tefa asked for real in-game light on the gun in VR. It already works: the engine lights the held model per pixel from
its own normals, and the md3 exporter writes correct normals. The 2026-10-06 "no normals" finding was a readout mistake
(`Material.Bright` is multiplied by the paint). Five painted flat runs and a metal shine map (needs a bump map beside
it) are in `tools/light_probe/`, pictures in `_renders/live/light-probe-2026-10-08/`. Two headset shortcuts
("light probe (colours)" / "light probe (real shine)") wait for Tefa. Next, once VR says yes: a shine map per cube weapon
from the exporter, and turn the baked per-face shade down so real light does the work.

## 2026-10-24 — the off hand is drawn mirrored; relaxed free left hand; every forge gun in the game (home PC)
- ⭐ **Everything drawn at the off hand (FollowOffhand) comes out with left and right swapped** `[verified-live 2026-10-24, n=1]`:
  the pump hand built as a true left hand was seen as "still the right hand :D just shaped different"; the same hand
  mirrored, as "it's a left hand now! it worked". It explains every free left hand since September reading as a right
  hand. With the relaxed hand the palm then faced out, so for this actor the swap acts on the file's up and down;
  lowering it by moving it UP in the file came out right ("height is right") `[verified-live 2026-10-24, n=1]`. Where
  in the engine the swap happens is NOT found `[hypothesis]` (engine/README.md).
- Free left hand (`tools/gz_left_hand.py`): the approved glove as a RIGHT hand in a relaxed pose, turned palm to the
  weapon, 3.5 cm lower, 4 cm back. Worn three times; the last change (4 cm back) is not yet worn.
- The lantern's hand is still built as a true left hand (lantern folder `lt_hand_pump.py`), so it will show as a right
  hand; Tefa wants the lantern with its hand designed together in Blender.
- Nine Episode 1 forge weapons in the game as still models (forge/README.md): flat check, all drawn, no errors
  `[verified-live 2026-10-24, n=1, flat]`. Placement and size per gun NOT yet seen in the headset.

## 2026-10-29 — a live scope on the FAL, and shine for it (dev PC, /pd)
- Tefa sent another modder's Brutal Doom VR pack (BD22Q) and asked for its scope in Ashes, plus the guns catching light.
  His pack has no light-catching guns (only muzzle and impact lights) `[inferred-static 2026-10-29]`, so ours is merged in.
- Built as our own code with his method: the FAL's eyepiece lens is its own part, exported as surface 0, and
  `scope/` draws a 3x camera picture on it while the FAL is held (`scope/README.md`). The FAL test pk3 also carries
  its shine. Model checked on the dev PC `[compile-verified 2026-10-29]`; the script is not compiled or run yet.
- Ashes is on the dev PC after all (`D:/ashes2063vr/`, stock gzdoomvr) `[measured 2026-10-29]`.

## 2026-10-29 — the player's body rig: torso, arms and walking legs (dev PC, /pd, Fable)
- Tefa: mechanics first, looks later; and the same afternoon, "legs animating with player speed". Full write-up and
  what each first sighting would mean: `engine/BODY-RIG.md`.
- Maths in `engine/body_rig.h` (pure, like the two-handed headers): neck 8 cm behind and 12 cm below the HMD along the
  head's own axes (stays put when nodding); chest yaw follows the head outside a 25° dead zone at 4/s and is pulled
  half-way toward the hands' midpoint; shoulders ±19 cm; two-bone IK arms to a wrist 6 cm behind and 2 cm below each
  controller, elbows out/down/back; hips 55 cm under the neck, capped where the legs reach; two-bone legs, knees
  forward, feet on the floor, bending when crouching; a walk cycle from the player's speed (0.65 m per cycle, 8 cm
  lift, feet alternate, stride shortens with speed, settles when standing, steps along the travel line so strafing
  steps sideways). 53 checks pass `[verified-numerically 2026-10-29, n=53]` (`engine/run_body_rig_test.bat`).
- Engine: `BodyPart` (int, 1..10) on any actor; `OpenVRMode::UpdateBodyRig` runs once per rendered frame right after
  the controller poses are read; `GetBodyPartTransform` turns a part pose into a model matrix through `GetPoseTransform`
  (the controller chain, so no `FollowOffhand` mirror expected `[inferred-static 2026-10-29]`); `RenderModel` uses it
  instead of the actor's position/angles, with one fixed matrix turning md3 axes (X along, Y left, Z up) into the
  part's frame; `hw_sprites` places the thing there for light and sector. Settings `vr_body*` (8). Builds RelWithDebInfo
  `[compile-verified 2026-10-29]`; branch quest-compat commit 629b030; `engine/gzdoomvr-body-rig.patch`.
- `body/build_body_test.py`: ten boxes straight to md3 (kit/gz_md3.py), centimetres with Scale 0.01, jacket / knit /
  jeans / boot / strap colours, a red patch on the LEFT upper arm as the handedness tell. 6 KB pk3. `--deploy` puts
  the engine build + the stock DLLs + the pk3 in `E:/Ashes2063VR-dev/body-test/` and writes the launcher
  `E:/Ashes2063VR-dev/Play Ashes 2063 VR - body test.bat` (`+vr_mode 0` for a flat check). Stamped with deployed.sh.
- Not run, not worn. The box sizes do not scale with `vr_body_height` yet; real-room steps do not move the legs.
- Left alone: an uncommitted `vr_debug_hudnormal` test knob in the engine tree's `hw_models.cpp` from 2026-10-18.

## 2026-10-29 — the body rig runs: flat and in the headset simulator (dev PC, /lm, Opus)
- Flat: the new engine and the body pack load, MAP01, no script errors `[verified-live 2026-10-29, n=1]`.
- Simulator (`body/run_body_test_sim.py`; OpenComposite + OpenXR Simulator + VR Bench + a test walker that turns to
  open space and pushes the player): the box body is drawn and follows the head and hands every frame. From the side
  (new `vr_body_preview` / `vr_body_preview_angle`): elbows reach the controllers, crouching bends the knees, walking
  steps, red patch on the LEFT arm = not mirrored `[verified-live 2026-10-29, n=4 sim runs]`. Pictures in
  `body/evidence-2026-10-29/`; a 51 s clip in MEGA `Videos/ashes-2063-weapons/` (Tefa asked for it).
- Walking speed now comes from how far the player really moved between drawn frames: the game's velocity read 0
  most frames because the test player was pinned against a wall `[measured 2026-10-29]`.
- The game crashes on close under the simulator route, with the body off as well: not ours `[measured 2026-10-29, n=3]`.
- Engine commit 6ad981f on quest-compat; `engine/gzdoomvr-body-rig.patch` refreshed. Write-up: `engine/BODY-RIG.md`.

## 2026-11-15 — Meshy guns: Tefa's Meshy models in the cube look, worn in the game (Developer PC, Opus)

Tefa made a shotgun and a Glock 19 in Meshy (image to 3D) and asked for them in the smudge-cube look: *"all that needs
to be done is filling the loose gaps and putting the bullet/shell eject on one side only"*. `sprite3d/meshy_kit.py`
turns a Meshy `.glb` into forge cubes: inside or outside by a six-ray vote (Meshy meshes are not closed), colours read
from the Meshy texture at 256 px and smudged in 3-cube blocks, the kit's mixed cube sizes (`sharp_kit.start`), and
helpers to fill gaps (`fill_box`, `fill_between`), split parts (`set_part`), take rust off (`derust`) and turn orange
into wood (`wood`, six colours read off a plank photo Tefa picked; only the numbers are kept).
- Shotgun `meshy_cube_pump.py`: the receiver's see-through window filled, the left port closed, the right port a dark
  pocket under a blocky-steel shell guard that slides open with the pump, the orange pump and grip turned to wood.
- 9mm `meshy_glock.py`: the slide-to-frame slit and pinholes filled, the top port closed on its left half, the rust on
  the frame and grip turned to worn grey.
- Into the game: `make_job_meshy_pump.py` (round 12's job, this port's 38-cube guard stroke, packed at 0.7 with the
  grip kept in the hand) and `make_job_meshy_glock.py` (the sharp 9mm's poses). The pk3s sit in `D:\Ashes 2063\3D
  blender\ashes shotgun meshy` and `...\ashes handgun meshy`; launcher "Play Ashes 2063 VR (meshy shotgun +
  handgun)", shortcut in "ashes tests".
- **Worn:** *"the guns felt amazing"* `[reported 2026-11-15, n=1 wear]`. Tefa also on the look: *"your final touch on it
  with cubekit makes it amazing"*.
- For the next Meshy model (Tefa asked): the texture size can be the smallest offered; the converter reads 256 px.
- **More Meshy guns converted (2026-11-16, not in the game yet):** the Stun Ram (Tefa's own concept, 0.85 m, slits
  sealed; `meshy_stun_ram.py`), the Junker Musket (1.39 m from MKTPA0; Meshy's open-shell barrel stretch rebuilt
  round; `meshy_musket.py`) and the crowbar (0.70 m; Meshy read the angled reference's V-slots as doubled tips, so
  each end is closed into one blade and a V-slot cut in from the top; `meshy_crowbar.py`). Tefa on all three: *"looks
  awesome again"*, *"that looks good"* `[reported 2026-11-16, Blender only]`. Sizes are still to be tried in VR.
- **Reference pictures** (`tools/weapon_refs.py`): every weapon of Ashes 2063, Afterglow and Hard Reset, one folder
  per version (attachments apart), on the Developer PC's desktop ("Ashes weapon references"); game pictures, never
  committed.
- **FAL, MQ11, heavy MQ11, silenced MQ11 (2026-11-16, Blender only):** FAL (1.33 m) with the ejection port cut on the
  right (bolt as its own part) and the cocking handle added on the LEFT, as on the real rifle (`meshy_fal.py`); MQ11
  (0.59 m with its stock unfolded) with the port on the right only (`meshy_mq11.py`); the heavy MQ11 built from two
  Meshy guns (`meshy_heavy_mq11.py`, `meshy_kit.transplant`): the heavy gun straightened 10 degrees, the MQ11's grip and
  magazine under its body, its stock 1.6x longer and 0.6x as wide; the silenced MQ11 with the heavy suppressor, darker
  (`meshy_mq11_silenced.py`). Tefa: *"we'll need to work out some kinks, but this is good, really good!"*
  `[reported 2026-11-16, Blender only]`. Open: the kinks (not named yet), a right-side port on the heavy body, sizes
  in VR, game parts and export for everything after the shotgun and 9mm.

## 2026-11-16 — the Meshy-look revolver, pass 2, and every Meshy gun in the game (Developer PC, Opus)

Tefa, on the Keeper's Meshy-look revolver: *"remove rust from it and replace it with some carved in scuffs and just a
weathered look, the shape is fine apart from a straight trigger and the trigger guard"*, with two photos of a stainless
S&W 625 (curved trigger, round guard). `sprite3d/meshy_look_revolver_pass2.py` works on the built blend (cubes read back
by `meshy_look_vox.py`): every rust-coloured side takes a neighbouring steel colour; 73 cubes on the flat sides carved
out one deep in short gouges, with a lighter lip under each so it reads as cut in; about 450 sides lighter as bright
scratches; worn top edges; the guard rebuilt as a round loop (teardrop, rounded in section) and the trigger as a curved
blade, both from a centre line in the same 1.7 mm cubes. The grip screw that lived in the trigger part is kept. Pictures:
`sprite3d/meshy/renders/meshy_look_revolver_pass2_*.png`; the blend in the transfer folder beside the Keeper's
(`meshy_look_revolver_v2.blend`, the original untouched) and in `D:\Ashes 2063\3D blender\ashes revolver meshy`.
`[not yet seen by Tefa]`

Then: *"please put all the meshy guns in the game and name the shortcut meshy guns test"*. `meshy_game_prep.py`
readies each Meshy blend for the export (a "grip" part cut out by a box read off a side view, the sharp gun's flashes
copied onto the muzzle, the revolver's reload rounds from the sharp revolver moved by its cylinder's offset);
`make_job_meshy_guns.py` writes each job from the sharp gun's frames, poses and kick, keeping only the parts the Meshy
gun has. Classes: revolver, FAL, JunkerMusket, Ingram (MQ11), Ingram2 (silenced MQ11), Ingram3 (heavy MQ11), Crowbar.
- Round 1 for the FAL, musket and MQ11s: one piece plus the grip, so they kick and flash (the FAL's and MQ11's bolt
  moves) but magazines and triggers stay still; the revolver moves fully. Sizes are the designs' own.
- The Stun Ram stands in for the JackHammer (Tefa: "it's the jackhammer"): held by the chainsaw's rear handle, the ram
  head is the jackhammer job's "chisel" and punches out on its firing frames, the throttle under the handle its trigger.
- Launcher "Play Ashes 2063 VR (meshy guns test)", shortcut "meshy guns test" in "ashes tests"; pk3s in
  `D:\Ashes 2063\3D blender\ashes <gun> meshy`. `[not yet loaded]`

## 2026-11-16 — the slim Meshy-look sawn-off; the revolver's sight no longer orange (Developer PC, Opus)

Tefa: *"change the double barrel, it's too fat and bulky"*, with a photo of a slim side-by-side coach gun (outside
hammers, thin barrels, slim wood fore-end, curved pistol grip): *"tweak our latest sawed off accordingly, to look
slimmer ... but still blocky and in the style of other meshy weapons"*, and *"remove the orange from the revolvers
sight"*. `sprite3d/meshy_look_sawed_off.py` (a forge design, painted as the Meshy-look revolver by `meshy_look.py`):
the sharp sawn-off's length, breech and muzzle; barrels 4.2 cubes round instead of 5 (3.5 was tried first and looked
thinner than the photo); no heavy rib, tape or blue cloth; the action as wide as the barrels and about half as deep,
with side plates and two hammers; a slimmer curved grip with a steel butt cap; very little rust. It breaks open on its
own hinge under the breech (`sharp_settings.MSAWN_*`, read by `make_job_meshy_guns.py`, which drives it with
`make_job_sawed_off.py`'s poses). The revolver pass 2 now takes the orange insert off the front sight too
(`meshy_look_revolver_v3.blend`). Both in the "meshy guns test" launcher. `[not yet loaded]`

## 2026-11-16 — the lantern: no hand, 25% smaller, a square handle (Developer PC)
Tefa asked for the hand off the lantern "for now", the lantern 25% smaller, and a square handle instead of the "half
moon". Done in the lantern's working folder (its NOTES.md, 2026-11-16 entry): hand switched off by one setting, the
lantern built from 25% fewer cubes of the same size, the handle straight up and across with small rounded corners. Only the
lantern parts were swapped into the lantern test file every launcher loads; its shine map remade to match. Old files
kept in that folder's `backups/before-no-hand-2026-11-16/`. Not loaded or worn yet.

## 2026-11-27 — the Meshy set: every Ashes gun of all three episodes remade, in the cube look (Build PC, Opus)

Tefa remade every gun in Meshy except the JackHammer (the Stun Ram of 2026-11-15 is used again) and asked: *"give them
the blocky cubekit treatment, using different cube sizes, scratches need to be cut out continuously (not dotted cut
outs) with very fine small cubes. gun barrels have to be empty inside like actual pipes and the moving parts on the
weapon all have to move as expected ... don't put hands on the weapons just yet, only make the guns and lantern for now,
size them up referencing the pump action shotgun's size and remove all weapons from the game that we have used before,
lantern as well. please do all episodes ... put the first versions - un-upgraded ones in the game"*. Tefa chose "all
at once, pictures at the end" for this batch (asked, because the standing rule is Blender work together step by step).

**Scripts** (`sprite3d/`, all `m2_*`):
- `m2_kit.py`: `load` (meshy_kit's mixed cubes), `bore` (a round hole in quarter cubes along the barrel, open at the
  muzzle, its lining darker the deeper it is; only the lining, so a thin barrel keeps its outside colour),
  `cut_scratches` (wandering lines walked in half-quarter steps, every quarter cell on the line cut one deep, the floor
  showing bright metal, on wood darker wood).
- `m2_anim.py`: moving parts read from the game's own weapon states, so the same code serves all three episodes: fire
  states (bright frames = the shot: kick, trigger, recoiling parts back, flash 1/2/3), cycle states (pump, lever, cock
  ...: a triangle out and back), reload states (magazines drop, are gone, come back; break actions and swing-out
  cylinders open, stay open, close; loop states slide rounds in). Named ready states claim their frames first.
- One design per gun, `m2_<gun>.py`: its file, real length, measured parts (`m2_probe.py` sections + gridded side views),
  `CLASSES` per episode (first versions only) and its `RIG`. `m2_make.py build|export|all <gun>|all` builds the blend,
  exports one pk3 per gun and episode (every gun packed at 0.7 with its grip kept in the hand, the scale of the Meshy
  shotgun Tefa wore on 2026-11-15, so the sizes hold against each other).
- `m2_lantern.py` + `m2_lantern_world.py`: the Meshy lantern (body, see-through glass, the glowing tube; the space
  between emptied) on the September off-hand lantern actors, the bare left hand never shown.
- `m2_launchers.py`: one launcher per episode, only the new packs plus fire lights / VR fixes / two-handed aim.

**Sizes** (real lengths; all packed at 0.7): pump 0.67 m, sawn-off 0.48, revolver 0.30, 9mm 0.186, police pistol
0.19, MAC 0.55, FAL-slot rifle 1.00, AR-15 0.99, modular 0.84, musket 1.15, flamethrower 0.95, lever 1.00, hunter 1.10,
crossbow 0.85, Thumper 0.73, lazer gun 0.20, crowbar 0.75 (turned level: Meshy laid it on a 27 degree slant), pipe bomb
0.28, bowling ball 0.218, JackHammer 0.85, lantern 0.28 tall.

**Guessed, for Tefa to judge** `[hypothesis]`: which piece of the Junker Musket is the "bullet cover" (read as the cream
lever on the receiver's right; it flips back on a reload); the rifles' bolt is the right side of the receiver over the
port sliding back; the lever and break-open angles; every hinge sign is from the exporter's maths, not seen moving.
**Not here yet:** the Killer P.I.G. (no Meshy file), the suppressed/upgraded builds, two-handed aim for the Afterglow and
Hard Reset long guns (the two-handed pack lists Episode 1 classes only), hands.

### 2026-11-28 — Tefa's first headset run of the Meshy set
Tefa: *"for some reason afterglow doesn't start at all and hard reset only has the bowling ball. episode 1 weapons
look great just need their sizes adjusted, but not today"*. `[verified-live 2026-11-28, n=1, Tefa's word]`
- Episode 1: the guns look great; sizes to adjust (next session).
- Afterglow: the VR launcher does not start at all. The flat check of 2026-11-27 did start it, so the difference is
  the VR run (vr_mode 10, ashes-vr-3dtest.ini) or something changed since. No log was written (the VR launchers have
  no +logfile; add one first). Lead to check: gzdoomvr-tefa\gzdoomvr.exe is dated 2026-11-27 23:47, after the flat
  checks (23:18): another session may have swapped the engine. `[hypothesis]`
- Hard Reset: only the bowling ball in hand, although the launcher gives all ten. The flat check saw the same thing for
  the Thumper (it showed the ball) and it was put down as switching timing; that reading is now doubtful. Leads: the
  episode's start (a map script that clears the inventory and hands out the ball after the command-line gives), or
  the give order (BowlBallWeapon last). `[hypothesis]`
- Tefa: no game starts tonight; continue tomorrow.

### 2026-11-28 — sizes, right-side ports, the scratch rule, dark silver, the new Machine Pistol (Build PC, Opus, Blender only)
All built and packed in background Blender; nothing worn yet (Tefa: the game check comes last, and ask before starting
Ashes). `[measured]` on the renders and side maps; not seen in the headset.
- **Sizes** (Tefa: *"handguns 1.7 x the size, all the other guns 1.3x bigger and shifted forward 15 cm all of them"*):
  `m2_make.py pack_size`, the grip kept in the hand, then 15 units forward along the barrel. Melee, throwables and
  the lantern keep theirs. The new Machine Pistol: *"sized like the pistol, but 1.5x bigger"*, read as its body
  (receiver to muzzle, stock left out) 1.5x the 9mm's length in the hand: 1.37x. Ask Tefa if that reading is right.
- **Ports and guards on the right only** (Tefa, every gun): 9mm (mirror), pump (pocket on the right, the left window
  filled and painted; the gap over the guard lidded), police pistol (dark strip, mirror), lever shotgun (window
  painted from the receiver behind it: the right has it faintly too, so a mirror copies it back), Junker Musket (the
  lever's "ghost" on the left was the filled middle taking the lever's colour through Meshy's open receiver; painted
  plain, its foot too, and a hole behind the lever filled), Machine Pistol (left window and slots painted with the
  flank's mean colour per height). Tool: `m2_sidemap.py` (wood/metal or `lum` map of one side) finds them.
- **Scratches** only a tiny bit lighter, floor and walls (a rule for every game, PREFERENCES.md).
- **Dark silver** metal for the 9mm and the pump; rust on the 9mm's metal, not the trigger guard; scuffs and 40 cuts
  on the pump. Tefa: pump *"colour is great"*; 9mm *"still too bright but colour way better"* (DARK_SILVER 56,59,64).
- **Pump clean-up**: trigger 4 cubes forward, the right port frame only a little darker (0.8), and the grip and pump
  handle all wood by place (darker 0.8, duller 0.35), so no orange specks on the barrel and no grey in the wood.
- **Machine Pistol one-handed** (Tefa: *"not a two handed weapon and has to be steered by right hand only"*): Ingram,
  Ingram2, Ingram3 off `LONG_GUNS` and off the built two-handed helper pk3 (old copy kept in its archive folder).
- The police pistol and lever shotgun (Hard Reset packs) were held back while another session worked on Hard Reset
  VR, then packed once it was done. Tefa on the Uzi's size: *"uzi should be noticably bigger than the 9mm"*; 1.37x
  (its body 1.5x the 9mm's length) stays.

### 2026-11-28 — Tefa's Episode 1 wear of the resized set, and the fixes
Tefa: *"junker musket is way too big, needs to be 25% smaller. uzi 10% smaller. 9mm 5% bigger . revolver 15% smaller.
crowbar extended in the middle straight bit and it's too fat - also the pointy part is facing the player and needs to
be rotated 180 degrees ... pipe bomb needs to be 5% bigger and the wires on it coloured red and yellow, properly
connected - there is a wire that has a gap in it. pump shotgun 10% bigger, sawn off 20% bigger."*
`[verified-live 2026-11-28, n=1, Tefa's word]`
- Sizes: `m2_make.SIZE_TUNE` on top of the group sizes; re-packed.
- Pipe bomb: Meshy's wire colours cannot be told from the rusty pipe (top colour map), so the raised wire parts are
  carved off and two clean one-cube wires laid: red left cap -> box, yellow box -> right cap.
- Crowbar: "the pointy part" is the hook's tip (Tefa chose it of the two readings). Rebuilt through a map from the
  Meshy: middle +40 cubes, 2.5 cubes off every side (distance to the Meshy's skin), and the arm's leaning part (above
  z -64) turned about x 212 so the tip points forward. Turning the whole arm left a step at the U: only the leaning
  part turns. `[measured]` on the renders; not worn yet.

### 2026-11-29 — the Episode 1 recheck: sizes settled
Tefa, after wearing the resized set: *"sizes look pretty damn good now, all now left to do is some little tweaks in
blender and animations, and hands as well.. but that is for another time."* `[verified-live 2026-11-29, n=1, Tefa's word]`
- The sizes in `m2_make.SIZE_TUNE` (d8fabea) stay. The crowbar and pipe bomb were in the same run; no complaint.
- Next, another day: small Blender tweaks (which ones still to be asked, gun by gun), the animations, the hands.

## 2026-12-12 — three new Meshy upgrades: Silenced Machine Pistol, Michonne Ultra, Classic Shotgun (Build PC, Opus)
Tefa's Meshy app models of the night (its project folder; copied with game names into "Ashes latest from Meshy"):
- `m2_silenced_mp.py` (Ingram2, Episode 1 + Afterglow, "Michonne Special" there): Meshy kept the Machine Pistol
  exactly and added the suppressor as a second unpainted piece; `m2_merge_parts.py` joins pieces into one, the others
  painted with the main piece's colour at a chosen point (the muzzle's dark metal). Same scale and parts as
  `m2_machine_pistol.py`; the bore runs on through the can (x 162-200 on the barrel line); a small flash.
- `m2_michonne_ultra.py` (Ingram3): the welded MP5K-shaped SMG; trigger, magazine, bored flash hider, the port Meshy
  painted on both sides covered on the left; no bolt part (the cocking handle could not be told apart).
- `m2_classic_shotgun.py` (pumpaction2, Episode 1 only): Meshy's "wasteland retro blaster", read as the Classic
  Shotgun from Tefa's "the other variant of the shotgun" `[hypothesis]`; wooden pump slides 20 cubes, upper barrel
  bored, the wrapped muzzle kept.
- `m2_make.py`: MACHINE_PISTOLS share the Machine Pistol's size in the hand.
- Flat [measured 2026-12-12, n=1]: all three load and show in hand. Where each sits in the hand is the same rule
  as every m2 gun (PACK_GRIP); the Ultra has its grip at the rear like the pump, the Machine Pistol family further
  forward: judge in the headset.

## 2026-12-15 evening — darker thugs, Nomad and Blackwater on the pretend headset, the huge enemies' frame cost (Build PC, Opus)
- Darker signal colours shared: `tools/signal_dim.py` (moved out of overnight_make.py, pixel-identical on a random
  test picture for all seven colours `[measured 2026-12-15]`).
- `cube_thug.py --dim <colour> --picture <front> [--pic-min] [--picture-check]`: the darker colours on the Meshy texture;
  the front picture laid on the rest (A-pose) body at one scale centred on the head (`enemies/tools/front_picture.py`;
  cube_enemy.py's row stretch would squeeze the torso between outstretched arms). Fits: 9mm 0.73, revolver 0.81,
  Outlaw 0.90. The thugs' red and green were already as dark as the settled colours (mohawk mean 45,82,41): texture
  only ≈ unchanged; with the sprite as picture the crossed arms and gun land on the chest. Built both ways, nothing in
  the game yet (board ASH-046). `enemies/tools/build_thugs_darker.sh`, `enemies/tools/stand_view.py` (front + 3/4).
- `tools/episode_sim.py`: any episode on the pretend headset (OpenComposite engine copy + OpenXR Simulator + VR Bench),
  pictures, frame times (the simulator's frame_timing), `--flat`, `--hold`, `--map none`. The simulator gives no
  picture for an OpenGL game (F-118), so the pictures are the game's own mirror window, put on top WITHOUT activation
  for 0.6 s and grabbed from the screen (PrintWindow gives black for GL).
- Nomad: MAP01 in VR, both eyes `[verified-live 2026-12-15, n=2, pretend headset]`. Blackwater: MAP12 black under
  OpenGL in every engine (F-458), MAP11 and the title map fine.
- The pretend headset was set to Quest 3 native (3840x3552 an eye, by another session): its own copy then cost 105 ms a
  frame. Runs here at 2016x2112 (settings.json backed up and put back after). Even then it adds ~18 ms a frame for an
  OpenGL game: judge cost by the game's GPU time, not by fps.
- Huge enemies, GPU ms a frame (both eyes, 2016x2112): none 2.7, one Major Meltdown + one Warlord 4.2, three of each
  7.4 `[measured 2026-12-15, n=1]` (`tools/perf_big_pack.py`, setting `perfbig`). Second round spoiled: SteamVR started
  meanwhile (GPU 480 ms a frame). Trucks over 32 MD3 surfaces (F-459): `tools/md3_merge.py`.
- Major Meltdown (the "trucks") is a SPRITE enemy (TBOS frames) defined in `Actors/PLAYER/Arcade.txt` of Afterglow and
  Blackwater, with arcade sounds and -COUNTKILL: most likely the boss of the in-game arcade mini-game `[inferred-static 2026-12-15]`.
  The big trucks parked in the levels are map geometry (TRUCK1-5 textures), not sprites and not ours. No episode ships a
  3D model of either (the only MODELDEFs are a debug radius model and Hard Reset's guns).
- Bigger cubes on the huge enemies (ASH-047, Tefa: "make it from bigger cubes so it ... doesn't exceed what normal enemies
  cost"): `cube_enemy.py --cube-scale N` grows every size in the mix; it also joins surfaces down to 32 by itself
  (F-459). Built in `D:/Ashes 2063/3D blender/big cubes 2026-12-15/`: Warlords x2.5 = 50-59k triangles (were ~380k);
  trucks x5 = 31-49k (too mushy to read), trucks x3.5 (`x3.5/`) = 70-111k. Pretend headset, the same setup as the
  first round (Nomad MAP01, -nomonsters, 2016x2112, label perfbig): GPU p50 none 2.66 / 2.68; one x5 truck + one
  Warlord 2.89 (+0.2); three of each x5 3.21 (+0.5); three of each, trucks x3.5, 3.32 (+0.65), against +4.7 ms for the
  overnight models `[measured 2026-12-15, n=1 each]`. Logs `2026-12-15-bigcubes-vr`. Claude's pick: trucks x3.5, for
  Tefa's word. Sheets: `trucks - now, middle 3.5x, big 5x.png`, `warlords - before left, after right.png`.
- Blackwater MAP12 black under OpenGL (F-458) = jumping straight into a map with +map: the whole frame (HUD too) stays
  black until the menu has been opened once (a ZDoom forum report says the same). Bisect pk3s (effects off, no things,
  no scripts, all three) all stayed black, so it is not the map's content `[measured 2026-12-15, n=1 each, flat]`; the
  probe `D:/Ashes 2063/blackwater map12 tests/bw-menuprobe.pk3` (StaticEventHandler: main menu open at ui-tic 280,
  closed at 385) makes MAP12 draw flat and on the pretend headset, both eyes `[verified-live 2026-12-15, n=1 each]`.
  gl_debug shows "No active program" right after the map title on MAP11 too, so that line alone is not it. Reader's
  hypothesis (`engine-research/2026-12-15-blackwater-map12-opengl.md`):
  FShaderManager::mActiveShader drifts from the real GL program (three direct glUseProgram paths); the menu's blur
  pass resets it `[hypothesis]`; untested splits: probe with gl_menu_blur 0, plain +map with wipetype 0. Launcher
  `Play Ashes Blackwater VR.bat` starts at the title screen, so New Game goes through the menu `[inferred-static]`.
  Yesterday's "MAP11 draws" was HUD, gun and one lit piece on black: MAP11 is mostly dark, cause not checked.
- Blackwater models (ASH-048): reader's list `overnight 2026-12-15/blackwater_list.txt` (9 new enemies, 6 new guns;
  the base guns and the Black Water gang were already made); sheets `tools/blackwater_sheets.py`; picks and order in
  `overnight 2026-12-15/blackwater/queue.txt`. Four enemies built 2026-12-15 (53-125k triangles); the queue was then
  stopped for low memory (F-461) with ComfyUI still running in the tray: quit ComfyUI before a TRELLIS queue.

## 2026-12-16 evening: bones in the engine proven; the asset rules and the Scavenger plan proposed (ASH-053)

- The engine loads IQM models with bones and bends the skin smoothly; stored animations play from states and from
  script `[verified-live 2026-12-16, n=2 runs, flat]`. Scripts cannot move single bones in the unchanged engine
  `[inferred-static]`; our addition `engine/gzdoomvr-bones.patch` (engine commit 560a512, branch `bones`) lets script
  and C++ turn any bone, over an animation or instead of it `[verified-live 2026-12-16, n=1 run, flat]`. Proof: a
  three-joint test finger written straight to IQM (`body/bones/`), pictures in `body/bones/evidence-2026-12-16/`.
  Full write-up, limits and what is not established: `engine/BONES.md`.
- The bones engine is installed BESIDE the usual one (`gzdoomvr-bones/` in the game folder); no launcher uses it yet.
- **2026-12-17, Tefa answered:** the rules agreed as written, the hand as its own master joined inside the cuff,
  the A-pose with fingers slightly spread, free 3D route first then Meshy for the body if needed: all yes. The 33
  old headset tests on the board went on hold (the restart from zero).
- Written 2026-12-16 as proposals, agreed 2026-12-17: `body/STANDARDS.md` (metres, facing, origin, 53 bone names matching Enhanced VR
  Presence's finger joints, gun markers, the VR budget) and `body/SCAVENGER-PLAN.md` (a stand-in body through the
  whole chain first; the hand as its own master joined at the cuff; free 3D route first).
- Trap: test actors with the sprite name `PLAY` and `+NOBLOCKMAP +NOINTERACTION` were not drawn at all `[measured, n=3]`.

## 2026-12-23 (/pd, no game started): one-handed long guns spray, a reload waits for both hands (ASH-058, ASH-060)

- Both rules are written in our engine and build; the numbers are tested on their own (16 checks); nothing has run.
  Full write-up, the hit table and what is not established: `engine/HAND-RULES.md`.
- "20% accuracy" became 9.16 degrees each way = 1 shot in 5 on a man at 15 m `[verified-numerically 2026-12-23]`. Up close a long gun
  still hits (95% at 4 m).
- Every gun of all four episodes reloads by itself when fired empty (`Fire` goes to `Reload`)
  `[measured 2026-12-23, the weapon scripts]`; so the rule sits on the weapon's Reload state, not on the B button.
- `handrules/`: a small add-on that names the long guns for launchers without our 3D guns.
- The next run is one command, after Tefa's yes: `python body/quest-avatar/run_evp_sim.py rules`.
- Inbox drained: the Blackwater MAP12 reading moved to `engine-research/2026-12-15-blackwater-map12-opengl.md` (cause
  known since 2026-12-15, above); its superseded geometry file, the two OPEN-heading notes and the Run 5 note (already
  in the control profile's KNOWN.md) are done. From the Run 5 note, worth keeping: the home PC's NVIDIA driver went
  from 617.42 to 621.14 between 2026-11-02 and 2026-11-06 `[measured 2026-11-06]`.

## 2026-12-23 afternoon (/pd, the pretend headset with Tefa's yes): the hand rules run, and running moves to the left stick (ASH-068)

- `run_evp_sim.py rules noapp`: all 12 hand-rule steps and all 9 running steps pass on engine 394a971; `zones hold noapp` passes on it too
  `[verified-live 2026-12-23, simulator, n=1 on the final engine]`. Pages: `engine/HAND-RULES.md`, `engine/STICK-RUN.md`.
- **Two faults found by the first runs, both fixed:** the one-handed spray also turned the laser sight's ray (its dot would have danced)
  and the pump's shell casing. Rule now: only what does damage scatters. The test first expected 6 pellets and counted 70, then 7:
  the count was right to complain both times.
- Tefa's answers: run on the left stick click, yes (ASH-068); zero spread with both hands on, no (ASH-067, out).
- Installed for Tefa's wear: the engine, the ini without `LShoulder=+speed`, and the hand-rules add-on in "Ashes 2063 VR - Koopa body
  test" (and "... with holsters", the same file). What was there is kept beside it in `before-hand-rules-2026-12-23/`. Both launchers
  dry-checked (every file they name is there); not started on Tefa's own headset.
- The runner's modes add up now (`zones hold noapp` in one start), and the game crashes on closing on the pretend headset as
  before (known, KNOWN.md).
