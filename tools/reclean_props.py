"""Rebuild earlier cube props with the clean-up (Tefa 2026-12-15: "remove all the loose cubes around models, new and
previous ones too, and fill in any holes and cavities that shouldn't be there, based on the reference image").
For every cubes/<name>.recipe.json made by cube_prop.py under the given folders: the same cube_prop.py run (same 3D
model, length, paint picture and options) with kit/cube_clean.py on, into a sibling folder "cubes clean 2026-12-15",
so the original stays as it is and the two can be compared before any game pack changes.
Usage: python reclean_props.py <folder> [<folder> ...]      (searched below each folder)
Writes "clean report.txt" in each output folder: the clean-up's line per prop."""
import os, sys, json, subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
OUTNAME = "cubes clean 2026-12-15"

jobs = []
for root in sys.argv[1:]:
    for d, _, fs in os.walk(root):
        if os.path.basename(d) != "cubes":
            continue
        for f in fs:
            if f.endswith(".recipe.json"):
                r = json.load(open(os.path.join(d, f), encoding="utf-8"))
                if "cube_prop" in str(r.get("made_by", "")) and r.get("from_file") and os.path.exists(r["from_file"]):
                    jobs.append((d, f[:-len(".recipe.json")], r))
print(len(jobs), "props to rebuild", flush=True)
for d, name, r in jobs:
    out = os.path.join(os.path.dirname(d), OUTNAME)
    os.makedirs(out, exist_ok=True)
    if os.path.exists(os.path.join(out, name + ".md3")):
        print("SKIP", name, flush=True); continue
    opts = sum([[k, str(v)] for k, v in (r.get("options") or {}).items()], [])
    cmd = [BLENDER, "-b", "--factory-startup", "--python", os.path.join(REPO, "world", "cube_prop.py"), "--",
           r["from_file"], out, name, str(r["length"]), "--preview"] + (["--paint", r["paint"]] if r.get("paint") else []) + opts
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    line = [l for l in p.stdout.splitlines() if l.startswith("cube_clean")]
    msg = line[0] if line else "FAILED " + p.stdout[-400:] + p.stderr[-300:]
    with open(os.path.join(out, "clean report.txt"), "a", encoding="utf-8") as f:
        f.write(msg + "\n")
    rec = dict(r); rec["made_by"] = "Voxel CubeKit (cube_prop.py, clean-up 2026-12-15)"
    rec["remade_from"] = os.path.join(d, name + ".md3")
    if line:
        json.dump(rec, open(os.path.join(out, name + ".recipe.json"), "w", encoding="utf-8"), indent=1)
    print(name, msg, flush=True)
# no asset ID scan here: the overnight queue runs scans too, and two at once would race on ASSET_IDS.tsv;
# run "python tools/asset_ids.py scan" when the queue is quiet
