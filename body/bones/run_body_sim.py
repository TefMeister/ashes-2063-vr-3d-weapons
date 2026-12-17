"""The stand-in body on the pretend headset (ASH-053 step 0, part 5): the bones engine through OpenComposite in the
OpenXR Simulator, VR Bench playing the head and the hands, pictures of each pose.

    python run_body_sim.py front     -> the body drawn 2.2 m ahead, facing you (vr_body_preview), five poses
    python run_body_sim.py side      -> the same from its side
    python run_body_sim.py own       -> no preview: your own eyes, looking ahead and down at yourself, + frame times
Pictures and the log go to body/bones/build/sim-<mode>/. Build the pack first (build_body_bones.py).
The engine used is a copy of the pretend-headset engine folder with the bones engine's program and script pack in it
(<ashes_dev>/engine-oc-bones), refreshed from this PC's engine build on every run; the usual folders are not touched.
The route (tools/episode_sim.py's): closes the game by its window; the route crashes on close (known, KNOWN.md).
"""
import ctypes
import ctypes.wintypes
ctypes.windll.user32.SetProcessDPIAware()
import json
import math
import os
import shutil
import subprocess
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS_ASHES = os.path.join(HERE, "..", "..", "tools")


def conf(key, default=""):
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


with open(os.path.expanduser(os.path.join("~", ".claude", "lanes", "active-root.txt")), encoding="utf-8") as f:
    VB = os.path.join(f.read().strip(), "tools", "vrbench")
sys.path.insert(0, VB)
sys.path.insert(0, TOOLS_ASHES)
import gzdrive as g  # noqa: E402
import vb_input as I  # noqa: E402
import vb_settings as S  # noqa: E402
import vb_sim  # noqa: E402

SIM = conf("openxr_sim", r"D:\claude video game stuff\tools\OpenXR-Simulator")
sys.path.insert(0, os.path.join(SIM, "mcp-server"))
import frame_timing  # noqa: E402

DEV = conf("ashes_dev", r"C:\NonSteam\Ashes2063VR-dev")
RES = conf("ashes_res", r"C:\NonSteam\Ashes 2063 VR\Resources")
BUILD_OUT = os.path.expanduser(os.path.join("~", "gzdoomvr-src", "gzdoomvr", "build-ovr1168", "RelWithDebInfo"))
ENGINE = os.path.join(DEV, "engine-oc-bones")
VRBENCH = [sys.executable, os.path.join(VB, "vrbench.py")]
FACE = 90.0          # the level's start faces a wall; the corridor is to the left, so the whole pretend player is turned left
EYE = 1.62

SIM_PACK_ZS = '''version "4.12"
// A TEST helper, never shipped: nothing may hurt or see the pretend player while pictures are taken.
class BodySimHandler : EventHandler
{
	override void WorldTick()
	{
		PlayerPawn p = players[consoleplayer].mo;
		if (p && Level.maptime == 2) p.player.cheats |= CF_NOTARGET | CF_GODMODE;
	}
}
'''


def turned(v, yaw_deg=FACE):
    """A place given as if the player faced -z, turned about the head's spot to where the pretend player faces."""
    a = math.radians(yaw_deg)
    x, y, z = v
    return (x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a))


def hands(right, left, r_ypr=(0, 0, 0), l_ypr=(0, 0, 0), trigger=0.0, squeeze=0.0):
    inp = I.Input().mode(poses="set", buttons="set")
    for hand, pos, ypr in ((S.HAND_RIGHT, right, r_ypr), (S.HAND_LEFT, left, l_ypr)):
        pose = I.pose_from_ypr(turned(pos), ypr[0] + FACE, ypr[1], ypr[2])
        inp.hand(hand, grip=pose, aim=pose, trigger=trigger, squeeze=squeeze)
    I.write(inp)


def head(y=EYE, yaw=0.0, pitch=0.0):
    vb_sim.head(0.0, y, 0.0, yaw + FACE, pitch)


def mirror_shot(h, out_png):
    """The game's own desktop mirror (both eyes) grabbed from the screen: the window is put on top for a moment WITHOUT
    activating it (no keyboard taken), then put back. The simulator gives no picture for an OpenGL game (F-118)."""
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
        p = ctypes.wintypes.DWORD()
        ctypes.windll.user32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid:
            out.append((h, t))
    return out


# name, head (height, yaw, pitch), right hand, left hand, right (yaw, pitch, roll), left, trigger, squeeze
POSES_PREVIEW = [
    ("1-hands-forward", (EYE, 0, 0), (0.20, 1.25, -0.40), (-0.20, 1.25, -0.40), (0, 0, 0), (0, 0, 0), 0, 0),
    ("2-left-up-right-down", (EYE, 0, 0), (0.25, 0.85, -0.10), (-0.30, 1.75, -0.35), (0, -60, 0), (0, 50, 0), 0, 0),
    ("3-fists", (EYE, 0, 0), (0.20, 1.25, -0.40), (-0.20, 1.25, -0.40), (0, 0, 0), (0, 0, 0), 1, 1),
    ("4-crouch", (1.05, 0, 0), (0.20, 0.80, -0.40), (-0.20, 0.80, -0.40), (0, 0, 0), (0, 0, 0), 0, 0),
    ("5-arms-wide", (EYE, 0, 0), (0.65, 1.45, -0.05), (-0.65, 1.45, -0.05), (-80, 0, 0), (80, 0, 0), 0, 0),
]
POSES_OWN = [
    ("1-ahead-hands-up", (EYE, 0, 0), (0.18, 1.35, -0.40), (-0.18, 1.35, -0.40), (0, 0, 0), (0, 0, 0), 0, 0),
    ("2-look-down", (EYE, 0, -65), (0.20, 1.10, -0.35), (-0.20, 1.10, -0.35), (0, 0, 0), (0, 0, 0), 0, 0),
    ("3-look-down-fists", (EYE, 0, -65), (0.20, 1.10, -0.35), (-0.20, 1.10, -0.35), (0, 0, 0), (0, 0, 0), 1, 1),
    ("4-look-at-left-hand", (EYE, 25, -25), (0.20, 1.10, -0.35), (-0.12, 1.40, -0.30), (0, 0, 0), (0, 20, 0), 0, 0),
]


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "front"
    out = os.path.join(HERE, "build", "sim-" + mode)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".png"):
            os.remove(os.path.join(out, f))
    if not os.path.isdir(ENGINE):
        shutil.copytree(os.path.join(DEV, "engine-oc"), ENGINE)
    shutil.copy(os.path.join(BUILD_OUT, "gzdoom.exe"), os.path.join(ENGINE, "gzdoomvr.exe"))
    shutil.copy(os.path.join(BUILD_OUT, "gzdoom.pk3"), os.path.join(ENGINE, "gzdoom.pk3"))
    exe = os.path.join(ENGINE, "gzdoomvr.exe")
    simpack = os.path.join(HERE, "build", "bodysim.pk3")
    with zipfile.ZipFile(simpack, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("zscript.txt", SIM_PACK_ZS)
        z.writestr("mapinfo.txt", 'GameInfo\n{\n\tAddEventHandlers = "BodySimHandler"\n}\n')
    files = [os.path.join(RES, n) for n in ("AshesSAMenu.pk3", "lightmodepatch.pk3", "Ashes2063Enriched2_23.pk3",
                                              "Ashes2063EnrichedFDPatch.pk3")]
    files += [os.path.join(HERE, "build", "body_bones.pk3"), simpack]
    cfg = os.path.join(DEV, "ashes-sim-bodybones.ini")
    if not os.path.exists(cfg):
        shutil.copy(os.path.join(DEV, "ashes-dev-vr.ini"), cfg)
    extra = ["+vr_body_debug", "1"]
    if mode in ("front", "side"):
        extra += ["+vr_body_preview", "2.2", "+vr_body_preview_angle", "180" if mode == "front" else "90"]
    poses = POSES_OWN if mode == "own" else POSES_PREVIEW

    print("bench start:", subprocess.run(VRBENCH + ["start", exe], capture_output=True, text=True).stdout.strip()[-160:])
    p0 = poses[0]
    hands(p0[2], p0[3], p0[4], p0[5], p0[6], p0[7])
    head(*p0[1])
    args = ["-iwad", os.path.join(RES, "freedoom-0.12.1", "freedoom2.wad"), "-file", *files, "-config", cfg,
            "+vr_mode", "10", "+vid_fullscreen", "0", "+win_w", "1280", "+win_h", "720", "+set", "language", "enu",
            "-skill", "3", "+map", "MAP01", "+snd_musicvolume", "0", "+i_pauseinbackground", "0",
            "+vid_activeinbackground", "1", "+use_mouse", "0"] + extra
    env = dict(os.environ, XR_RUNTIME_JSON=os.path.join(SIM, "openxr_simulator.json"))
    log_path = os.path.join(out, "game.log")
    log = open(log_path, "w")
    front_before = ctypes.windll.user32.GetForegroundWindow()
    proc = subprocess.Popen([exe, *args], cwd=ENGINE, stdout=log, stderr=subprocess.STDOUT, env=env)
    result = {"mode": mode}
    try:
        t0 = time.time()
        h = None
        while time.time() - t0 < 180 and proc.poll() is None:
            lv = [w for w in windows_of(proc.pid) if " - " in w[1] and not w[1].startswith("OpenXR Simulator")]
            if lv:
                h = lv[0][0]
                break
            time.sleep(0.5)
        print("level window after %.0f s" % (time.time() - t0), "EXITED" if proc.poll() is not None else "")
        if h:
            if front_before and ctypes.windll.user32.GetForegroundWindow() != front_before:
                g.fg(front_before)                       # the new window took the keyboard: hand it back
            time.sleep(12)
            print("simulator loaded in the game:", vb_sim.loaded_in(proc.pid), flush=True)
            pics = {}
            for name, hd, r, l, rypr, lypr, trig, sq in poses:
                hands(r, l, rypr, lypr, trig, sq)
                head(*hd)
                time.sleep(3.0)                          # the chest catches up with the head, the arms settle
                p = os.path.join(out, name + ".png")
                pics[name] = mirror_shot(h, p)
            result["pictures"] = pics
            print("pictures:", pics)
            if mode == "own":
                hands(poses[0][2], poses[0][3])
                head(EYE, 0, 0)
                s = frame_timing.live_summary({"pid": proc.pid, "seconds": 12})
                keep = {k: s.get(k) for k in ("delivered_fps", "frames", "one_percent_low_fps", "headroom_p50_ms", "error")}
                keep["frame_time_ms"] = s.get("frame_time_ms")
                keep["gpu"] = s.get("gpu")
                result["perf"] = keep
                print("perf:", json.dumps(keep))
    finally:
        if proc.poll() is None:
            g.quit(proc, timeout=40)
        log.close()
        subprocess.run(VRBENCH + ["stop"], capture_output=True, text=True)
        result["exit"] = proc.returncode
        json.dump(result, open(os.path.join(out, "result.json"), "w"), indent=1)
        print("exit", proc.returncode, "(0xC0000005 on close is the route's known crash)" if proc.returncode in (-1073741819, 3221225477) else "")
        n = 0
        for line in open(log_path, encoding="utf-8", errors="replace"):
            low = line.lower()
            if "body:" in low or "script error" in low or "fatal" in low:
                n += 1
                if n <= 6 or n % 40 == 0:
                    print("  LOG:", line.rstrip()[:260])


if __name__ == "__main__":
    main()
