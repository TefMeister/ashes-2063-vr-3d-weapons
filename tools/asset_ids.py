"""Asset IDs for Ashes 2063: every picture, 3D model, cube model, sound and move gets its own ID, linked to what it was
made from, so a cube prop can be traced back to its TRELLIS model and the ComfyUI picture (and that picture's prompt and
seed) and remade at any step (Tefa 2026-12-14).

    python tools/asset_ids.py scan              find every item, give new ones an ID, link them, write the lists
    python tools/asset_ids.py show <ID>         one item and its whole line back to the picture, with prompt and seed
    python tools/asset_ids.py find <text>       IDs whose file or thing contains the text
    python tools/asset_ids.py remake <ID>       the command that makes that picture again (same prompt, same seed)
    python tools/asset_ids.py sheet <folder> <name> [<name> ...]   a labelled picture: picture / cubes with their IDs

IDs: ASH-IMG-0001 picture, ASH-MDL-0001 3D model before cubes, ASH-CUB-0001 cube model (Voxel CubeKit),
ASH-SND-0001 sound, ASH-ANM-0001 animation (moves). Numbers count up in the order the files were made and never change;
a file that is made again with different content is a new item with a new ID (the old ID stays in the list, marked gone).
The list is assets/ASSET_IDS.tsv (one row per item); assets/ASSETS.md is the same grouped by thing, for reading.
Each folder that holds items also gets an _IDs.txt (file name -> ID), so the ID can be read while browsing the folder.
Where an item came from is read from a .recipe.json beside it (pick_sheet.py and pics_to_cubes.py write these since
2026-12-14), from ComfyUI's own notes inside its pictures (prompt and seed), from the 3D model library's info.json, and
from matching names (box_a.png -> box_a.glb -> cubes/box_a.md3). Where none of these says, "from" is left empty.
"""
import csv
import datetime
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(REPO, "assets")
TSV = os.path.join(OUT, "ASSET_IDS.tsv")
HOME = os.path.expanduser("~")
ROOTS = [r"D:\Ashes 2063\3D blender", os.path.join(REPO, "world", "build")]
LIBRARY = r"D:\3D model library\ashes-2063"
EXTRA_SOUNDS = [r"D:\AudioGen\out\rifle_shot_00001.flac", r"D:\AudioGen\out\mag_reload_00001.flac"]  # ASH-029 rifle
MODEL_EXT = (".glb", ".gltf", ".fbx", ".obj")
SOUND_EXT = (".wav", ".flac", ".ogg", ".mp3")
ANIM_WORDS = re.compile(r"(walk|moves|anim|_run|idle|attack|trot|motion)", re.I)
COLS = ["id", "kind", "thing", "file", "sha", "from", "made_by", "date", "recipe", "also_at", "state"]
KINDS = {"IMG": "picture", "MDL": "3D model (before cubes)", "CUB": "cube model", "SND": "sound", "ANM": "animation"}


def tilde(p):
    p = os.path.normpath(p)
    return "~" + p[len(HOME):] if p.lower().startswith(HOME.lower()) else p


def untilde(p):
    return HOME + p[1:] if p.startswith("~") else p


CACHE_P = os.path.join(OUT, ".scan_cache.json")      # not committed: path -> [size, mtime, sha, kind]
CACHE = {}


def cached(path):
    st = os.stat(path)
    c = CACHE.get(path)
    if c and c[0] == st.st_size and c[1] == st.st_mtime:
        return c
    return None


def sha(path):
    c = cached(path)
    if c and c[2]:
        return c[2]
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    st = os.stat(path)
    old = CACHE.get(path)
    CACHE[path] = [st.st_size, st.st_mtime, h.hexdigest()[:16], old[3] if old and old[0] == st.st_size and old[1] == st.st_mtime else None]
    return CACHE[path][2]


def comfy_recipe(path):
    """ComfyUI writes its whole job into the picture: read the prompt text and the seed back out."""
    try:
        from PIL import Image
        info = Image.open(path).info
    except Exception:
        return None
    if "prompt" not in info:
        return None
    try:
        wf = json.loads(info["prompt"])
    except Exception:
        return {"made_by": "ComfyUI"}
    r = {"made_by": "ComfyUI"}
    for node in wf.values():
        t, i = node.get("class_type", ""), node.get("inputs", {})
        if t == "CLIPTextEncode" and isinstance(i.get("text"), str):
            r["prompt"] = i["text"]
        if t == "KSampler":
            r.update(seed=i.get("seed"), steps=i.get("steps"))
        if t == "CheckpointLoaderSimple":
            r["model"] = i.get("ckpt_name")
        if t == "EmptySD3LatentImage":
            r.update(width=i.get("width"), height=i.get("height"))
    if "flux" in str(r.get("model", "")).lower():
        r["made_by"] = "ComfyUI FLUX.1 schnell"
    return r


def side_recipe(path):
    p = os.path.splitext(path)[0] + ".recipe.json"
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8"))
        except Exception:
            return None
    return None


def kind_of(path):
    low = path.lower()
    name = os.path.basename(low)
    if low.endswith(".md3"):
        return "CUB"
    if low.endswith(SOUND_EXT):
        return "SND"
    if low.endswith(".bvh"):
        return "ANM"
    if low.endswith(MODEL_EXT):
        return "ANM" if ANIM_WORDS.search(name) and "rigged with moves" not in name else "MDL"
    if low.endswith(".png"):
        c = cached(path)
        if c and c[3] is not None:
            return c[3] or None
        st = os.stat(path)
        k = png_kind(path)
        prev = CACHE.get(path)
        CACHE[path] = [st.st_size, st.st_mtime, prev[2] if prev and prev[0] == st.st_size and prev[1] == st.st_mtime else None, k or ""]
        return k
    return None


def png_kind(path):
    """A picture counts as an item when ComfyUI made it (its recipe file, or ComfyUI's notes inside the picture)."""
    r = side_recipe(path)
    if (r and "ComfyUI" in str(r.get("made_by", ""))) or comfy_recipe(path):
        return "IMG"
    return None


def thing_of(path):
    for root in ROOTS + [LIBRARY]:
        if path.lower().startswith(root.lower()):
            rel = os.path.relpath(os.path.dirname(path), root)
            parts = [p for p in rel.split(os.sep) if p not in (".", "cubes", "looks")]
            return " / ".join(parts[:3]) or os.path.basename(root)
    return os.path.basename(os.path.dirname(path))


def collect():
    """(path, kind, extra) for every item on disk."""
    found = []
    for root in ROOTS:
        for d, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(d, f)
                k = kind_of(p)
                if k:
                    found.append((p, k, {}))
    for p in EXTRA_SOUNDS:
        if os.path.exists(p):
            found.append((p, "SND", {"thing": "tactical rifle 2026-12-13 (ASH-029)"}))
    # the 3D model library: smooth models (Meshy, TRELLIS, Poly Haven, rigs); its info.json says where each came from
    for d, _, fs in os.walk(LIBRARY):
        if "info.json" not in fs:
            continue
        info = json.load(open(os.path.join(d, "info.json"), encoding="utf-8"))
        for e in info.get("files", []):
            p = os.path.join(d, e["name"])
            if not os.path.exists(p):
                continue
            low = p.lower()
            k = "ANM" if ANIM_WORDS.search(os.path.basename(low)) else "MDL"
            if not (low.endswith(MODEL_EXT) or low.endswith(".blend")):
                continue
            found.append((p, k, {"thing": "%s / %s" % (info.get("kind", ""), info.get("name", "")),
                                 "made_by": e.get("made_by") or "", "came_from": untilde(e.get("from") or ""),
                                 "date": e.get("file_date")}))
    return found


def load():
    if not os.path.exists(TSV):
        return []
    with open(TSV, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def save(rows):
    os.makedirs(OUT, exist_ok=True)
    with open(TSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLS})


def link_candidates(path, kind, rec):
    """Files this item was probably made from, best first."""
    d, base = os.path.dirname(path), os.path.splitext(os.path.basename(path))[0]
    out = []
    if rec and rec.get("from_file"):
        out.append(rec["from_file"])
    if kind == "CUB":
        for dd in (d, os.path.dirname(d)):
            out += [os.path.join(dd, base + e) for e in MODEL_EXT]
    if kind in ("MDL", "ANM"):
        out.append(os.path.join(d, base + ".png"))
        out.append(os.path.join(d, re.sub(r"_(sq|input)$", "", base) + ".png"))
    return out


def scan():
    global CACHE
    if os.path.exists(CACHE_P):
        try:
            CACHE = json.load(open(CACHE_P, encoding="utf-8"))
        except Exception:
            CACHE = {}
    rows = load()
    by_sha = {r["sha"]: r for r in rows if r.get("state") != "gone"}
    by_path = {}
    for r in rows:
        for p in [r["file"]] + [x for x in r.get("also_at", "").split(";") if x]:
            by_path[os.path.normcase(untilde(p))] = r
    counters = {k: 0 for k in KINDS}
    for r in rows:
        k = r["id"].split("-")[1]
        counters[k] = max(counters[k], int(r["id"].split("-")[2]))
    found = collect()
    found.sort(key=lambda t: (os.path.getmtime(t[0]), t[0].lower()))
    seen_paths, new = set(), 0
    for p, k, extra in found:
        s = sha(p)
        np_ = os.path.normcase(p)
        seen_paths.add(np_)
        old = by_path.get(np_)
        if old and old["sha"] != s and old.get("state") != "gone" and os.path.normcase(untilde(old["file"])) == np_:
            old["state"] = "gone"          # remade with new content: a new item, the old ID kept
            by_sha.pop(old["sha"], None)
        r = by_sha.get(s)
        if r:
            if os.path.normcase(untilde(r["file"])) != np_:
                also = [x for x in r.get("also_at", "").split(";") if x]
                if tilde(p) not in also:
                    r["also_at"] = ";".join(also + [tilde(p)])
            continue
        counters[k] += 1
        new += 1
        rec = side_recipe(p) or (comfy_recipe(p) if k == "IMG" else None) or {}
        made = rec.get("made_by") or extra.get("made_by") or {"CUB": "Voxel CubeKit"}.get(k, "")
        keep = {x: rec[x] for x in ("prompt", "seed", "steps", "width", "height", "length", "options", "paint") if x in rec and rec[x] is not None}
        r = {"id": "ASH-%s-%04d" % (k, counters[k]), "kind": k, "thing": extra.get("thing") or thing_of(p), "file": tilde(p),
             "sha": s, "from": "", "made_by": made,
             "date": extra.get("date") or rec.get("date") or datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat(),
             "recipe": json.dumps(keep, ensure_ascii=False) if keep else "", "also_at": "", "state": "",
             "_cands": link_candidates(p, k, rec) + ([extra["came_from"]] if extra.get("came_from") else [])}
        rows.append(r)
        by_sha[s] = r
        by_path[np_] = r
    # links: the first candidate file that is itself an item (a library copy counts as its original)
    for r in rows:
        cands = r.pop("_cands", None)
        if cands is None or r.get("from"):
            continue
        for c in cands:
            hit = by_path.get(os.path.normcase(untilde(c)))
            if hit is None and os.path.exists(untilde(c)):
                hit = by_sha.get(sha(untilde(c)))      # e.g. a _sq picture: not an item, its own picture is
            if hit is None and c.endswith(".png"):
                hit = by_path.get(os.path.normcase(re.sub(r"_(sq|input)\.png$", ".png", untilde(c))))
            if hit is not None and hit is not r:
                r["from"] = hit["id"]
                break
    # older items with no recipe: a piece "box_a_3.md3" is cut from the cube model "box_a.md3"; the frames of a cube
    # enemy in a folder named like a library model ("Vulture Thug") come from that model (its rigged copy first)
    live = [r for r in rows if r.get("state") != "gone"]
    cub_by_stem, lib_by_name = {}, {}
    for r in live:
        stem = os.path.splitext(os.path.basename(r["file"]))[0].lower()
        if r["kind"] == "CUB" and not re.search(r"_\d+$", stem):
            cub_by_stem.setdefault(stem, r)
        if r["kind"] in ("MDL", "ANM") and " / " in r["thing"]:
            lib_by_name.setdefault(r["thing"].split(" / ", 1)[1].lower(), r)
    for r in live:
        if r["from"] or r["kind"] != "CUB":
            continue
        stem = os.path.splitext(os.path.basename(r["file"]))[0].lower()
        m = re.match(r"(.+)_\d+$", stem)
        if m and m.group(1) in cub_by_stem and cub_by_stem[m.group(1)] is not r:
            r["from"] = cub_by_stem[m.group(1)]["id"]
            continue
        folder = os.path.basename(os.path.dirname(untilde(r["file"]))).lower()
        hit = lib_by_name.get(folder + " - rigged with moves") or lib_by_name.get(folder)
        if hit:
            r["from"] = hit["id"]
    ids = {r["id"]: r for r in rows}
    for r in rows:     # a model made from a picture with nothing else said was made by TRELLIS.2 (2026-12-13 on)
        if r["kind"] == "MDL" and not r["made_by"] and r["from"].startswith("ASH-IMG"):
            r["made_by"] = "TRELLIS.2"
    for r in rows:
        if r.get("state") != "gone" and not os.path.exists(untilde(r["file"])):
            alive = [x for x in r.get("also_at", "").split(";") if x and os.path.exists(untilde(x))]
            if alive:
                r["file"], r["also_at"] = alive[0], ";".join(a for a in r["also_at"].split(";") if a and a != alive[0])
            else:
                r["state"] = "gone"
    save(rows)
    json.dump(CACHE, open(CACHE_P, "w", encoding="utf-8"))
    write_md(rows)
    write_folder_lists(rows)
    live = [r for r in rows if r.get("state") != "gone"]
    print("items %d (new %d); " % (len(live), new) + ", ".join("%s %d" % (k, sum(1 for r in live if r["kind"] == k)) for k in KINDS))
    print("linked to a source: %d of %d models and cube models" % (
        sum(1 for r in live if r["kind"] in ("MDL", "CUB", "ANM") and r["from"]),
        sum(1 for r in live if r["kind"] in ("MDL", "CUB", "ANM"))))


def write_md(rows):
    live = [r for r in rows if r.get("state") != "gone"]
    groups = {}
    for r in live:
        groups.setdefault(r["thing"], []).append(r)
    L = ["# Ashes 2063: every made item and its ID", "",
         "Made by `tools/asset_ids.py scan`; do not edit by hand. IDs: ASH-IMG picture, ASH-MDL 3D model before cubes,",
         "ASH-CUB cube model, ASH-SND sound, ASH-ANM animation. \"from\" is the item it was made from.",
         "`python tools/asset_ids.py show <ID>` prints the whole line back to the picture with its prompt and seed.", "",
         "%d items. Per kind: %s." % (len(live), ", ".join("%s %d" % (KINDS[k], sum(1 for r in live if r["kind"] == k)) for k in KINDS)), ""]
    for thing in sorted(groups):
        L += ["## " + thing, "", "| ID | from | file | made by |", "| --- | --- | --- | --- |"]
        for r in sorted(groups[thing], key=lambda r: (r["kind"] != "IMG", r["kind"] != "MDL", r["id"])):
            L.append("| %s | %s | %s | %s |" % (r["id"], r["from"], os.path.basename(r["file"]), r["made_by"]))
        L.append("")
    open(os.path.join(OUT, "ASSETS.md"), "w", encoding="utf-8").write("\n".join(L))


def write_folder_lists(rows):
    per = {}
    for r in rows:
        if r.get("state") == "gone":
            continue
        for p in [r["file"]] + [x for x in r.get("also_at", "").split(";") if x]:
            full = untilde(p)
            if full.lower().startswith(REPO.lower()):
                continue
            per.setdefault(os.path.dirname(full), []).append((os.path.basename(full), r))
    for d, items in per.items():
        L = ["Asset IDs of the files in this folder (written by ashes-2063-weapons/tools/asset_ids.py scan; do not edit).",
             "file -> ID (made from)", ""]
        for name, r in sorted(items, key=lambda t: (t[0], t[1]["id"])):     # one file can be listed twice (moved, 2026-12-15)
            L.append("%s -> %s%s" % (name, r["id"], ("  (from %s)" % r["from"]) if r["from"] else ""))
        try:
            open(os.path.join(d, "_IDs.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
        except OSError:
            pass


def get(i):
    i = i.upper()
    return next((r for r in load() if r["id"] == i), None)


def show(i):
    r = get(i)
    if not r:
        sys.exit("no such ID: " + i)
    while r:
        print("%s  %s  %s" % (r["id"], KINDS[r["kind"]], "(gone)" if r.get("state") == "gone" else ""))
        print("   thing  : %s" % r["thing"])
        print("   file   : %s" % r["file"])
        print("   made by: %s, %s" % (r["made_by"], r["date"]))
        if r.get("recipe"):
            for k, v in json.loads(r["recipe"]).items():
                print("   %-7s: %s" % (k, v))
        r = get(r["from"]) if r.get("from") else None
        if r:
            print("   made from:")


def find(text):
    t = text.lower()
    for r in load():
        if t in r["file"].lower() or t in r["thing"].lower() or t in r["id"].lower():
            print("%s  %-48s %s%s" % (r["id"], r["thing"][:48], os.path.basename(r["file"]), ("  <- " + r["from"]) if r["from"] else ""))


def remake(i):
    r = get(i)
    if not r or r["kind"] != "IMG" or not r.get("recipe"):
        sys.exit("only a picture with a known prompt and seed can be remade: " + i)
    rec = json.loads(r["recipe"])
    print('python "D:/ComfyUI models/comfy_gen.py" "%s" remake_%s %s %s %s' % (
        rec["prompt"].replace('"', "'"), r["id"], rec.get("seed"), rec.get("width", 1024), rec.get("height", 1024)))


def sheet(folder, names):
    from PIL import Image, ImageDraw, ImageFont
    rows = load()
    byfile = {}
    for r in rows:
        if r.get("state") != "gone":
            for p in [r["file"]] + [x for x in r.get("also_at", "").split(";") if x]:
                byfile[os.path.normcase(untilde(p))] = r
    try:
        font = ImageFont.truetype("arialbd.ttf", 22)
    except Exception:
        font = ImageFont.load_default()
    cols = []
    for n in names:
        pic, glb, md3 = (os.path.join(folder, n + ".png"), os.path.join(folder, n + ".glb"), os.path.join(folder, "cubes", n + ".md3"))
        ids = [byfile.get(os.path.normcase(x), {}).get("id", "?") for x in (pic, glb, md3)]
        ims = [Image.open(pic).convert("RGB"), Image.open(os.path.join(folder, "cubes", n + "_preview_iso.png")).convert("RGB")]
        ims = [i.resize((360, int(i.height * 360 / i.width))) for i in ims]
        col = Image.new("RGB", (360, sum(i.height for i in ims) + 110), "white")
        dr = ImageDraw.Draw(col)
        dr.text((6, 4), "picture " + ids[0], fill=(0, 90, 0), font=font)
        col.paste(ims[0], (0, 34))
        y = 34 + ims[0].height
        dr.text((6, y + 4), "3D " + ids[1], fill=(0, 0, 140), font=font)
        dr.text((6, y + 38), "cubes " + ids[2], fill=(150, 0, 0), font=font)
        col.paste(ims[1], (0, y + 72))
        cols.append(col)
    out = Image.new("RGB", (sum(c.width for c in cols) + 8 * len(cols), max(c.height for c in cols)), (200, 200, 200))
    x = 0
    for c in cols:
        out.paste(c, (x, 0))
        x += c.width + 8
    p = os.path.join(folder, "IDs sheet.png")
    out.save(p)
    print("SHEET", p)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    {"scan": lambda: scan(), "show": lambda: show(a[1]), "find": lambda: find(a[1]), "remake": lambda: remake(a[1]),
     "sheet": lambda: sheet(a[1], a[2:])}[a[0]]()
