"""Redraws each Episode 1 weapon from the game's OWN pictures with FLUX.2 klein 4B (Apache 2.0), which takes pictures as
references (2026-12-23: FLUX schnell only read the words and drew other guns: a pump gun for the sawed-off, a rifle for
the machine pistol).

    python ep1_redraw.py "<work folder>" [item ...] [--icon 3] [--both 3] [--sister 3] [--seed 11]

The number in a file's name is its seed less 10, so another --seed adds pictures. k1..: picture 1 = the pickup icon, big square pixels on white (the shape). b1..: the same + picture 2 = the in-hand
frame (materials, small parts). s1..: the icon + the in-hand frame + a clean side view of its SISTER gun's older model, for the
guns that have one (SISTER; the picture is <work folder>/redraw/sisters/<gun>.png, model_views_cpu.py --one). Written to <work folder>/redraw/<item>/ with <item>_sheet.png beside them, the game's
icon first. Memory guard, queue and check are ep1_pictures.py's own; start the picture maker with comfy_lean.sh."""
import os
import sys
import time

from PIL import Image

import ep1_pictures as P
from picture_specs import GUNS, IN_HAND

UNET, CLIP, VAE = "flux-2-klein-4b-fp8.safetensors", "qwen_3_4b.safetensors", "flux2-vae.safetensors"
STEPS, FILL = 4, 0.86
SIZE = {"longgun": (1360, 768), "side": (1360, 768), "handgun": (1152, 896)}
ASK = ("Redraw the pixel art weapon of image 1 as one real, finished, highly detailed object for a modern video game. "
       "Keep the outline, the proportions, the place of every part and the direction it points exactly as in image 1. "
       "It is %s: %s. Materials: %s. %s"
       "Seen exactly from the side, flat, no perspective, the whole object in the picture with space around it, on a "
       "seamless pure white background, flat even light, no shadow, no hands, no text, sharp smooth edges, no pixels.")
SISTER = {"classic_shotgun": "the closely related pump shotgun: the same family, grip shape and pump, but keep the receiver, colours, "
          "cloth and lengths of images 1 and 2",
          "machine_pistol": "this very gun, its older model: keep its clean stamped body, grip, magazine, sights and barrel, but fold the "
          "wire stock flat against the back and over the top as in image 1, and hang the short tan leather strap under the front",
          "michonne_ultra": "the plain machine pistol this one was built from: the same body, grip, magazine and wire stock, but with "
          "the long suppressor, the black colour, the slanted ribs and the riveted plates of images 1 and 2"}
ASK3 = "Image 3 is a finished model of %s; match its level of detail and realism. "
ASK2 = "Image 2 shows the same weapon held in the game: take its colours, materials and small parts from there, not the hands. "


def true_pixels(path):
    """A sprite at the game's own size, cut to what is drawn."""
    im = Image.open(path).convert("RGBA")
    return im.crop(im.getbbox())


def big(im, w, h, flip=False):
    """The sprite in big square pixels in the middle of a white picture."""
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    k = max(1, int(min(w * FILL / im.width, h * FILL / im.height)))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    out = Image.new("RGB", (w, h), (255, 255, 255))
    out.paste(im, ((w - im.width) // 2, (h - im.height) // 2), im)
    return out


def workflow(prompt, seed, w, h, prefix, pictures):
    wf = {"1": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
          "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": CLIP, "type": "flux2", "device": "default"}},
          "3": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
          "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
          "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
          "6": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
          "7": {"class_type": "Flux2Scheduler", "inputs": {"steps": STEPS, "width": w, "height": h}},
          "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
          "9": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}}}
    pos, neg = ["4", 0], ["5", 0]
    for i, name in enumerate(pictures):
        a = str(20 + 10 * i)
        wf[a] = {"class_type": "LoadImage", "inputs": {"image": name}}
        wf[a + "e"] = {"class_type": "VAEEncode", "inputs": {"pixels": [a, 0], "vae": ["3", 0]}}
        wf[a + "p"] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": pos, "latent": [a + "e", 0]}}
        wf[a + "n"] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": neg, "latent": [a + "e", 0]}}
        pos, neg = [a + "p", 0], [a + "n", 0]
    wf["10"] = {"class_type": "CFGGuider", "inputs": {"model": ["1", 0], "positive": pos, "negative": neg, "cfg": 1.0}}
    wf["11"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["9", 0], "guider": ["10", 0], "sampler": ["8", 0],
                "sigmas": ["7", 0], "latent_image": ["6", 0]}}
    wf["12"] = {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["3", 0]}}
    wf["13"] = {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": prefix}}
    return wf


def main():
    args, opt = sys.argv[1:], {"--icon": 3, "--both": 3, "--sister": 3, "--seed": 11}
    for k in opt:
        if k in args:
            i = args.index(k)
            opt[k] = int(args[i + 1])
            del args[i:i + 2]
    out, names, low, t0 = args[0], args[1:], [99.0, 99.0], time.time()
    refs = os.path.join(out, "refs", "Ashes 2063 (Episode 1)")
    for name in names or [n for n in GUNS if GUNS[n]["icon"]]:
        s, folder = GUNS[name], os.path.join(out, "redraw", name)
        w, h = SIZE[s["kind"]]
        os.makedirs(folder, exist_ok=True)
        one, two = os.path.join(folder, "ref_icon.png"), os.path.join(folder, "ref_hand.png")
        big(true_pixels(os.path.join(refs, s["icon"])), w, h, s["flip"]).save(one)
        big(true_pixels(os.path.join(refs, IN_HAND[name])), 1024, 1024).save(two)
        pics = {"k": [one], "b": [one, two]}
        if name in SISTER:
            pics["s"] = [one, two, os.path.join(out, "redraw", "sisters", name + ".png")]
        n_of = {"k": opt["--icon"], "b": opt["--both"], "s": opt["--sister"]}
        want = [(kind, os.path.join(folder, "%s%d.png" % (kind, opt["--seed"] - 10 + i)), opt["--seed"] + i) for kind in pics for i in range(n_of[kind])]
        files, ti = [f for _, f, _ in want], time.time()
        want = [w_ for w_ in want if not os.path.exists(w_[1])]
        up = {p: P.upload(p) for kind in {k for k, _, _ in want} for p in pics[kind]}
        words = {"k": "", "b": ASK2, "s": ASK2 + ASK3 % SISTER.get(name, "")}
        ask = {k: ASK % (s["what"], s["parts"] or s["what"], s["looks"], words[k]) for k in pics}
        said = ["the game's pickup icon", "the game's in-hand frame", "its sister gun's older model"]
        P.make(name, [(f, workflow(ask[k], seed, w, h, "ep1r_" + name, [up[p] for p in pics[k]]),
                       dict(made_by="ComfyUI FLUX.2 klein 4B fp8 (Apache 2.0)", tool="ep1_redraw.py", prompt=ask[k], seed=seed,
                            references=said[:len(pics[k])])) for k, f, seed in want], low)
        ok, n = P.checked_sheet(name, s["kind"], files, one, os.path.join(out, "redraw", name + "_sheet.png"))
        print("SHEET %s: %d of %d passed, %.0f s, least free so far %.1f GB (%.1f with the page file)" % (
            name, ok, n, time.time() - ti, low[0], low[1]), flush=True)
    P.let_go()
    print("ALL DONE in %.0f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
