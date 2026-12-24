# Ashes 2063 in VR — pixel-style 3D models (work in progress)

3D models for **Ashes 2063** in a blocky, pixelated style, with deliberately choppy, frame-by-frame (stop-motion)
animations, so they sit alongside the game's retro look in **VR** (GZDoom VR), where flat sprites look out of place. It
began with the weapons in September 2026. Now it is also the player's body, enemies, pickups, props, fire and blasts, all
made of little cubes with our [Voxel CubeKit](https://github.com/TefMeister/blender-cubekit).

> ⚠️ **Disclaimer.** This is an unofficial, non-commercial fan project. It is **not** made by or
> affiliated with the creators of Ashes 2063. The one thing to play so far is the small test release below.
> **No original game files, sprites, sounds or other assets are included.** The game is used only as a visual
> reference. The models are built in Blender, or start as a model from an AI model maker or a free one and are then
> turned into cubes; the free ones are credited in
> [`world/FREE_MODELS_CREDITS.md`](world/FREE_MODELS_CREDITS.md).
>
> **Ashes 2063 is free.** It is a standalone mod (it does not need Doom or any other game), and you
> can download it from its official page on ModDB:
> **https://www.moddb.com/mods/ashes-2063/downloads**
>
> ⚠️ **Caution.** Once this is used in VR it will be unfinished work and **may cause severe motion
> sickness and discomfort**. Take breaks and stop if you feel unwell.

## ▶️ Play it in VR — v0.1.1 (2026-09-23)

**[Download from Releases](https://github.com/TefMeister/ashes-2063-vr-3d-weapons/releases/latest)** — four weapons as
3D models in your hands: the **revolver**, the **pistol** in a half-glove hand, the **shotgun** with gloved hands
and a real **two-handed grip**, and the **lantern** in your left hand, held by its handle.

**You need first:** only the free, unmodded Ashes 2063 standalone pack, version 1.51
([ModDB](https://www.moddb.com/mods/ashes-2063/downloads)), and a PC VR headset through SteamVR. The mod brings its
own VR engine.
**Install:** unzip the download into your Ashes 2063 folder (the one holding `Resources`), then start
`Play Ashes 2063 VR - 3D Weapons.bat` with the headset on and SteamVR running. Nothing of your game or your VR
setup is overwritten; full instructions are in `3DWeapons/README.txt` inside the download.

The release carries its own copy of **GZDoomVR** (by hh79, GPL-3.0) with our changes, which let a mod see
your left hand and aim a long gun between your two hands. Those changes are in [`engine/`](engine/) and inside
the download as patches. From here on each weapon is improved one at a time.

## Where it stands (2026-12-23)

<!-- where it stands: copied by Lanes from the front page's row; change the row, not this line -->
**Newest (2026-12-24):** Restarting from the player's body, all seen on the pretend headset only (not yet worn): the Scavenger, the player's own character, has a body on bones that follows the head and both hands. He holds all fourteen remade Episode 1 weapons with both hands, and his hands work the reloads, with the magazines, shells and bolts moving along. Enhanced VR Presence, a right-hip weapon swap, long guns that spray when held in one hand and running on a stick click are in too. The first real wear is next. About 250 cube models wait for review.
<!-- /where it stands -->

- **Starting again from the player's body**, so that hands, holsters and weapons all hang on it. In our own build of the
  VR engine these work: both hands on every weapon, a weapon swap at the right hip, long guns that spray when held in one
  hand, and running on a stick click. Checked on a pretend headset, not worn yet.
- **About 250 cube models** are made and wait to be looked over. None of them is in the game yet.
- **The download above is older:** the first four weapons, from September.

## What's here

| Folder | Item | Files |
| --- | --- | --- |
| [`body/`](body/) | The player's body and arms | started 2026-10-29 |
| [`enemies/`](enemies/) | Enemies in cubes | test stage |
| [`world/`](world/) | Pickups, props, fire and blasts in cubes | builders, pictures, credits |
| [`forge/`](forge/) | Every weapon of all three episodes in mixed cube sizes | first pass, 2026-10-19 |
| [`engine/`](engine/) | Our changes to GZDoomVR | patches and notes |
| [`assets/`](assets/) | The list of every item made, each with its own ID | |
| [`lantern/`](lantern/) | Lantern (makeshift fusion-battery lamp) | model + flicker/lightning animation, version history |
| [`handgun/`](handgun/) | 9mm handgun | model, shoot 1, reload, plus `_static` versions |
| [`revolver/`](revolver/) | .45 revolver | model, shoot 1, reload, plus `_static` versions (timed from the game) |
| [`jackhammer/`](jackhammer/) | Jackhammer | model, shoot 1, plus `_static` version |
| [`shotgun/`](shotgun/) | Pump-action shotgun | model, shoot 1, reload (dry) and reload (partial), plus `_static` versions — **and it runs in the game** ([`shotgun/gzdoom/`](shotgun/gzdoom/)) |
| [`crowbar/`](crowbar/) | Crowbar | model, shoot 1 (swing) |
| [`kit/`](kit/) | Python scripts that build the weapons' `.blend` files | |

Each weapon has **one Blender file per job**: the model on its own, and one file per animation. The
animation files link the model, so fixing a model updates all of its animations.

Every animation comes in **two versions**:
- the normal file, with the movement the game intends (kick, turning the gun to reload), and
- a **`_static`** file, where the weapon itself never moves and only its parts do (muzzle flash,
  slide, casing, magazine out and in). That is for anyone who later wants to add hands.

Details, measurements and open questions: [`NOTES.md`](NOTES.md) and [`lantern/NOTES.md`](lantern/NOTES.md).

## The first weapons in pictures (September 2026)

All pictures are **unlit on purpose**: no lights or reflections, just the flat colours the game will show.

Pictures of each big step are in each item's `progress/` folder, named by date.

| Item | Latest |
| --- | --- |
| Lantern | ![lantern](lantern/progress/2026-09-17-unlit-v1.png) |
| Handgun | ![handgun](handgun/progress/2026-09-17-model-unlit-v1.png) |
| Handgun reload | ![reload](handgun/progress/2026-09-17-reload-unlit-v1.png) |
| Revolver | ![revolver](revolver/progress/2026-09-17-model-unlit-v1.png) |
| Revolver reload | ![revolver reload](revolver/progress/2026-09-17-reload-unlit-v1.png) |
| Shotgun | ![shotgun](shotgun/progress/2026-09-18-model-unlit-v1.png) |
| Shotgun (port) | ![shotgun port](shotgun/progress/2026-09-18-port-and-shell-v1.png) |
| Shotgun shot | ![shotgun shot](shotgun/progress/2026-09-19-shoot1-ingame-fov-v2-f001.png) |
| Shotgun reload | ![shotgun reload](shotgun/progress/2026-09-19-reload-ingame-fov-v2-f064.png) |
| Shotgun in the game | ![shotgun in game](shotgun/gzdoom/evidence-2026-09-19/flat-idle.png) |
| Jackhammer | ![jackhammer](jackhammer/progress/2026-09-17-shoot1-unlit-v1.png) |
| Crowbar | ![crowbar](crowbar/progress/2026-09-17-model-unlit-v1.png) |

## Rebuilding

Blender 5.2. Each script rebuilds its file, for example (runs in the background, no window):

```
blender -b --factory-startup --python kit/run_background.py -- anim_handgun_reload.py static
```

Scripts currently use absolute paths under `~\ashes-2063-weapons`; change the paths at
the top of each script if you clone elsewhere.

## Credits

- **Ashes 2063** by Vostyok and contributors, the game these designs are based on.
- **Blender** (Blender Foundation), used for all modelling, animation and rendering.
- **GZDoom / GZDoom VR** and the Doom modding community, the engine these are meant for.
- **[presidentkoopa](https://github.com/presidentkoopa)**, whose **Forge2** workshop and painter shaped the cube jackhammer, and whose public work on bodies in VR
  gave us ideas for ours.
- Design direction, drawings and screenshots: Tefa. Modelling and scripting: made with Claude (Anthropic).

If you should be credited here and aren't, open an issue on this repository and we'll fix it as soon as
possible. We honour correction and removal requests from rights holders.
