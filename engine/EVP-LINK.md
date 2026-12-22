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

## How the fly camera works here

Every frame the engine asks the headset for all poses in one call. While `fly` is on, the head as it was when flying
began is put back into that list before anything reads it, so the player's turn, the walk by the head, the hands'
places in the world, the body rig and the head handed to scripts all stand still on the kept head. The real head is
used in three places only, all of them the picture: the eye's shift from the player (`GetViewShift`), the view's yaw
(then `SetViewAngle`), and the view's pitch and roll. `GetViewShift` takes the flight's turn out again before it
works out how the room is turned against the map, or the room would swing with the camera.

## Not established

- Nothing of this has run in the game: the first run on the pretend headset waits for Tefa's word.
- Whether the view's turn, set where it is set, reaches the level's hidden-surface cut (walls missing at the edge of
  a flown picture would be the sign).
- The window's other tabs: only Freeze is answered. Next: the engine's settings on the Game tab, then zone spheres.
