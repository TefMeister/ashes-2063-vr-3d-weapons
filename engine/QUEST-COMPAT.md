# Running presidentkoopa's VR add-ons in Ashes: what our engine is missing (2026-10-29)

Tefa, 2026-10-29: *"please use all of it in Ashes, that will boost our mod quality by a gazillion %."*

presidentkoopa's add-ons ([RSQ_UBQSeries](https://github.com/presidentkoopa/RSQ_UBQSeries): distance grab, shield-saw,
lightsaber, holster rig, slow motion, laser sight, grappling hook, HP bars, arcade score, minibosses, Gun Bonsai for VR,
one accessibility menu) are pure ZScript, written for stock **QuestZDoom 17.3**. Ashes runs on **our patched GZDoomVR
4.13.2.2** on PC. His readme says the arcade parts read what monsters do rather than their names, so they should run on
Ashes's monsters too `[reported]`.

## The gap, measured from his code and both engines' sources `[inferred-static 2026-10-29]`

Read: every `.zs` in his repo (commit of 2026-10-28), QuestZDoom's engine (`DrBeef/gzdoom`, branch `questzdoom`) and
ours (`E:/Ashes2063VR-dev/src/gzdoomvr` on the dev PC, which builds).

| What his add-ons use | QuestZDoom | Ours | Used by |
| --- | --- | --- | --- |
| A real weapon in the OFF hand: `+OFFHANDWEAPON` / `bOffhandWeapon`, `player.OffhandWeapon`, `LAF_ISOFFHAND`, `ALF_ISOFFHAND`, `CHAN_OFFWEAPON` | yes (about 130 C++ lines over 20 files, plus the weapon scripts) | **no** | ShieldSaw, Saber, TacticalRig, GunBonsaiVR, LaserSight, Grapple, DistanceGrab, Score, HP bars |
| `OffhandDir(actor, angle, pitch)` as a function | yes | a FIELD of the same name (no mod of ours reads it) | Grapple, ShieldSaw (+ BD22Q's own scripts) |
| `player.PlayInVR` | yes | **no** | GunBonsaiVR, ShieldSaw, Saber |
| `WF_TWOHANDSTABILIZED` | yes | **no** | Score, ShieldSaw |
| `AttackPos/Dir/Angle/Pitch/Roll`, `OverrideAttackPosDir`, `OffhandPos/Angle/Pitch/Roll` | yes | yes | all |
| `vr_control_scheme`, `vr_height_adjust`, `vr_crouch_use_button`, `vr_secondary_button_mappings` | yes | no | read through `CVar.FindCVar`, so missing ones only fall back to defaults; nothing breaks |
| Rumble | his own (`A_Quake` based) | works anywhere | DistanceGrab, SlowMo, LaserSight |

So one engine job unlocks all of it: **teach our GZDoomVR QuestZDoom's script-side VR API.** Nothing of his has to be
edited, which keeps his add-ons updatable as he improves them.

## The plan

1. **Small pieces first** (script side of the engine, `wadsrc/`, plus a few C++ lines): `OffhandDir()` as a function
   (our field renamed, no mod uses it), `player.PlayInVR`, `WF_TWOHANDSTABILIZED`, `CHAN_OFFWEAPON`, the four settings.
   Then SlowMo, TopHPBars, Score, Accessibility, Miniboss should load: they need little or none of the off-hand weapon.
2. **The off-hand weapon**, ported from QuestZDoom's engine: the weapon flag, `player.OffhandWeapon`, its own psprite
   layer drawn at the off hand, its attacks fired from the off hand, its sounds. Then ShieldSaw, Saber, TacticalRig,
   LaserSight, Grapple, DistanceGrab, GunBonsaiVR.
3. **Ashes's own off hand**: the lantern lives there today. Decide with Tefa how the lantern, the shield-saw and the
   saber share the left hand (a holster on the rig is the obvious answer).
4. Each add-on loaded and checked flat on the dev PC, then worn at home.

QuestZDoom is GPL-3.0, as GZDoomVR is, so porting its engine code into ours is allowed with credit (DrBeef / Team
Beef, emawind84). Engine changes stay in our patch file (`gzdoomvr-gvr4.13.2.2-offhand-stopmotion.patch`).

His add-ons themselves carry no licence file, so they are not copied into any of our repos: they are loaded from his
own pk3s, as he ships them.

## Done so far

- **Step 1, 2026-10-29 (dev PC):** `gzdoomvr-quest-compat-step1.patch`, on top of the dev PC's engine tree (commit
  `85c33e8`, branch `quest-compat` there). `OffhandDir(actor, angle, pitch)` is now a function returning angle and pitch,
  exactly as QuestZDoom's (`MapOffhandDir`, our `MapAttackDir`'s maths on the off hand); our old field of that name is
  now `OffhandForward`. `player.PlayInVR` is set while the headset view is on. The off-hand weapon-state flags
  (`WF_OFFHAND*`) and `WF_TWOHANDSTABILIZED` exist with QuestZDoom's values, nothing sets them yet.
  The engine and its script pack build `[compile-verified 2026-10-29]`; the scripts have not been loaded by a running
  engine yet. ⚠️ The home PC's engine has the 2026-10-25 darkness change that this tree lacks: apply this patch on top
  of the main patch there.
- **Step 2a, 2026-10-29 (dev PC):** `gzdoomvr-quest-compat-step2a.patch` (apply after step 1). The data side of the
  off-hand weapon, copied from emawind84/gzdoom (questzdoom, "4.15pre"): `player.OffhandWeapon`,
  `PremorphWeaponOffhand`, `ohattackdown` (saved with the game and kept by the garbage collector), `WeaponState` widened
  to 32 bits (step 1's off-hand flags go past 16: without this they were silently cut off), the weapon flags
  `+WEAPON.OFFHANDWEAPON` / `NOHANDSWITCH` / `TWOHANDED` / `NO_AUTO_REVERSE`, the buttons `BT_OFFHANDATTACK` /
  `ALTATTACK` / `RELOAD`, and `CHAN_OFFWEAPON`. Nothing uses them yet. Builds `[compile-verified 2026-10-29]`.
- **Next, step 2b:** `p_pspr.cpp` from emawind: the `PSP_OFFHANDWEAPON` layer (1000000), `GetPSprite`/`P_SetPsprite`
  with a caller, the off-hand rows of the weapon-button table, `P_CheckWeaponButtons(hand)`, raising and lowering the
  off-hand weapon. Then the scripts (`weapons.zs`, `stateprovider.zs`, `attacks.zs`, `player.zs`), the attack flags
  (`LAF_/ALF_/RGF_/FPF_/TRF_ISOFFHAND` in `p_map.cpp` / `p_mobj.cpp`), drawing it at the off hand (`hw_weapon.cpp`), and
  the left trigger as `BT_OFFHANDATTACK` in `gl_openvr.cpp`. The two engines differ in version (4.13 vs 4.15pre), so
  each hunk is carried by hand, not merged.

## 2026-12-22 (Build PC): steps 1 and 2a on the `bones` engine, and the head's place for scripts

Tefa, 2026-12-22, about presidentkoopa's new whole-body pack for stock QuestZDoom 17.3 (script and models only, no
engine of his own): *"please use that in our Ashes game. just download everything you need but don't run the game
before asking"*.

Measured against this PC's engine (branch `bones`, 769c544) `[inferred-static 2026-12-22]`: the pack would stop at
three things. Its scripts ask for script version 4.14 (ours is 4.13 and refuses at the first line); they read the
head's place in metres (`HmdPosition`, which ours did not have) and `player.PlayInVR` / `player.OffhandWeapon`
(steps 1 and 2a, which this PC's engine did not carry yet). Everything else it reads (the hands' places and turns,
the mirror-only flag, angle gliding, the model switches, the protected options menu) is in our engine.

- **Engine, branch `quest-avatar` (d19273c, on top of `bones`):** steps 1 and 2a carried over as they were (both
  applied cleanly), plus `HmdPosition` on actors: the headset in metres in the play space, y up from the floor
  (`vr_floor_offset` taken off), written where the hands are written. The whole change against `bones`:
  `gzdoomvr-quest-compat-on-bones-hmd.patch`. Builds `[compile-verified 2026-12-22]`. Not loaded by a running
  engine yet. The engine sits in its own folder beside the others (`gzdoomvr-quest/`); nothing installed was changed.
- **The pack itself is not edited and not copied into any repo.** `body/quest-avatar/fit_pack.py` makes a local copy
  with the version line lowered to 4.13, in two forms: the body alone, and the pack as it ships with his holster rig
  built in (the rig leans on the off-hand weapon about 120 times: whether it loads on step 2a's names alone is not
  known `[hypothesis]`).
- **Not known until it runs:** whether any script line needs 4.14; whether the hands' turns match (his rules were
  checked on QuestZDoom; our OFF hand's angles are our own code); the low-health and armour looks on Ashes's player.
- Our own body rig (ASH-053) is untouched and off in this test (no pack of ours with body parts is loaded).

## 2026-12-22 midday (Build PC): the first runs on the pretend headset, and what the engine learned from them

Tefa's yes to the first run: *"yes please, but only once Village, SH2 and Fallout sessions have finished"*, then
*"go, all three are done"*. Run with `body/quest-avatar/run_avatar_sim.py body|full` (our engine through OpenComposite
in the OpenXR Simulator, VR Bench as head and hands, eight poses pictured from the game's own mirror).

- **Body alone, first run:** one script error, `Too many arguments in call to Init`: QuestZDoom's
  `OptionMenuItemStaticText.Init` / `InitDirect` take a third value, `bool center = true`. Added to ours as it is
  there. Second run: no script error; his debug line reads 15 pieces, `vr 1`, `tracked 1`, about 40 to 70 millionths
  of a second a tic; arms, hands and boots are in the looking-down pictures, the chest fades as he designed it
  `[verified-live 2026-12-22, n=1]`.
- **Body with his holster rig, first run:** 24 script errors, five missing things behind them: the off hand's weapon
  layer `PSP_OFFHANDWEAPON` (1000000), a fourth value on `SetPsprite` (`Actor newcaller`), the weapon flag under the
  name `NoAutoReverse` (ours had it as `No_Auto_Reverse`, October's spelling), and `PickNextWeapon(int hand)` /
  `PickPrevWeapon(int hand)`. All five added (engine `quest-avatar` fcf7bbc): the layer exists and belongs to
  `player.OffhandWeapon`; `SetPsprite` hands the layer to the new caller; both flag names set the same bit; the
  hand value is taken and NOT used yet. Second run: no script error (one harmless warning in his file), `rig 1`,
  a holster ring visible in the looking-down picture `[verified-live 2026-12-22, n=1]`.
- **Not done, said plainly:** this is not step 2b. Nothing in our engine draws or fires a weapon from the off hand's
  layer yet (a state set on it would be drawn like any other overlay, on the main hand). The rig's two-gun side is
  therefore unproven; one gun in the main hand is what the check covered.
- **Not judged on the pretend headset:** the hands' fine turns on the controllers, where Ashes's own guns sit in his
  hand, his hurt and armour looks. Those are Tefa's wear (board row ASH-064, checks a to f).
- Frame rate in the simulator is not a headset number; the tic cost above is his own counter.
