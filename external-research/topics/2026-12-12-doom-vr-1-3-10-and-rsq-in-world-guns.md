# Doom VR 1.3.2 to 1.3.10, the shots report closed, and presidentkoopa's guns drawn in the world

**Status:** 🆕 new · **Priority:** low. A follow-up to the 2026-11-21 topic
(`2026-11-21-doom-vr-1-3-shots-leave-the-barrel.md`) and the 2026-11-11 topic
(`2026-11-11-doom-vr-openxr-engine-and-modelswapper-hand-reloads.md`). It bears on the "SHOTS FROM THE GUN, NOT SEEN
YET" row (where a shot starts and where it goes) and on the hand-reload idea taken from ModelSwapper. Nothing here
replaces our engine.

## What is public

Read online on 2026-12-12 through the GitHub viewer and API; nothing downloaded. All `[reported 2026-12-12]`.

- **The shots report is closed.** Doom VR issue #2 ("Projectiles not firing from weapon") was closed on 2026-11-22.
  The author, GameOrDie007, says there that both faults from our 2026-11-21 topic, the shot start drifting away from
  the body and the gun having to be tipped down to hit where it points, were fixed in 1.3.0, and that **1.3.3**
  fixes a two-handed gun (the minigun) firing from the shoulder: with "Shots leave the gun" on, its guns now fire from
  the muzzle. The reporter (aidangken-cell) had found an in-game way round it before that: the engine's "bullets come
  from gun" option plus its "tune your weapon model" mode, which lets the model be turned in the headset.
- **Doom VR kept moving, 1.3.2 to 1.3.10 (2026-11-21 to 2026-12-01).** The parts that touch us:
  - **1.3.8:** a Cheats page in the VR options (god, buddha, give, noclip, fly, notarget, kill monsters, automap)
    usable from the headset without a keyboard.
  - **1.3.10:** the texture filter is reset once to "sharp pixels up close, smooth in the distance", and **mods can no
    longer change it** (some console-port mods had switched it to a filter without mipmaps and left every later game
    shimmering). It also makes the Steam Frame's two eyes always come from the same frame.
  - Smaller: 1.3.5/1.3.4 put 3D guns into "build your own game" setups and optional extra guns on the body; 1.3.6 and
    1.3.7 are menu and game-picker fixes.
- **presidentkoopa's ModelSwapper repo is gone** (404 today); the hand-loaded pump shells design from our 2026-11-11
  topic now has no public source of its own. The same author's packs carry the idea on: **RSQ_BrutalDoom_Reloaded**
  (Brutal Doom v22 on QuestZDoom 17.3, version 3.0.5.3, "VR hands, reloading", all script, stock engine) and a new
  **RSQ_BrutalWolfenstein_Reloaded** (created 2026-12-03, reloadable weapons, left hand and dual wield).
- **A second, unpublished Doom VR engine: REMA ("UZDXREMA", also called DoomXR)**, by the same author. Its engine is
  not public (only a server list repo, created 2026-11-25). Per the Brutal Doom pack's REMA notes, on REMA the guns
  are **drawn in the world, in the avatar's hands**, not on the flat weapon layer: a wall hides a gun pushed into it,
  a mirror shows it, other players see it. Hand finger poses and the gun's size in the hand come from small data
  lumps of the avatar pack (`VRHANDPOSE`, `VRHANDS`, `VRGUNFIT`); a separate small pk3 makes shots, casings, scopes
  and hand reloads follow the drawn gun.
- **Quiet since the last pass:** hh79's gzdoomvr (newest release still gvr4.13.2.2, 2025-01-24; last push 2025-10-18);
  Team Beef's QuestZDoom (1.6.2, 2026-09-30); emawind84's QuestZDoom (qzd17.3, last push 2026-11-03); UZDoom only an
  automatic preview build (5.1.0-pre, 2026-12-05).
- **Ashes 2063 itself:** no new public news found from its makers (one web search; ModDB refused an automated fetch,
  which is not a negative). GOG still lists it free, Episode 1 plus Dead Man Walking, "more episodes" to come.

## What it means here

- **Shots row:** the two faults we listed are real in a sister engine and were engine-side there, fixed in the
  engine `[reported]`. Our gzdoomvr-based builds are not known to carry such a fix, so the two checks in the 2026-11-21 topic (head turned
  45 degrees, then after walking and turning; puff against barrel) stay the right test for our wear
  `[inferred-static]`.
- **Texture filter:** our pixel look comes from cube geometry and our own textures, not from switching the engine's
  filter, so 1.3.10's lock should not matter to us; if we ever try Ashes on Doom VR and the guns look smoother than on
  our build, that lock is the first suspect `[hypothesis]`.
- **Guns in the world:** REMA is the first Doom-engine VR build seen that draws the held gun as a world object, which
  is what makes walls and mirrors behave. It cannot be used (not public), but it shows the per-gun hand-fit data
  (poses, size in hand) kept as data lumps beside the guns, a layout our hand fits could copy if we ever move off the
  flat weapon layer `[inferred-static]`.

## Concrete next step

None needed now. In the "SHOTS FROM THE GUN" wear, run the two checks of the 2026-11-21 topic unchanged.

## Sources

- GameOrDie007, *Doom VR* releases v1.3.2 to v1.3.10 and commit list, <https://github.com/GameOrDie007/Doom-VR/releases>
  (read 2026-12-12).
- GameOrDie007, aidangken-cell: *Doom VR* issue #2, closing comments of 2026-11-22,
  <https://github.com/GameOrDie007/Doom-VR/issues/2>.
- presidentkoopa, *RSQ_BrutalDoom_Reloaded* (README and REMA notes), <https://github.com/presidentkoopa/RSQ_BrutalDoom_Reloaded>;
  *RSQ_BrutalWolfenstein_Reloaded*, <https://github.com/presidentkoopa/RSQ_BrutalWolfenstein_Reloaded>;
  *rema-servers*, <https://github.com/presidentkoopa/rema-servers>.
- hh79, *gzdoomvr*, <https://github.com/hh79/gzdoomvr/releases>; Team Beef, *QuestZDoom*,
  <https://github.com/Team-Beef-Studios/QuestZDoom>; emawind84, *QuestZDoom*, <https://github.com/emawind84/QuestZDoom>;
  UZDoom, <https://github.com/UZDoom/UZDoom/releases>.
- GOG store page, *Ashes 2063*, <https://www.gog.com/en/game/ashes_2063>.
