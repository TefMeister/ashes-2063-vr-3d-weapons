# The whole game world made out of cubes, like the weapons

Order: 5
From: the ideas repo, `games/ashes-2063.md` (<https://github.com/TefMeister/mod-ideas/blob/main/games/ashes-2063.md>), copied 2026-11-30

`[considered]` · `[looks doable]` for the look on walls and floors, `[big job]` for real cubes everywhere — *not checked against our GZDoom VR build; a one-room first look started 2026-11-30*

> "ok, a bit of a crazy idea... how mad is it, to make the whole Ashes 2063 game world out of cubes? like the weapons are"

Verbatim record: [`inbox/2026-11-30-ashes-the-whole-world-out-of-cubes.md`](../inbox/2026-11-30-ashes-the-whole-world-out-of-cubes.md)

**What it'd take.** Three levels, cheapest first:
1. **Walls and floors that LOOK built from mixed-size cubes** (the guns' rule: big cubes on flat parts, smaller ones at
   edges). Each wall and floor picture gets a matching bump map, so the light catches cube edges; GZDoom loads bump maps
   per picture, and we build our own VR engine for Ashes. One tool could run over every picture in the game.
   ⚠️ Unchecked: whether our VR build draws bump maps, and what it costs in the headset (both eyes).
2. **Props, pickups and enemies as real cube models**: already happening (the cube Vulture Thugs). A long list, one at
   a time.
3. **Real 3D cubes for the level shapes themselves**: thousands of surfaces per level, drawn twice in VR. The mad part.

**First look (Tefa's yes 2026-11-30):** one room's walls in the cube look; the game is run only on Tefa's yes.
