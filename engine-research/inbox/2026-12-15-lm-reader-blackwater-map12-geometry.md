> **SUPERSEDED (2026-12-15, same evening):** the live session found the cause. MAP12 is black under OpenGL only
> when started straight from the command line (`+map MAP12`); opening and closing the menu once makes it draw and
> stay drawn. The geometry reading below is kept for the record only. The E/F/G pk3s are not needed.

# 2026-12-15 lm reader: MAP12 geometry against the OpenGL backend's fixed sizes (F-458, round 2)

Follows `2026-12-15-lm-reader-blackwater-map12.md`. Input: the coordinator's bisect results (all of test-0, A, B,
C and D still fully black on GZDoomVR flat OpenGL; the same three GL errors on MAP11 and MAP12; MAP11 shows only
the HUD, the gun and one small lit piece). Static only: the episode pk3s, the logs in `2026-12-15-bw-bisect/`, the
GZDoomVR source in `~/gzdoomvr-src/gzdoomvr`. Nothing launched.

## Short answer

**No fixed size in the OpenGL backend is crossed by MAP12.** Every count of MAP12 is at most about 1.3x the size
of Nomad MAP01, which draws under OpenGL in the same engine, and all are far below every fixed limit found.
So "the map is too big for OpenGL" is not the answer `[inferred-static]`. Two geometry bisect pk3s are built to
narrow it further: one with every slope flattened (the one geometry feature that grows MAP12 > MAP11 > Nomad = 0)
and two half-maps.

## The numbers `[measured 2026-12-15]` (from TEXTMAP and the shipped ZNODES)

| | MAP12 | MAP11 | Nomad MAP01 (draws) | Title map (draws) |
|---|---|---|---|---|
| sectors | 4,836 | 1,666 | 2,568 | small |
| linedefs | 19,393 | 7,927 | 12,081 | |
| sidedefs | 32,193 | 13,620 | 22,105 | |
| map vertices + node vertices | 14,636 + 5,710 | 6,446 + 3,405 | 9,885 + 6,482 | 25 + 17 |
| segs | 56,409 | 28,061 | 48,564 | 109 |
| subsectors / nodes | 11,374 / 11,373 | 5,440 / 5,439 | 9,278 / 9,277 | 23 / 22 |
| node format | XGL3 (uncompressed GL nodes, 32-bit) | XGL3 | XGL3 | XGL3 |
| flat triangles per plane set (est.) | 33,661 | 17,181 | 30,008 | 63 |
| static plane vertices, floor + ceiling, before 3D floors | 64,122 | 26,984 | 44,060 | |
| distinct floor/ceiling heights | 475 | 350 | 302 | |
| 3D floors (Sector_Set3DFloor) | 19 | 3 | 47 | 0 |
| **slopes (Plane_Align lines)** | **339** (366 aligned planes, 4 one-sided ignored) | **37** | **0** (6 vertex heights) | **0** |
| sky sectors | 162 | 605 | 671 | |
| map extent | ±9,500 | -10,240..2,712 | | |

No slope is degenerate: the steepest is 55 degrees, none closer than 1 unit to its hinge line.

## The engine's fixed sizes, and where OpenGL differs from Vulkan `[inferred-static]`

- **Flat vertex buffer** (`FFlatVertexBuffer`, `src/common/rendering/hwrenderer/data/flatvertices.h`):
  `BUFFER_SIZE = 2,000,000` vertices, `NUM_RESERVED = 20`, shared by both backends. It holds the map's static
  plane vertices (MAP12 about 64k plus 3D floors) plus each frame's walls and sprites. Running out is a
  fatal error with a message ("Out of vertex memory"), not a silent black screen. MAP12 is 3% of it.
- **Index type:** OpenGL draws with `GL_UNSIGNED_INT` (`gl_renderstate.cpp`, `glDrawElements`); no 16-bit indices
  anywhere in the GL world path. No MAP12 count reaches 65,535 anyway (largest: 56,409 segs; Nomad 48,564).
- **Viewpoint buffer** (`hw_viewpointbuffer.cpp`): starts at 100 viewpoints a frame and doubles. It depends on
  portals, not map size. (Side bug noted last round: OpenGL's `GLBuffer::Resize` copies with the new size, an
  invalid call, so one frame's earlier viewpoints are lost. MAP12 has one skybox and no mirrors or line portals,
  so it never needs 100 `[inferred-static]`.)
- **Light buffer / bone buffer:** grow on demand; lights were off in the failing runs, and no models are placed.
- **Node and seg data** never go to the graphics card as such; the hardware renderer walks them on the CPU,
  same code for both backends.
- **No map lightmap**, no camera textures, no custom world shaders: nothing per-map is created in the GL backend
  except the static vertex and index buffers.
- The only OpenGL-only, map-independent difference found that can hide geometry: OpenGL turns clip planes on and
  off (`FGLRenderState::EnableClipDistance`, split planes for 3D floors in `ApplyState`), Vulkan leaves them all on.
  The shader (`shaders/glsl/main.vp`) leaves `ClipDistance3/4` unset when a split's bottom plane has z = 0 but the
  top plane is not all zero; OpenGL then clips by an undefined value while the split is on. That could hide
  split walls, not a whole frame and the HUD `[inferred-static]`.

## About the GL debug errors

- The debug printer (`gl_debug.cpp` `PrintMessage`) prints each distinct message ONCE per run and stops at 50, so
  "No active program" after the map title may be repeating every frame unseen `[measured: the code]`. Because MAP11
  shows the same lines, they do not separate the maps, but they do not rule out a per-frame failure either.
- "No active program" is OpenGL refusing a call (a uniform set or a draw) because no shader program is bound.
  If it repeats on world draws it would explain a black world with a nearly idle graphics card `[hypothesis]`.
  To see where it comes from: `gl_debug_breakpoint=true` (in the ini, with `gl_debug=true`) makes the engine
  stop in the debugger at the first error; with the game under x64dbg (a /lm job, not mine) the call stack names
  the caller.

## Is MAP11 actually affected too?

The coordinator reports MAP11 under OpenGL draws only the HUD, gun and one lit piece. MAP11 is a night map in
the rain with lightmode 3 (dark), so that may be its normal look, or it may be the same fault. One Vulkan picture
of MAP11 at the same start (stock 4.12.2, `vid_preferbackend=1`) answers it. If MAP11's world is lit under
Vulkan, the fault is general to these maps, and MAP12 additionally loses the HUD. The gradient that matches is
slopes: MAP12 339, MAP11 37, Nomad and the title map 0 `[hypothesis]`.

## New bisect pk3s (load after AshesBlackwater.pk3, then `map MAP12`)

Built in the reader's scratch folder `.../scratchpad/reader/out/`, builder `build_geo.py` beside it. They hold
the episode's own map data: local testing only, never published.
- `bw-map12-test-E-flat-slopes.pk3`: all 339 Plane_Align lines lose their special, so every floor and ceiling
  is flat. Everything else identical (sectors and things checked equal); shipped ZNODES kept (slopes do not change
  the node tree). Things and scripts kept.
- `bw-map12-test-F-east-half.pk3`: the 2,420 sectors east of the median sector centre (holds the default player
  start), 9,107 lines; lines that bordered the removed half become one-sided walls (3,061, a texture copied onto
  the middle); polyobject start lines cleared; no things except the start, no scripts; **ZNODES removed, so the
  engine builds its own nodes at load** (`maploader.cpp`: no nodes -> `ForceNodeBuild` -> `FNodeBuilder`). Expect
  a few seconds' extra load and possible missing-texture or HOM spots near the cut; for this test only the
  question "black or not" matters.
- `bw-map12-test-G-west-half.pk3`: the other 2,416 sectors, start moved to MAP12's west player start
  (-3976, -5964), same treatment.
Index checks passed for both halves (every line points at an existing vertex and side, every side at an existing
sector). Neither half has been run.

Reading the results:
- E draws → slopes are the trigger; then flatten half the slopes at a time to find the sector(s), and the fix
  is either a MAP12 override with those few slopes changed (episode files untouched) or an engine fix once the
  failing GL call is known.
- E black, one half draws → the trigger is in the other half: split that half again (the builder takes a
  dividing line; cheap to rerun).
- Both halves black → not one place in the map; back to the per-frame GL error (breakpoint run above).

## What a fix could be, by outcome

- A specific sector/slope: an override pk3 with MAP12 corrected at that spot (local only).
- A per-frame GL error: an engine change in our GZDoomVR build at the call the breakpoint names (for example
  binding a program before the call, or skipping the call when none is bound). No setting found in the
  source that would work around a size limit, because no size limit is hit.
