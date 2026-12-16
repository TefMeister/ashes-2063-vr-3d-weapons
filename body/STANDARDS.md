# The rules every Ashes asset follows: AGREED by Tefa 2026-12-17 (written 2026-12-16, board row ASH-053)

**State: agreed as written (Tefa, 2026-12-17: "agreed").** The "Proposal" column below is the rule. Nothing is
generated in a batch before one asset has gone through the whole chain. Each rule has its reason;
numbers marked `[hypothesis]` are starting points to be measured with the first asset that goes through the whole
chain. What the engine can do with bones: `engine/BONES.md`.

## 1. Size, facing, origin

| Rule | Proposal | Why |
| --- | --- | --- |
| Units | **Real metres** in every master and every game file (a 1.75 m Scavenger is 1.75 long). | One number for everything; the engine line (MODELDEF `Scale`) turns metres into map units: **34 units to a metre** (`vr_vunits_per_meter=34` in our VR settings `[measured 2026-12-16]`). |
| Up | Z up. | Blender's and the engine's own. |
| Facing in Blender | A character **looks along -Y** (Blender's front view shows the face side); a gun's **barrel points along -Y** too, sights up. | A gun dropped into the body's file already points where the body looks. |
| Facing in the game file | +X forward, +Y left, +Z up (what the engine and the old box body use). | The export tool turns the Blender facing into this; nobody does it by hand. |
| Origin: body, enemy, townsfolk | On the floor, between the feet. | The game places things by their feet. |
| Origin: gun in hand | **The grip point**: where the web of the hand (between thumb and index finger) sits on the grip. | The hand and the gun meet at one known spot; a new gun needs no nudging. |
| Origin: gun on the floor, pickups, props | Centre of the footprint, on the floor, lying or standing as it would rest. | It sits on the floor without sinking. |
| Applied transforms | Scale 1, rotation 0 on every object before export. | No hidden sizes. |

## 2. Bone names (one skeleton for the Scavenger; enemies and townsfolk use the body part of it)

Names match Enhanced VR Presence's finger joints exactly, so its Hand poses tab and pose files work without a
translation table: `L_` / `R_` in front, fingers `IndexF1..3`, `MiddleF1..3`, `RingF1..3`, `PinkyF1..3`, `Thumb1..3`
(1 = nearest the palm).

```
Root                       (on the floor, between the feet; never animated)
└ Hips
  ├ Spine ─ Chest ─ Neck                      (the neck is the top: no head bone, no head)
  │           ├ Hood                          (the bunched hood on the upper back: sways a little)
  │           ├ Backpack
  │           ├ L_Shoulder ─ L_UpperArm ─ L_Forearm ─ L_Hand
  │           │                                         ├ L_IndexF1 ─ L_IndexF2 ─ L_IndexF3
  │           │                                         ├ L_MiddleF1 ─ L_MiddleF2 ─ L_MiddleF3
  │           │                                         ├ L_RingF1 ─ L_RingF2 ─ L_RingF3
  │           │                                         ├ L_PinkyF1 ─ L_PinkyF2 ─ L_PinkyF3
  │           │                                         └ L_Thumb1 ─ L_Thumb2 ─ L_Thumb3
  │           └ R_Shoulder ─ ... the same
  ├ L_Thigh ─ L_Shin ─ L_Foot ─ L_Toe
  └ R_Thigh ─ R_Shin ─ R_Foot ─ R_Toe
```
53 bones (the engine takes 255 a model). Rules for building it:
- **Every bone's own Y axis runs along the bone** (Blender's default), and **every finger bone curls about its own X
  axis** with positive = closing the fist. Then "curl 40 degrees" means the same on every finger and every character.
- Rest pose: an **A-pose** (arms about 45 degrees down, palms facing the thighs, **fingers straight and slightly
  spread**, thumbs out). Jacket shoulders bend better from an A-pose than from a T-pose, and spread fingers can be
  told apart by the 3D maker and by the weight painting.
- Forearm twist: one extra bone `L_ForearmTwist` / `R_ForearmTwist` if the sleeve wrings when the wrist turns
  (decided when seen, not before).

## 3. Marker points on guns (empties in Blender, exported as bones of the gun so the game can read them by name)

| Marker | Where | Used for |
| --- | --- | --- |
| `Grip` | the origin (see above) | the holding hand |
| `Trigger` | the middle of the trigger's front face | the index finger's tip; the trigger's own bone turns about its pin |
| `Support` | where the second hand holds (forend, pump, magazine well) | two-handed aim, the hand that rides along |
| `Muzzle` | the centre of the bore at the front, -Y the way the shot goes | the shot line, the flash |
| `Sight` | on the sight line, at the rear sight | lining the gun up with the eye |
| `MagWell` | the mouth of the magazine well, pointing the way a magazine goes in | reloads |
| `Eject` | the ejection port, pointing the way cases fly | spent cases |
| One bone per **moving part** | `Slide`, `Hammer`, `Cylinder`, `Pump`, `Bolt`, `Magazine`, `Lever`, `Safety`, `Trigger` | each with a second marker `<Part>_End` at the far end of its travel, so its travel line and length are in the file |
| `Holster` | where the gun hangs on the body | the body has matching `Holster_*` markers |

Guns are built **without hands** (rule of 2026-10-29); each moving part is its own separate object (rule of
2026-10-23), weighted whole to its bone, so parts never bend.

## 4. The VR budget `[hypothesis]`: starting points, to be measured in the headset with the first asset

| Thing | Triangles | Pictures (colour + bump + shine) | Bones |
| --- | --- | --- | --- |
| The Scavenger's body without hands (one, always drawn) | 40,000 | 4K | 23 |
| Each hand (the closest thing to the eyes, all day) | 10,000 | 2K | 15 |
| A gun in hand | 30,000 | 2K (4K for the long guns) | under 20 |
| A gun on the floor, a pickup | 3,000 | 512 | none |
| An enemy or townsperson (many on screen) | 15,000 | 1K to 2K | 23 (53 with fingers, only for ones seen close) |
| A prop | 500 to 5,000 by size | 512 to 1K | none |

- The master of everything is made at the highest detail first (1 million triangles and more, 4K paint) and kept;
  the game copy is slimmed from it with the fine bumps baked into a bump map (`tools/slim_game.py`).
- Bump and shine maps on a model in our engine are not yet tried by us `[hypothesis]`; the first asset through the
  chain settles whether they show, and what they cost.
- What is known about cost: cube models of the huge enemies cost real frame time on 2026-12-15 (board row ASH-047),
  so numbers of cubes and triangles matter in this engine; the budget is checked with the performance recorder, not
  assumed.
- **Cube versions** come after the detailed version and use the SAME skeleton and markers: every cube belongs whole
  to one bone, so cubes stay crisp while the bones move.

## 5. Files and IDs

- Every picture, master, game copy, cube copy, sound and move gets its asset ID as today (`tools/asset_ids.py`).
- One folder per asset: the picture(s), the master, the game copy, the cube copy, a `.recipe.json` saying how each
  was made.
- Game files: IQM for anything with bones or moving parts, MD3 only for things that never move.
- The export tool (`tools/iqm_export.py`, to be written on top of `body/bones/make_finger_iqm.py`, which already
  writes valid files) checks the rules on the way out: metres, facing, origin, bone names from this list, markers
  present, the budget; it refuses with a plain reason rather than exporting something off-standard.
