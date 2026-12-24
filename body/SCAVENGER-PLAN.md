# The Scavenger's body: the plan (2026-12-16, board row ASH-053). AGREED by Tefa 2026-12-17; the smooth body made 2026-12-23, the cube one 2026-12-24 (last two sections), neither in the game yet

What Tefa asked for: the body with bones, arm and leg IK, three-joint fingers, legs that step with the player's speed,
**headless with a neck** (*"looking down still shows a neck"*), the **hood down behind the neck** (thick, oversized,
bunched on the upper back), the Episode 1 outfit: green hood, black leather jacket with straps and pouches, brown
backpack, blue jeans, dark knee pads, black boots, black leather FINGERLESS gloves with bare tanned fingertips, a
stitched seam and a ribbed knit cuff. References: `D:/Ashes 2063/3D blender/scavenger refs/`. The highest detail
first, always; cubes after. Blender work together with Tefa, one step at a time.

The rules it is built to: `STANDARDS.md` (agreed 2026-12-17). What the engine does with bones: `../engine/BONES.md`.

## The order, and why

**Step 0. A stand-in body through the whole chain first (free, no Tefa time).**
The old box body (ten boxes, `build_body_test.py`) becomes ONE skinned model with the 53 proposed bones, box fingers
included. It proves, before anything detailed is made or paid for: the export tool, the bone names, the C++ that
writes the arm, leg and finger bones once per drawn frame (the maths is the checked `engine/body_rig.h`), the
simulator run with the robot's hands, and the first cost numbers. Whatever is wrong with the rules shows up on boxes.

**Step 1. The two masters: the hand apart from the body.**
- **The hand is its own master.** It is the closest thing to the eyes in VR and the hardest shape for any 3D maker
  (fingers fuse). One RIGHT hand, open, fingers straight and slightly spread, thumb out, in the fingerless glove,
  ending in the ribbed cuff. The left hand is its mirror. The cuff is the seam: the hand joins the sleeve inside the
  cuff, where no join shows.
- **The body master** is headless with a short neck stub, hood down, in an A-pose, with **no hands** (sleeves end
  open at the cuff). One piece of clothing per look, so the other outfits can later be repaints
  (`tools/swap_paint.py`).
- Pictures first, on the local picture maker, the side-view way (`lanes:game-assets`): a front and a back picture of
  the body, a back-of-hand and a palm picture of the hand, checked, shown to Tefa BEFORE any 3D is made.
- 3D, free route first (rule of 2026-12-13): TRELLIS.2 at `1536_cascade`, 1 million faces, 4K paint, two tries each.
  The learning run says what to expect: dark matte clothing comes out well; the hidden back of a thing pictured from
  the front comes out mushy; thin separate things (fingers) are the risk.
- **Meshy only if the free one is not good enough, cost said first:** a full model in the desktop app is about 35
  credits; the weekly bonus had 49 of 300 left on 2026-12-16 and refills on 21 December. Meshy's strength is the shape
  all round (the back), which is exactly the body's weak spot on the free route. It refused a gun part; a clothed
  body and a gloved hand should pass `[hypothesis]`.
- Both masters go to `D:/3D model library` untouched before anything else is done to them (rule of 2026-12-13).

**Step 2. The skeleton, in Blender, together.**
- The 53 bones are placed by a script from a few points Tefa and I mark on the master together (neck base, shoulders,
  elbows, wrists, hips, knees, ankles, and on the hand: each knuckle). The script makes the names, the axes (every
  finger curls about its own X, positive = closing) and the A-pose rest, so every later character gets the same
  skeleton.
- Skin weights: the body from the local rigging tool (SkinTokens) or Blender's automatic weights, then fixed by eye
  at the shoulders, elbows and hips. **The fingers by hand, joint by joint**: each knuckle's ring of points shared by
  its two bones (the test finger does exactly this and bends cleanly). One finger at a time, Tefa watching it curl.
- A test curl of every joint (a stored animation `check`) so wrong weights show at once.

**Step 3. The game copy.**
`slim_game.py`: body to about 40,000 triangles, each hand to about 10,000, fine detail baked into a bump map; the
skeleton and weights carried over; exported with the new export tool, which checks the rules on the way out.

**Step 4. In the game.**
- One actor holds the body model; our C++ writes its bones once per drawn frame: the arms from the controllers (two-
  bone IK, the elbow rule from `body_rig.h`), the chest turn, the legs from the walk cycle (stride by the player's
  real speed, knees bent when crouching), the neck from the headset.
- Fingers: from pose files with the names Enhanced VR Presence already uses (`L_IndexF1` ...), blended between
  poses; the trigger finger follows the trigger.
- First the simulator with the robot's hands, pictures from the side (`vr_body_preview`), then Tefa in the headset.

**Step 5. Cubes.** The cube version on the same skeleton, every cube belonging whole to one bone.

## Decided by Tefa, 2026-12-17 (answers to the four questions of the 2026-12-16 write-up)

1. The rules in `STANDARDS.md`: **agreed** as written.
2. The hand as its own master, joined to the sleeve inside the ribbed cuff: **yes**.
3. The rest pose, arms about 45 degrees down, fingers straight and slightly spread: **yes**.
4. The 3D route, free local maker first, Meshy for the body only if the free back comes out mushy (about 35
   credits, the cost said again before it is spent): **yes**.

## What could go wrong, said now

- The engine addition turns bones but does not yet MOVE or SIZE them; arm length per player needs sizing. A small
  addition at the same spot, to be made in step 0.
- The simulator cannot be worn: how the neck and chest look from the player's own eyes is for the first real wear.
- Bump and shine maps on a model are untried in this engine; if they do not show, the detail has to live in the
  triangles and the colour picture, and the budget moves.
- The old box body's engine patch (`engine/gzdoomvr-body-rig.patch`) was made on the other PC's `quest-compat`
  branch; this PC's tree is on the weapon branch. Step 0 carries the rig over to here rather than re-applying that
  patch blind.

## 2026-12-17: step 0 so far, and presidentkoopa's RS_Avatar

**Done today (step 0, parts 1 to 3 of five):**
- The engine moves and sizes bones as well as turning them (`engine/BONES.md`, the 2026-12-17 section).
- `tools/iqm_write.py`: the one IQM writer (plain lists in, a valid file out). The Blender half
  (`tools/iqm_export.py`, gathering those lists from a scene and checking STANDARDS.md) is NOT written yet.
- `body/bones/build_body_bones.py`: the stand-in body, 53 bones with the agreed names, 126 boxes (box fingers, bare
  fingertips, a neck and no head, the hood lump, the backpack, a red mark on the LEFT upper arm and a blue one on the
  right), 756 triangles; `build/body_bones.pk3` with its MODELDEF and a script that expects `BodyPart = 11` (the whole
  body). It has NOT been seen in the game yet: the engine does not have `BodyPart` on this PC's tree until part 4.
- (done later the same day, see below) part 4 (the rig in this PC's engine, writing the bones once per drawn frame; the plan for it is that
  every driven bone gets its PLACE and TURN from the rig's joints, mode 2, so arm length needs no sizing) and part 5
  (the simulator run with pictures).

**Later the same day: parts 4 and 5 done. The stand-in body runs on the pretend headset.**
- `engine/body_bones.h` (pure, tested by `engine/run_body_bones_test.bat`, 17 checks over 2,000 random poses
  `[verified-numerically 2026-12-17, n=17]`): the rig's joints become a PLACE and a TURN per bone, relative to its
  parent, mode 2. The turn is "the rig's frame now against the rig's frame of the model's REST pose, laid over the
  bone's rest turn", so a model's own bone axes do not matter, only the names and the rest pose. Hands take the
  controller's own frame; the neck half-follows the head; fingers curl about their own X (the index finger with the
  trigger, the others with the grip, relaxed otherwise; pose files come after).
- Engine commit `769c544` (branch `bones`; patch `engine/gzdoomvr-body-bones-rig.patch`, which replaces the old
  `gzdoomvr-body-rig.patch` for this PC's tree): `BodyPart` on actors, the rig run once per drawn frame, **BodyPart 11
  = the whole body as one model**, drawn at a frame on the floor under the hips, its bones written just before they
  are calculated. New settings: `vr_body_hand_pitch` (how the hand sits on the controller), `vr_body_fingers`.
- Flat (`run_bones_test.py body`): the model loads, stands upright, 53 bones found by name, its blue (right) arm on
  the right side of a figure facing you: not mirrored `[verified-live 2026-12-17, n=2 runs, flat]`
  (`evidence-2026-12-17/statue-flat-four-sides.png`).
- Pretend headset (`run_body_sim.py front|side|own`: OpenComposite + the OpenXR Simulator, VR Bench as head and
  hands) `[verified-live 2026-12-17, n=2 runs, pretend headset]`: the log line "the player's body has 53 bones";
  seen from the front (`pretend-headset-front-five-poses.jpg`: hands forward, left arm up and right arm down, fists,
  crouching with the knees bent and the boots on the floor, arms wide) and from the player's own eyes
  (`pretend-headset-own-eyes.jpg`: sleeves running from the body to the hands, bare fingertips, the red mark on the
  left, the pistol in the right hand's place). Frame times with the body: graphics card 1.7 ms median, 61 pictures a
  second delivered by the simulator's own pacing.
- NOT established: nothing worn on a real headset (how the hand sits on a real controller is a guess,
  `vr_body_hand_pitch 0`); walking legs were not exercised (the pretend player stood still); the side view was not
  run; looking down from the simulator's head shows the chest from the inside, as on 2026-10-29 (the simulator turns
  the head about the lenses, not the neck).
- To wear: `Play Ashes 2063 VR (body with bones test).bat` in the game folder (the bones engine beside the usual
  one, the plain game plus the body pack from `D:/Ashes 2063/3D blender/body bones 2026-12-17/`), shortcut
  "Ashes 2063 VR - body with bones test" in the ashes tests folder.

**presidentkoopa's player body (Tefa, 2026-12-17: its author allows us to build on it for our mod).** presidentkoopa
has a finished player body for Doom in VR (arms and legs solved live, a fit mode, hand poses on guns, holsters,
pulling things to the hand). Read 2026-12-17 while its page was public; it was taken off public view the same morning,
so nothing of it is copied or described in detail here. What matters for our plan `[inferred-static]`:
- What was readable is the data and script side; the rig itself lives in his own engine, which is not public. On our
  GZDoomVR it does not run as it is.
- Two ways on, Tefa's call after asking him: (A) his engine, if he shares it: Ashes would run on it with the
  Scavenger as one more body, and our own engine additions (two-handed drawing and aim, the lantern on the off hand,
  the framey gun, darkness on the gun) would have to be looked for there or carried over; (B) our engine: keep
  building step 0 and take over only what he hands us.
- Lessons that apply to our body whatever the route: an actor on the `TNT1` no-sprite frame is skipped before the
  renderer looks for a model; the body actor needs a big radius, because culling is done against the actor while the
  rig draws the model up to a metre away; the bone calculation's Y/Z swap can mirror a body if its root is stood up
  carelessly.
- Also sent by Tefa the same morning, purpose not yet said: his `RSQ_UBQSeries` folder `Gore`, his
  `RSQ_EngineSurvey` folder `QZD_17.3` (what a mod can build on QuestZDoom 17.3; its reports on grabbing, input, the
  VR layer and the gameplay classes bear on the hand rules ASH-054 to ASH-059), and the pack `RSQ_GlowInTheDark.pk3`.

## 2026-12-23: the body's tools are ready before the body is (ASH-069)

- `../tools/iqm_export.py`: Blender to the game's file, checked against `STANDARDS.md` (7 of 7 checks; the stand-in body goes
  through and comes out the same) `[compile-verified]`.
- `fit_body.py` (step 2 of the plan, without Blender): the joints are read off a front and side picture on a 10 cm grid, the
  points are tied to the bones by the distance THROUGH the body, and the model is moved onto the agreed skeleton. Tried on a
  thug that stands wide-legged with uneven arms: he ends in our rest pose, soles at 0.000 m, and arms forward, a step and a
  crouch bend without anything dragging along `[verified-numerically 2026-12-23, n=1 model]`; seen in pictures only, never in
  the game. Not in it yet: cutting the head off at the neck, the hand (its own master), hood and backpack boxes untried.
- `../ep1forge/ep1_people.py`: the Scavenger's pictures (front, back, side, back of the hand, palm) from the game's own
  sprites. Not run yet. They go to Tefa before any 3D, as agreed.
- **The hand master already exists** (found the same day): Tefa's Meshy glove of 2026-11-27, 1.2 million triangles, open, black
  stitched leather, bare fingertips, the glove ending at the middle knuckles. The files "right hand ashes" and "left hand
  ashes" are one and the same file, and it is a LEFT hand; the right one is its mirror. `fit_hand.py` lays it on the agreed
  hand (188 mm from wrist to fingertip) and ties it to the 15 finger bones plus the wrist: open, half closed, fist and trigger
  finger out all bend cleanly, fingers apart `[verified-numerically 2026-12-23, n=1]`, seen in pictures only. So
  `ep1_people.py hand / palm` is not needed unless Tefa wants another glove. Still to do: the slim game copy (10,000
  triangles, bumps baked), and the join with the sleeve.

### The pictures, second version (2026-12-23 evening)

- Tefa on the first sheet: *"the front has to be covered all the way up to yhe neck, to be sheilded from harsh enviroments and the
  hood looks more like a scarf, needs to be more at the back and not even seen around the neck"*. (The first sheet had the hood as a
  cloth round the shoulders, against the answer of 2026-12-16: bunched on the upper back.)
- Now: the jacket zipped shut, a tall black leather collar with a buckle up to the jaw, no green in the front view, the hood hanging
  empty behind the collar on top of the backpack. Picks in `<work>/people/`: `closed_pick.png` (closed42), `side_pick.png`
  (sidefix34), `back_pick.png` (back37); the sheet is `scavenger_for_tefa_2.png`. Sent to Tefa, who said yes the same evening.
- Learned: "the hood lies down in folds round the shoulders" gives a scarf; "a jacket hood sewn on at the back of the collar, hangs
  down empty, only as wide as his head" gives a hood (7 of 7 from behind). From the side it melts into the collar 7 of 7; a second
  pass that changes only the neck fixed it. Naming the straps that must stay kept them 7 of 7 (without it 1 of 4).
- The views differ in small things (the back has no green arm bands and no sleeve straps): the front picture leads.

### The body in 3D (2026-12-23 late evening)

Tefa on the second pictures: *"yes please, build the scavenger's 3d body"*. Built the same evening, no Meshy credits spent; seen in
pictures only, **never in the game, never worn**. Work folder `<work>/body/`; the picture for Tefa is `scavenger_for_tefa_3d.png`.

1. **Master:** `../ep1forge/views_to_3d.py` with the front AND the back picture (`picks.json`, `scavenger_fb`, try 1): the true hood and
   backpack. From the front picture alone the back was guesswork in 3 of 3 tries; adding the side picture gave nothing better by eye.
   Kept whole in the 3D model library (`scavenger-body-2026-12-23`).
2. **Head and hands off:** `cut_person.py` with `cuts.json`. Fixed there: the rim is now found by place, not by point number (the
   paint's cuts run through the rim, so the lids had holes).
3. **Light copy, 39,800 triangles:** `outer_skin.py` (one closed outer skin), then `../tools/rewrap_game.py` (slim, new layout, colours and
   bumps painted on from the master). Why not the old way: TRELLIS.2 makes every surface a double wall and cuts the paint in
   thousands of scraps; `slim_game.py` tears that into shards at 40,000, and cutting the inside away first left crumbs.
4. **Paint:** the maker's leather came out 2.4 times and the jeans 1.4 times darker than the picture `[measured 2026-12-23, n=1]`;
   `--tone 0.7` lifts the dark tones and leaves plain greys and near black alone.
5. **On the skeleton:** `joints.json` + `fit_body.py fit`: soles at 0.000 m, edges stretched 0.69 to 1.64. Two numbers matter to the
   wearer: `neck` 1.53 (the collar tops out at the jaw; at 1.47 it stood at eye height) and `spine_x` 0.05 (the chest further back).
6. **With both gloves, one pack:** `build_body.py`, 59,800 triangles, 25 MB, `pack/scavenger.pk3`.
7. **Pictures without the game:** `body_look.py` (new): front, side, back, both hands up, and the wearer's eyes at 40 and 75 degrees down,
   the eyes where `../engine/body_rig.h` puts them (0.12 m above and 0.08 m ahead of the neck joint).

What the numbers say for the wear `[verified-numerically 2026-12-23, n=1]`: the eyes stay about 4 cm in front of the collar when the
head nods, so nobody looks into the jacket; straight down shows the zip, the crossed straps and the chest, and the chest hides
the belt and the boots unless you lean. Small faults left: two dark nicks behind the knees, a thigh buckle that sticks out, slivers
of skin inside the collar. The bump picture is made but the pack does not use it yet.

Next: ~~Tefa's word on the picture; the cube version on the same skeleton (step 5)~~ (both done 2026-12-24, below); the body and the new guns together on the pretend
headset (ask Tefa before any start), then the wear. Hand poses are Tefa's.

### The body in cubes (step 5, 2026-12-24, ASH-071)

Tefa on the smooth one: *"Scavenger looks great!"*, then *"re-do all the forge2 guns, and the scavenger with our cubekit ... make sure to
save them separately"*. The smooth pack stays as it was. Seen in pictures only, **never in the game, never worn**. Picture for Tefa:
`scavenger_for_tefa.png` in the work folder `ep1 cubekit 2026-12-24`; pack `body/pack/scavenger_cubes.pk3` there.

`cube_body.py` makes it from the fitted smooth body and the two gloves, then `build_body.py` packs it as piece `cubes:<npz>:<glb>`.
Trunk and limbs in cubes of 32, 16 and 8 mm, hands 16, 8 and 4 mm, fingers 8 and 4 mm, every cube one colour.
**84,178 triangles** `[measured 2026-12-24]` against 59,800 for the smooth one; whether VR carries that is not known yet.

- **Bones:** a limb's cube belongs whole to one bone, so it never bends. A trunk cube carries a mix of the trunk's bones in quarters,
  the same for all eight corners: it moves as one block, and the chest turns without tearing.
- **Joints:** a ball of cubes sits inside each joint on the upper bone, so a bent elbow or knee opens on cubes, not on air.
- **Fill first, bones after.** Filling bone by bone made a seam of tiny cubes at every joint: 280,722 triangles, now 84,178.
- **The smooth body is a thin skin, open at the collar and cuffs,** so it is filled slice by slice, with cracks closed over 21 slices
  (behind a knee); only the ring round the neck stays open.
- Small faults left: the buckles, the arm badge and the crossed straps are blurred at this cube size; the belt's edge is ragged.

## Body and guns together (2026-12-24, ASH-053, ASH-069)

First run of the smooth Scavenger, the fourteen Episode 1 guns and the hand rules in one game, on the pretend headset
`[verified-live 2026-12-24, simulator, n=1]`. `scav_sim.py` starts it once and leaves it running for many looks.

- In the level after 13 s; the log says the body has 53 bones and the rig drives trunk, arms, legs, hands and fingers.
- Drawn right from outside (jacket, straps, belt, jeans, boots) and from the wearer's own eyes (sleeves, zip, chest).
- Graphics card with body and pistol: 1.0 ms in the middle, 1.9 ms worst 1 in 100. The simulator's 63 pictures a second is its own pace.
- **The right hand floats 10 to 12 cm ahead of and above the pistol's grip**, fingers open; the left hand sits beside the gun, not on it.
  Cause `[inferred-static]`: the hand follows the bare controller (straight ahead), the gun hangs from it tilted (`openvr_weaponRotate`) and lower.
- Small: the cuffs are open tubes, dark inside when seen from the front.

**How the hands get onto the guns (decided):** both hands follow the gun's own frame as it is drawn, two-handed line included. Per gun: a
place and a turn for each hand in that frame, plus finger bends; the arms follow by themselves. Shipped as a file per gun, tuned by Tefa in
the Enhanced VR Presence window (his hand poses, my docking). A reload is a list of left-hand places per game picture, glided between.
On the game's hidden pictures inside a reload (F-570) the last model stays in the hand.
