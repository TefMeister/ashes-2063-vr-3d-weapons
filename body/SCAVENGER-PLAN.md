# The Scavenger's body: the plan (2026-12-16, board row ASH-053). AGREED by Tefa 2026-12-17, nothing made yet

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
- Still to do: part 4 (the rig in this PC's engine, writing the bones once per drawn frame; the plan for it is that
  every driven bone gets its PLACE and TURN from the rig's joints, mode 2, so arm length needs no sizing) and part 5
  (the simulator run with pictures).

**RS_Avatar (Tefa, 2026-12-17: its author said a fork for our mod is fine).** `presidentkoopa/RS_Avatar` is a
finished player body for Doom in VR: arms and legs solved live, a fit mode, hand poses on guns, six holsters, an ammo
pouch, pulling things to the hand, a mirror. Read 2026-12-17 (commit `b6216da`) `[inferred-static]`:
- Its repository is the DATA and SCRIPT side (about 5,800 lines of ZScript, the tables, the hand-pose files, five
  Doom bodies that are not ours to use). **The rig itself lives in his own engine, UZDXREMA** (`VRRigRole`,
  `VRAvatarTable`, `vr_rig`, the torso and gear cores, the pose bench, the Quake VR finger solver), and that engine is
  not public on GitHub as of today. On our GZDoomVR none of it runs as it is.
- Two ways on: (A) his engine, if he shares it (source or a Windows build): Ashes would run on it with the Scavenger
  as one more body ("a mod ships its own VRAVATAR lump beside its model"); our own engine additions (two-handed
  drawing and aim, the lantern on the off hand, the framey gun, darkness on the gun) would have to be looked for
  there or carried over. (B) our engine: keep building step 0 and take from RS_Avatar what is script and data (the
  holster rules, the grab gestures, the hand-pose files, the lessons in its notes).
- Lessons from its notes that apply to our body whatever the route: an actor on the `TNT1` no-sprite frame is skipped
  before the renderer looks for a model; the body actor needs a BIG radius (64) because culling is done against the
  actor while the rig draws the model up to a metre away, and a tight one flickers at some angles; the bone
  calculation's Y/Z swap mirrors a body if the root is stood up carelessly; an arm solver's "right" must be
  forward x up.
- A reading copy (scripts and notes only, no models) is on this PC at `D:/Ashes 2063/reference/RS_Avatar-read`.
- Also sent by Tefa the same morning, purpose not yet said: `presidentkoopa/RSQ_UBQSeries` folder `Gore` (Brutal
  Doom's gore replayed cheaply), `presidentkoopa/RSQ_EngineSurvey` folder `QZD_17.3` (what a mod can build on
  QuestZDoom 17.3: its reports 06 grab, 21 input, 27 VR layer and 28 gameplay classes bear on the hand rules
  ASH-054 to ASH-059), and the pack `RSQ_GlowInTheDark.pk3` (darker levels, a flashlight, glowing surfaces).
