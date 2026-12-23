"""The picked pictures become 3D masters with TRELLIS.2 on this PC (2026-12-23). Guns only: Meshy refuses them.

    python ep1_models.py "<work folder>" [gun ...] [--tries 3] [--detail 1536_cascade] [--faces 1000000]

Reads <work folder>/picks.json ({gun: picture, relative to the work folder}; or {gun: {"front": .., "back": .., "left": ..}},
then views_to_3d.py builds it from all of them; "options": ["--side", "0.5"] goes along to it). Per gun: cut_out.png (BiRefNet), then
models/<gun>/try1.glb ... each made in its OWN process (that is what gives the memory back), the model check, and
models/<gun>_views.png with every try from six sides. Tries already there are kept. The pick is made by eye with
ep1_keep.py. Memory is read every second: under LOW_GB the try is stopped and the run ends with a plain line. Never beside
the picture maker."""
import json
import os
import subprocess
import sys
import time
import urllib.request

import ep1_pictures as P

TRELLIS = os.path.join("D:" + os.sep, "TRELLIS2")
PY = os.path.join(TRELLIS, "venv", "Scripts", "python.exe")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
LOW_GB = (2.5, 5.0)                 # stop under this much free memory / free memory with the page file
START_GB = (15.0, 18.0)             # one model needs about 13 GB
TRY_TIMEOUT_S = 600
HERE = os.path.dirname(os.path.abspath(__file__))


def views_of(pick):
    return {v: p for v, p in pick.items() if v != "options"} if isinstance(pick, dict) else {"front": pick}


def cut_name(view):
    return "cut_out.png" if view == "front" else "cut_%s.png" % view


def guarded(cmd, cwd, log, what):
    """Run one maker, watching the memory; returns the seconds it took."""
    t0, low = time.time(), [99.0, 99.0]
    with open(log, "w", encoding="utf-8", errors="replace") as f:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
        while p.poll() is None:
            m = P.free_gb()
            low = [min(a, b) for a, b in zip(low, m)]
            slow = time.time() - t0 > TRY_TIMEOUT_S
            if m[0] < LOW_GB[0] or m[1] < LOW_GB[1] or slow:
                p.kill()
                p.wait()
                raise SystemExit("STOPPED %s: %s" % (what, "over %d s" % TRY_TIMEOUT_S if slow else
                                                     "memory down to %.1f GB (%.1f with the page file)" % m))
            time.sleep(1)
    return time.time() - t0, low, p.returncode


def main():
    args, opt = sys.argv[1:], {"--tries": "3", "--detail": "1536_cascade", "--faces": "1000000"}
    for k in opt:
        if k in args:
            i = args.index(k)
            opt[k] = args[i + 1]
            del args[i:i + 2]
    out, names, t0 = args[0], args[1:], time.time()
    try:
        urllib.request.urlopen(P.HOST + "/system_stats", timeout=2)
        raise SystemExit("STOPPED: the picture maker is still running; close it first")
    except OSError:
        pass
    picks = json.load(open(os.path.join(out, "picks.json"), encoding="utf-8"))
    names = names or list(picks)
    pairs = []
    for g in names:
        os.makedirs(os.path.join(out, "models", g), exist_ok=True)
        for v, pic in views_of(picks[g]).items():
            cut = os.path.join(out, "models", g, cut_name(v))
            if not os.path.exists(cut):
                pairs += [os.path.join(out, pic), cut]
    if pairs:
        s, low, rc = guarded([PY, os.path.join(P.TOOLS, "cutout_birefnet.py")] + pairs, HERE,
                             os.path.join(out, "models", "cut_outs.log"), "the cut-outs")
        print("CUT %d pictures in %.0f s%s" % (len(pairs) // 2, s, "" if rc == 0 else " FAILED, see cut_outs.log"), flush=True)
        if rc:
            raise SystemExit(1)
    for g in names:
        folder, made = os.path.join(out, "models", g), []
        for n in range(1, int(opt["--tries"]) + 1):
            dst = os.path.join(folder, "try%d.glb" % n)
            if not os.path.exists(dst):
                f = P.free_gb()
                if f[0] < START_GB[0] or f[1] < START_GB[1]:
                    raise SystemExit("STOPPED before %s try %d: only %.1f GB free (%.1f with the page file)" % ((g, n) + f))
                part = os.path.join(folder, "part%d.glb" % n)
                cmd = [os.path.join(TRELLIS, "trellis2_direct.py"), os.path.join(folder, "cut_out.png"), part, str(n),
                       opt["--faces"], opt["--detail"]]
                if isinstance(picks[g], dict):
                    cmd = [os.path.join(HERE, "views_to_3d.py"), part, str(n)] + [
                        "%s=%s" % (v, os.path.join(folder, cut_name(v))) for v in views_of(picks[g])] + [
                        "--faces", opt["--faces"], "--detail", opt["--detail"]] + picks[g].get("options", [])
                s, low, rc = guarded([PY, "-u"] + cmd, os.path.join(TRELLIS, "ComfyUI"),
                                     os.path.join(folder, "try%d.log" % n), "%s try %d" % (g, n))
                if rc or not os.path.exists(part):
                    print("FAILED %s try %d, see its log" % (g, n), flush=True)
                    continue
                os.replace(part, dst)
                print("MADE %s try %d in %.0f s, least free %.1f GB" % (g, n, s, low[0]), flush=True)
            made.append(dst)
        if not made:
            continue
        kind = P.picture_specs.GUNS.get(g, {"kind": "person"})["kind"]      # not a gun: the Scavenger
        kind = {"side": "prop"}.get(kind, kind)
        r = subprocess.run([PY, os.path.join(P.TOOLS, "model_check.py"), kind] + made, capture_output=True, text=True)
        for ln in r.stdout.splitlines():
            print("CHECK", g, ln.replace(folder + os.sep, ""), flush=True)
        subprocess.run([BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, "model_views.py"), "--",
                        os.path.join(out, "models", g + "_views.png")] + made, capture_output=True)
        print("VIEWS", g, flush=True)
    print("ALL DONE in %.0f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
