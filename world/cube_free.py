"""Every matched free model (free_models.json) and every finished Meshy prop in cubes, and the game's model list for them.

    python cube_free.py build [<n> ...]     cube each match (all, or these folder numbers) with cube_prop.py in Blender
    python cube_free.py pack                write modeldef.cubeprops.txt for every built prop and build/cubeprops_test.pk3
2026-12-01, Tefa: "did you do all the other ones you got for free? i mean in blender and cubekit".

Size: each thing is built at the size the game draws its sprite (picture pixels times the actor's scale, from the
thing's prompt.txt), and the model list undoes the actor's scale. Frames: every picture of the thing's sprite in its
Spawn state gets the model (a death or break state keeps the game's own pictures).
Left out on purpose: 51 burning drum (its flames are part of the sprite; a model would put the fire out).
"""
import json
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.join(os.path.expanduser("~"), "Desktop", "Ashes Meshy refs")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
OUT = os.path.join(HERE, "build", "props")
PK3 = r"C:\NonSteam\Ashes 2063 VR\Resources\Ashes2063Enriched2_23.pk3"
SKIP = {51: "the flames are part of its sprite", 64: "the free model is one tyre; the pile needs several stacked"}
SETS = {19, 20, 27, 36}             # the free model is a set; one piece of it (cube_prop --largest)
MESHY = {10: "ammo45"}
# built but left out of the pack: the piece taken from the set is the wrong one (white bottle, a juice carton)
NOT_PACKED = {19: "white bottle, the game's is green", 20: "white bottle", 36: "a juice carton, not a can"}
EXTRA = {13: ["--up", "y"], 20: ["--up", "y"]}   # the tyre lies flat in the game (the free model stands on its edge)          # Tefa's Meshy props already built by hand (folder number: model name)


def folder(n):
    hits = [d for d in os.listdir(REFS) if d.startswith(f"{int(n):03d} ")]
    return os.path.join(REFS, hits[0])


def facts(n):
    t = open(os.path.join(folder(n), "prompt.txt"), encoding="utf-8").read()
    m = re.search(r"\((\d+) x (\d+) picture pixels at scale ([\d.]+)\)", t)
    w, h, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return dict(length=max(w, h) * s, scale=s)


def entry(n):
    return next(e for e in json.load(open(os.path.join(REFS, "index.json"), encoding="utf-8")) if e["n"] == int(n))


def spawn_letters(classes, sprite):
    """The letters of this sprite each class shows while it stands (its Spawn state, up to the next state label)."""
    import thing_refs as T      # noqa: E402  (tools/)
    gz = zipfile.ZipFile(PK3)
    ez = zipfile.ZipFile(os.path.join(os.path.dirname(os.path.dirname(PK3)), "gzdoomvr", "gzdoom.pk3"))
    table = T.class_table(gz, ez)
    letters = set()
    for cls in classes:
        c = cls.lower()
        seen = set()
        while c in table and c not in seen:
            seen.add(c)
            block = table[c]["block"]
            m = re.search(r"(?im)^\s*spawn:\s*$", block)
            if m:
                for ln in block[m.end():].splitlines():
                    if re.match(r"^\s*[\w.]+:\s*$", ln) or re.match(r"(?i)^\s*(stop|goto)\b", ln.strip() + " "):
                        if letters:
                            break
                    f = re.match(r'^\s*"?(\w{4})"?\s+"?([A-Z\[\]\\#]+)"?\s', ln + " ")
                    if f and f.group(1).upper() == sprite:
                        letters |= set(f.group(2).upper())
                if letters:
                    break
            c = table[c]["parent"]
    return sorted(letters) or [None]


def build(numbers):
    os.makedirs(OUT, exist_ok=True)
    matches = json.load(open(os.path.join(HERE, "free_models.json"), encoding="utf-8"))["matches"]
    for m in matches:
        n = m["n"]
        if numbers and n not in numbers:
            continue
        if n in SKIP:
            print(f"{n}: skipped ({SKIP[n]})")
            continue
        src = os.path.join(folder(n), "free_" + m["id"])
        gl = next((os.path.join(src, f) for f in os.listdir(src) if f.endswith(".gltf")), None)
        if not gl:
            print(f"{n}: no glTF in {src}")
            continue
        name = "free_%03d" % n
        cmd = [BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, "cube_prop.py"), "--", gl, OUT, name,
               "%.2f" % facts(n)["length"], "--preview"] + (["--largest"] if n in SETS else []) + EXTRA.get(n, [])
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
        line = [ln for ln in r.stdout.splitlines() if "cubes by size" in ln]
        err = [ln for ln in (r.stdout + r.stderr).splitlines() if "Error" in ln or "Traceback" in ln]
        print(f"{n} {m['thing']}: " + (line[0].split(": ", 1)[1] if line else "FAILED " + " | ".join(err[-3:])))


def pack():
    built = {}
    for n, model in MESHY.items():
        built[n] = model
    for f in os.listdir(OUT):
        mm = re.match(r"free_(\d{3})\.md3$", f)
        if mm and int(mm.group(1)) not in NOT_PACKED:
            built[int(mm.group(1))] = f[:-4]
    lines = ["// Cube props (2026-12-01): the game's own things drawn as cube models instead of their sprites.",
             "// Generated by world/cube_free.py. Each Scale undoes the actor's own scale (the engine multiplies by it)."]
    with zipfile.ZipFile(os.path.join(HERE, "build", "cubeprops_test.pk3"), "w", zipfile.ZIP_DEFLATED) as z:
        for n, model in sorted(built.items()):
            e = entry(n)
            spr, _ = e["sprite"].split()
            k = 1.0 / facts(n)["scale"]
            letters = spawn_letters(e["classes"], spr)
            for cls in e["classes"]:
                lines += ["", f"// {n:03d} {e['name']}", f"Model {cls}", "{", '\tPath "models/ashes2063/cubeworld"',
                          f'\tModel 0 "{model}.md3"', f'\tSkin 0 "{model}_skin.png"', f"\tScale {k:g} {k:g} {k:g}"]
                lines += [f"\tFrameIndex {spr} {L} 0 0" for L in letters if L] + ["}"]
            for ext in (".md3", "_skin.png"):
                z.write(os.path.join(OUT, model + ext), "models/ashes2063/cubeworld/" + model + ext)
        text = "\n".join(lines) + "\n"
        z.writestr("modeldef.cubeprops.txt", text)
    open(os.path.join(HERE, "modeldef.cubeprops.txt"), "w", encoding="utf-8", newline="\n").write(text)
    print(f"packed {len(built)} props:", ", ".join(f"{n:03d}" for n in sorted(built)))


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(HERE, "..", "tools"))
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "build":
        build({int(x) for x in a[1:]})
    elif a[0] == "pack":
        pack()
