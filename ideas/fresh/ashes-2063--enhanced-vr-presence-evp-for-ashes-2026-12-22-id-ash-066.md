# Enhanced VR Presence (EVP) for Ashes (2026-12-22) `[ID ASH-066]`

Order: 15
From: the ideas repo, `games/ashes-2063.md` (<https://github.com/TefMeister/mod-ideas/blob/main/games/ashes-2063.md>), copied 2026-12-22

`[raw]` `[looks doable]` Tefa: "is it possible to port EVP over to Ashes as well?"
**What it'd take:** EVP is a window of its own that reads a small state file from the game and writes placements
back. Ashes runs on our own engine, so the game's half is ours to write: the state out (camera, gun, both hands),
placements in, zone spheres drawn in the world, a free camera. The window's tabs that are plain numbers (grip zones,
holster zone, weapon in the hand, collision shapes, timings) carry over. Limit: the whole-body pack's hands are rigid
pieces with five ready-made poses, no finger joints, so the Hand poses tab can only pick among those five on his
hands; finger-by-finger posing needs our own jointed hands (ASH-053). Judged from the notes and the code, not run.
