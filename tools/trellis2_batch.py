"""Several pictures -> textured 3D models with TRELLIS.2, the models loaded once for the whole batch (2026-12-15).
D:/TRELLIS2/trellis2_direct.py loads every model again for each picture (about a third of its 200 s); this keeps them.
Run from D:/TRELLIS2/ComfyUI with D:/TRELLIS2's venv python:
  ../venv/Scripts/python.exe -u <this> [--rembg] <pipeline 512|1024|1024_cascade> <picture> <out.glb> [<picture> <out.glb> ...]
Seed 1, 200,000 faces, 2048 texture, the same steps as trellis2_direct.py. An out.glb that exists is skipped.
Prints "SAVED <out> in <s>" per model and "FAILED <out>: <why>" for one that throws (the rest go on)."""
import faulthandler, sys, os, time, traceback
faulthandler.dump_traceback_later(600, repeat=True, file=sys.stderr)
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
os.environ["ATTN_BACKEND"] = "xformers"
os.environ["SPARSE_ATTN_BACKEND"] = "xformers"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
sys.path.insert(0, r"D:\TRELLIS2\ComfyUI")
sys.path.insert(0, r"D:\TRELLIS2\ComfyUI\custom_nodes\ComfyUI-Trellis2")

argv = sys.argv[1:]
REMBG = "--rembg" in argv        # cut the object out with TRELLIS.2's own background model (BiRefNet), not by white:
if REMBG:                        # a soft floor shadow closed in by legs survived the white flood and became a slab
    argv.remove("--rembg")       # (the rad roach, 2026-12-15); also writes <out>_cut.png, the cut-out on white
ptype = argv[0]
pairs = list(zip(argv[1::2], argv[2::2]))
SEED, FACES = 1, 200000

import torch
import numpy as np
from scipy import ndimage
from PIL import Image
from trellis2.pipelines import Trellis2ImageTo3DPipeline
import o_voxel


class Bar:
    def update(self, n=1):
        pass


t0 = time.time()
p = Trellis2ImageTo3DPipeline.from_pretrained(r"D:\TRELLIS2\ComfyUI\models\visualbruno\TRELLIS.2-4B-FP8",
                                              keep_models_loaded=True, use_fp8=True, use_reconviagen=False,
                                              isPixal3D=False, isPixal3DMV=False)
p.low_vram = True
p.cuda()
print(f"model ready {time.time()-t0:.0f}s", flush=True)
for src, dst in pairs:
    if os.path.exists(dst):
        print("SKIP", dst, flush=True); continue
    t1 = time.time()
    try:
        img = Image.open(src)
        if REMBG:
            rgb_ = img.convert("RGB")
            p.rembg_model.to(p.device)
            cut = p.rembg_model(rgb_)
            p.rembg_model.cpu()
            a_ = np.array(cut)[:, :, 3]
            a_ = np.where(a_ > 127, 255, 0).astype(np.uint8)
            img = Image.fromarray(np.dstack([np.array(rgb_), a_]), "RGBA")
            img.save(os.path.splitext(dst)[0] + "_input.png")
            white = np.array(rgb_).copy(); white[a_ == 0] = 255
            Image.fromarray(white).save(os.path.splitext(dst)[0] + "_cut.png")
        elif img.mode != "RGBA":
            rgb = np.array(img.convert("RGB")).astype(int)
            white = (rgb.min(axis=2) >= 245)
            lab, _ = ndimage.label(white)
            edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
            bg = np.isin(lab, list(edge))
            alpha = np.where(bg, 0, 255).astype(np.uint8)
            alpha = ndimage.binary_erosion(alpha > 0, iterations=1).astype(np.uint8) * 255
            img = Image.fromarray(np.dstack([rgb.astype(np.uint8), alpha]), "RGBA")
            img.save(os.path.splitext(dst)[0] + "_input.png")
        mesh = p.run(img, seed=SEED, preprocess_image=True, pipeline_type=ptype, pbar=Bar(), sampler="euler", use_tiled=False)[0]
        glb = o_voxel.postprocess.to_glb(vertices=mesh.vertices, faces=mesh.faces, attr_volume=mesh.attrs,
                                         coords=mesh.coords, attr_layout=mesh.layout, voxel_size=mesh.voxel_size,
                                         aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]], decimation_target=FACES,
                                         texture_size=2048, remesh=True, remesh_band=1, remesh_project=0, verbose=False)
        glb.export(dst, extension_webp=False)
        print(f"SAVED {dst} in {time.time()-t1:.0f}s", flush=True)
    except Exception as e:
        print(f"FAILED {dst}: {e}", flush=True)
        traceback.print_exc()
    del_ = None
    torch.cuda.empty_cache()
faulthandler.cancel_dump_traceback_later()
print(f"ALL DONE {time.time()-t0:.0f}s", flush=True)
