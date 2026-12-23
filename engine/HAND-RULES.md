# What a gun may do while the left hand is off it (ASH-058, ASH-060)

Written and built 2026-12-23 (/pd), run on the pretend headset the same day with Tefa's yes: all 12 steps pass
`[verified-live 2026-12-23, simulator, n=1 on the final engine]`. Not worn yet. Numbers `[verified-numerically 2026-12-23]`.
Engine branch `quest-avatar` (local): d3d6ed0, then 394a971; patches `gzdoomvr-hand-rules.patch` and
`gzdoomvr-stick-run.patch` (the second also carries the two fixes below), on top of `gzdoomvr-evp-grip-hold.patch`.

Tefa, 2026-12-17: a long gun fired without the left hand on it has "20% accuracy", pistols and the crowbar one-handed are
"fully accurate"; "while LG is held, B does not reload the weapon, reload can only happen wehn both hands are on the gun".

## The two rules

| Setting | Standard | What it does |
| --- | --- | --- |
| `vr_onehand_accuracy` | 20 | percent of well-aimed shots that hit a man at 15 m with a long gun held in one hand; 100 = no penalty |
| `vr_reload_two_hands` | on | the gun goes into its Reload only with both hands on it |
| `vr_handrules_debug` | off | says every scattered pellet in the console |

The first two are on the Enhanced VR Presence window's Game tab by themselves (group vr); the second was switched over
that same pipe in the run `[verified-live 2026-12-23, simulator, n=2]`.

- **"The hand is off"** = the hold runs (`vr_grip_hold`), the left controller is tracked, and it does not hold. A controller
  that is asleep never counts as letting go: that would lock the reload. In flat play neither rule does anything.
- **Long gun** = the mod asks `TwoHandedAim` for it. The list has one home, `LONG_GUNS` in `kit/gz_shotgun.py`; the
  weapons pk3 sets it, and `handrules/build_handrules.py` makes a 1 KB add-on that sets the same for launchers without
  our 3D guns (the whole-body test). Episode 1's guns only: the later episodes' long guns (M16, lever action, hunter
  shotgun, the -2 and -3 upgrades ...) are not on the list yet.
- **The spray** is Doom's own kind of spread added to each pellet, bullet and missile, on top of the gun's own. Melee
  swings, smoke, casings and laser dots are left out: only what does damage scatters. **Both first runs found one of these:**
  the laser sight looks for its dot with a harmless ray every tic, and that ray was scattered too (64 in under two seconds: the dot would
  have danced); and the shell casing the pump throws counts as a missile. In all four episodes everything a weapon
  throws or fires with no damage is a casing, a spawner or a laser dot, never a shot `[measured 2026-12-23, all episodes' scripts]`.
- **The reload** is caught where the weapon enters its `Reload` state, so it covers B and also the trigger: every gun of
  all four episodes goes to Reload by itself when fired empty `[measured 2026-12-23, read from the weapon scripts]`. The trigger on an
  empty gun gives Ashes's own dry click, once a press. A reload already running is not cut off: no reload chain of
  these guns goes back to `Reload` `[measured 2026-12-23, same scripts]`.

## What 20% means

A percentage needs a target and a distance: a man 32 units wide and 56 tall at 512 units (15 m). That comes to 9.16
degrees each way. A million simulated shots, their direction made with the engine's formula: 19.7% hit
(`run_hand_rules_test.bat`, 16 checks). By distance, one hand (both hands in brackets):

| Gun (its own spread) | 4 m | 8 m | 15 m | 30 m |
| --- | --- | --- | --- | --- |
| musket (1) | 95% (100) | 56% (100) | 20% (100) | 6% (99) |
| FAL (2) | 94% (100) | 55% (100) | 19% (99) | 5% (66) |
| pump shotgun, per pellet (4) | 92% (100) | 51% (99) | 17% (66) | 5% (25) |
| sawed-off, per pellet (7) | 86% (100) | 43% (75) | 14% (31) | 4% (9) |

## The run that proves it

`python body/quest-avatar/run_evp_sim.py rules noapp` (about two and a half minutes; ASK TEFA before starting the game): the
real pump shotgun and pistol on the pretend headset, 12 steps, each one-handed step with the same step two-handed as its
control, then the 9 steps of running (`STICK-RUN.md`). Results of 2026-12-23: one shell one-handed = 6 pellets, all
scattered, none past 9.2 degrees, two-handed none; the pistol one-handed none; the laser's ray straight; B one-handed loads
nothing, with both hands it loads; the trigger on an empty gun clicks once one-handed and reloads with both hands; with
`vr_reload_two_hands` off B reloads one-handed again. `zones hold noapp` once more on the same engine: all pass.

## Not established

- How it feels: Tefa's wear (ASH-055's test row, g and h). Whether 20% at 15 m is the 20% Tefa means.
- Tefa's older idea "two hands on the weapon makes the spread go away" is OUT for Ashes: "no", 2026-12-23 (ASH-067).
- Other games: in every other game the left hand is on the gun only while the left grip is held. An engine copy for
  such a game needs both settings looked at first.
