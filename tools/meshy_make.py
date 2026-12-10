"""Send one Ashes reference folder to Meshy and save the model back into it (2026-11-30).

Tefa, 2026-11-30: "can you talk directly to Meshy now, or do i have to manually copy-paste prompts" ... "i got a
paid plan". The key lives only in ~/.meshy/meshy-key.txt (Tefa pastes it there; never printed, never committed).

    python meshy_make.py check                      the key works? (a free list call, no credits)
    python meshy_make.py <number> [<number> ...]    e.g. 4 27: make those folders' models, one after the other
    options: --refs <folder>   the reference folders (default: the Desktop's "Ashes Meshy refs")
             --dry             show what would be sent, send nothing

What is sent: the folder's own pictures (front first, then side, back, top and bottom when there are, four at most;
several pictures go to Meshy's Multi-Image to 3D, one picture to Image to 3D) and the description from its prompt.txt
as the texture words.
Settings (Meshy API docs read 2026-11-30, again 2026-12-10): newest model ("latest" = Meshy 7.5 since 2026-12-04, its
files are 2 to 3 times bigger), Meshy 7 textures, 2K texture (the smallest; it becomes cubes anyway), GLB only, people
and enemies in an A-pose (arms away from the body, easier to pose later). About 30 credits a model; a failed task
costs nothing (Meshy refunds it).
API v2 since 2026-12-10 (v1 stops working on 2027-03-15): a textured model must name its texture model, the create
call answers with the whole task (its "id"), every task is read at /tasks/<id>, and the results sit under "output".
What comes back into the folder: model.glb (model_2.glb ... if one is there already: nothing is overwritten),
meshy_preview.png, meshy_task.json (task id, credits used, the settings sent).
"""
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

API = "https://api.meshy.ai/openapi/v2"
KEY_FILE = os.path.join(os.path.expanduser("~"), ".meshy", "meshy-key.txt")
REFS = os.path.join(os.path.expanduser("~"), "Desktop", "Ashes Meshy refs")
POLL_S = 10
TIMEOUT_S = 20 * 60
SETTINGS = dict(ai_model="latest", should_texture=True, texture_model="meshy-7", texture_resolution="2k",
                target_formats=["glb"])
VIEWS = ("front", "side", "back", "top", "bottom")   # front first; top and bottom need Meshy 7.5 ("latest")
MAX_VIEWS = 4
POSED_KINDS = ("person", "enemy")


def key():
    try:
        k = open(KEY_FILE, encoding="utf-8-sig").read().strip()
    except FileNotFoundError:
        k = ""
    if not k:
        sys.exit("No Meshy key yet: paste it into the key file (one line) and save it.")
    return k


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method,
                                 headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json"},
                                 data=json.dumps(body).encode() if body is not None else None)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400]
            if e.code == 429 and attempt < 4:
                time.sleep(int(e.headers.get("Retry-After") or 5))
                continue
            sys.exit(f"Meshy said {e.code}: {msg}" + {401: "  (the key is wrong or expired)",
                                                      402: "  (not enough credits, or the plan has no API use)"}.get(e.code, ""))
    return {}


def data_uri(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


SMOOTH_NOTE = ("smooth realistic 3D object, NOT voxel, NOT pixelated, NOT made of blocks: the reference picture is a "
               "low-resolution game sprite, read it as a real object")


def smooth_copy(folder, view):
    """The 8x picture is blocky on purpose; Meshy built blocks from it (box 004, 2026-11-30). Send a soft copy instead:
    back to the game's own size, then up again smoothly (sent_<view>.png, kept in the folder as a record)."""
    from PIL import Image, ImageFilter
    im = Image.open(os.path.join(folder, view + ".png")).convert("RGBA")
    small = im.resize((im.width // 8, im.height // 8), Image.NEAREST)
    big = small.resize((small.width * 8, small.height * 8), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.5))
    out = os.path.join(folder, f"sent_{view}.png")
    big.save(out)
    return out


def folder_for(refs, number):
    want = f"{int(number):03d} "
    hits = [d for d in os.listdir(refs) if d.startswith(want) and os.path.isdir(os.path.join(refs, d))]
    if not hits:
        sys.exit(f"No folder {want.strip()} in {refs}")
    return os.path.join(refs, hits[0])


def read_prompt(folder):
    text = open(os.path.join(folder, "prompt.txt"), encoding="utf-8").read()
    kind = re.search(r"^WHAT IT IS: .*\((\w+)\)", text, re.M)
    words = text.split("MESHY", 1)[1].split("\n", 1)[1]
    words = " ".join(ln.strip() for ln in words.splitlines()
                     if ln.strip() and not ln.startswith(("Texture:", "A person:")))
    return (kind.group(1) if kind else "prop"), words[:800]


def free_name(folder, stem, ext):
    p = os.path.join(folder, stem + ext)
    n = 2
    while os.path.exists(p):
        p = os.path.join(folder, f"{stem}_{n}{ext}")
        n += 1
    return p


def make(refs, number, dry=False):
    folder = folder_for(refs, number)
    kind, words = read_prompt(folder)
    views = [v for v in VIEWS if os.path.exists(os.path.join(folder, v + ".png"))][:MAX_VIEWS]
    if not views:
        sys.exit(f"{os.path.basename(folder)}: no pictures in it")
    body = dict(SETTINGS, texture_prompt=(SMOOTH_NOTE + ". " + words)[:800])
    if kind in POSED_KINDS:
        body["pose_mode"] = "a-pose"
    if len(views) > 1:
        endpoint = "/multi-image-to-3d"
        body["image_urls"] = [data_uri(smooth_copy(folder, v)) for v in views]
    else:
        endpoint = "/image-to-3d"
        body["image_url"] = data_uri(smooth_copy(folder, "front"))
    shown = {k: (v if not str(k).startswith("image") else f"<{len(views)} picture(s): {', '.join(views)}>")
             for k, v in body.items()}
    print(f"{os.path.basename(folder)}: {endpoint[1:]}, {', '.join(views)}")
    if dry:
        print(json.dumps(shown, indent=1))
        return
    task = call("POST", endpoint, body)["id"]
    print("  sent, task", task)
    t0 = time.time()
    while True:
        time.sleep(POLL_S)
        st = call("GET", f"/tasks/{task}")
        status = st.get("status")
        print(f"  {status} {st.get('progress', 0)}%", flush=True)
        if status in ("SUCCEEDED", "FAILED", "CANCELED") or time.time() - t0 > TIMEOUT_S:
            break
    record = dict(task=task, endpoint=endpoint, status=status, consumed_credits=st.get("consumed_credits"),
                  sent=shown, made=time.strftime("%Y-%m-%d %H:%M"))
    if status != "SUCCEEDED":
        record["error"] = st.get("task_error")
        json.dump(record, open(free_name(folder, "meshy_task", ".json"), "w"), indent=1)
        sys.exit(f"  Meshy did not finish ({status}): {st.get('task_error')}")
    out = st.get("output") or {}
    glb = free_name(folder, "model", ".glb")
    urllib.request.urlretrieve(out["model_urls"]["glb"], glb)
    if out.get("thumbnail_url"):
        urllib.request.urlretrieve(out["thumbnail_url"], free_name(folder, "meshy_preview", ".png"))
    record["saved"] = os.path.basename(glb)
    json.dump(record, open(free_name(folder, "meshy_task", ".json"), "w"), indent=1)
    print(f"  saved {os.path.basename(glb)} ({os.path.getsize(glb) // 1024} KB), credits used: {st.get('consumed_credits')}")


def main():
    args = sys.argv[1:]
    refs = REFS
    if "--refs" in args:
        i = args.index("--refs")
        refs = args[i + 1]
        del args[i:i + 2]
    dry = "--dry" in args
    args = [a for a in args if a != "--dry"]
    if not args:
        sys.exit(__doc__)
    if args[0] == "check":
        call("GET", "/tasks?type=image-to-3d&page_size=1")
        print("The Meshy key works.")
        return
    for n in args:
        make(refs, n, dry)


if __name__ == "__main__":
    main()
