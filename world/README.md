# Cube world (first look, 2026-11-30)

Tefa's idea: the whole Ashes world made of cubes, like the weapons. Filed in mod-ideas (Ashes page, Visuals).

- `mapread.py MAP01 [--room]`: what a level's walls and floors are made of (reads the game's pack, read-only).
- `cube_world.py room [--sheet]`: mixed-size cube versions of the pictures near MAP01's start, into
  `build/cubeworld_test.pk3` (made from the game's art, so never committed or shipped; a real version would build them
  on the player's PC). See-through pictures (bars, supports) are left alone: cubes turned the bars into mush.
- `viewtest/` + `look.py cubes|plain`: flat run in a window, five views of the start room, game closed by its own
  window close. State-o-matiC said "gameplay" before the first picture each run.

## What the first look showed [verified-live 2026-11-30, n=2 runs, flat only, judged by Claude, not yet by Tefa]

- Painted cubes (one colour per cube, a light and a dark edge, 35% of the old picture kept) do NOT read as cubes in the
  game: from playing distance the walls look like a blurrier, lower-resolution copy of themselves. The floor reads as
  a grid of lines. The level's shapes are unchanged, so nothing looks built from blocks.
- So the look has to come from LIGHT on the cube edges (bump maps the engine lights, GLDEFS materials) or real depth
  (a height trick in a material shader, or real cube geometry for props). Paint alone is a dead end at these settings.
- Not checked: whether our GZDoomVR 4.13.2.2 build draws bump maps; what any of it costs in the headset.
