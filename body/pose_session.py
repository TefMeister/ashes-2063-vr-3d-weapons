"""One click to pose the Scavenger's hands on the guns at the monitor (2026-12-24, ASH-066, ASH-069).

    python body/pose_session.py            the Desktop icon "Ashes EVP test" (body/evp_start.bat) runs this
    python body/pose_session.py poses      only brings the saved poses to every place they belong

Starts Ashes on the pretend headset with the robot's hands on a gun, opens Enhanced VR Presence on it and asks for a gun by its
number. Closing the posing window (or typing q) closes the game by its own window and copies the poses:
    the shared folder (beside the hand rules pack)  ->  the headset launcher's engine folder  ->  holds/poses/ in this repo.
Whichever of the three play folders was posed in last is the one that counts; what it replaces is kept in "before <date>".
"""
import filecmp
import os
import shutil
import subprocess
import sys
import time

WORDS, sys.argv = sys.argv[1:], sys.argv[:1]
os.environ["EVP_REAL"] = "1"                                                  # the real window writes evp.json, not our script
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scav_sim as S  # noqa: E402

L = S.L
SHARED = os.path.join(L.HANDS, "poses")
WEAR = os.path.join(L.GAME, L.EPISODES["ep1body"]["engine"])
REPO = os.path.join(S.HERE, "..", "holds", "poses")
WINDOW = os.path.join(os.path.expanduser("~"), "github-backups", "enhanced-vr-presence", "dist", "EnhancedVRPresence.exe")
NAMES = {"Crowbar": "crowbar", "Glock": "handgun", "revolver": "revolver", "pumpaction": "pump shotgun", "pumpaction2": "classic shotgun",
         "SawedOff": "sawed-off", "Ingram": "machine pistol", "Ingram2": "silenced machine pistol", "Ingram3": "Michonne Ultra",
         "JunkerMusket": "junker musket", "FAL": "battle rifle", "JACKHAMMER": "jackhammer", "NapalmGun": "flamethrower", "pipebomb": "pipe bomb"}


def places(folder):
    """The pose files and the moves' keys of one play folder: {short name: full path}."""
    guns, tracks = os.path.join(folder, "hand_poser", "guns"), os.path.join(folder, "evp", "tracks.json")
    got = {"hand_poser/guns/" + n: os.path.join(guns, n) for n in (os.listdir(guns) if os.path.isdir(guns) else []) if n.endswith(".json")}
    if os.path.exists(tracks):
        got["evp/tracks.json"] = tracks
    return got


def newest(folder):
    return max((os.path.getmtime(p) for p in places(folder).values()), default=0)


def mirror(src, dst):
    """dst gets exactly src's poses; what dst had and loses is kept beside it first. Returns how many files changed."""
    a, b = places(src), places(dst)
    differ = [n for n in set(a) | set(b) if n not in a or n not in b or not filecmp.cmp(a[n], b[n], shallow=False)]
    lost = [n for n in differ if n in b]
    if lost and os.path.abspath(dst) != os.path.abspath(REPO):                # git keeps the repo's own history
        keep = os.path.join(dst, "poses before %s" % time.strftime("%Y-%m-%d %H%M%S"))
        for n in lost:
            os.makedirs(os.path.dirname(os.path.join(keep, n)), exist_ok=True)
            shutil.move(b[n], os.path.join(keep, n))
    for n in differ:
        out = os.path.join(dst, n)
        if n in a:
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copy2(a[n], out)
        elif os.path.exists(out):
            os.remove(out)
    return len(differ)


def keep_milestones():
    """What SAVE MILESTONE and SAVE COMPLETE wrote: every place gets every one, none is ever taken away."""
    for a in (S.ENGINE, WEAR, SHARED):
        for at, _dirs, files in os.walk(os.path.join(a, "hand_poser", "milestones")):
            for n in files:
                for b in (SHARED, REPO):
                    out = os.path.join(b, os.path.relpath(os.path.join(at, n), a))
                    if a != b and not os.path.exists(out):
                        os.makedirs(os.path.dirname(out), exist_ok=True)
                        shutil.copy2(os.path.join(at, n), out)


def spread():
    """The folder posed in last gives its poses to all the others."""
    keep_milestones()
    src = max((S.ENGINE, WEAR, SHARED), key=newest)
    if not newest(src):
        return "no poses saved yet"
    changed = sum(mirror(src, d) for d in (S.ENGINE, WEAR, SHARED, REPO) if d != src)
    return "%d pose files, %s" % (len(places(src)), "copied to the headset launcher" if changed else "all places the same already")


def running(name):
    return name.lower() in subprocess.run(["tasklist", "/fi", "IMAGENAME eq " + name], capture_output=True, text=True).stdout.lower()


def alive(pid):
    return str(pid) in subprocess.run(["tasklist", "/fi", "PID eq %d" % pid], capture_output=True, text=True).stdout


def gun(name):
    try:
        S.do("gun %s; own -25" % name)
        print("  in hand: %s" % NAMES.get(name, name))
    except SystemExit as e:
        print("  that did not work:", e)


def session():
    if running("gzdoomvr.exe"):
        raise SystemExit("Ashes is already running: close it first.")
    if running("EnhancedVRPresence.exe"):
        raise SystemExit("The posing window is already open: close it first.")
    if os.path.exists(S.STATE):
        os.remove(S.STATE)                                                    # left over from a run that was closed by hand
    print("Poses:", spread())
    print("Starting Ashes on the pretend headset, about 20 seconds...")
    S.start([os.path.join(L.HANDS, "Ashes2063_hand_holds_test.pk3")])
    if not os.path.exists(S.STATE) or "window" not in open(S.STATE).read():
        raise SystemExit("The game did not start. Tell Claude.")
    pid = S.json.load(open(S.STATE))["pid"]
    gun("Glock")
    window = subprocess.Popen([WINDOW, "--game", S.ENGINE])
    print("\nThe posing window is open. LOOK AT + FROM + GO looks at the gun; HAND POSES has the fingers; on GRIP ZONES open the")
    print("Front Grip row for the RELOAD slider. Type a number here and press Enter for another gun, q to stop.\n")
    names = [g for g in S.GUNS if g in NAMES]
    for i in range(0, len(names), 2):
        print("   " + "".join("%2d  %-28s" % (k + 1, NAMES[names[k]]) for k in range(i, min(i + 2, len(names)))))
    asked = []
    S.threading.Thread(target=lambda: [asked.append(ln.strip()) for ln in sys.stdin] + [asked.append("q")], daemon=True).start()
    while window.poll() is None and alive(pid):
        word = asked.pop(0) if asked else ""
        if word.lower() == "q":
            break
        if word.isdigit() and 0 < int(word) <= len(names):
            gun(names[int(word) - 1])
        elif word:
            print("  a number from the list, or q")
        time.sleep(0.5)
    if window.poll() is None:
        h = S.ctypes.windll.user32.FindWindowW(None, "Enhanced Virtual Presence")
        S.ctypes.windll.user32.PostMessageW(h, 0x0010, 0, 0)                  # its own way out
        window.wait(15)
    S.stop()
    print("Poses:", spread())


if __name__ == "__main__":
    print("Poses:", spread()) if WORDS == ["poses"] else session()
