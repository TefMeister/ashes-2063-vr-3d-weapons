"""Makes the picture choices for the Episode 1 weapons and the Scavenger (picture_specs.py) on the local picture maker,
checks them and puts each item on one numbered sheet (2026-12-23).

    python ep1_pictures.py <out folder> [item ...] [--text 4] [--sprite 3] [--seed 1]

--text    pictures made from the words alone
--sprite  pictures redrawn from the game's own flat side view (sprite_start.py, then picture to picture at 0.85)
ComfyUI has to answer on 127.0.0.1:8188 (start it with comfy_lean.sh). One item at a time, and pictures already there
are kept: a stopped run carries on where it was.
MEMORY (2026-12-23): 107 pictures asked for in one go took this 32 GB PC down to 2 GB free and got other windows' jobs
stopped. So memory is read every second while a picture is made; under LOW_GB the queue is cleared, the models are
unloaded and the run ends with a plain line."""
import ctypes
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import uuid

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "..", "tools")
sys.path.insert(0, HERE)
import picture_specs  # noqa: E402

HOST = "http://127.0.0.1:8188"
SHARED = os.path.join(os.environ["LOCALAPPDATA"], "Comfy-Desktop", "ComfyUI-Shared", "output")
CKPT = "D-drive\\flux1-schnell-fp8.safetensors"
STRENGTH = 0.85                     # tools/sprite_start.py: the only strength that gives a sharp gun with this maker
ITEM_TIMEOUT_S = 240
LOW_GB = (4.5, 7.0)                 # stop under this much free memory / free memory with the page file
START_GB = (7.0, 12.0)              # and do not start an item under this much
BACKDROP = "isolated on a seamless pure white background, high key product photo, flat even lighting, no shadows"
SIDE = ("seen exactly from the side, flat profile view, orthographic, the camera level with the object, the front end "
        "pointing right, the whole object visible with space around it, " + BACKDROP)
CAMERA = {
    "longgun": ("video game weapon concept art, " + SIDE, 1344, 768),
    "handgun": ("video game weapon concept art, " + SIDE, 1152, 896),
    "side": ("video game prop, " + SIDE, 1344, 768),
    "person": ("video game character, full body standing in a wide A-pose with both arms held well away from the body, "
               "empty hands, the whole figure in frame from head to feet, " + BACKDROP, 896, 1152),
    "prop": ("video game asset, the whole object in frame with space around it, " + BACKDROP, 896, 1152),
}


class _Mem(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in (
        "phys", "free", "page", "page_free", "virt", "virt_free", "ext")]


def free_gb():
    """(free memory, free memory with the page file), GB."""
    m = _Mem()
    m.n = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.free / 2 ** 30, m.page_free / 2 ** 30


def let_go():
    """Clear the queue and give the picture maker's memory back."""
    for path, body in (("/queue", b'{"clear":true}'), ("/interrupt", b"{}"),
                       ("/free", b'{"unload_models":true,"free_memory":true}')):
        try:
            urllib.request.urlopen(urllib.request.Request(HOST + path, data=body,
                                                          headers={"Content-Type": "application/json"}), timeout=10).read()
        except OSError as e:
            print("could not ask for", path, e, flush=True)


def prompt_for(s):
    if s.get("plain"):
        return "%s, %s, %s" % (s["what"], s["looks"], CAMERA[s["kind"]][0])
    return "%s, one solid connected object, every part firmly attached, %s, %s, %s" % (
        s["what"], s["parts"], s["looks"], CAMERA[s["kind"]][0])


def post(path, body, headers):
    return json.load(urllib.request.urlopen(urllib.request.Request(HOST + path, data=body, headers=headers), timeout=30))


def upload(path):
    b, name = uuid.uuid4().hex, "ep1_" + uuid.uuid4().hex[:8] + ".png"
    body = ("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\nContent-Type: image/png\r\n\r\n"
            % (b, name)).encode() + open(path, "rb").read() + ("\r\n--%s--\r\n" % b).encode()
    return post("/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b})["name"]


def workflow(prompt, seed, w, h, prefix, start=None):
    wf = {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
          "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
          "3": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["2", 0]}},
          "4": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
          "5": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                "latent_image": ["4", 0], "seed": seed, "steps": 4, "cfg": 1.0, "sampler_name": "euler",
                "scheduler": "simple", "denoise": 1.0}},
          "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
          "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": prefix}}}
    if start:
        wf["4"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["8", 0], "vae": ["1", 2]}}
        wf["8"] = {"class_type": "LoadImage", "inputs": {"image": start}}
        wf["5"]["inputs"].update(denoise=STRENGTH, steps=5)
    return wf


def make(name, jobs, low):
    """Make one item's pictures: jobs = [(file, workflow, recipe)]. Memory is read every second; low = the least seen."""
    if not jobs:
        return
    f = free_gb()
    if f[0] < START_GB[0] or f[1] < START_GB[1]:
        let_go()
        time.sleep(5)
        f = free_gb()
        if f[0] < START_GB[0] or f[1] < START_GB[1]:
            raise SystemExit("STOPPED before %s: only %.1f GB free (%.1f with the page file)" % ((name,) + f))
    left, t0 = {}, time.time()
    for dst, wf, recipe in jobs:
        left[post("/prompt", json.dumps({"prompt": wf}).encode(), {"Content-Type": "application/json"})["prompt_id"]] = (dst, recipe)
    while left:
        f = free_gb()
        low[:] = [min(a, b) for a, b in zip(low, f)]
        if f[0] < LOW_GB[0] or f[1] < LOW_GB[1]:
            let_go()
            raise SystemExit("STOPPED in %s: memory down to %.1f GB (%.1f with the page file); given back" % ((name,) + f))
        if time.time() - t0 > ITEM_TIMEOUT_S:
            let_go()
            raise SystemExit("STOPPED: %s took over %d s" % (name, ITEM_TIMEOUT_S))
        for pid in list(left):
            hist = json.load(urllib.request.urlopen(HOST + "/history/" + pid, timeout=30))
            if pid not in hist:
                continue
            dst, recipe = left.pop(pid)
            pics = [p for n in hist[pid].get("outputs", {}).values() for p in n.get("images", [])]
            if not pics:
                why = [m[1].get("exception_message", "") for m in hist[pid].get("status", {}).get("messages", [])
                       if m[0] == "execution_error"]
                print("PICTURE FAILED", name, os.path.basename(dst), *why, flush=True)
                continue
            shutil.copy(os.path.join(SHARED, pics[0].get("subfolder", ""), pics[0]["filename"]), dst)
            json.dump(recipe, open(dst[:-4] + ".recipe.json", "w", encoding="utf-8"), indent=1)
        time.sleep(1)


def checked_sheet(name, kind, files, icon, path):
    """Run the picture check on what was made and lay it out beside the game's own picture; returns (passed, made)."""
    have = [p for p in files if os.path.exists(p)]
    if not have:
        print("NO PICTURES", name, flush=True)
        return 0, 0
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "pic_check.py"), kind] + have,
                       capture_output=True, text=True).stdout.splitlines()
    verdict = {p: next((ln[:5] + ln[5 + len(p):].strip()[:30] for ln in r if ln[5:].startswith(p)), "?") for p in have}
    sheet(name, have, verdict, icon, path)
    return sum(v.startswith("PASS") for v in verdict.values()), len(have)


def sheet(name, files, verdict, icon, path):
    w, h = Image.open(files[0]).size
    tw, th = (560, int(560 * h / w)) if w > h else (400, int(400 * h / w))
    cells = ([icon] if icon else []) + files
    cols = 4
    im = Image.new("RGB", (tw * cols, (th + 26) * ((len(cells) + cols - 1) // cols)), (28, 28, 28))
    d = ImageDraw.Draw(im)
    for k, f in enumerate(cells):
        x, y = (k % cols) * tw, (k // cols) * (th + 26)
        pic = Image.open(f).convert("RGB")
        pic.thumbnail((tw, th))
        im.paste(pic, (x + (tw - pic.width) // 2, y + 26))
        if icon and k == 0:
            d.text((x + 8, y + 7), name + ": the game's own", fill=(255, 220, 90))
        else:
            v = verdict.get(f, "?")
            d.text((x + 8, y + 7), os.path.basename(f)[:-4] + "  " + v,
                   fill=(120, 255, 120) if v.startswith("PASS") else (255, 110, 110))
    im.save(path)


def main():
    args, opt = sys.argv[1:], {"--text": 4, "--sprite": 3, "--seed": 1}
    for k in opt:
        if k in args:
            i = args.index(k)
            opt[k] = int(args[i + 1])
            del args[i:i + 2]
    out, names = args[0], args[1:]
    specs = dict(picture_specs.GUNS, **picture_specs.PEOPLE)
    refs = os.path.join(out, "refs", "Ashes 2063 (Episode 1)")
    t0, low = time.time(), [99.0, 99.0]
    for name in names or list(specs):
        s = specs[name]
        folder = os.path.join(out, "pictures", name)
        os.makedirs(folder, exist_ok=True)
        cam, w, h = CAMERA[s["kind"]]
        prompt, start = prompt_for(s), None
        if s["icon"]:
            start = os.path.join(folder, "start.png")
            subprocess.run([sys.executable, os.path.join(TOOLS, "sprite_start.py"), os.path.join(refs, s["icon"]), start,
                            str(w), str(h)] + (["--flip"] if s["flip"] else []), check=True, capture_output=True)
        want = [("t%d" % (i + 1), None) for i in range(opt["--text"])]
        want += [("s%d" % (i + 1), start) for i in range(opt["--sprite"] if start else 0)]
        files = [os.path.join(folder, t + ".png") for t, _ in want]
        todo = [(k, src) for k, (_, src) in enumerate(want) if not os.path.exists(files[k])]
        up = upload(start) if any(src for _, src in todo) else None
        ti = time.time()
        make(name, [(files[k], workflow(prompt, opt["--seed"] + k, w, h, "ep1_" + name, up if src else None),
                     dict(made_by="ComfyUI FLUX.1 schnell fp8", tool="ep1_pictures.py", prompt=prompt,
                          seed=opt["--seed"] + k, start="the game's pickup icon" if src else None)) for k, src in todo], low)
        ok, n = checked_sheet(name, s["kind"], files, start, os.path.join(out, "pictures", name + "_sheet.png"))
        print("SHEET %s: %d of %d passed, %.0f s, least free so far %.1f GB (%.1f with the page file)" % (
            name, ok, n, time.time() - ti, low[0], low[1]), flush=True)
    let_go()
    print("ALL DONE in %.0f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
