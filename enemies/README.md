# Ashes 2063 enemies in 3D cubes (work in progress, test stage)

The enemies' own notes. The weapons keep theirs in `../NOTES.md`; this folder has its own so the two never edit the same
file. Started 2026-11-29 on the Workshop PC. Fan project: no Ashes 2063 files are in here. The enemy's look comes from
VR Workshop's own Meshy model; the game's sprites were used only as a reference, on that PC, and are not committed.

## The Vulture Thug (the 9mm enemy, `PistolThug`, sprite `VUL1`)

From the game's own actor (Ashes2063Enriched2_23.pk3, `Actors/Enemies/Enemies.txt`): health 30, speed 8, radius 15,
height 58, mass 80, scale 0.8. Missile: two shots of `BulletTracerSmall` (speed 125, fast 160, damage 6-12), spread
random -9..9 degrees. Death G-L, gib death M-U.

![the poses](vulture_thug/renders/poses_side.png)

**What is built** `[measured 2026-11-29, n=3, flat, from the game log and screenshots]`:
- `vulture_thug/cube_thug.py` (background Blender, about 3.5 minutes): the Meshy .glb in cubes of 27.2 mm (8 times the
  weapons' 3.4 mm cube, about one pixel of the sprite; the weapons' cube would make a man millions of cubes). The
  smooth body is cut into thighs, shins, upper arms, forearms and head at joints measured from the mesh, each pose turns
  them, and every pose is made into cubes on its own (stop-motion). One MD3 per pose, one skin, MODELDEF on the game's
  own VUL1 frames: idle V, walk A-D, half aim W, aim E, fire F, pain G-H, falling I-J, lying K-U.
  `blender -b --factory-startup --python cube_thug.py -- <meshy.glb> <out folder>` (needs blender-cubekit beside this
  repo, or set `CUBEKIT`).
- **The wall fake** (`vulture_thug/zscript.txt`): a thug killed by a shotgun (`pumpaction`, `pumpaction2`, `SawedOff`)
  is hidden and a cube body (`CubeThugBody`) is thrown away from the shooter, 6-16 units a tic by distance. Every tic
  it looks ahead along its flight; at a wall (solid, or a ledge higher than 40 units) its back is put against it, a
  blood decal goes on the wall, and it plays hit, slide, sit. Without a wall it lands on its back. A close shotgun
  kill would gib him: the plain death is used instead so no gibs fly off the cube body. In the test it hit the wall
  at t+6 tics, slid at +11, sat at +19, 11 units from the wall, the same tic for tic in all 3 runs.
  Only a kill by the shotgun's own pellets throws him: damage marked as an explosion (barrel, grenade) or dealt by a
  missile (rocket) does not, even with a shotgun in hand. The test kills one thug each way; neither was thrown.

**Size, per pose** (printed by the cube build; solid cubes before merging, triangles as drawn; stand.md3 holds the 5
frames of the fall at the same size):

| Pose | Cubes | Triangles | | Pose | Cubes | Triangles |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| stand | 9,366 | 6,234 | | fire | 9,763 | 6,786 |
| walk1 | 9,600 | 6,820 | | thrown | 10,188 | 7,896 |
| walk2 | 9,383 | 6,582 | | wallhit | 11,709 | 9,524 |
| walk3 | 9,551 | 6,674 | | slide | 11,019 | 8,212 |
| walk4 | 9,451 | 6,454 | | sit | 10,443 | 8,042 |
| aimhalf | 9,609 | 6,504 | | | | |
| aim | 9,708 | 6,664 | | | | |

One thug on screen draws one pose: about 6,200-9,500 triangles, so ten thugs are under 100,000. Not yet measured in
the headset `[hypothesis]`.

![the wall poses](vulture_thug/renders/wall_poses_side.png)

**Real colours (2026-11-29, Build PC):** the textured Meshy export (`Meshy_AI_9mm_punk_20261129_texture.glb`, same mesh as the generate export, so every joint and pose carries over) is read the way the guns are: the texture shrunk to 512, read at the nearest surface point of each posed cube, half the cube's own colour and half its 2-cube block's, and a small cube-to-cube brightness wobble. The untextured file still gets the placeholder colours. Pictures: `vulture_thug/renders/textured_*.png`.

![textured, six views](vulture_thug/renders/textured_six_views.png)

**Guessed / not done** `[hypothesis]`:
- Colours: from the texture since 2026-11-29 (above); not yet seen in the game or the headset.
- The pose angles are by eye; joints split cleanly, so knees and shoulders can look torn close up. The aimed pistol
  tilts a little up. Meshy's own rigging could give smoother poses to voxelise.
- Not worn in the headset yet. Whether the throw and timing feel right in VR is the open question.
- The thug's dropped pistol stays where he died, not where the body lands.
- A kick or punch while a shotgun is in hand is not told apart from a shotgun shot, so it would throw him too.
- The body is put against the wall while still in the air, and the wall check is one ray at chest height: thin posts
  and door frames can be missed.

## The revolver Vulture Thug (`RevolverThug`, sprite `VUL2`): the goon

Built 2026-11-29 on the Build PC from the same Meshy body (`cube_thug.py ... goon`; Tefa: "make the revolver goon look like this too, just with different hair colour and all over head, not just a mohawk - the one game uses, thinner and brown boots, no shoulder spikes", "no crowbar in hand!"):
- **thinner:** width and depth below the neck times 0.88 (the head keeps its size); the joints move with it;
- **hair:** the green mohawk cubes go, and a round cap of ginger-brown hair (the VUL2 sprite's colour) one cube outside a skull shape measured from the smooth body, down to a hairline that is high at the forehead and low at the back; it turns with the head in every pose;
- **brown boots:** below 0.36 m the cubes keep their brightness but turn leather brown;
- **no spikes, no crowbar:** they are part of the one Meshy mesh (no separate pieces) and their paint is not distinct enough to cut by colour (tried, `[disproved 2026-11-29]`), so cubes only one or two thick are shaved off inside three areas: the left hand's crowbar and both shoulders;
- own models (`models/cubegoon`), MODELDEF for `RevolverThug` and `ThugTalkative2`, its own cube body `CubeGoonBody` (sprite `CTGN`) for the shotgun wall throw. The zscript rides in `thug_test.pk3` only: load both packs.

![the goon](vulture_thug/renders/goon_views.png)

## Mixed cube sizes and the goon's goggles (2026-11-29, Build PC)

Tefa: "when we mod these older games and create assets like these, i always mean different size cubes". Both thugs now go through the guns' mixed fill (`sprite3d/sharp_kit.chunky`): double cubes inside and on flat parts, whole cubes on flat faces, half cubes on curves. The one-size cells still decide the shape (cuts, hair, boots); inside them the posed mesh and the added shapes decide each half cube. Cells with three or fewer solid neighbours stay whole, so thin bars (the crowbar) do not break up. The goon got basic goggles (Tefa: "the revolver thug needs basic goggles"): two round dark lenses with rims and a shine, a bridge, an olive strap round the head (`goggles_at`, `GOGGLES`).

Cost: about 30,000-50,000 triangles a pose (the one-size build was 6,000-9,500) in 23-37 MD3 surfaces. Not yet measured in the headset with several on screen.

![mixed thug](vulture_thug/renders/mixed_thug.png) ![mixed goon](vulture_thug/renders/mixed_goon.png)

**Next: real motion from Meshy.** The Meshy desktop agent rigs a human or four-legged model and animates it from its motion-capture library; a skill on the Build PC (`~/.meshy/skills/ashes-enemy-handoff`) tells it which actions and where to save (`D:/Ashes 2063/3D blender/meshy handoff/<enemy>/`). The builder will then sample those frames instead of the hand-bent poses.

## Install for a test (not a release)

Into the Ashes 2063 folder that holds `3DWeapons\`: the built `thug_test.pk3` in `3DWeapons\enemies\`, and a launcher
that calls the 3D Weapons one by its full path with `-file ".\3DWeapons\enemies\thug_test.pk3"`. (The full path
matters where `NoDefaultCurrentDirectoryInExePath` is set: cmd then will not run a .bat by its bare name.)

## Test tools (`tools/`)

- `ashes_shot.ps1`: start the game flat in a window, wait for the map, take pictures of the window, close the game by
  its own window close. It TAKES THE FOCUS for each picture. Steps are only `SHOT:<name>` and `WAIT:<seconds>`; the
  game is driven by a ZScript test pack given with `-Extra` (console commands typed into the game never arrived). The
  game draws with OpenGL, so a window capture (PrintWindow) is black; a screen copy of the window works.
- `thug_preview/`: a row of thugs frozen on each frame, in front of the player.
- `wall_test/`: gives the pump shotgun, kills a thug in front of a wall through the game's own damage call, and logs
  every frame of the cube body (`walltest:` lines in the log). Two more thugs die with the shotgun in hand, one by an
  explosion and one by a missile; the log line `bodies after explosion and missile kills` must say 1. Pack a folder's two files into a .pk3 to use it.
- `repack.py`: replace files inside a built pk3 (a script change does not need the 3.5-minute cube rebuild).

## To do

- Split `cubes()` and `export()` in `cube_thug.py` into helpers (Inspector I-0002, I-0003: nested 6 deep). On its
  own, with the outputs compared byte for byte before and after.
- A textured Meshy export, then real colours instead of `region()`.
- Wear the wall fake in the headset; tune the throw (6-16 units a tic), the pose timing and the wall gap.

## The red shotgun thug (`shotgunthug`, sprite VUL3; DeadBandit, GibbedBandit) - 2026-12-01, Build PC

Tefa's own Meshy body (red leather jacket, A-pose), rigged and given ten library moves by the Meshy app (hand-over in
`D:\Ashes 2063\3D blender\meshy handoff\red-thug`, instruction in the Desktop refs folder 001). Tefa: "the red one needs a
pump action shotgun and some animations like the other thugs".
- `cube_thug.py ... red --anim red-thug_animated.glb`: the `red` variant. His moves (`MESHY_RED`, matched to Meshy's
  names loosely, at a share of the way through each move): ready stance (Lower Weapon, Look, Raise), walk (Slow Walk
  Reload in place), aim (Walk Backward with Gun 1), fire (Run and Shoot), the pump after a shot (Slow Walk Reload), and
  the other thugs' pain, falls and wall poses.
- The Meshy pump shotgun (`sprite3d/meshy/ashes_shotgun_meshy_2026-11-15.glb`, 0.95 m) is put in every frame: grip in
  the right palm, pointing at the left palm when both hands are on it, else along the right forearm (`gun_place`,
  `GUN_GRIP` by eye). Checked first on the Vulture Thug's rig (`--test-moves`).
- His cube body `CubeRedBody` (sprite CTRD) in the wall throw (`zscript.txt`, BodyFor).
- [verified-live 2026-12-01, n=1, flat] two posed red thugs in the first corridor (`world/look.py red`,
  `enemies/tools/red_view`): idle, walk, aim, fire and lying all drawn, gun in his hands. Idle holds the gun out to his
  side; pain poses swing it oddly (one-handed). Not seen fighting, not worn in the headset.

## Faces, the Savage Cannibal and the Pitfiend - 2026-12-11 (night), Build PC

Tefa: *"see if you can make them have clearly distinct, even though cubed and blurry eyes or goggles, mouth, nose and
like facial features still, even though they are cube figures"*.
- `tools/face_pass.py`: after the body is in mixed cubes, every cube inside a ball round the head is rebuilt in half
  cubes, each painted from the full-size (2048) texture at its own nearest surface point with no smudge, the face's
  contrast raised round its own average (x1.55), and hollows shaded by a short-range occlusion test (eye sockets,
  nostrils, mouth darker; bright spots like glowing eyes shaded a third as much). Quarter cubes were tried on the
  Savage Cannibal and turned the face to noise; half cubes read best. The zone for a person: the top 11 % of the body,
  no higher than eye level (0.925 of the height: the 9mm thug's mohawk lifted it onto the scalp in the first try).
- `vulture_thug/cube_thug.py` runs it on every pose (the zone follows the Head bone). The revolver thug's goggles and
  hair cap stay (`extra`), and his green mohawk stays out (`drop`: it came back green under the cap in the first try).
- `cube_enemy.py`: a still cube enemy from one Meshy .glb (the Savage Cannibal, the Pitfiend: no moves yet, Tefa waits
  for Meshy credits). `--kind person|beast` (a beast is turned so its spine runs along y and its head is the higher
  end), `--height` in metres, `--actor-scale` (the actor's Scale, default 0.8). MD3 frames: stand, two falling, lying
  (people fall back about the heels, beasts roll onto their side).
- `tools/pack_still.py savage|fiend <folder> <out.pk3> [--look <name>]`: MODELDEF on the game's own frames (SARG,
  TROO): walking, attacking and pain show the standing model, the death frames tip it, gib frames keep the sprites.
- `tools/enemy_view/` + `world/look.py enemies`: TEST helper, one enemy at a time 80 units ahead, eight pictures.
  look.py now starts the game with `+i_pauseinbackground 0 +vid_activeinbackground 1` (the flat test settings
  paused the game behind other windows and no picture came).
- [measured 2026-12-11, n=1, flat] all five stand on the floor (4 units above it, the floor clip), face the player,
  the dead Savage Cannibal and Pitfiend lie down; faces judged only in Blender pictures. Not worn yet.
- Builds (D:\Ashes 2063\3D blender\enemies 2026-12-11\, one folder per enemy, game names): Vulture Thug, Vulture Thug
  - revolver, Vulture Outlaw, Savage Cannibal (+ second look), Pitfiend (+ second look). Launcher
  "Ashes 2063 VR - cube enemies with faces" in ashes tests.
- Tefa's Meshy files were renamed to the game's names (the m2 gun scripts' FILE lines follow). The full list of what is
  done and left, by episode, with a Meshy prompt for every item, is the Desktop file
  "Ashes 2063 - done, to do and Meshy prompts.txt".
- 2026-12-12: the folder "Vulture Thug (revolver)" became "Vulture Thug - revolver": brackets in a path inside the
  launcher's `if not exist (...)` block closed the block early and the launcher stopped before the game (Tefa: "game is
  not starting"). No brackets in build folder names.

## Variety: two looks of each enemy, eight office chairs, picked at random - 2026-12-12, Build PC

Tefa: *"just add both that the wasteland can have more variety of baddies that do the same thing"*.
- `tools/pack_variety.py <out.pk3>` -> `variety_test.pk3`: every extra look is its own class that only inherits the
  game's (DECORATE `actor ScabbieSavageB : ScabbieSavage {}`), with its own MODELDEF; `CubeVarietyHandler`
  (CheckReplacement) turns half of the Savage Cannibals and Pitfiends into their second look and every office chair
  (PropChairStanding) into one of the eight looks of `world/chair_variants.py` (the wrecks Height 14). The first looks
  stay in `savage_test.pk3` / `fiend_test.pk3`.
- Two traps, both met: a fixed `(class<Actor>)("Name")` of a DECORATE class stops ZScript compiling (DECORATE is read
  after it), so the names sit in strings looked up at run time; and ZScript's `Actor.Spawn` skips replacement unless
  given `ALLOW_REPLACE` (the map's own spawns always go through it).
- [measured 2026-12-12, n=1, flat] `world/look.py enemies`: rows of four spawned by the game's class names came out
  3 of 4 savages as the second look, 1 of 4 Pitfiends, four different chairs (B_onearm, B_nowheels, B_full, B_wreck).
