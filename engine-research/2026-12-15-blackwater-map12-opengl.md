# 2026-12-15 lm reader: why Blackwater MAP12 is black under OpenGL (F-458), and the Nomad map list

Background reader for the live session. Read-only: the episode pk3s, yesterday's logs, the GZDoomVR source in
`~/gzdoomvr-src/gzdoomvr`. Nothing launched, nothing in a game folder touched.

## Short answer

Not found yet. The cause is NOT a shader that fails to compile, and NOT the post-process shader: there is no error
of any kind in any log, and the episode's only custom shader is switched off unless the player is drunk. What the
numbers do say: under OpenGL on MAP12 the graphics card does almost no work a frame, so nothing at all is being
drawn (the world, the gun and the status bar), not "drawn black". Two cheap tests settle where it breaks (below),
and five small test pk3s are built to find which part of the map triggers it.

## Measured

- **No error lines.** The stock GZDoom 4.12.2 OpenGL log and the Vulkan log of the same MAP12 start are the same
  line for line, apart from the graphics-API lines; both end at `MAP12 - Lost Paradise` / `Could not find
  autoloaded ACS library FIRECHECK`. The FIRECHECK line also appears on MAP11, which draws. No GLSL, shader,
  texture or model error anywhere in the 11 Blackwater log folders. `[measured 2026-12-15]`
- **The only differences between the failing stock runs:** `vid_preferbackend` (1 Vulkan draws, 0 OpenGL black);
  `gl_lights` and `gl_fogmode` changed nothing. Post-processing was already all off in those runs (`gl_bloom`,
  `gl_tonemap`, `gl_ssao`, `gl_fxaa`, `gl_lens` off, `gl_light_shadowmap` off). `[measured 2026-12-15]`
- **The graphics card is almost idle on MAP12.** Pretend headset, GZDoomVR OpenGL, MAP12: GPU 0.64 ms a frame
  (p50), 718 frames in 15 s, so the game loop is running. Same rig: Nomad MAP01 1.78 ms, the "no big enemies" perf
  run 2.7 ms. 0.64 ms for two eyes is about a clear and a present: nothing is being drawn, or everything is thrown
  away before it reaches pixels. `[measured 2026-12-15, n=1 each]`
- **The flat GZDoomVR MAP12 run closed cleanly on quit (exit 0)**, so the game is not hung. `[measured 2026-12-15]`
- **MAP11 under OpenGL** shows the gun and HUD; MAP12 under OpenGL shows neither. `[measured 2026-12-15]`
- **The drunk post-process shader** (`drunknessshader`, GLDEFS `HardwareShader PostProcess Scene`,
  `shaders/PostProcess/drunkness.fp`, GLSL 330): plain GLSL, nothing Vulkan-only. The event handler
  `DrunkSystem` (`zsc/DrunknessHandler.zc`) switches it on only while the player carries 20+ `drunkness`, and the
  engine compiles a custom post-process shader only when it is first switched on. It is registered for every map,
  so it is not MAP12-specific. Also: "PostProcess Scene" runs before the status bar is drawn, so it could not hide
  the HUD by failing. `[measured 2026-12-15]` → ruled out `[inferred-static]`.
- **MAP12 entry scripts:** OPEN 28 sets the weather to `MedRain` (MAP11 sets `MaxRain`, same system); ENTER 65
  changes the player's TID, pushes him and removes thing 1. No camera, canvas, fade, sky or shader call on entry.
  ZScript has no `level.MapName` check for MAP12 (the weather pattern reader looks up patterns by map name, but the
  pk3 has no pattern for MAP12). `[measured 2026-12-15]`
- **MAPINFO MAP12 vs MAP11:** identical (sky ASKY2B, lightmode 3, outsidefog Midnightblue, fogdensity 16,
  skyfog 40) except MAP11 also has `lightning`. `[measured 2026-12-15]`
- **No unusual textures:** every MAP12-only texture is a small 8-bit PNG (largest 640x128, 512x512); the biggest
  pictures in the whole pk3 are 3840x2160 intermission backgrounds, far under the card's 32768 limit. One MODELDEF
  (bushes and a debug model), none placed in MAP12. No camera textures, no lightmap lump. `[measured 2026-12-15]`

## What MAP12 has that the two maps that DO draw under OpenGL (Blackwater MAP11 and Nomad MAP01) do not

`[measured 2026-12-15]` from the map text (UDMF):
- 62 sectors with `renderstyleceiling = "add"` + `fogdensity = 1` (light-beam ceilings, textures BLD20265/BLD20270
  and a few others). Engine read: plane render style is ignored for ordinary ceilings and density 1 rounds to 0,
  so these should be harmless `[inferred-static]`.
- 248 sectors with `lightceilingabsolute` (Nomad has only `lightfloorabsolute` x3).
- 15 swimmable (water) 3D floors (`Sector_Set3DFloor` type 2); Nomad has 1, MAP11 none.
- 897 things vs 386 in MAP11, including many actor types the other maps lack (the Blackwater boss, Hammer,
  cannibal gladiators/annihilators, Wendigo, Mojo, Kurt, Porcelain, PROPLensFlare, PatrolPoint...).
- Bigger map: 4836 sectors / 19393 lines (MAP11 1666 / 7927), coordinates within about ±9500, nothing extreme.
- Exonerated because Nomad MAP01 draws under OpenGL with them: skybox (SkyViewpoint), line portals, sector
  portals, mirrors, polyobjects, translucent lines, spotlights, PROPLensFlare.

## Engine reading (GZDoomVR source, shared with GZDoom 4.12 for these parts)

- All OpenGL world shaders are compiled at start-up, not per map, so a map cannot bring a new failing world shader
  `[inferred-static]` (`gl_shader.cpp`, `FShaderCollection` constructor).
- Side find, probably not the cause: `GLBuffer::Resize` (`src/common/rendering/gl/gl_buffers.cpp`) sets
  `buffersize` to the new size inside `SetData` and then copies `buffersize` bytes from the smaller old buffer, so
  the copy is an invalid GL call and the data already written that frame is lost. It only triggers when more than
  100 viewpoints are used in one frame (portals), lasts one frame, and Vulkan does not have it.
  `[inferred-static]` Worth a note for our engine copy, not for F-458.
- In OpenGL the whole frame (world, gun, HUD, console) goes through the same final "present" step and the same
  shared vertex buffer as the world; a GL error that leaves state broken, or a lost GL context (the driver resets
  the card after a bad draw), blacks out everything at near-zero GPU cost, which is what the numbers show.
  Vulkan does not share that path. `[hypothesis]`

## Next tests (cheapest first; the main session runs them, nothing here launched)

1. **Open the console while MAP12 is black under OpenGL** (stock 4.12.2, flat). Console visible = only the scene
   and HUD fail. Console also black = the whole frame/present is failing (context lost or broken GL state).
2. **OpenGL debug output:** in the stock test ini set `gl_debug=true` and `gl_debug_level=3` (global settings; both
   are read when the GL context is created, so put them in the ini, not on the command line), keep `+logfile`.
   GL errors then print as `[API] High, Error: ...` lines. This should name the failing call outright.
3. **The other backends of the same exe:** `vid_preferbackend=2` (OpenGL ES backend) on stock 4.12.2. If ES draws,
   the fault is in the full-OpenGL backend code, not the driver's GLSL.
4. **Other Blackwater maps under OpenGL:** `map MAP09`, `MAP13`, `MAP14`, `MAP29`. If some are black too, the
   common features narrow fast.
5. **Map bisect pk3s** (built, load each AFTER AshesBlackwater.pk3, then `map MAP12`), stock 4.12.2 OpenGL:
   - `bw-map12-test-0-identical.pk3`: MAP12 rewritten with no change. Must still be black; proves the override
     route changes nothing on its own.
   - `bw-map12-test-A-fx-off.pk3`: the 15 water 3D floors removed, the `renderstyleceiling`/`fogdensity`/
     absolute-light keys removed from 310 sectors, the 11 LBEAM line alphas removed, the skybox thing removed.
   - `bw-map12-test-B-no-things.pk3`: every thing removed except the 7 player starts.
   - `bw-map12-test-C-no-scripts.pk3`: BEHAVIOR, SCRIPTS and DIALOGUE lumps removed (no ACS, no rain call).
   - `bw-map12-test-D-all.pk3`: A + B + C together. If D still goes black, the cause is the geometry itself (size
     or a particular sector), not things, scripts or the listed map effects.
   Lines, sides, sectors and vertices are untouched in all five (counts checked), so the map's own ZNODES stay
   valid. They contain the episode's own map data: local testing only, never published.
   Builder: `build.py` beside them. They sit in the reader's scratch folder, which a reboot can clear: copy them
   to the project's tools or test folder if they are kept.

No fix pk3 yet: a fix needs the trigger first. Once a test above names it, the fix is a small override pk3 with
only MAP12 (or one actor / one GLDEFS line) changed, loaded after the episode.

## Ashes Nomad: the maps

`[measured 2026-12-15]` AshesNomad.pk3 holds ONE map: `Maps/MAP01.wad`, lump `MAP01`, "The Canal Blockage".
MAPINFO: `clearepisodes`, one episode "Nomad" starting MAP01, and `next = "MAP01"` (the end loops back to itself;
the real ending is a cutscene by script: script 20 freezes the player and starts a conversation, `EndSeq1` the
knockout camera). There is no secret or bonus map lump. `[measured]`
What the "little extra" most likely is `[inferred-static]`:
- the **penthouse** section inside MAP01, reached by a fake elevator ride (script 14: fade, `TeleportInSector`,
  sky and music change, elevator doors open), which feels like a separate small map but is the same map;
- the **"ModSecret"** use-line secret (door tag 83 opens, floor 84 scrolls), added in the 26/06/2026 update
  ("Added a new secret"), plus the 23/06 "little easteregg".
Note: the Nomad launcher loads AshesAfterglow1_16.pk3 underneath, so Afterglow's 21 maps (MAP10-MAP29, INT0-3,
TITLEMAP) are still inside the game and reachable by console `map`, but no Nomad menu or exit leads to them.
