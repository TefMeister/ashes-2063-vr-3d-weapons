# Ashes 2063: asset IDs

Tefa, 2026-12-14: *"give every single item created an ID, same goes for every sound, animation, image, model before the
Voxel cubekit and model after using voxel cubekit ... so we know which cubekit prop is tied to trellis 3d model and what
that is tied to Comfy image, so if needed, we can go back and regenerate at the image level."*

## The labels

| Label | What it is | Made by |
| --- | --- | --- |
| `ASH-IMG-0001` | a picture | ComfyUI (FLUX) |
| `ASH-MDL-0001` | a 3D model before cubes | TRELLIS.2, Meshy, Poly Haven, Blender, SkinTokens rigs |
| `ASH-CUB-0001` | a cube model | Voxel CubeKit (cube_prop.py and the other cube builders) |
| `ASH-SND-0001` | a sound | Stable Audio, Kokoro, Chatterbox |
| `ASH-ANM-0001` | an animation (moves) | Meshy moves, our walk scripts, mocap |

- Each kind counts on its own, in the order the files were made. A number never changes and is never reused.
- Every item names the item it was made from, so a cube prop leads back to its 3D model and to the picture:
  `ASH-CUB-0616 <- ASH-MDL-0176 <- ASH-IMG-0048`. The picture's prompt and seed are kept with it, so it can be made
  again exactly, or changed and made again.
- A file made again with different content is a new item with a new ID; the old ID stays in the list marked "gone".
- Not items: picture sheets, preview renders, the squared copy of a picture made for TRELLIS (`_sq`), game packs.
- The board's feature IDs (`ASH-030`) are something else: a job on the board, not a file.

## Where they are written

- `ASSET_IDS.tsv`: the list, one row per item (ID, kind, thing, file, short checksum, made from, made by, date,
  recipe = prompt and seed for pictures, other places the same file sits, gone or not).
- `ASSETS.md`: the same, grouped by thing, for reading.
- `_IDs.txt` in every folder on D: that holds items: file name -> ID (and what it was made from).
- `IDs sheet.png` in a prop folder: each picture with its ID above its cube model with the 3D and cube IDs.
- The game pack's MODELDEF names the cube model's ID above each model block.

## Commands

    python tools/asset_ids.py scan              find new items and give them IDs (pick_sheet.py and pics_to_cubes.py run it by themselves)
    python tools/asset_ids.py show ASH-CUB-0616 the item and its whole line back to the picture, prompt and seed
    python tools/asset_ids.py find shells       IDs whose file or thing contains the word
    python tools/asset_ids.py remake ASH-IMG-0048   the command that makes that picture again
    python tools/asset_ids.py sheet <folder> <name> ...   the labelled sheet

## What is linked and what is not

From 2026-12-14 every picture -> 3D model -> cube model step writes a `.recipe.json` beside the file it makes, so new
items are always linked. Older items were linked where it could be proven: ComfyUI's own notes inside its pictures,
the 3D model library's records, matching names (`box_a.png -> box_a.glb -> cubes/box_a.md3`, pieces `box_a_3.md3`
from `box_a.md3`), and cube enemies from the Meshy model of the same name. The cube guns of 2026-11 (built from Meshy
models in several steps), the cube fire (built by script from nothing) and some early tests have an empty "made from".
