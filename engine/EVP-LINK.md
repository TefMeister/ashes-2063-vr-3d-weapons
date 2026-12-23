# The link to the Enhanced VR Presence window (EVP), in the engine (ASH-066)

Tefa, 2026-12-22: *"is it possible to port EVP over to Ashes as well?"*, then *"EVP first and we really need to log
everything down when adding EVP to all sorts of different games"*. The step-by-step log for every game is in the
`enhanced-vr-presence` repo, `docs/PORTING.md` (the Ashes section) and `docs/GAMES-LOG.md`; this page says what is in
THIS repo and how to check it.

## What is here

- `evp_link.h`: the shipped copy of the engine's `src/rendering/gl/stereo3d/evp_link.h`. Plain C++17, no engine types.
  Reads the window's `evp.json` (only `fly` so far), writes `evp_state.json` four times a second while the window is
  there, in the folder `evp` beside the program.
- `evp_link_test.cpp`, `run_evp_link_test.bat`: 18 checks without the game. `[verified-numerically 2026-12-22]`
- `gzdoomvr-evp-link.patch`: the engine change on top of branch `quest-avatar` (fcf7bbc): the header, and in the
  headset code the switches `vr_evp` (on by default) and `vr_evp_debug`, the kept head while flying, the flying
  head applied to the picture alone, the state file. `[compile-verified 2026-12-22]`

- `evp_bridge.cpp` (the shipped copy) and, in the engine, `evpbridge/bridge.c` + `bridge.h` (the MCP Game Bridge's
  in-game half, unchanged): the engine's settings on the window's Game tab. Every console setting whose name starts
  with a word in `vr_evp_groups` (`vr rsqav`) is offered as `<word>.<rest>`; the window's changes go down the
  console's own road on the game's thread. Patch: `gzdoomvr-evp-bridge.patch` (on top of the link's).
  `[compile-verified 2026-12-22]`

- `evp_zones.h` (the shipped copy), `evp_zones_test.cpp`, `run_evp_zones_test.bat` (25 checks): the window's zone
  files, the lookup rule, the body's turn. In the headset code: the weapon's grip zone (place and size from
  `zones.json`, told back in the state file, not yet wired to the two-handed hold), zone spheres drawn with the
  map's particles (the window's open row, or all with `vr_evp_spheres`), and the right hip (ASH-065): the weapon
  hand in it with a grip press swaps to the weapon used before this one; `vr_hip_swap`, `vr_hip_right / _down /
  _fwd / _reach / _slack`. Patch: `gzdoomvr-evp-zones-hip.patch` (on top of the bridge's).
  `[compile-verified 2026-12-22]`, not run.

## How the fly camera works here

Every frame the engine asks the headset for all poses in one call. While `fly` is on, the head as it was when flying
began is put back into that list before anything reads it, so the player's turn, the walk by the head, the hands'
places in the world, the body rig and the head handed to scripts all stand still on the kept head. The real head is
used in three places only, all of them the picture: the eye's shift from the player (`GetViewShift`), the view's yaw
(then `SetViewAngle`), and the view's pitch and roll. `GetViewShift` takes the flight's turn out again before it
works out how the room is turned against the map, or the room would swing with the camera.

## The first run (2026-12-22 afternoon, the pretend headset) `[verified-live 2026-12-22, simulator, n=1]`

`python body/quest-avatar/run_evp_sim.py`: the state file (weapon "revolver", head, gun, both hands, four a
second, none before the window was there); FLY with the head 60 cm away and turned 40 degrees: the body's yaw and
the right arm's angles the same to the degree, the picture from beside the body with every wall in place, and with
FLY off the same head move turns the body (the control); 82 settings on the pipe (52 `vr`, 30 `rsqav`), the body
pack's `rsqav_grip_fwd` set, read back and put back; the real window's status line "Ashes 2063, in play,
revolver". Pictures and the log stay local (`body/quest-avatar/build/sim-evp/`).

## The zones' run (2026-12-22 evening, the pretend headset) `[verified-live 2026-12-22, simulator]`

`python body/quest-avatar/run_evp_sim.py zones`, twice. The first run had the hip on the LEFT (a sign; fixed in
f577531, the script now says the side by numbers: 0.20 m to the head's right, 0.70 m below). Hip swap: Crowbar to
revolver and back on two grip presses at the hip, none with the hands in front. Grip zone: built-in numbers, moved
and sized by `zones.json`, back when the file goes. Spheres: green by the gun hand, amber at the right hip, white
with the hand in it, none with no row open. The window's Grip zones tab: one row, "Front Grip". 93 settings on
the pipe. Not judged: the grip sphere's place against the drawn gun; the grip's own binding at the hip.

## The hold (2026-12-22 night, engine 95b83d9) `[verified-live 2026-12-22, simulator, n=1]`

The grip zone now decides something (ASH-054, ASH-055; Tefa's hand rules of 2026-12-17). Patch:
`gzdoomvr-evp-grip-hold.patch` (f577531..95b83d9).

- `vr_grip_hold` (on): the off hand holds the weapon. The off hand's own grip button LETS GO.
- `vr_grip_hold_always` (on, Tefa's rule): held whenever that button is up. Off: the hold starts only with the off
  hand in the weapon's grip zone, then stays wherever the hand goes until the button lets go.
- While held, a long gun (the weapons mod's `TwoHandedAim`) aims and is drawn along the hand line as before; not
  held, it is one-handed. Any other weapon: the off hand is reported on the grip zone's middle (`OffhandPos`, and the
  body rig's hand input), so the loaded body draws the hand on the weapon.
- `OffhandOnWeapon` (read-only, on the player) tells a mod. A short buzz in the off hand when the hold starts.
- The rule itself is `evpz::GripHold` in `evp_zones.h` (`run_evp_zones_test.bat`: 32 checks).

Run: `python body/quest-avatar/run_evp_sim.py hold` (13 steps; the first run failed one step because the pretend
hand lands 10 cm off, the script now measures that and aims again; second run all pass). Both settings are on the
window's Game tab by themselves (group vr).

Not established: the feel; the hand's place per weapon (one built-in spot for all until zones are placed in the
window); a real long gun from the weapons pk3 (the run set `TwoHandedAim` itself); the left grip is also "run" in
Ashes VR, so running lets go of the weapon. ASH-058 (a long gun one-handed spreads) and ASH-060 (B reloads only with
both hands on) are written in the engine since 2026-12-23, not run yet: `HAND-RULES.md`.

## Not established

- Tefa has not tried any of it; nothing on a real headset.
- The window's own FLY button and camera helpers, and the Game tab's rows in its window, were not pressed or read.
- The body pack hides pieces by the kept head: the run had `rsqav_cull 0`. Not handled in the engine yet.
- The window's other tabs: Freeze and Game are answered. Next: zone spheres, grip zones.
