"""Several pictures of ONE thing (front, back, his left, his right) -> one 3D model with TRELLIS.2 on this PC (2026-12-23).

    cd D:/TRELLIS2/ComfyUI
    PY -u <this file> <out.glb> <seed> front=<cut_out.png> back=<cut_out.png> [left=...] [right=...] [options]
        (PY = D:/TRELLIS2/venv/Scripts/python.exe; ep1_models.py runs it, with the memory watched)
        --faces 1000000   --detail 1536_cascade   --paint 4096   --pull 3.0   --deep 0.20   --wide 0.30   --side 1.0

One picture gives a good front and a guessed back. The ComfyUI-Trellis2 add-on can blend several views, each view leading on
its own side, but its directions are wrong for this model: it takes the first axis for front-to-back and the third for
left-to-right, while the model has x = left-right (his left +x), y = front-back (front = -y) and z = up (o_voxel's own export
turns (x, y, z) into (x, z, -y)). So the blend is replaced HERE, in memory; the installed add-on is not changed.

--deep / --wide: how far from the middle (half the picture = 1) a view has taken over; a person is thin, so 0.20 front-back.
--pull: how hard the nearest view wins (0 = all views mixed everywhere). --side: weight of the left / right views beside
front and back (a side view whose arms hang differently should pull less)."""
import faulthandler
import os
import sys
import time

faulthandler.dump_traceback_later(240, repeat=True, file=sys.stderr)
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
os.environ["ATTN_BACKEND"] = "xformers"
os.environ["SPARSE_ATTN_BACKEND"] = "xformers"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
ROOT = os.path.join("D:" + os.sep, "TRELLIS2", "ComfyUI")
sys.path[:0] = [os.path.join(ROOT, "custom_nodes", "ComfyUI-Trellis2"), ROOT]

import torch  # noqa: E402
from PIL import Image  # noqa: E402

OPT = {"--faces": 1000000, "--detail": "1536_cascade", "--paint": 4096, "--pull": 3.0, "--deep": 0.20, "--wide": 0.30,
       "--side": 1.0}


def scores(x, y, views):
    """How much each view may say at a place; x, y from -1 to 1 across the box."""
    f, s = (-y / OPT["--deep"]).clamp(-1, 1), (x / OPT["--wide"]).clamp(-1, 1)
    side = float(torch.log(torch.tensor(max(OPT["--side"], 1e-4))))
    at = {"front": f, "back": -f, "left": s + side / OPT["--pull"], "right": -s + side / OPT["--pull"]}
    return [at[v] for v in views]


def sparse_weights(self, coords, views, front_axis="z", blend_temperature=2.0):
    c = coords[:, 1:].float()
    k = (c.max(0).values - c.min(0).values).argmax()                    # the longest way fills the box, so it is centred
    size = c[:, k].max() + c[:, k].min() + 1                            # = the grid this step works on (32, 64 ... 96)
    x, y = c[:, 0] / size * 2 - 1, c[:, 1] / size * 2 - 1
    return torch.softmax(torch.stack(scores(x, y, views), dim=1) * OPT["--pull"], dim=1)


def dense_weights(self, shape, device, views, front_axis="z", blend_temperature=2.0):
    X, Y, _ = torch.meshgrid(*[torch.linspace(-1, 1, n, device=device) for n in shape[2:5]], indexing="ij")
    return torch.softmax(torch.stack(scores(X, Y, views), dim=0) * OPT["--pull"], dim=0)


class Bar:
    def update(self, n=1):
        print("  step done at %.0f s" % (time.time() - T0), flush=True)


def main():
    args = sys.argv[1:]
    for k in list(OPT):
        if k in args:
            i = args.index(k)
            OPT[k] = type(OPT[k])(args[i + 1])
            del args[i:i + 2]
    dst, seed = args[0], int(args[1])
    pics = dict(a.split("=", 1) for a in args[2:])
    if "front" not in pics or set(pics) - {"front", "back", "left", "right"}:
        raise SystemExit("needs front=..., and any of back= left= right=")
    from trellis2.pipelines import Trellis2ImageTo3DPipeline
    from trellis2.pipelines.samplers import flow_euler
    import o_voxel
    flow_euler.FlowEulerMultiViewSampler._compute_view_weights_sparse = sparse_weights
    flow_euler.FlowEulerMultiViewSampler._compute_view_weights_dense = dense_weights
    p = Trellis2ImageTo3DPipeline.from_pretrained(os.path.join(ROOT, "models", "visualbruno", "TRELLIS.2-4B-FP8"),
                                                  keep_models_loaded=False, use_fp8=True, use_reconviagen=False,
                                                  isPixal3D=False, isPixal3DMV=False)
    p.low_vram = True
    p.cuda()
    views = {}
    for v, path in pics.items():
        img = Image.open(path)
        if img.mode != "RGBA":
            raise SystemExit("cut %s out first (cutout_birefnet.py)" % v)
        views[v] = p.preprocess_image(img)
    print("model ready, views: %s" % " ".join(views), flush=True)
    mesh = p.run_multiview(**views, seed=seed, pipeline_type=OPT["--detail"], pbar=Bar(), sampler="euler", use_tiled=False)[0]
    print("shape and colour done %.0f s, peak graphics memory %.1f GB" % (
        time.time() - T0, torch.cuda.max_memory_allocated() / 2 ** 30), flush=True)
    glb = o_voxel.postprocess.to_glb(vertices=mesh.vertices, faces=mesh.faces, attr_volume=mesh.attrs, coords=mesh.coords,
                                     attr_layout=mesh.layout, voxel_size=mesh.voxel_size,
                                     aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]], decimation_target=OPT["--faces"],
                                     texture_size=OPT["--paint"], remesh=True, remesh_band=1, remesh_project=0, verbose=False)
    glb.export(dst, extension_webp=False)
    print("SAVED %s in %.0f s" % (os.path.basename(dst), time.time() - T0), flush=True)
    faulthandler.cancel_dump_traceback_later()


if __name__ == "__main__":
    T0 = time.time()
    main()
