"""The QuestZDoom whole-body pack on the pretend headset (ASH-064): our engine with the QuestZDoom names in it, through
OpenComposite in the OpenXR Simulator, VR Bench playing the head and the hands, pictures of each pose.

    python run_avatar_sim.py body    -> the body alone (QuestAvatar_body_fit.pk3)
    python run_avatar_sim.py full    -> the body with its holster rig (QuestAvatar_full_fit.pk3)
The fitted packs are made by fit_pack.py and stay on this PC (lanes.conf key quest_avatar_fit, else the default
below); nothing of the pack is in this repo. Pictures and the log go to body/quest-avatar/build/sim-<mode>/.
The engine used is a copy of the pretend-headset engine folder (<ashes_dev>/engine-oc-quest), refreshed from this
PC's engine build on every run. The game is closed by its window (the route's known crash on close, KNOWN.md).
"""
import ctypes
import ctypes.wintypes
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bones"))
import run_body_sim as B  # noqa: E402  (the pretend player, the picture taker, the settings reader)

FIT = B.conf("quest_avatar_fit", r"D:\Ashes 2063\reference\quest-avatar-fit")
ENGINE = os.path.join(B.DEV, "engine-oc-quest")
EYE = B.EYE

SIM_PACK_ZS = '''version "4.12"
// A TEST helper, never shipped: nothing may hurt or see the pretend player while pictures are taken.
class AvatarSimHandler : EventHandler
{
	override void WorldTick()
	{
		PlayerPawn p = players[consoleplayer].mo;
		if (p && Level.maptime == 2) p.player.cheats |= CF_NOTARGET | CF_GODMODE;
	}
}
'''

# name, head (height, yaw, pitch), right hand, left hand, right (yaw, pitch, roll), left, trigger, squeeze
POSES = [
    ("1-ahead-hands-up", (EYE, 0, 0), (0.18, 1.35, -0.40), (-0.18, 1.35, -0.40), (0, 0, 0), (0, 0, 0), 0, 0),
    ("2-look-down", (EYE, 0, -65), (0.20, 1.10, -0.35), (-0.20, 1.10, -0.35), (0, 0, 0), (0, 0, 0), 0, 0),
    ("3-look-down-fists", (EYE, 0, -65), (0.20, 1.10, -0.35), (-0.20, 1.10, -0.35), (0, 0, 0), (0, 0, 0), 1, 1),
    ("4-look-at-left-hand", (EYE, 25, -25), (0.20, 1.10, -0.35), (-0.12, 1.40, -0.30), (0, 0, 0), (0, 20, 0), 0, 0),
    ("5-look-at-right-hand", (EYE, -25, -25), (0.12, 1.40, -0.30), (-0.20, 1.10, -0.35), (0, 20, 0), (0, 0, 0), 0, 0),
    ("6-hands-rolled", (EYE, 0, -30), (0.20, 1.20, -0.40), (-0.20, 1.20, -0.40), (0, 0, 90), (0, 0, -90), 0, 0),
    ("7-crouch-look-down", (1.05, 0, -55), (0.20, 0.70, -0.35), (-0.20, 0.70, -0.35), (0, 0, 0), (0, 0, 0), 0, 0),
    ("8-arms-wide", (EYE, 0, -20), (0.60, 1.40, -0.15), (-0.60, 1.40, -0.15), (-60, 0, 0), (60, 0, 0), 0, 0),
]

WATCH = ("rsq", "script error", "script warning", "fatal", "unknown", "error", "could not", "cannot", "not found",
         "execution could not continue")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "body"
    pack = os.path.join(FIT, "QuestAvatar_%s_fit.pk3" % mode)
    if not os.path.exists(pack):
        sys.exit("no fitted pack: " + pack + " (make it with fit_pack.py)")
    out = os.path.join(HERE, "build", "sim-" + mode)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".png"):
            os.remove(os.path.join(out, f))
    if not os.path.isdir(ENGINE):
        shutil.copytree(os.path.join(B.DEV, "engine-oc"), ENGINE)
    shutil.copy(os.path.join(B.BUILD_OUT, "gzdoom.exe"), os.path.join(ENGINE, "gzdoomvr.exe"))
    shutil.copy(os.path.join(B.BUILD_OUT, "gzdoom.pk3"), os.path.join(ENGINE, "gzdoom.pk3"))
    exe = os.path.join(ENGINE, "gzdoomvr.exe")
    simpack = os.path.join(HERE, "build", "avatarsim.pk3")
    with zipfile.ZipFile(simpack, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("zscript.txt", SIM_PACK_ZS)
        z.writestr("mapinfo.txt", 'GameInfo\n{\n\tAddEventHandlers = "AvatarSimHandler"\n}\n')
    files = [os.path.join(B.RES, n) for n in ("AshesSAMenu.pk3", "lightmodepatch.pk3", "Ashes2063Enriched2_23.pk3",
                                                "Ashes2063EnrichedFDPatch.pk3")]
    files += [pack, simpack]
    cfg = os.path.join(B.DEV, "ashes-sim-questavatar.ini")
    if not os.path.exists(cfg):
        shutil.copy(os.path.join(B.DEV, "ashes-dev-vr.ini"), cfg)
    console_log = os.path.join(out, "console.log")
    if os.path.exists(console_log):
        os.remove(console_log)

    print("bench start:", subprocess.run(B.VRBENCH + ["start", exe], capture_output=True, text=True).stdout.strip()[-160:])
    p0 = POSES[0]
    B.hands(p0[2], p0[3], p0[4], p0[5], p0[6], p0[7])
    B.head(*p0[1])
    args = ["-iwad", os.path.join(B.RES, "freedoom-0.12.1", "freedoom2.wad"), "-file", *files, "-config", cfg,
            "+vr_mode", "10", "+vid_fullscreen", "0", "+win_w", "1280", "+win_h", "720", "+set", "language", "enu",
            "-skill", "3", "+map", "MAP01", "+snd_musicvolume", "0", "+i_pauseinbackground", "0",
            "+vid_activeinbackground", "1", "+use_mouse", "0", "+set", "rsqav_debug", "1",
            "+logfile", console_log]
    env = dict(os.environ, XR_RUNTIME_JSON=os.path.join(B.SIM, "openxr_simulator.json"))
    log_path = os.path.join(out, "game.log")
    log = open(log_path, "w")
    front_before = ctypes.windll.user32.GetForegroundWindow()
    proc = subprocess.Popen([exe, *args], cwd=ENGINE, stdout=log, stderr=subprocess.STDOUT, env=env)
    result = {"mode": mode}
    try:
        t0 = time.time()
        h = None
        while time.time() - t0 < 180 and proc.poll() is None:
            lv = [w for w in B.windows_of(proc.pid) if " - " in w[1] and not w[1].startswith("OpenXR Simulator")]
            if lv:
                h = lv[0][0]
                break
            time.sleep(0.5)
        print("level window after %.0f s" % (time.time() - t0), "EXITED" if proc.poll() is not None else "")
        result["level_window"] = bool(h)
        if h:
            if front_before and ctypes.windll.user32.GetForegroundWindow() != front_before:
                B.g.fg(front_before)                     # the new window took the keyboard: hand it back
            time.sleep(12)
            print("simulator loaded in the game:", B.vb_sim.loaded_in(proc.pid), flush=True)
            pics = {}
            for name, hd, r, l, rypr, lypr, trig, sq in POSES:
                if proc.poll() is not None:
                    break
                B.hands(r, l, rypr, lypr, trig, sq)
                B.head(*hd)
                time.sleep(3.0)
                pics[name] = B.mirror_shot(h, os.path.join(out, name + ".png"))
            result["pictures"] = pics
            print("pictures:", pics)
            B.hands(POSES[0][2], POSES[0][3])
            B.head(EYE, 0, 0)
            if proc.poll() is None:
                s = B.frame_timing.live_summary({"pid": proc.pid, "seconds": 10})
                keep = {k: s.get(k) for k in ("delivered_fps", "frames", "one_percent_low_fps", "error")}
                keep["frame_time_ms"] = s.get("frame_time_ms")
                result["perf"] = keep
                print("perf:", json.dumps(keep))
    finally:
        if proc.poll() is None:
            B.g.quit(proc, timeout=40)
        log.close()
        subprocess.run(B.VRBENCH + ["stop"], capture_output=True, text=True)
        result["exit"] = proc.returncode
        json.dump(result, open(os.path.join(out, "result.json"), "w"), indent=1)
        print("exit", proc.returncode,
              "(0xC0000005 on close is the route's known crash)" if proc.returncode in (-1073741819, 3221225477) else "")
        for path in (console_log, log_path):
            if not os.path.exists(path):
                continue
            n = 0
            seen = set()
            for line in open(path, encoding="utf-8", errors="replace"):
                low = line.lower()
                if any(w in low for w in WATCH):
                    key = low[:60]
                    if key in seen:
                        continue
                    seen.add(key)
                    n += 1
                    if n <= 60:
                        print("  LOG:", line.rstrip()[:300])
            print("  (%d different lines of interest in %s)" % (n, os.path.basename(path)))


if __name__ == "__main__":
    main()
