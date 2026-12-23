# Fingers closed joint by joint until they touch the gun, and a public survey of QuestZDoom's engine

**Status:** 🆕 new · **Priority:** medium. For the Scavenger body and hands, and for `engine/QUEST-COMPAT.md`.

Read online on 2026-12-23. Ideas only; nothing downloaded, nothing copied. All `[reported 2026-12-23]`.

## Fingers that find the gun by themselves

Three separate makers do the same thing now:

- **Quake VR** (Vittorio Romeo and contributors): the hand closes on whatever it holds, worked out in the game;
  <https://github.com/vittorioromeo/quakevr>, 1.2.0 beta 14 of 2026-12-21.
- **Forge2** by presidentkoopa (MIT, 2026-12-16): turns a side picture of a gun into a finished VR gun inside Blender and
  closes the fingers there, joint by joint, until each touches; <https://github.com/presidentkoopa/Forge2>.
- **Metro Exodus VR** by RippeR37 (v0.9.4): made-up grip poses for every grabbable thing.

The shared recipe: put the palm at the grip, then bend each finger from the knuckle outwards, stopping a joint when its part
touches the model; the next joint carries on until it touches too.

**For us:** Tefa makes the poses. This would only give each gun a **starting** hand that already lies on it, to finish by hand. It fits
Blender (once per gun, the result saved as a pose), so the game pays nothing for it `[hypothesis]`. The cube guns have
flat, simple faces, which makes the touching test easy.

## QuestZDoom's engine, surveyed

**RSQ_EngineSurvey** by presidentkoopa: <https://github.com/presidentkoopa/RSQ_EngineSurvey>. A walk through QuestZDoom 17.3's
source with the file named for every claim: guns as models, how models are chosen, actors, the script language, events,
drawing, particles, sound, maps. **Use:** go down `engine/QUEST-COMPAT.md` line by line against it before promising anything
on the standalone Quest. It describes his reading, so anything we lean on gets checked in the engine's own source.

## Engine news

- **UZDoom 5.0.4** (2026-12-18): security fixes and saved-game fixes. Worth taking at the next engine sync for the security
  part.
- presidentkoopa's own engine is still private; a "bodies only" branch of his avatar pack is announced, but it needs that engine.
