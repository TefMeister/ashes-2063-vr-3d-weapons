"""Overnight maker (2026-12-15, Tefa asleep): chosen pictures -> TRELLIS.2 -> cube model, for enemies and guns.
Like D:/ComfyUI models/pics_to_cubes.py, but enemies go through enemies/cube_enemy.py (body in mixed cubes, the face
pass on the head, its own texture: a front picture painted on the back would put a face on the back of the head), and
a TRELLIS crash (exit 3221225477) is retried on its own instead of taking the rest of the run down.

Usage: python overnight_make.py <folder> enemy <height m> <person|beast> <name> [<name> ...]
       python overnight_make.py <folder> gun <length map units> <name> [<name> ...]
For each <folder>/<name>.png: <name>_sq.png, <name>.glb (+ .recipe.json), cubes/<name>.md3 (+ skin, recipe, pictures),
then <folder>/cubes_sheet.png and an asset ID scan. The cut-out is BiRefNet (tools/cutout_birefnet.py) unless --colour-cut. Options: --tol <n> (prep_square), --cells <n> (guns), --turn <deg>,
--pipe 512|1024|1024_cascade (TRELLIS.2's pipeline, default 1024_cascade), --tries <n> (n 3D tries, model_check.py keeps the best), --check longgun|handgun|prop|person (what the tries are measured as)."""
import os, sys, json, time, subprocess, urllib.request
from PIL import Image

argv = sys.argv[1:]
opts = {}
REMBG = "--rembg" in argv        # TRELLIS.2's own hook: switched off in this TRELLIS.2 build; BiRefNet runs as the prep step
if REMBG:
    argv.remove("--rembg")
COLOUR_CUT = "--colour-cut" in argv   # the old colour cut instead of BiRefNet (see the prep step below)
if COLOUR_CUT:
    argv.remove("--colour-cut")
FLIP = "--flip" in argv           # guns: turned half round when finished, so every gun points the same way (2026-12-15)
if FLIP:
    argv.remove("--flip")
for key in ("--tol", "--cells", "--turn", "--fixturn", "--trimfloor", "--break", "--pipe", "--dim", "--cube-scale", "--tries", "--check"):
    if key in argv:
        i = argv.index(key); opts[key] = argv[i + 1]; del argv[i:i + 2]
folder, mode = argv[0], argv[1]
if mode == "enemy":
    height, kind, names = argv[2], argv[3], argv[4:]
else:
    length, names = argv[2], argv[3:]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMFY = r"D:\ComfyUI models"
TRELLIS = r"D:\TRELLIS2"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
CRASH_RETRIES = 2                      # a TRELLIS crash (exit 3221225477) is retried this many times


def free_comfy():
    try:
        urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8188/free",
                               data=b'{"unload_models":true,"free_memory":true}',
                               headers={"Content-Type": "application/json"}), timeout=10)
    except Exception:
        pass


# --dim <colour>: the enemy's signal colour made dimmer (Tefa 2026-12-15: "these colours have to be dimmer, not bright").
# Only strong, saturated pixels of that hue (or, for white, bright colourless ones) are toned down, on the squared picture
# the 3D step and the cube paint both read; skin and dull parts stay. A marker file keeps it from being done twice.
# the recipe itself lives in signal_dim.py (shared with cube_thug.py, 2026-12-15)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from signal_dim import DIM_HUES, DIM_RECIPE, DIM_WHITE, dim_rgb   # noqa: E402


def dim(sq, colour):
    marker = sq[:-4] + ".dimmed"
    if os.path.exists(marker):
        return 0
    src_im = Image.open(sq)
    alpha = src_im.getchannel("A") if src_im.mode == "RGBA" else None   # a see-through cut-out stays see-through
    im = src_im.convert("RGB")
    px = im.load()
    w, h = im.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            d = dim_rgb(r / 255, g / 255, b / 255, colour)
            if d is not None:
                px[x, y] = (int(d[0] * 255), int(d[1] * 255), int(d[2] * 255)); n += 1
    if alpha is not None:
        im.putalpha(alpha)
    im.save(sq)
    open(marker, "w").write(colour)
    print("dim", os.path.basename(sq), colour, n, "pixels", flush=True)
    return n


def unbar(pic):
    """FLUX sometimes frames a wide picture with black bars (letterbox) at the top and bottom, now and then with small
    text in them; the white background cut cannot start from a black edge. Bar rows -> white, into <name>_unbar.png
    (the original stays as it is). Returns the picture to square."""
    im = Image.open(pic).convert("RGB")
    w, h = im.size
    px = im.load()
    def bar(y):
        dark = sum(1 for x in range(0, w, 4) if max(px[x, y]) < 40)
        return dark > 0.9 * (w // 4)
    rows = []
    y = 0
    while y < h // 3 and bar(y):
        rows.append(y); y += 1
    y = h - 1
    while y > 2 * h // 3 and (bar(y) or (rows and h - 1 - y < 40 and sum(max(px[x, y]) < 60 for x in range(0, w, 4)) > 0.6 * (w // 4))):
        rows.append(y); y -= 1
    if len(rows) < 4:
        return pic
    for y in rows:
        for x in range(w):
            px[x, y] = (255, 255, 255)
    out = pic[:-4] + "_unbar.png"
    im.save(out)
    print("unbar", os.path.basename(pic), len(rows), "rows", flush=True)
    return out


free_comfy()
# 1. every picture squared; 2. one TRELLIS.2 process for all models still missing (models loaded once, trellis2_batch.py);
# a crash (exit 3221225477) takes that process down: run it again for what is still missing, up to CRASH_RETRIES times
# the cut-out (2026-12-16): BiRefNet, a real cut-out model (tools/cutout_birefnet.py), is the default: a colour cut
# shredded a white mug on white and holed silver cans; with BiRefNet the same pictures came out whole. --colour-cut
# keeps the old way (prep_square.py's flood + cut_shadow.py). All pictures go through one BiRefNet process.
todo = [n for n in names if not os.path.exists(os.path.join(folder, n + ".glb"))]
if todo and not COLOUR_CUT:
    pairs = sum([[unbar(os.path.join(folder, n + ".png")), os.path.join(folder, n + "_sq.png")] for n in todo], [])
    r = subprocess.run([os.path.join(TRELLIS, "venv", "Scripts", "python.exe"),
                        os.path.join(REPO, "tools", "cutout_birefnet.py")] + pairs, capture_output=True, text=True)
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("OK", "EMPTY"))) or r.stderr[-800:], flush=True)
for n in names:
    if n in todo:
        if COLOUR_CUT or not os.path.exists(os.path.join(folder, n + "_sq.png")):
            src = unbar(os.path.join(folder, n + ".png"))
            subprocess.run([sys.executable, os.path.join(COMFY, "prep_square.py"), src,
                            os.path.join(folder, n + "_sq.png")] + ([opts["--tol"]] if "--tol" in opts else []), check=True)
            # the soft floor shadow out (tools/cut_shadow.py; the white flood leaves a shadow that legs close in)
            subprocess.run([sys.executable, os.path.join(REPO, "tools", "cut_shadow.py"), os.path.join(folder, n + "_sq.png"),
                            os.path.join(folder, n + "_sq.png")], check=True)
        mk = os.path.join(folder, n + "_sq.dimmed")
        if os.path.exists(mk):
            os.remove(mk)                                        # a fresh squared picture: not dimmed yet
    if "--dim" in opts:
        dim(os.path.join(folder, n + "_sq.png"), opts["--dim"])
PIPE = opts.get("--pipe", "1024_cascade")
TRIES = int(opts.get("--tries", "1"))
if TRIES > 1:
    # several TRELLIS.2 tries of each picture (seeds 1..N, one loaded process), tools/model_check.py measures each and
    # the best becomes <name>.glb (2026-12-16, Tefa's yes to "two or three 3D tries per picture"): one in one piece and
    # thinnest for its kind wins; every try and the choice stay in the folder (<name>_tries.txt)
    CHECK = opts.get("--check", "person" if mode == "enemy" else "prop")
    tpy = os.path.join(TRELLIS, "venv", "Scripts", "python.exe")
    want = [n for n in names if not os.path.exists(os.path.join(folder, n + ".glb"))]
    pairs = sum([[os.path.join(folder, n + "_sq.png"), os.path.join(folder, f"{n}_seed{k}.glb")]
                 for n in want for k in range(1, TRIES + 1)], [])
    if pairs:
        with open(os.path.join(folder, "_trellis_batch.log"), "a") as log:
            subprocess.run([tpy, "-u", os.path.join(REPO, "tools", "trellis2_batch.py")] + (["--rembg"] if REMBG else [])
                           + [PIPE] + pairs, cwd=os.path.join(TRELLIS, "ComfyUI"), stdout=log, stderr=subprocess.STDOUT)
    for n in want:
        rows = []
        for k in range(1, TRIES + 1):
            g = os.path.join(folder, f"{n}_seed{k}.glb")
            if not os.path.exists(g):
                continue
            r = subprocess.run([tpy, os.path.join(REPO, "tools", "model_check.py"), CHECK, g],
                               capture_output=True, text=True)
            line = (r.stdout.strip().splitlines() or ["FAIL ? no answer"])[-1]
            nums = dict(w.split("=", 1) for w in line.split() if "=" in w)
            rows.append((not line.startswith("PASS"), int(nums.get("pieces", 9)), float(nums.get("thick/long", 9)), k, line))
        if not rows:
            continue
        rows.sort()
        best = rows[0][3]
        import shutil
        shutil.copy2(os.path.join(folder, f"{n}_seed{best}.glb"), os.path.join(folder, n + ".glb"))
        with open(os.path.join(folder, n + "_tries.txt"), "w", encoding="utf-8") as f:
            f.write(f"kept seed {best} as {n}.glb (check: {CHECK})\n" + "\n".join(r[4] for r in sorted(rows, key=lambda r: r[3])) + "\n")
        print(n, "tries:", ", ".join(f"seed{r[3]}={'ok' if not r[0] else 'FAIL'} {r[2]}" for r in sorted(rows, key=lambda r: r[3])),
              "-> kept seed", best, flush=True)
SPOOL = os.path.join(os.path.dirname(os.path.abspath(folder)), "..", "_trellis_spool")
SPOOL = os.path.abspath(os.path.join(r"D:\Ashes 2063\3D blender\overnight 2026-12-15", "_trellis_spool"))


def server_alive():
    try:
        return time.time() - float(open(os.path.join(SPOOL, "alive")).read()) < 30
    except Exception:
        return False


if server_alive() and not REMBG:
    # hand the models to the running TRELLIS.2 server (tools/trellis2_batch.py --serve), loaded once for the night
    for n in names:
        glb = os.path.join(folder, n + ".glb")
        if os.path.exists(glb):
            continue
        tag = f"{time.time():.3f}_{n}"
        tmp = os.path.join(SPOOL, tag + ".tmp")
        open(tmp, "w", encoding="utf-8").write(f"{os.path.join(folder, n + '_sq.png')}\n{glb}\n{PIPE}\n")
        os.replace(tmp, os.path.join(SPOOL, tag + ".req"))
        done = os.path.join(SPOOL, tag + ".done")
        t0 = time.time()
        while not os.path.exists(done):
            if not server_alive() or time.time() - t0 > 1200:
                print(n, "server gone or stuck: falling back to its own process", flush=True); break
            time.sleep(3)
        if os.path.exists(done):
            print("server:", open(done).read(), flush=True); os.remove(done)
for attempt in range(CRASH_RETRIES + 1):
    missing = [n for n in names if not os.path.exists(os.path.join(folder, n + ".glb"))]
    if not missing:
        break
    pairs = sum([[os.path.join(folder, n + "_sq.png"), os.path.join(folder, n + ".glb")] for n in missing], [])
    with open(os.path.join(folder, "_trellis_batch.log"), "a") as log:
        r = subprocess.run([os.path.join(TRELLIS, "venv", "Scripts", "python.exe"), "-u",
                            os.path.join(REPO, "tools", "trellis2_batch.py")] + (["--rembg"] if REMBG else []) + [PIPE] + pairs,
                           cwd=os.path.join(TRELLIS, "ComfyUI"), stdout=log, stderr=subprocess.STDOUT)
    print("TRELLIS batch exit", r.returncode, "attempt", attempt + 1, flush=True)
done = []
for n in names:
    t0 = time.time()
    pic, sq, glb = (os.path.join(folder, n + s) for s in (".png", "_sq.png", ".glb"))
    cut = os.path.join(folder, n + "_cut.png")       # the background model's cut-out on white (--rembg), else the white flood
    if not os.path.exists(cut):
        cut = sq
    if not os.path.exists(glb):
        print(n, "FAILED: no 3D model", flush=True); continue
    if not os.path.exists(glb[:-4] + ".recipe.json"):
        with open(glb[:-4] + ".recipe.json", "w", encoding="utf-8") as f:
            json.dump({"made_by": "TRELLIS.2 (trellis2_batch.py, " + PIPE + ")", "from_file": pic, "squared": sq, "seed": 1,
                       "prep_tol": opts.get("--tol"), "date": time.strftime("%Y-%m-%d")}, f, indent=1)
    out = os.path.join(folder, "cubes")
    if mode == "enemy":
        cmd = [BLENDER, "-b", "--factory-startup", "--python", os.path.join(REPO, "enemies", "cube_enemy.py"), "--",
               glb, out, n, "--height", height, "--kind", kind, "--picture", cut] + (["--turn", opts["--turn"]] if "--turn" in opts else []) \
            + (["--fixturn", opts["--fixturn"]] if "--fixturn" in opts else [])
        cmd += ["--cube-scale", opts["--cube-scale"]] if "--cube-scale" in opts else []   # big enemies: bigger cubes (ASH-047)
        maker = "Voxel CubeKit (cube_enemy.py)"
    else:
        cmd = [BLENDER, "-b", "--factory-startup", "--python", os.path.join(REPO, "world", "cube_prop.py"), "--",
               glb, out, n, length, "--preview", "--paint", cut] + \
              sum([[k, opts[k]] for k in ("--cells", "--turn", "--trimfloor", "--break") if k in opts], []) \
              + (["--flip"] if FLIP else [])
        maker = "Voxel CubeKit (cube_prop.py)"
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, n + "_cube.log"), "w", encoding="utf-8") as f:     # the builder's own report (turn,
        f.write("\n".join(l for l in r.stdout.splitlines() if not l.startswith("Fra:")) + "\n" + r.stderr)  # fit, colours)
    md3 = os.path.join(out, n + ".md3")
    if not os.path.exists(md3) or os.path.getmtime(md3) < t0:     # an older cube model left from before is no success
        print(n, "FAILED: no new cube model", r.stdout[-600:], r.stderr[-300:], flush=True); continue
    with open(os.path.join(out, n + ".recipe.json"), "w", encoding="utf-8") as f:
        json.dump({"made_by": maker, "from_file": glb, "mode": mode,
                   "height_m" if mode == "enemy" else "length": height if mode == "enemy" else length,
                   "paint": cut, "picture": cut, "options": {k: opts[k] for k in opts if k not in ("--tol", "--pipe", "--dim")}, "dimmed": opts.get("--dim"), "flipped": FLIP,
                   "date": time.strftime("%Y-%m-%d")}, f, indent=1)
    done.append(n)
    print(n, "OK", f"{time.time() - t0:.0f}s", flush=True)


def views(n):
    """The cube pictures each builder leaves: cube_prop.py <n>_preview_front/iso; cube_enemy.py <n>_pic_*."""
    out = os.path.join(folder, "cubes")
    got = [os.path.join(out, f"{n}_preview_{v}.png") for v in ("front", "iso")]
    if all(os.path.exists(g) for g in got):
        return got
    # the whole body first (2026-12-15: sorted by name, the sheet showed the two face close-ups)
    whole = [os.path.join(out, f"{n}_pic_{v}.png") for v in ("front", "threequarter")]
    if all(os.path.exists(g) for g in whole):
        return whole
    pics = sorted(f for f in os.listdir(out) if f.startswith(n + "_pic_") and f.endswith(".png") and "_pic_face" not in f)
    return [os.path.join(out, f) for f in pics[:2]]


cols = []
for n in done:
    ims = [Image.open(os.path.join(folder, n + ".png")).convert("RGB")] + [Image.open(v).convert("RGB") for v in views(n)]
    ims = [i.resize((max(1, int(i.width * 400 / i.height)), 400)) for i in ims]
    col = Image.new("RGB", (max(i.width for i in ims), 400 * len(ims)), "white")
    for k, i in enumerate(ims):
        col.paste(i, (0, 400 * k))
    cols.append(col)
if cols:
    sheet = Image.new("RGB", (sum(c.width for c in cols), max(c.height for c in cols)), "white")
    x = 0
    for c in cols:
        sheet.paste(c, (x, 0)); x += c.width
    sheet.save(os.path.join(folder, "cubes_sheet.png"))
    print("SHEET", os.path.join(folder, "cubes_sheet.png"))
subprocess.run([sys.executable, os.path.join(REPO, "tools", "asset_ids.py"), "scan"])
