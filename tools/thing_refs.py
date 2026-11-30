"""Meshy reference folders for every sprite THING in Ashes 2063 (props, people, enemies, pickups), 2026-11-30.

Tefa, 2026-11-30: "the original world is great, i just want to replace all the sprites, bins, junk and garbage bags,
and other things in the game, characters as well" ... "can you make a prompt and prepare the game assets for Meshy for
reference, so it can make them, modelled in 3d and fine tuned in blender, then you take over and place them in the game?"

Every thing the maps place is looked up (the map's thing number -> the game's class, or the engine's own class that
the game repaints), its standing picture is taken from the game's own files, and one folder per distinct LOOK is made
(things sharing one picture share one folder):
    front.png / side.png / back.png   the picture from those sides, 8x bigger (nearest pixel), transparent background
                                      (props that look the same from every side have front.png only)
    *_white.png                       the same on plain white, for tools that do not like transparency
    prompt.txt                        what it is, the words for Meshy, the game's own size, which classes use it
Folders are numbered: what the first level shows most comes first, then the rest by how often the maps use it.
Pictures come out of the installed game and stay on this PC: nothing of them is committed.

    python thing_refs.py <game Resources folder> <out folder> [--map MAP01]
"""
import collections
import json
import os
import re
import sys
import zipfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weapon_refs as W  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "world"))
import mapread as M  # noqa: E402

GAME_PK3 = "Ashes2063Enriched2_23.pk3"
BIG = 8
# hand-written words for things whose class name says little; filled in after looking at the pictures (2026-11-30)
WORDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "thing_words.json")
SKIP_CLASSES = re.compile(r"(?i)^(playerstart|teleportdest|mapspot|.*sound.*|.*spawner$|.*emitter.*|.*ray.*|"
                          r".*light$|pointlight.*|.*interpolation.*|.*patrol.*|.*camera.*|.*secret.*|.*marker.*)$")
KIND_BY_FILE = {"props": "prop", "npc": "person", "enemies": "enemy", "items": "pickup", "weapons": "weapon"}


def class_table(game_zip, engine_zip):
    """{lower class name: dict(name, parent, num, block, kind, size)} from the engine's Doom actors and the game's own."""
    table = {}

    def add(text, kind_of):
        for name, parent, block in W.classes(text):
            head = next((ln for ln in block.splitlines() if ln.strip()), "")
            num = re.search(r"(?i)^\s*actor\s+\w+(?:\s*:\s*\w+)?(?:\s+replaces\s+\w+)?\s+(\d+)", head)
            rep = re.search(r"(?i)replaces\s+\"?(\w+)", head)
            r = re.search(r"(?im)^\s*radius\s+(\d+)", block)
            h = re.search(r"(?im)^\s*height\s+(\d+)", block)
            sc = re.search(r"(?im)^\s*scale\s+([\d.]+)", block)
            tag = re.search(r'(?im)^\s*tag\s+"([^"]+)"', block)
            table[name.lower()] = dict(name=name, parent=(parent or "").lower(), num=int(num.group(1)) if num else None,
                                       replaces=rep.group(1).lower() if rep else None, block=block, kind=kind_of,
                                       radius=int(r.group(1)) if r else None, height=int(h.group(1)) if h else None,
                                       scale=float(sc.group(1)) if sc else None, tag=tag.group(1) if tag else None)

    for n in engine_zip.namelist():
        if n.lower().startswith("zscript/actors/doom/") and n.endswith(".zs"):
            add(engine_zip.read(n).decode("latin-1"), "engine")
    for n in game_zip.namelist():
        low = n.lower()
        if (low.startswith(("actors/", "zactors/")) and low.endswith((".txt", ".zs"))) or low.split("/")[-1] in (
                "decorate.txt", "decorate"):
            kind = next((v for k, v in KIND_BY_FILE.items() if f"/{k}/" in low), "other")
            add(game_zip.read(n).decode("latin-1"), kind)
    return table


def doomednums(engine_zip, table):
    nums = {}
    for n in ("mapinfo/doomitems.txt",):
        for m in re.finditer(r"(?m)^\s*(\d+)\s*=\s*\"?(\w+)\"?", engine_zip.read(n).decode("latin-1")):
            nums[int(m.group(1))] = m.group(2).lower()
    for c in table.values():
        if c["num"] is not None and c["kind"] != "engine":
            nums[c["num"]] = c["name"].lower()
    # a game class that "replaces" an engine class takes the engine class's numbers
    rep = {c["replaces"]: c["name"].lower() for c in table.values() if c["replaces"]}
    return {k: rep.get(v, v) for k, v in nums.items()}


def field(table, cls, key):
    seen = set()
    while cls in table and cls not in seen:
        seen.add(cls)
        if table[cls][key] is not None:
            return table[cls][key]
        cls = table[cls]["parent"]
    return None


def spawn_frame(table, cls):
    """The first real sprite frame of the Spawn state, following parents."""
    seen = set()
    while cls in table and cls not in seen:
        seen.add(cls)
        f = W.state_frames(table[cls]["block"], "Spawn")
        if f:
            return f[0][0], f[0][1][0]
        cls = table[cls]["parent"]
    return None


def rotation_lump(idx, spr, letter, rot):
    """(path, mirrored) for sprite spr, frame letter, rotation rot (0 = all sides alike)."""
    for lump, path in idx.items():
        if lump[:4] != spr:
            continue
        if lump[4:6] == f"{letter}{rot}":
            return path, False
        if lump[6:8] == f"{letter}{rot}":
            return path, True
    return None, False


README = """ASHES 2063: MESHY REFERENCES FOR EVERY THING IN THE GAME ({n} folders)

One folder per thing. The first {first} folders are the things in the first level ({map}), most-seen first;
after them the rest of the game, by how often the levels use it. Guns are not here: they are done.

IN EACH FOLDER
  prompt.txt        what it is, how big the game draws it, and the words to paste into Meshy
  front.png         the game's own picture, 8x bigger (see-through background)
  side.png/back.png for people, enemies and a few props the game draws from several sides
  *_white.png       the same pictures on white, if Meshy prefers that

IN MESHY
  1. Image to 3D. People and enemies with front/side/back: use the multi-view option and give all three.
  2. Paste the MESHY lines from prompt.txt where Meshy asks for a description (texture prompt).
  3. Texture: the smallest size is enough (it all becomes cubes after).
  4. Download as .glb.

WHEN A MODEL IS DONE (Blender tuning optional)
  Save the .glb into the thing's own folder, named model.glb (or model_tuned.glb after Blender),
  then tell Claude the folder number. Claude turns it into mixed-size cubes, puts it in the game in place of
  the flat picture, and says when it can be worn.

These pictures come from your own copy of the game. They stay on this PC; do not upload them anywhere public.
"""


def iwad_sprites(path):
    """{lump name: bytes} of the sprites in the base game file (Freedoom), for pictures the Ashes pack does not repaint"""
    import struct
    data = open(path, "rb").read()
    _, n, off = struct.unpack_from("<4sii", data, 0)
    out, inside = {}, False
    for i in range(n):
        lo, sz, nm = struct.unpack_from("<ii8s", data, off + 16 * i)
        nm = nm.rstrip(b"\0").decode("ascii", "replace").upper()
        if nm in ("S_START", "SS_START"):
            inside = True
        elif nm in ("S_END", "SS_END"):
            inside = False
        elif inside and sz:
            out[nm] = data[lo:lo + sz]
    return out


def words_for(name):
    w = re.sub(r"(?i)^prop", "", name)
    w = re.sub(r"([a-z])([A-Z0-9])", r"\1 \2", w).replace("_", " ").strip()
    return w.lower()


def main():
    res, out = sys.argv[1], sys.argv[2]
    first_map = sys.argv[sys.argv.index("--map") + 1] if "--map" in sys.argv else "MAP01"
    gz = zipfile.ZipFile(os.path.join(res, GAME_PK3))
    ez = zipfile.ZipFile(os.path.join(res, "..", "gzdoomvr", "gzdoom.pk3"))
    pal = W.palette(zipfile.ZipFile(os.path.join(res, "..", "gzdoomvr", "gzdoom.pk3"))) or None
    if pal is None:
        import struct
        data = open(os.path.join(res, "freedoom-0.12.1", "freedoom2.wad"), "rb").read()
        _, n, off = struct.unpack_from("<4sii", data, 0)
        for i in range(n):
            lo, sz, nm = struct.unpack_from("<ii8s", data, off + 16 * i)
            if nm.rstrip(b"\0") == b"PLAYPAL":
                raw = data[lo:lo + 768]
                pal = [tuple(raw[j:j + 3]) for j in range(0, 768, 3)]
    idx = W.sprite_index(gz)
    iwad = iwad_sprites(os.path.join(res, "freedoom-0.12.1", "freedoom2.wad"))
    for k in iwad:
        idx.setdefault(k, ("IWAD", k))
    lang = W.language(gz)
    table = class_table(gz, ez)
    nums = doomednums(ez, table)
    words = json.load(open(WORDS_FILE, encoding="utf-8")) if os.path.exists(WORDS_FILE) else {}

    counts_first, counts_all = collections.Counter(), collections.Counter()
    for n in gz.namelist():
        if n.lower().startswith("maps/") and n.lower().endswith(".wad"):
            name = n.split("/")[-1][:-4].upper()
            M.PK3 = os.path.join(res, GAME_PK3)
            try:
                m = M.read_map(name)
            except Exception as e:  # noqa: BLE001
                print("skip map", name, e)
                continue
            for t in m["things"]:
                counts_all[t[3]] += 1
                if name == first_map:
                    counts_first[t[3]] += 1

    looks = {}
    unknown = collections.Counter()
    for num, total in counts_all.items():
        cls = nums.get(num)
        if not cls or cls not in table:
            unknown[num] += total
            continue
        if SKIP_CLASSES.match(table[cls]["name"]):
            continue
        sf = spawn_frame(table, cls)
        if not sf or sf[0] in W.SKIP_SPRITES:
            continue
        key = sf
        L = looks.setdefault(key, dict(classes=[], first=0, total=0, kind=None))
        L["classes"].append(table[cls]["name"])
        L["first"] += counts_first.get(num, 0)
        L["total"] += total
        k = table[cls]["kind"]
        if L["kind"] in (None, "engine", "other"):
            L["kind"] = k

    # guns lying on the floor use the cube guns already made (sprite3d/); they are not part of this job
    looks = {k: v for k, v in looks.items() if v["kind"] != "weapon"}
    order = sorted(looks.items(), key=lambda kv: (-kv[1]["first"], -kv[1]["total"]))
    os.makedirs(out, exist_ok=True)
    index = []
    for i, ((spr, letter), L) in enumerate(order, 1):
        main_cls = L["classes"][0].lower()
        tag = field(table, main_cls, "tag")
        if tag and tag.startswith("$"):
            tag = lang.get(tag.upper())
        if tag and tag.startswith("$"):
            tag = None
        name = words.get(f"{spr} {letter}", {}).get("name") or tag or words_for(L["classes"][0])
        kind = {"engine": "prop", "other": "prop"}.get(L["kind"], L["kind"])
        kind = words.get(f"{spr} {letter}", {}).get("kind") or kind
        folder = os.path.join(out, f"{i:03d} {kind} - {W.safe(name)}")
        # a renamed thing keeps its folder (and any model in it): the old folder of the same number is moved, not left
        old = [d for d in os.listdir(out) if d.startswith(f"{i:03d} ") and d != os.path.basename(folder)] \
            if os.path.isdir(out) else []
        if old and not os.path.exists(folder):
            os.rename(os.path.join(out, old[0]), folder)
        os.makedirs(folder, exist_ok=True)
        views = {}
        p0, _ = rotation_lump(idx, spr, letter, 0)
        if p0:
            views["front"] = (p0, False)
        else:
            for view, rot in (("front", 1), ("side", 3), ("back", 5)):
                p, mir = rotation_lump(idx, spr, letter, rot)
                if not p and view == "side":
                    p, mir = rotation_lump(idx, spr, letter, 7)
                    mir = not mir
                if p:
                    views[view] = (p, mir)
        made = []
        front_wh = None
        for view, (path, mir) in views.items():
            im = W.doom_patch(iwad[path[1]], pal) if isinstance(path, tuple) else W.picture(gz, path, pal)
            if im is None:
                continue
            box = im.getbbox()
            im = im.crop(box) if box else im
            if mir:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            big = im.resize((im.width * BIG, im.height * BIG), Image.NEAREST)
            pad = Image.new("RGBA", (big.width + 2 * BIG * 4, big.height + 2 * BIG * 4), (0, 0, 0, 0))
            pad.alpha_composite(big, (BIG * 4, BIG * 4))
            pad.save(os.path.join(folder, f"{view}.png"))
            white = Image.new("RGBA", pad.size, (255, 255, 255, 255))
            white.alpha_composite(pad)
            white.convert("RGB").save(os.path.join(folder, f"{view}_white.png"))
            made.append(view)
            if view == "front":
                front_wh = im.size
        scale = field(table, main_cls, "scale") or 1.0
        desc = words.get(f"{spr} {letter}", {}).get("meshy") or f"a {name}"
        # as drawn: one picture pixel is one map unit times the thing's scale; 1 unit is about 3.2 cm
        size = (f"about {front_wh[1] * scale * 0.032:.2f} m tall and {front_wh[0] * scale * 0.032:.2f} m wide as the "
                f"game draws it ({front_wh[0]} x {front_wh[1]} picture pixels at scale {scale:g})") if front_wh else "size unknown"
        with open(os.path.join(folder, "prompt.txt"), "w", encoding="utf-8") as f:
            f.write(f"""WHAT IT IS: {name} ({kind})
USED BY: {', '.join(L['classes'])}   (game picture {spr} {letter}; placed {L['first']}x in {first_map}, {L['total']}x in all maps)
SIZE: {size}
PICTURES: {', '.join(made) or 'none found'}{'  (same from every side: one picture)' if 'front' in made and len(made) == 1 else ''}

MESHY (Image to 3D; {'Multi-view: front, side, back' if len(made) > 1 else 'one image: front'}):
{desc}, post-apocalyptic wasteland style, worn and dirty, realistic proportions, one single object standing on its own,
no ground or base under it, no extra objects, whole object visible, clean closed shape, game asset.
Texture: the smallest size offered is enough (it is turned into cubes after).
{'A person: A-pose or T-pose if offered, arms away from the body, no weapon in the hands unless the picture shows one.' if kind in ('person', 'enemy') else ''}
""")
        index.append(dict(n=i, kind=kind, name=name, sprite=f"{spr} {letter}", classes=L["classes"], first=L["first"],
                          total=L["total"], views=made, folder=os.path.basename(folder)))
        print(f"{i:3d} {kind:7s} {name[:34]:34s} {spr} {letter} first {L['first']:3d} all {L['total']:4d} {'/'.join(made)}")
    json.dump(index, open(os.path.join(out, "index.json"), "w", encoding="utf-8"), indent=1)
    with open(os.path.join(out, "README.txt"), "w", encoding="utf-8") as f:
        f.write(README.format(n=len(index), first=sum(1 for e in index if e["first"]), map=first_map))
    if unknown:
        print("thing numbers with no class found:", dict(unknown.most_common(15)))


if __name__ == "__main__":
    main()
