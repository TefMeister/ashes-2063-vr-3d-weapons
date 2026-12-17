"""Cube-world first look: start Ashes flat in a window at MAP01, picture the start room from five views, close it.

    python look.py cubes     -> with world/build/cubeworld_test.pk3 loaded
    python look.py plain     -> the game's own pictures, for comparison
Pictures and the game log go to world/build/look/<cubes|plain>/. The game is closed by its own window close.
The game window is brought to the front only for each picture (an OpenGL window cannot be copied from behind);
the window that was in front before gets the focus back after each one.
"""
import ctypes
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import gzdrive as G  # noqa: E402
from PIL import ImageGrab  # noqa: E402

SOM = os.path.join(os.path.expanduser("~"), "github-backups", "_lanes-next-wt", "plugins", "lanes", "tools",
                   "menu-o-matic", "state_o_matic.py")
STATES = os.path.join(os.path.expanduser("~"), "github-backups", "ai-game-control-profiles", "routes", "ashes-2063",
                      "states.json")
u32 = ctypes.windll.user32


def game_window(pid):
    for h, t in G.all_windows():
        p = ctypes.c_ulong()
        u32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and " - " in t:
            return h, t
    return None, None


def shot(h, path):
    before = u32.GetForegroundWindow()
    G.fg(h)
    time.sleep(0.5)
    r = ctypes.wintypes.RECT()
    u32.GetWindowRect(h, ctypes.byref(r))
    ImageGrab.grab((r.left, r.top, r.right, r.bottom), all_screens=True).save(path)
    if before and before != h:
        G.fg(before)


def shot_bg(h, path):
    """A picture of the game window WITHOUT bringing it to the front (PrintWindow, full content), so whoever is
    typing keeps their keyboard (2026-12-17: the front-and-back way put Tefa's typing into the game's chat line).
    Falls back to shot() when the picture comes back black. Returns "bg" or "front"."""
    from PIL import Image
    g32 = ctypes.windll.gdi32
    r = ctypes.wintypes.RECT()
    u32.GetWindowRect(h, ctypes.byref(r))
    wd, ht = r.right - r.left, r.bottom - r.top
    hdc = u32.GetWindowDC(h)
    mdc = g32.CreateCompatibleDC(hdc)
    bmp = g32.CreateCompatibleBitmap(hdc, wd, ht)
    g32.SelectObject(mdc, bmp)
    ok = u32.PrintWindow(h, mdc, 2)                    # 2 = PW_RENDERFULLCONTENT
    buf = ctypes.create_string_buffer(wd * ht * 4)
    hdr = ctypes.create_string_buffer(40)
    import struct as _s
    hdr.raw = _s.pack("<IiiHHIIiiII", 40, wd, -ht, 1, 32, 0, 0, 0, 0, 0, 0)
    g32.GetDIBits(mdc, bmp, 0, ht, buf, hdr, 0)
    g32.DeleteObject(bmp); g32.DeleteDC(mdc); u32.ReleaseDC(h, hdc)
    im = Image.frombuffer("RGBA", (wd, ht), buf, "raw", "BGRA", 0, 1).convert("RGB")
    if ok and im.resize((32, 18)).getextrema() != ((0, 0), (0, 0), (0, 0)):
        im.save(path)
        return "bg"
    shot(h, path)
    return "front"


def main():
    import ctypes.wintypes  # noqa: F401
    mode = sys.argv[1] if len(sys.argv) > 1 else "cubes"
    out = os.path.join(HERE, "build", "look", mode)
    os.makedirs(out, exist_ok=True)
    log = os.path.join(out, "game.log")
    if os.path.exists(log):
        os.remove(log)
    files = [os.path.join(HERE, "build", "viewtest.pk3")]
    if mode == "cubes":
        files.insert(0, os.path.join(HERE, "build", "cubeworld_test.pk3"))
    if mode == "red":                      # the red shotgun thug (2026-12-01): his pack, the thugs' logic, two posed thugs
        red = r"D:\Ashes 2063\3D blender\enemies 2026-12-01\red"
        files = [os.path.join(red, f) for f in ("red_test.pk3", "thug_logic_test.pk3", "red_view.pk3")]
    if mode == "enemies":                  # every cube enemy in a row (2026-12-11): the face pass, savage and pit fiend
        en = r"D:\Ashes 2063\3D blender\enemies 2026-12-11"
        view = os.path.join(HERE, "build", "enemy_view.pk3")
        import zipfile
        with zipfile.ZipFile(view, "w") as z:
            for f in ("zscript.txt", "mapinfo.txt"):
                z.write(os.path.join(HERE, "..", "enemies", "tools", "enemy_view", f), f)
        files = [os.path.join(en, f) for f in (r"Vulture Thug\thug_test.pk3", r"Vulture Thug - revolver\goon_test.pk3",
                                                r"Vulture Outlaw\red_test.pk3", r"Savage Cannibal\savage_test.pk3",
                                                r"Pitfiend\fiend_test.pk3", "variety_test.pk3")]
        m2 = r"D:\Ashes 2063\3D blender\meshy set 2026-11-27\pk3\ep1"
        files += [os.path.join(m2, f) for f in ("m2_silenced_mp.pk3", "m2_michonne_ultra.pk3", "m2_classic_shotgun.pk3")]
        files += [view]
    if mode == "cylfire":                  # gas cylinders and cube fire (2026-12-13, ASH-030/031): leak and burst views
        view = os.path.join(HERE, "build", "cylfire_view.pk3")
        import zipfile
        with zipfile.ZipFile(view, "w") as z:
            for f in ("zscript.txt", "mapinfo.txt"):
                z.write(os.path.join(HERE, "cylfire_view", f), f)
        files = [os.path.join(HERE, "build", "cubeprops_test.pk3"),
                 r"D:\Ashes 2063\3D blender\cube fire 2026-12-13\cubefire_test.pk3", view]
    if mode == "propvariety":              # more prop looks (2026-12-13, ASH-034): four of each in rows
        view = os.path.join(HERE, "build", "propvariety_view.pk3")
        import zipfile
        with zipfile.ZipFile(view, "w") as z:
            for f in ("zscript.txt", "mapinfo.txt"):
                z.write(os.path.join(HERE, "propvariety_view", f), f)
        files = [os.path.join(HERE, "build", "cubeprops_test.pk3"),
                 r"D:\Ashes 2063\3D blender\cube fire 2026-12-13\cubefire_test.pk3",
                 r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\props_variety_test.pk3", view]
    if mode in ("pickups", "pickups2"):    # Episode 1 pickups in three looks (2026-12-14): three of each in rows
        view = os.path.join(HERE, "build", mode + "_view.pk3")
        import zipfile
        with zipfile.ZipFile(view, "w") as z:
            for f in ("zscript.txt", "mapinfo.txt"):
                z.write(os.path.join(HERE, mode + "_view", f), f)
        files = [os.path.join(HERE, "build", "cubeprops_test.pk3"),
                 r"D:\Ashes 2063\3D blender\cube fire 2026-12-13\cubefire_test.pk3",
                 r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\props_variety_test.pk3", view]
    if mode == "chunks":                   # cylinder and cardboard pieces (2026-12-13): boxes break, then cylinders burst
        view = os.path.join(HERE, "build", "chunks_view.pk3")
        import zipfile
        with zipfile.ZipFile(view, "w") as z:
            for f in ("zscript.txt", "mapinfo.txt"):
                z.write(os.path.join(HERE, "chunks_view", f), f)
        files = [os.path.join(HERE, "build", "cubeprops_test.pk3"),
                 r"D:\Ashes 2063\3D blender\cube fire 2026-12-13\cubefire_test.pk3",
                 r"D:\Ashes 2063\3D blender\trellis props 2026-12-13\props_variety_test.pk3", view]
    if mode == "allprops":                 # every cube prop in a row down the first corridor (2026-12-01)
        files = [os.path.join(HERE, "build", f) for f in ("cubeprops_test.pk3", "propall.pk3")]
    if mode in ("props", "props_plain"):   # cube props (2026-12-01): three .45 boxes put in front of the player
        files = [os.path.join(HERE, "build", "proptest.pk3")]
        if mode == "props":
            files.insert(0, os.path.join(HERE, "build", "cubeprops_test.pk3"))
    # keep running behind other windows: the flat test settings pause the game in the background
    # (i_pauseinbackground=true), and the helper's views then never came (2026-12-11, the enemies look)
    proc = G.launch(extra_files=files, extra_args=("+snd_musicvolume", "0", "+logfile", log,
                                                   "+i_pauseinbackground", "0", "+vid_activeinbackground", "1"))
    h = None
    for _ in range(90):
        time.sleep(1)
        h, title = game_window(proc.pid)
        if h or proc.poll() is not None:
            break
    if not h:
        print("NO LEVEL WINDOW; exit code", proc.poll())
        G.quit(proc)
        return 1
    print("window:", title)
    seen = set()
    VIEWS = {"enemies": 7, "cylfire": 10, "propvariety": 3, "chunks": 8, "pickups": 4, "pickups2": 4}.get(mode, 5)
    t0 = time.time()
    verdict_done = False
    while time.time() - t0 < 90 and len(seen) < VIEWS:
        time.sleep(0.25)
        text = open(log, encoding="latin-1", errors="replace").read() if os.path.exists(log) else ""
        if not verdict_done and "cubeview: 0" in text:
            v = subprocess.run([sys.executable, SOM, "watch", title, "--seconds", "1", "--states", STATES],
                               capture_output=True, text=True, cwd=os.path.dirname(SOM))
            print("state-o-matic:", (v.stdout.strip().splitlines() or ["(nothing)"])[-1][:300])
            verdict_done = True
        for n in range(VIEWS):
            if n not in seen and f"cubeview: {n}" in text:
                time.sleep(0.6)
                p = os.path.join(out, f"view{n}.png")
                shot(h, p)
                seen.add(n)
                print("shot", p)
    rc = G.quit(proc)
    print("closed, exit code", rc)
    text = open(log, encoding="latin-1", errors="replace").read()
    for line in text.splitlines():
        low = line.lower()
        if ("adding" in low and ".pk3" in low) or "error" in low or "gvr" in low[:40] or "cylinder" in low or "chunk" in low or low.startswith("box ") or low.startswith("junk ") or "warning" in low or low.startswith("prop "):
            print("log:", line[:200])


if __name__ == "__main__":
    sys.exit(main())
