# Bones in our GZDoomVR: what the engine can do while playing (2026-12-16, Build PC, Fable, board row ASH-053)

Tefa, 2026-12-16: *"we have to make the body and hands with bones and ik first, before anything else"*. The first
step was to find out what the engine (hh79's GZDoomVR `gvr4.13.2.2` plus our patches) really does with bones, and to
prove it with the smallest model in the running game, not by reading alone.

## The short answer

| Question | Answer | How sure |
| --- | --- | --- |
| Does it load a model with bones? | Yes: **IQM** (Inter-Quake Model, version 2). MD3, MD2, OBJ and the voxel formats have no bones. | `[verified-live 2026-12-16, n=2 runs, flat]` |
| Does the skin bend smoothly at a joint? | Yes: up to 4 bones share a point, with weights. | `[verified-live 2026-12-16, n=2 runs, flat]` |
| Can a stored animation play? | Yes, two ways: frame by frame through the actor's states (the engine blends in between), and started from script with `SetAnimation` (+DECOUPLEDANIMATIONS, MODELDEF `BaseFrame`). | `[verified-live 2026-12-16, n=2 runs, flat]` |
| Can a script move ONE bone? | **Not in the unchanged engine.** Scripts can only start, stop and re-time whole stored animations. | `[inferred-static 2026-12-16]` the script functions in `actor.zs`: `SetAnimation`, `SetAnimationFrameRate`, `SetModelFlag`, `A_ChangeModel`, nothing per bone |
| Can it be added? | **Yes, done:** `gzdoomvr-bones.patch` (engine commit `560a512`, branch `bones`). Scripts and our own C++ can now turn any bone, on top of an animation or instead of it. | `[verified-live 2026-12-16, n=1 run, flat]` |

So inverse kinematics for the arms, three-joint fingers and legs that step with the player's speed are all possible:
the maths runs in our code (the arm and leg maths already exists and is checked: `body_rig.h`, 53 numeric checks), and
its result is written into the bones through the new table.

## What was read (the engine's source, tree `~/gzdoomvr-src/gzdoomvr`)

- `src/common/models/models_iqm.cpp`: the loader and the bone calculation. `CalculateBonesIQM` decides each bone's
  local place, turn and size from the animation frames, then multiplies down the chain. That one spot is where the
  new table is read.
- `src/common/models/bonecomponents.h`: `DBoneComponents`, one per actor, holds the last calculated bones (so unchanged
  bones are not recalculated). It was never reachable from script.
- `src/r_data/models.cpp` (`RenderFrameModels`): calls the bone calculation once per drawn frame per actor.
- `src/common/rendering/hwrenderer/data/hw_bonebuffer.cpp`: where the bones go to the graphics card.

## The limits `[inferred-static 2026-12-16]` (from the source; none of them was pushed to its edge in a run)

| Limit | Value | Where |
| --- | --- | --- |
| Bones per point | 4 | the IQM format, `FModelVertex::SetBoneSelector` |
| Bones per model | 255 with byte indexes (what exporters write); the loader also takes 32-bit indexes | `LoadBlendIndexes` |
| Bones per drawn model | 1,024 (one 64 KB block of 4x4 tables) | `gl.maxuniformblock = min(65536, v)`, `BONE_SIZE` 64 bytes |
| Bones in one drawn frame, all models together | 80,000 | `BoneBuffer`: `maxNumberOfBones = 80000` |
| Points and triangles | 32-bit counts, no fixed cap found | the loader |
| Surfaces with their own picture per model | 32 (`MD3_MAX_SURFACES`, used for IQM too) | `models.cpp`; more than 32 MD3 surfaces hung the load on 2026-11-29 (fault F-459) |

A body with three-joint fingers needs about 22 body bones + 30 finger bones: far inside every limit.

## The proof (everything in `body/bones/`)

- `make_finger_iqm.py` writes the smallest model with bones straight to an IQM file, no Blender: **one finger of three
  joints** (52 points, 200 triangles, 3 bones `prox` / `mid` / `dist`, the ring of points ON each joint shared half and
  half by its two bones), with one stored animation `curl` (frame 0 straight, frame 1 every joint bent 60 degrees). Each
  segment has its own colour (red, green, blue) so a bend is easy to see.
- `pack_stock/` (unchanged engine) and `pack_hook/` (bones engine): the MODELDEF and ZScript of six test fingers.
- `run_bones_test.py stock|hook` starts Ashes flat in a window at MAP01, takes 12 pictures a third of a second apart
  and closes the game by its own window close. The installed engine is not touched: the bones engine sits beside it in
  the game folder as `gzdoomvr-bones/`.

**Unchanged engine** (`evidence-2026-12-16/unchanged-engine.png`): the straight finger, the curled finger, the finger
that flips between the two by its states (seen half-way bent in between: the engine blends), and the finger whose
`curl` is started from script: all four drawn, bending smoothly at the joints.

**Bones engine** (`evidence-2026-12-16/scripted-bones-engine.png`, log beside it):
- *Scripted finger*: no animation at all; each tic the script turns each of the three bones by its own amount (three
  waves out of step). It wriggles through shapes the stored animation does not contain: different in every picture.
- *Layered finger*: the stored `curl` plays, and the script holds the last bone straight against it (mode 2, instead
  of the animation) and turns the first bone sideways on top of it (mode 1). Animation and script together.
- The log line `bonetest: scripted finger has 3 bones; prox=0 mid=1 dist=2 nosuch=-1`: bones are found by name.

## The new script functions (on every actor)

```
int  GetBoneIndex(Name boneName, int modelIndex = 0);      // -1 = no such bone
int  GetBoneCount(int modelIndex = 0);
void SetBoneRotation(int bone, double qx, double qy, double qz, double qw, int mode = 1, int modelIndex = 0);
void SetBoneTurn(int bone, Vector3 axis, double degrees, int mode = 1, int modelIndex = 0);   // the easy one
void ClearBoneRotations();
```
`mode` 1 = on top of the animation, 2 = instead of the animation's turn, 0 = off. The turn is in the bone's own frame,
as stored in the model file. From C++ the same table is `actor->boneComponentData->SetTurn(model, bone, mode, quat)`.

## Moving and sizing a bone (added 2026-12-17, engine commit `845ba28`, patch `gzdoomvr-bones-move-size.patch`)

The same table now carries a place and a size per bone, read at the same spot in `CalculateBonesIQM`:

```
void SetBoneOffset(int bone, double x, double y, double z, int mode = 1, int modelIndex = 0);   // in the parent's frame, file units
void SetBoneScale(int bone, double x, double y, double z, int mode = 1, int modelIndex = 0);
```
`mode` 1 = added to the animation's place / multiplied into its size, 2 = instead of it, 0 = off. From C++:
`boneComponentData->SetMove(...)` / `SetSize(...)`. `ClearBoneRotations()` clears all three.

Proven flat with three more test fingers (`evidence-2026-12-17/slide-grow-stretch.png`, six moments top to bottom,
fingers left to right: straight, sliding, growing, stretching, wriggling) `[verified-live 2026-12-17, n=1 run, flat]`:
- *Sliding*: the middle bone moved 0 to 6 units along the finger: the green and blue segments slide out and back,
  the red one stays (a gun's slide or pump).
- *Growing*: the first bone sized 0.5 to 1.5: the whole finger grows from its root, because **a size passes down
  the chain**.
- *Stretching*: the first bone sized along the finger only, the middle bone given the opposite size: only the red
  segment gets longer, the others keep their shape and thickness (one arm bone fitted to the player). This only
  cancels cleanly while the next bone is not turned; with a bent joint a one-way size shears what hangs below it, so
  for arm length the body rig moves the joints instead (mode 2 places) and sizes nothing.

Two things met on the way: (1) test things spawned above each other were drawn on top of each other, because the
level squeezed them under a low ceiling (`floorz`/`ceilingz` in the log); the test row is one row now. (2) The
runner took its pictures by bringing the game to the front, which put Tefa's typing into the game's chat line;
`world/look.py shot_bg` now takes them without the keyboard (PrintWindow), and the runner hands the focus back.

## What is NOT established

1. **Nothing here has run in VR or on the simulator.** The bone calculation is the same code in VR, so it should
   `[hypothesis]`; the first VR run is the body itself.
2. **Smoothness.** A script runs 35 times a second; the headset draws 72 to 90. A bone turned from script alone will
   step. Hands and arms must be written from C++ once per drawn frame (the way the old box body's parts were placed);
   scripts are fine for slow things (a pose change, a reload key).
3. ~~Only turns so far~~ (done 2026-12-17, see above). Moving a bone (a gun's slide travelling) and sizing a bone (arm length per player) need the
   same table to carry a place and a size too: the same spot in the code, a small addition, to be made and proven with
   the first gun part. Enhanced VR Presence needs both ("the part's joint writable each frame", "bone lengths writable
   before the arm solve").
4. **Savegames** do not keep the table (whatever drives the bones writes them again each tic or frame).
5. **Axes.** The engine swaps the file's Y and Z when it draws (`swapYZ` in the bone calculation), and a turn is given
   in the bone's own frame. Which way "curl" is for each finger bone is fixed by how the skeleton is built in Blender:
   one more reason to settle the skeleton rules first (`body/STANDARDS.md`).
6. **Upstream.** Newer GZDoom has its own script functions for bones `[reported]`; ours are deliberately few. If hh79's
   fork moves to a newer base, ours should give way to those.
7. **A trap met on the way** `[measured 2026-12-16, n=3 runs]`: test actors using the sprite name `PLAY` (the player's)
   with `+NOBLOCKMAP +NOINTERACTION` were not drawn at all, model or not; with the sprite name `BOX1` and without those
   two flags they were. Both were changed in one step, so which of the two hid them is not known.
8. **The engine build tree on this PC** is at the framey-gun commit (`02d3729`), the same as the installed engine; the
   compiler had been updated since November, so the precompiled header had to be deleted before it would build.
