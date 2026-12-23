# Running by a click of the left stick (ASH-068)

Written and built 2026-12-23. Tefa: "run with a lthumb click while holding LS forward, let go to walk, hold 0.3 sec to
always run" (2026-11-18); asked on 2026-12-23 whether run should move to the stick so that the left grip only lets go of the
gun: "yes". Engine branch `quest-avatar` 394a971 (local), patch `gzdoomvr-stick-run.patch` on top of `gzdoomvr-hand-rules.patch`.
Run on the pretend headset the same day: 9 of 9 steps, three runs in a row (`run_evp_sim.py rules noapp`, part 8)
`[verified-live 2026-12-23, simulator, n=3]`: the push doubles from 6400 to 12800, both hands stay on the gun while running, the
left grip lets go without running, and with the setting off the click is its old key again. Not worn yet.

| What you do | What happens |
| --- | --- |
| push forward and click the stick | run, until the stick is let go (turning to the side keeps running) |
| click first, push forward while it is still in | the same |
| hold the click 0.3 s, stick forward or not | "Always run" switched over, the same setting as in the game's menu; the screen says ON or off |
| click with the stick in the middle or back | nothing |
| the left grip | only lets go of the gun |

- Setting `vr_stick_run` (on), on the Enhanced VR Presence window's Game tab with the rest of group vr.
- The rule is `stick_run.h`, no engine in it; test `run_stick_run_test.bat`, 22 checks `[verified-numerically 2026-12-23]`. The
  engine's side is `VR_StickRuns` in `gl_openvr.cpp` and three lines in `G_BuildTiccmd` (`g_game.cpp`).
- While it is on, the click does not reach the key it is bound to. By default that is "use item", which X does too
  `[measured 2026-12-23, commonbinds.txt and every ini]`. In a menu, and when a key is being chosen, the click is an ordinary key.
- **The left grip was "run" in two places.** (1) The engine's default keys: taken out. An ini keeps its own keys, so a launcher
  that moves to this engine needs `LShoulder=+speed` taken out of its ini once. (2) The weapons kit's `+tefagrip` does run
  and grip together, in the pk3s the older engines use as well: `handrules/build_handrules.py` replaces it, so that add-on
  loads AFTER the 3D guns.
- Older engines (`gzdoomvr-tefa`, `gzdoomvr`, `gzdoomvr-bones`) are untouched: there the grip still runs.
