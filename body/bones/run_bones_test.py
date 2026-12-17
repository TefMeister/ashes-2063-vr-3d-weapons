"""Bone test runner (ASH-053): start Ashes flat in a window with the bone test pack, take 12 pictures 1/3 s apart, close it.

    python run_bones_test.py stock            -> the installed engine (gzdoomvr-tefa), unchanged
    python run_bones_test.py hook             -> the bones engine (gzdoomvr-bones) + the scripted finger
Pictures and the log go to body/bones/build/run-<mode>/. The game is closed by its own window close.
"""
import ctypes
import ctypes.wintypes
import os
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import gzdrive as G  # noqa: E402
import look as L  # noqa: E402


def pack(name, folder, models=True):
    out = os.path.join(HERE, "build", name)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in os.listdir(os.path.join(HERE, folder)):
            z.write(os.path.join(HERE, folder, f), f)
        if models:
            for f in ("finger.iqm", "finger.png"):
                z.write(os.path.join(HERE, "build", f), "models/bonetest/" + f)
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "stock"
    out = os.path.join(HERE, "build", "run-" + mode)
    os.makedirs(out, exist_ok=True)
    log = os.path.join(out, "game.log")
    if os.path.exists(log):
        os.remove(log)
    files = [pack("bones_stock.pk3", "pack_stock")]
    if os.environ.get("BONES_WITH_PROPS"):
        files.insert(0, os.path.join(HERE, "..", "..", "world", "build", "cubeprops_test.pk3"))
    engine = "gzdoomvr-tefa"
    if mode == "body":                      # the stand-in body as a statue (build_body_bones.py first)
        files = [os.path.join(HERE, "build", "body_bones.pk3"), pack("bodyview.pk3", "pack_bodyview", models=False)]
        engine = "gzdoomvr-bones"
    if mode == "hook":
        files.append(pack("bones_hook.pk3", "pack_hook", models=False))
        engine = "gzdoomvr-bones"
    u32 = ctypes.windll.user32
    front_before = u32.GetForegroundWindow()
    proc = G.launch(extra_files=files, engine=engine,
                    extra_args=("+snd_musicvolume", "0", "+logfile", log, "+i_pauseinbackground", "0",
                                "+vid_activeinbackground", "1", "+use_mouse", "0"))
    h = None
    for _ in range(90):
        time.sleep(1)
        h, title = L.game_window(proc.pid)
        if h or proc.poll() is not None:
            break
    if not h:
        print("NO LEVEL WINDOW; exit code", proc.poll())
        G.quit(proc)
        return 1
    print("window:", title)
    if front_before and u32.GetForegroundWindow() == h:      # the new window took the keyboard: hand it back
        G.fg(front_before)
    seen = set()
    how = set()
    t0 = time.time()
    while time.time() - t0 < 60 and len(seen) < 12:
        time.sleep(0.05)
        text = open(log, encoding="latin-1", errors="replace").read() if os.path.exists(log) else ""
        for n in range(12):
            if n not in seen and f"boneview: {n}\n" in text:
                p = os.path.join(out, f"view{n:02d}.png")
                how.add(L.shot_bg(h, p))
                seen.add(n)
    print("pictures:", len(seen), "taken", "/".join(sorted(how)))
    rc = G.quit(proc)
    print("closed, exit code", rc)
    for line in open(log, encoding="latin-1", errors="replace").read().splitlines():
        low = line.lower()
        if "bonetest" in low or "bodyview" in low or "error" in low or "warning" in low or "bones" in low or "iqm" in low:
            print("log:", line[:200])


if __name__ == "__main__":
    sys.exit(main())
