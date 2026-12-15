"""Any Ashes episode (or test set) on the pretend headset: our GZDoom VR build through OpenComposite in the OpenXR
Simulator, VR Bench holding the hands, a two-eye picture looking ahead, left and right, and the frame times
(2026-12-15: Tefa, on Ashes Nomad and Ashes Blackwater: "just to make sure they actually work in vr"; and the
frame-rate cost of the huge cube enemies "on the pretend headset"). The route is vr_probe.py's (KNOWN.md, Headset).

    python episode_sim.py <out folder> --map MAP01 --files <pk3> [<pk3> ...] [--wait 25] [--perf 20]
                          [--label <name>] [--cmd "+give pumpaction +use pumpaction"]
A pk3 named without a folder is taken from the game's Resources (lanes.conf ashes_res). Music is off (+snd_musicvolume 0).
Prints: the level window's title, whether the simulator runtime is in the game, the pictures, and the frame-time
summary (delivered fps, frame time p50/p99, share over the 90 Hz budget). Closes the game by its window (the
simulator route crashes on close, exit 0xC0000005: expected, KNOWN.md).
Each episode keeps its own config copy (<ashes_dev>/ashes-sim-<label>.ini), so one run's settings never leak into another.
"""
import argparse
import ctypes
import ctypes.wintypes
ctypes.windll.user32.SetProcessDPIAware()
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def conf(key, default=""):
    """`key = value` from this PC's lanes.conf"""
    import re
    path = os.environ.get("LANES_CONFIG") or os.path.expanduser(os.path.join("~", ".claude", "lanes.conf"))
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                m = re.match(r"^\s*" + re.escape(key) + r"\s*=\s*(.*?)\s*(?:\s#.*)?$", line.rstrip("\r\n"))
                if m:
                    return m.group(1).strip().strip('"')
    except OSError:
        pass
    return default


def lanes_root():
    """the Lanes this PC runs (active-root.txt)"""
    with open(os.path.expanduser(os.path.join("~", ".claude", "lanes", "active-root.txt")), encoding="utf-8") as f:
        return f.read().strip()


TOOLS = os.path.join(lanes_root(), "tools", "vrbench")
sys.path.insert(0, TOOLS)
sys.path.insert(0, HERE)
import gzdrive as g  # noqa: E402
import vb_input as I  # noqa: E402
import vb_settings as S  # noqa: E402
import vb_sim  # noqa: E402

SIM = conf("openxr_sim", r"D:\claude video game stuff\tools\OpenXR-Simulator")
sys.path.insert(0, os.path.join(SIM, "mcp-server"))
import frame_timing  # noqa: E402

DEV = conf("ashes_dev", r"C:\NonSteam\Ashes2063VR-dev")
RES = conf("ashes_res", r"C:\NonSteam\Ashes 2063 VR\Resources")
EXE = os.path.join(DEV, "engine-oc", "gzdoomvr.exe")
SIM_JSON = os.path.join(SIM, "openxr_simulator.json")
VRBENCH = [sys.executable, os.path.join(TOOLS, "vrbench.py")]
EYE_Y = 1.6                              # standing eye height, metres
LOOK_YAW = 35                            # degrees left and right for the side pictures
HAND_R, HAND_L = (0.18, 1.30, -0.35), (-0.18, 1.30, -0.35)

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--map", required=True)
ap.add_argument("--files", nargs="+", required=True)
ap.add_argument("--wait", type=float, default=25)
ap.add_argument("--perf", type=float, default=20)
ap.add_argument("--label", default="run")
ap.add_argument("--cmd", default="")
ap.add_argument("--flat", action="store_true", help="the plain engine, no headset: is a fault VR's or the episode's own?")
ap.add_argument("--hold", type=float, default=0, help="seconds to keep the game up after the measures (pictures by hand)")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)


def mirror_shot(h, out_png):
    """The game's own desktop mirror (both eyes side by side) grabbed from the screen: the window is put on top for a
    moment WITHOUT activating it (no keyboard focus taken), then put back. The simulator gives no picture for an
    OpenGL game (FAULTS F-118: 'OpenGL preview: Failed to create RTV'), and PrintWindow gives black for it."""
    from PIL import ImageGrab
    u32 = ctypes.windll.user32
    flags = 0x0001 | 0x0002 | 0x0010                    # no size, no move, no activate
    u32.SetWindowPos(h, ctypes.wintypes.HWND(-1), 0, 0, 0, 0, flags)
    time.sleep(0.6)
    r = ctypes.wintypes.RECT(); u32.GetClientRect(h, ctypes.byref(r))
    pt = ctypes.wintypes.POINT(0, 0); u32.ClientToScreen(h, ctypes.byref(pt))
    img = ImageGrab.grab(bbox=(pt.x, pt.y, pt.x + r.right, pt.y + r.bottom), all_screens=True)
    u32.SetWindowPos(h, ctypes.wintypes.HWND(-2), 0, 0, 0, 0, flags)
    img.save(out_png)
    return img.size[0] > 100


def windows_of(pid):
    out = []
    for h, t in g.all_windows():
        got = ctypes.wintypes.DWORD()
        g.u32.GetWindowThreadProcessId(h, ctypes.byref(got))
        if got.value == pid:
            out.append((h, t))
    return out


if a.flat:
    EXE = os.path.join(DEV, "engine", "gzdoomvr.exe")
cfg = os.path.join(DEV, "ashes-sim-%s.ini" % a.label)
if not os.path.exists(cfg):
    shutil.copy(os.path.join(DEV, "ashes-dev-vr.ini"), cfg)
files = [f if os.path.dirname(f) else os.path.join(RES, f) for f in a.files]
for f in files:
    assert os.path.exists(f), "missing: " + f
print("bench start:", subprocess.run(VRBENCH + ["start", EXE], capture_output=True, text=True).stdout.strip()[-200:])
inp = I.Input().mode(poses="set", buttons="pass")
inp.hand(S.HAND_RIGHT, grip=I.pose_from_ypr(HAND_R, 0, 0, 0), aim=I.pose_from_ypr(HAND_R, 0, 0, 0))
inp.hand(S.HAND_LEFT, grip=I.pose_from_ypr(HAND_L, 0, 0, 0), aim=I.pose_from_ypr(HAND_L, 0, 0, 0))
I.write(inp)
vb_sim.head(0.0, EYE_Y, 0.0, 0, 0)
args = ["-iwad", os.path.join(RES, "freedoom-0.12.1", "freedoom2.wad"), "-file", *files, "-config", cfg,
        "+vr_mode", "0" if a.flat else "10", "+vid_fullscreen", "0", "+win_w", "1280", "+win_h", "720", "+set", "language", "enu",
        *([] if a.map == "none" else ["-skill", "3", "+map", a.map]), "+snd_musicvolume", "0", "+i_pauseinbackground", "0",
        "+vid_activeinbackground", "1"] + a.cmd.split()
env = dict(os.environ, XR_RUNTIME_JSON=SIM_JSON)
log_path = os.path.join(a.out, "game.log")
log = open(log_path, "w")
proc = subprocess.Popen([EXE, *args], cwd=os.path.dirname(EXE), stdout=log, stderr=subprocess.STDOUT, env=env)
result = {"label": a.label, "map": a.map, "files": [os.path.basename(f) for f in files]}
try:
    t0 = time.time()
    h = None
    while time.time() - t0 < 180 and proc.poll() is None:
        # the game's level window ("<map> - <game>"); the simulator's preview lives in the same process
        lv = [w for w in windows_of(proc.pid) if " - " in w[1] and not w[1].startswith("OpenXR Simulator")]
        if lv:
            h, result["title"] = lv[0]
            break
        time.sleep(0.5)
    result["level_window_s"] = round(time.time() - t0) if h else None
    print("level window:", result.get("title"), "after %.0f s" % (time.time() - t0),
          "EXITED" if proc.poll() is not None else "")
    if h:
        time.sleep(a.wait)
        result["simulator_in_game"] = None if a.flat else vb_sim.loaded_in(proc.pid)
        print("simulator loaded in the game:", result["simulator_in_game"], flush=True)
        pics = {}
        for name, yaw in (("ahead", 0), ("left", LOOK_YAW), ("right", -LOOK_YAW), ("ahead2", 0)):
            vb_sim.head(0.0, EYE_Y, 0.0, yaw, 0)
            time.sleep(2.0)
            p = os.path.join(a.out, "vr_%s.png" % name)
            pics[name] = (not a.flat and vb_sim.screenshot(p, timeout_s=6)) or ("mirror" if mirror_shot(h, p) else False)
        result["pictures"] = pics
        print("pictures:", pics)
        if a.perf > 0 and not a.flat:
            vb_sim.head(0.0, EYE_Y, 0.0, 0, 0)
            s = frame_timing.live_summary({"pid": proc.pid, "seconds": a.perf})
            keep = {k: s.get(k) for k in ("delivered_fps", "frames", "seconds", "one_percent_low_fps", "hitches",
                                          "headroom_p50_ms")}
            keep["frame_time_ms"] = s.get("frame_time_ms")
            keep["over_budget"] = s.get("over_budget")
            keep["gpu"] = s.get("gpu")
            keep["error"] = s.get("error")
            result["perf"] = keep
            json.dump(s, open(os.path.join(a.out, "perf_full.json"), "w"), indent=1)
            print("perf:", json.dumps(keep))
    if a.hold > 0:
        print("holding the game for", a.hold, "s; pid", proc.pid, flush=True)
        t1 = time.time()
        while time.time() - t1 < a.hold and proc.poll() is None:
            if os.path.exists(os.path.join(a.out, "release.flag")):
                break
            time.sleep(1)
finally:
    if proc.poll() is None:
        g.quit(proc, timeout=40)     # closes the window; never types
    log.close()
    subprocess.run(VRBENCH + ["stop"], capture_output=True, text=True)
    result["exit"] = proc.returncode
    errs = []
    for line in open(log_path, encoding="utf-8", errors="replace"):
        low = line.lower()
        if any(k in low for k in ("error", "fatal", "openvr", "openxr", "version", "script error", "unknown")):
            errs.append(line.rstrip()[:200])
    result["log_lines"] = errs[:60]
    json.dump(result, open(os.path.join(a.out, "result.json"), "w"), indent=1)
    print("exit", proc.returncode, "(0xC0000005 on close is the route's known crash)" if proc.returncode in (-1073741819, 3221225477) else "")
    for l in errs[:25]:
        print("  LOG:", l)
