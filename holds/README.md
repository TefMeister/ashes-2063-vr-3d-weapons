# Both hands on every Episode 1 gun (ASH-069), worked out without the game

A **starting** hold for each of the fourteen guns: where both wrists sit on the gun, how they are turned, and how every finger
bends. The final finger poses are Tefa's, made in the Enhanced VR Presence window; this gives a hand that already sits on the gun.

| File | What it does |
| --- | --- |
| `gun_frame.py` | reads a gun's pack and gives its triangles in **the gun's own frame** |
| `hand_model.py` | the Scavenger's glove, bent by its own finger bones |
| `specs.py` | per gun and hand: which line of the gun the hand closes round, and where the trigger is |
| `fit_holds.py` | the fitting; `all.py` does every gun at once (about a minute); results in `data/` |
| `overview.py`, `closeup.py`, `grid.py`, `look.py` | pictures: all guns, one gun from six sides, a gun on a 2 cm grid |
| `deep.py` | which finger bones are inside the gun, and how far |

## The gun's own frame

The weapon hand's controller tilted by `openvr_weaponRotate` (-40 degrees): x right, y up, z **back**, metres, the controller at 0.
From an MD3's raw numbers (X, Y, Z) and its MODELDEF Offset/Scale:

    x = 0.01 * (xoff + xs*Y)        y = 0.01 * (5 + zoff + zs*Z)        z = 0.01 * (30 + yoff - ys*X)

The middle of every gun's grip is the model's own point (20, 0, -16).

## Why the body's hand floated beside the gun (measured 2026-12-24, n=1)

The guns were tuned in the headset to the real palm, which sits 10 to 12 cm below the controller's own zero point in that tilted
frame. The body's wrist was put 6 cm behind the bare controller instead. So the hand must follow **the gun**, not the controller;
a free hand must use the same standing (a right-hand hold, mirrored) so that it does not jump when it lets go.

## How the fitting works

The gun becomes a solid in 1.5 mm cells. The palm moves in until it touches, every finger closes joint by joint until it touches,
the trigger finger and the thumb are led to a place (many guesses with the bones alone, the best settled against the solid). A few
ways round the grip are tried and the best kept. For two hands on one grip, the first hand is part of the solid for the second.

What had to be learned:
- **Thin bars counted as hollow**, so a hand went straight through: small gaps between cubes are closed first; one bar is given by hand.
- **Thumbs went through the gun.** These guns are wide (a 4 cm slide), so the thumb often cannot reach over: it may also lie
  along the near side, and being inside the gun costs far more than missing its place.
- **Long guns need the hand set diagonally** (`cant`), or the trigger finger points at the floor and the forearm sticks out sideways.
- A finger that starts inside the gun must be opened first, or it stays straight.

Still rough: right thumb and trigger finger on the battle rifle (20 mm off the trigger), and the jackhammer's right-hand fingers.

## Into the engine

`build_holds.py <out.pk3>` writes `HANDHOLD.json`, read by the engine's `hand_holds.h` (`engine/`, its own test beside it; patch
`gzdoomvr-hand-holds.patch`). `parts.py` reads how each part of a gun moves in every picture of the weapon straight from the packed
model, so both hands go along with the recoil and the left one with the pump, and cannot drift off the part they are on.
Weapons marked `keep` in `specs.py` stay in the hand on the pictures the game leaves empty inside a reload (F-570).

## The reloads

`../ep1forge/e1_reloads.py` says, picture by picture, where every loose part is and which hold each hand uses; the packer reads the
same table, so gun and hands cannot drift apart. The extra holds (on the magazine, the slide, the bolt, a shell ...) are `EXTRA` in
`specs.py`: a line to close round (`at` ...), or `pinch` = the place where thumb and first finger meet, for a hand that brings a
shell. `sh redo.sh <gun> ...` fits a gun's reload holds again and writes the data file (seconds; all eleven about 40 s).
`reload_look.py <json> <gun> <PICTURES> <out.png> [left|wearer|right|below] [x,y,z,size]` draws a reload with both hands.
`build_holds.py` stops when a pack is more than 2 mm off the table.

State 2026-12-24 17:28: engine built, 28 + 23 + 18 checks pass, all eleven packs within 0.1 mm of the table; NOT yet seen in the game.

## Seen in the game (pretend headset, 2026-12-24, n=1 each)

- Both hands sit on all fourteen guns. All eleven reloads were filmed as they really play (fire, press B, a quarter of the speed), and nine were also walked
  through with the Reload slider. Magazines, shells, slug, rounds, valve and knob travel with the hand. `[verified-live 2026-12-24, n=1]`
- The gun stays in the hand on the game's empty frames (F-570): seen on the handgun, both of its empty moments.
- Letting go with the left grip: the gun turns back to one hand, the hand goes to its own place, and it takes hold again. Seen on the battle rifle.
- Found there and changed (second look owed): a hand that brings a round, a shell or a slug now JUMPS with it (`build_holds.py`, `LOOSE`); before, the round
  showed first and the hand glided after it. The handgun's reload ends with the pictures of its beginning, so the table names the picture with which the
  hands' work is over (`"done": "GLOKT"`).
- Holds of the kind `pinch` (`specs.py`) are placed by where the fingertips meet, the thumb and two fingers solved to stand 17 mm apart (`pinched()`).

### Looking at it: `body/scav_sim.py`

`strip` = the slider, one picture per step; `film` = a real reload. The camera takes one picture a second, so slow the game first: `set vr_test_slow 0.25`,
ONCE after a start. The game's clock stands still for up to 40 seconds after a change, then runs steadily; going back to 1 makes it stutter, so start again instead.
`gun <class>` now stops with an error when the game holds another gun: Ashes takes the plain pump shotgun and machine pistol out of the bag when
their better models are there, and two sheets of the first round showed the wrong gun because of it.
