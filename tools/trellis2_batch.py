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
SERVE = None                     # --serve <spool folder>: stay loaded and take requests (2026-12-15: every new process
if "--serve" in argv:            # spent 70-130 s loading and warming up, an hour over the night's jobs)
    i = argv.index("--serve"); SERVE = argv[i + 1]; del argv[i:i + 2]
ptype = argv[0]
pairs = list(zip(argv[1::2], argv[2::2]))
SEED, FACES = 1, 200000
TEX = 2048
if "--tex" in argv:              # paint picture size (2026-12-16: 4096 for the high-detail master)
    i = argv.index("--tex"); TEX = int(argv[i + 1]); del argv[i:i + 2]
    ptype = argv[0]
    pairs = list(zip(argv[1::2], argv[2::2]))
if "--faces" in argv:            # the settings comparison of 2026-12-16: fewer / more faces than the 200,000 default
    i = argv.index("--faces"); FACES = int(argv[i + 1]); del argv[i:i + 2]
    ptype = argv[0]
    pairs = list(zip(argv[1::2], argv[2::2]))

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
def requests():
    """Pairs from the command line, or, serving, from <spool>/*.req files (src, dst, pipeline per line), one at a time;
    each answered with <name>.done (SAVED/FAILED line). A heartbeat file says the server is alive."""
    if not SERVE:
        yield from ((a, b, ptype, None) for a, b in pairs); return
    os.makedirs(SERVE, exist_ok=True)
    import threading

    def beat():                  # alive all the time, also while one model takes minutes
        while True:
            open(os.path.join(SERVE, "alive"), "w").write(str(time.time()))
            time.sleep(5)
    threading.Thread(target=beat, daemon=True).start()
    while True:
        reqs = sorted(f for f in os.listdir(SERVE) if f.endswith(".req"))
        if not reqs:
            time.sleep(2); continue
        r = os.path.join(SERVE, reqs[0])
        try:
            a, b, pt = open(r, encoding="utf-8").read().splitlines()[:3]
        except Exception:
            time.sleep(1); continue
        os.remove(r)
        yield a, b, pt, r[:-4] + ".done"


for src, dst, pt, answer in requests():
    if os.path.exists(dst):
        print("SKIP", dst, flush=True)
        if answer:
            open(answer, "w").write("SKIP " + dst)
        continue
    t1 = time.time()
    result = None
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
        # an out name ending in _seed<N> (best_of.py, 2026-12-16) is made with seed N: several tries of one picture in one
        # loaded process; every other name keeps seed 1
        stem = os.path.splitext(os.path.basename(dst))[0]
        seed = int(stem.rsplit("_seed", 1)[1]) if "_seed" in stem and stem.rsplit("_seed", 1)[1].isdigit() else SEED
        mesh = p.run(img, seed=seed, preprocess_image=True, pipeline_type=pt, pbar=Bar(), sampler="euler", use_tiled=False)[0]
        glb = o_voxel.postprocess.to_glb(vertices=mesh.vertices, faces=mesh.faces, attr_volume=mesh.attrs,
                                         coords=mesh.coords, attr_layout=mesh.layout, voxel_size=mesh.voxel_size,
                                         aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]], decimation_target=FACES,
                                         texture_size=TEX, remesh=True, remesh_band=1, remesh_project=0, verbose=False)
        glb.export(dst, extension_webp=False)
        result = f"SAVED {dst} in {time.time()-t1:.0f}s"
        print(result, flush=True)
    except Exception as e:
        result = f"FAILED {dst}: {e}"
        print(result, flush=True)
        traceback.print_exc()
    if answer:
        open(answer, "w").write(result)
    del_ = None
    torch.cuda.empty_cache()
faulthandler.cancel_dump_traceback_later()
print(f"ALL DONE {time.time()-t0:.0f}s", flush=True)
