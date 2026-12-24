"""The Scavenger with the new Episode 1 guns on the pretend headset, one start for many looks (2026-12-24, ASH-053, ASH-069).

    python body/scav_sim.py start [more.pk3 ...] [slow=0.1]     starts the game and leaves it running (ASK TEFA before every start);
                                                     slow = the game's speed, for films; WEAR=1 before it = the wear launcher's settings
    python body/scav_sim.py do "gun Glock; hands; own ahead; shot a; cam right; shot b"
    python body/scav_sim.py stop                     closes it by its window, puts the pretend headset away, prints problems

Steps for `do`, split by ";" :
    gun <class> [loaded n]      take that weapon in hand (every one is given at the start)
    hands [rx ry rz lx ly lz] [letgo] [trigger] [b]     both controllers, metres, as if facing -z (nothing said: the usual hold)
    own <pitch> [yaw]           your own eyes, the head that way
    cam <side> [metres] [a<metres>] [on right|left]    the flying camera, looking at the gun in the hand (a0.2 = that far ahead of
                                its grip) or at a controller; sides: right, left, front, back, top, under, rq, lq, rf, lf
    shot <name>                 the picture (left eye, cut to the middle) -> <out>/<name>.png
    set <console setting> <value>       over the engine's own pipe
    zoom <degrees>              narrows the view (half its width), 0 puts it back
    sheet <name> <picture> ...  those pictures side by side
    press trigger|b [times] [seconds between]        a button pressed and let go, the hands where they are
    pose <0..60>|off            the posing window's Reload slider: the gun held on that moment of its reload
    strip <name> <gun file> [PICS]      the slider walked through that gun's reload, one picture each, as a sheet
    film <name> <seconds>       pictures as fast as they come, each with the game's own weapon picture, as a sheet
    wait <seconds> | log <text> [n] | perf [seconds]

The engine is a copy of the pretend-headset engine folder, refreshed from this PC's engine build at `start`; the installed
folders are not touched. Pictures and logs: body/build/scav/ (never on GitHub)."""
import ctypes
import json
import math
import os
import shutil
import subprocess
import sys
import threading
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ARGV, sys.argv = sys.argv, sys.argv[:1]
sys.path[:0] = [os.path.join(HERE, "bones"), os.path.join(HERE, "quest-avatar"), os.path.join(HERE, "..", "sprite3d"),
                os.path.join(HERE, "..", "handrules")]
import run_body_sim as B  # noqa: E402
import run_evp_sim as V  # noqa: E402
import m2_launchers as L  # noqa: E402

OUT = os.path.join(HERE, "build", "scav")
ENGINE = os.path.join(B.DEV, "engine-oc-scav")
STATE = os.path.join(OUT, "running.json")
CONSOLE = os.path.join(OUT, "console.log")
EVP = os.path.join(ENGINE, "evp")
BODY = os.path.join(L.EP1NEW, "body", "pack", "scavenger.pk3")
HOLDS = os.path.join(HERE, "build", "hand_holds.json")
LEVEL = 40                                   # the controllers tip up this far, so that a gun tilted by -40 lies level
EYE, WINDOW = B.EYE, (2200, 1100)
RIGHT, LEFT = (0.14, 1.28, -0.34), (-0.06, 1.30, -0.62)
GUNS = L.EPISODES["ep1new"]["give"].split()

SIM_ZS = '''version "4.12"
// A TEST helper, never shipped: hands out every gun, nothing hurts the pretend player, says what is on screen.
class ScavSimHandler : EventHandler
{
	int lastAsk; String lastSaid;
	override void WorldTick()
	{
		let pl = players[consoleplayer];
		PlayerPawn p = pl.mo;
		if (!p) return;
		static const Name guns[] = { %(guns)s };
		static const Name ammo[] = { %(ammo)s };
		if (Level.maptime == 2)
		{
			pl.cheats |= CF_NOTARGET | CF_GODMODE;
			for (int i = 0; i < guns.Size(); i++) { class<Inventory> c = guns[i]; if (c) p.GiveInventory(c, 1); }
			for (int i = 0; i < ammo.Size(); i++) { class<Inventory> c = ammo[i]; if (c) p.GiveInventory(c, 999); }
		}
		int ask = CVar.FindCVar('sim_gun').GetInt();
		if (Level.maptime > 5 && ask != lastAsk && ask > 0 && ask <= guns.Size())
		{
			lastAsk = ask;
			class<Inventory> c = guns[ask - 1];
			let w = c ? Weapon(p.FindInventory(c)) : null;
			if (!w && c)		// a better model of the same gun took this one out of the bag
			{
				p.GiveInventory(c, 1);
				w = Weapon(p.FindInventory(c));
			}
			if (w && w != pl.ReadyWeapon) pl.PendingWeapon = w;
			if (!w) Console.Printf("SIM: no weapon %%s", guns[ask - 1]);
		}
		let ps = pl.FindPSprite(PSP_WEAPON);
		if (ps && ps.CurState && pl.ReadyWeapon)
		{
			String s = String.Format("%%s %%s %%c on %%d", pl.ReadyWeapon.GetClassName(), TexMan.GetName(ps.CurState.GetSpriteTexture(0)), 65 + ps.Frame, p.OffhandOnWeapon);
			if (s != lastSaid) { lastSaid = s; Console.Printf("SIM: t %%d %%s", Level.maptime, s); }
		}
	}
}
'''


def arg_list(extra):
    e = L.EPISODES["ep1new"]
    files = [os.path.join(B.RES, n) for n in ("AshesSAMenu.pk3", "lightmodepatch.pk3")]
    files += [os.path.join(B.RES, os.path.basename(f)) for f in e["files"]]
    files += L.HELPERS + [L.LANTERN] + L.packs_of("ep1new") + [BODY]
    import build_handrules
    rules = os.path.join(OUT, "handrules.pk3")
    build_handrules.build(rules)
    sim = os.path.join(OUT, "scavsim.pk3")
    names = lambda ws: ", ".join("'%s'" % w for w in ws)                      # noqa: E731
    with zipfile.ZipFile(sim, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("zscript.txt", SIM_ZS % dict(guns=names(GUNS), ammo=names(e["ammo"].split())))
        z.writestr("cvarinfo.txt", "server int sim_gun = 0;\n")
        z.writestr("mapinfo.txt", 'GameInfo\n{\n\tAddEventHandlers = "ScavSimHandler"\n}\n')
    files += [rules, *(os.path.abspath(f) for f in extra), sim]               # the game runs in another folder
    for f in files:
        if not os.path.exists(f):
            raise SystemExit("NOT FOUND: " + f)
    cfg = os.path.join(B.DEV, "ashes-sim-scav.ini")
    if not os.path.exists(cfg):
        shutil.copy(os.path.join(B.DEV, "ashes-sim-questavatar.ini"), cfg)
    if os.environ.get("WEAR"):                                                # a copy of the settings Tefa's own launcher uses
        cfg = os.path.join(B.DEV, "ashes-sim-scavwear.ini")
        shutil.copy(os.path.join(L.GAME, L.EPISODES["ep1body"]["engine"], "ashes-vr-scavenger.ini"), cfg)
    return ["-iwad", os.path.join(B.RES, "freedoom-0.12.1", "freedoom2.wad"), "-file", *files, "-config", cfg,
            "+vr_mode", "10", "+vid_fullscreen", "0", "+win_w", str(WINDOW[0]), "+win_h", str(WINDOW[1]), "+set", "language", "enu",
            "-skill", "3", "+map", "MAP01", "+snd_musicvolume", "0", "+i_pauseinbackground", "0", "+vid_activeinbackground", "1",
            "+use_mouse", "0", "+vr_evp", "1", "+vr_evp_debug", "0", "+vr_evp_groups", "vr sim", "+vr_grip_hold", "1",
            "+vr_grip_hold_always", "1", "+vr_two_handed_min_sep", "0", "+vr_two_handed_max_disagree", "180", "+vr_weapon_glide", "0",
            "+logfile", CONSOLE]


def set_hands(right=RIGHT, left=LEFT, letgo=False, trigger=0.0, b=False):
    inp = B.I.Input().mode(poses="set", buttons="set")
    for hand, pos in ((B.S.HAND_RIGHT, right), (B.S.HAND_LEFT, left)):
        pose, r = B.I.pose_from_ypr(B.turned(pos), B.FACE, LEVEL, 0), hand == B.S.HAND_RIGHT
        inp.hand(hand, grip=pose, aim=pose, trigger=trigger if r else 0.0, squeeze=0.0 if r else float(letgo), b=b and r)
    B.I.write(inp)


def start(extra):
    os.makedirs(OUT, exist_ok=True)
    if os.path.exists(STATE):
        raise SystemExit("already running (or stop was never called): " + STATE)
    clash = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(B.VRBENCH[-1]))), "clash.py")
    held = subprocess.run([sys.executable, clash], capture_output=True, text=True).stdout.strip() if os.path.exists(clash) else ""
    if held and "nothing held" not in held:                                   # another window's game has this PC's one place for a game
        raise SystemExit("not started, another window has the game place: " + held.splitlines()[0])
    if not os.path.isdir(ENGINE):
        shutil.copytree(os.path.join(B.DEV, "engine-oc"), ENGINE)
    shutil.copy(os.path.join(B.BUILD_OUT, "gzdoom.exe"), os.path.join(ENGINE, "gzdoomvr.exe"))
    shutil.copy(os.path.join(B.BUILD_OUT, "gzdoom.pk3"), os.path.join(ENGINE, "gzdoom.pk3"))
    exe = os.path.join(ENGINE, "gzdoomvr.exe")
    if os.path.exists(CONSOLE):
        os.remove(CONSOLE)
    slow = next((w[5:] for w in extra if w.startswith("slow=")), None)
    args = arg_list([w for w in extra if not w.startswith("slow=")])
    if slow:                                                                  # slow from the first frame on: a change later makes the game's clock stand still
        args += ["+vr_test_slow", slow]
    print("bench:", subprocess.run(B.VRBENCH + ["start", exe], capture_output=True, text=True).stdout.strip()[-120:])
    set_hands()
    B.head(EYE, 0, -20)
    env = dict(os.environ, XR_RUNTIME_JSON=os.path.join(B.SIM, "openxr_simulator.json"))
    front, t0 = ctypes.windll.user32.GetForegroundWindow(), time.time()
    with open(os.path.join(OUT, "game.log"), "w") as log:
        proc = subprocess.Popen([exe, *args], cwd=ENGINE, stdout=log, stderr=subprocess.STDOUT, env=env)
    json.dump({"pid": proc.pid}, open(STATE, "w"))
    h = None
    while time.time() - t0 < 180 and proc.poll() is None and not h:
        h = next((w for w, t in B.windows_of(proc.pid) if " - " in t and not t.startswith("OpenXR Simulator")), None)
        time.sleep(0.5)
    if not h:
        print("NO LEVEL WINDOW; exit code", proc.poll())
        return
    if front and ctypes.windll.user32.GetForegroundWindow() != front:
        B.g.fg(front)
    json.dump({"pid": proc.pid, "window": h, "slow": float(slow or 1)}, open(STATE, "w"))
    time.sleep(8)
    print("in the level after %.0f s, pretend headset in the game: %s" % (time.time() - t0, B.vb_sim.loaded_in(proc.pid)))


SIDES = {"right": (1, 0.1, 0), "left": (-1, 0.1, 0), "front": (0.15, 0.1, -1), "back": (0, 0.25, 1), "top": (0, 1, 0.12), "under": (0, -1, 0.12),
         "rq": (0.8, 0.45, 0.45), "lq": (-0.8, 0.45, 0.45), "rf": (0.75, 0.35, -0.6), "lf": (-0.75, 0.35, -0.6)}


class Run:
    at, letgo, press = (RIGHT, LEFT), False, 0.12

    def __init__(self):
        got = json.load(open(STATE))
        self.pid, self.h = got["pid"], got["window"]
        self.press = 0.12 / got.get("slow", 1)                                # a press must last one of the game's ticks
        self.win = Slider(EVP)
        self.win.on = True
        if not os.environ.get("EVP_REAL"):                                    # the real window writes evp.json itself: no flying, no slider from here
            self.win.start()
        self.at = (RIGHT, LEFT)
        self.state = os.path.join(EVP, "evp_state.json")
        time.sleep(0.9)

    def ask(self, *cmds):
        return V.pipe_ask(self.pid, list(cmds))

    def step(self, words):
        what, rest = words[0], words[1:]
        if what == "gun":
            self.ask("set sim.gun %d" % ([g.lower() for g in GUNS].index(rest[0].lower()) + 1))
            t0, held = time.time(), ""
            while held.lower() != rest[0].lower() and time.time() - t0 < 6 * self.press / 0.12:
                time.sleep(0.3)
                said = V.last_lines(CONSOLE, "SIM: t", 1)
                held = said[-1].split()[3] if said else ""
            if held.lower() != rest[0].lower():
                raise SystemExit("the game holds %s, not %s: %s" % (held or "nothing", rest[0], V.last_lines(CONSOLE, "SIM: no", 1)))
            time.sleep(0.8 * self.press / 0.12)
        elif what == "hands":
            flags = {w for w in rest if w in ("letgo", "trigger", "b")}
            n = [float(w) for w in rest if w not in flags]
            self.at, self.letgo = (tuple(n[:3]) if n else RIGHT, tuple(n[3:6]) if len(n) > 3 else LEFT), "letgo" in flags
            set_hands(*self.at, "letgo" in flags, float("trigger" in flags), "b" in flags)
            time.sleep(0.5)
        elif what == "own":
            self.win.fly = False
            time.sleep(0.5)
            B.head(EYE, float(rest[1]) if len(rest) > 1 else 0, float(rest[0]) if rest else 0)
            time.sleep(1.2)
        elif what == "cam":
            self.cam(rest)
        elif what == "zoom":                                  # half the view's width in degrees; 0 = the headset's own
            d = float(rest[0])
            a = math.radians(d)
            eye = {"aL": -a, "aR": a, "aU": a, "aD": -a}
            B.vb_sim._command("fov_command.json", {"left": eye, "right": eye} if d else {"clear": True}, B.S.SIM_DATA_DIR)
            time.sleep(0.8)
        elif what == "shot":
            self.shot(rest[0])
        elif what == "set":
            say = "set %s %s" % (rest[0].replace("_", ".", 1), rest[1])
            print("  ", rest[0], "->", (self.ask(say, say) or [["no answer"]])[0][-1])      # twice: it is carried out at the next word
            if rest[0] == "vr_test_slow":
                raise SystemExit("start the game with slow=0.25 instead: its clock stands still for minutes after a change")
            time.sleep(0.4)
        elif what == "sheet":
            sheet(rest[1:], rest[0])
        elif what == "press":
            keys = {"trigger": float(rest[0] == "trigger"), "b": rest[0] == "b"}
            for _ in range(int(rest[1]) if len(rest) > 1 else 1):
                set_hands(*self.at, letgo=self.letgo, **keys)
                time.sleep(self.press)
                set_hands(*self.at, letgo=self.letgo)
                time.sleep(float(rest[2]) if len(rest) > 2 else 0.5)
        elif what == "pose":
            self.win.step = None if rest[0] == "off" else float(rest[0])
            self.win.say()
            time.sleep(0.6)
        elif what == "strip":
            self.strip(*rest)
        elif what == "film":
            self.film(rest[0], float(rest[1]))
        elif what == "wait":
            time.sleep(float(rest[0]))
        elif what == "log":
            for ln in V.last_lines(CONSOLE, " ".join(w for w in rest if not w.isdigit()), int(rest[-1]) if rest[-1].isdigit() else 5):
                print("   LOG:", ln[:220])
        elif what == "perf":
            s = B.frame_timing.live_summary({"pid": self.pid, "seconds": int(rest[0]) if rest else 8})
            print("   perf:", json.dumps({k: s.get(k) for k in ("delivered_fps", "frames", "frame_time_ms", "gpu", "error")}))
        else:
            raise SystemExit("unknown step: " + what)

    def cam(self, rest):
        """The flying camera round one hand; the player keeps the head it had when flying began."""
        side = SIDES[rest[0]]
        dist = next((float(w) for w in rest[1:] if w.replace(".", "").isdigit()), 0.55)
        if not self.win.fly:
            self.win.fly = True
            time.sleep(0.9)
        st = V.read_state(self.state)
        r, l = st["rhand_w"][:3], st["lhand_w"][:3]
        ahead = next((float(w[1:]) for w in rest[1:] if w[0] == "a" and w[1:].replace(".", "").isdigit()), 0.05)
        at = l if "left" in rest[1:] else r if "right" in rest[1:] else [a + b for a, b in zip(r, B.turned((0, -0.09, -ahead)))]
        n = math.sqrt(sum(v * v for v in side))
        off = B.turned(tuple(v / n * dist for v in side))
        x, y, z = (a + b for a, b in zip(at, off))
        yaw = math.degrees(math.atan2(off[0], off[2]))
        pitch = -math.degrees(math.asin(off[1] / dist))
        B.vb_sim.head(x, y, z, yaw, pitch)
        time.sleep(1.0)

    def strip(self, name, gun, pics=""):
        """The Reload slider put in the middle of every picture of the reload (or of those named by their letters)."""
        r = json.load(open(HOLDS))["guns"][gun]["reload"]
        at, total, names = 0.0, float(sum(r["tics"])), []
        for i, (pic, tics) in enumerate(zip(r["pics"], r["tics"])):
            mid, at = (at + tics / 2.0) / total * 60.0, at + tics
            if pics and pic[4] not in pics:
                continue
            self.win.step = mid
            self.win.say()
            time.sleep(0.55)
            names.append("%s_%02d_%s" % (name, i, pic))
            self.shot(names[-1], quiet=True)
        self.win.step = None
        self.win.say()
        sheet(names, name, cols=6, size=330)

    def film(self, name, seconds):
        t0, names = time.time(), []
        while time.time() - t0 < seconds:
            said = V.last_lines(CONSOLE, "SIM: t", 1)
            names.append("%s_%04.0f_%s" % (name, (time.time() - t0) * 1000, "".join(said[-1].split()[4:6]) if said else ""))
            self.shot(names[-1], quiet=True)
        print("   film", name, len(names), "pictures")
        sheet(names, name, cols=8, size=250)

    def shot(self, name, quiet=False):
        from PIL import Image
        path = os.path.join(OUT, name + ".png")
        B.mirror_shot(self.h, path)
        im = Image.open(path).convert("RGB")
        eye = im.crop((0, 0, im.width // 2, im.height))
        import numpy as np
        a = np.asarray(eye, float) / 255                                        # the level's start is dark: lifted for looking
        lift = 0.62 / max(float(np.percentile(a, 97)), 0.2)
        eye = Image.fromarray((np.clip(a * lift, 0, 1) ** 0.75 * 255).astype("uint8"))
        eye.save(path)
        if not quiet:
            print("   picture", name, eye.size)


class Slider(V.Window):
    """The window's part with its Reload slider: evp.json as Link.cs writes it."""
    step = None

    def run(self):
        while not self.stop:
            self.say()
            time.sleep(0.25)

    def say(self):
        on = self.step is not None
        try:
            with open(self.path, "w") as f:
                json.dump({"puppet": on, "fly": self.fly, "lg": False, "move": "reload" if on else "", "zone": "reload" if on else "",
                           "step": self.step or 0}, f)
        except OSError:
            pass


def sheet(names, out, cols=4, size=480):
    """Pictures side by side with their names."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (cols * size, size * ((len(names) + cols - 1) // cols)))
    for i, n in enumerate(names):
        im.paste(Image.open(os.path.join(OUT, n + ".png")).resize((size, size)), (i % cols * size, i // cols * size))
        ImageDraw.Draw(im).text((i % cols * size + 6, i // cols * size + 4), n, fill=(255, 255, 120))
    im.save(os.path.join(OUT, out + ".png"))
    print("SHEET", os.path.join(OUT, out + ".png"))


def do(text):
    run = Run()
    try:
        for part in text.split(";"):
            if part.split():
                run.step(part.split())
    finally:
        run.win.fly, run.win.step = False, None
        time.sleep(0.4)
        run.win.stop = True


def stop():
    pid = json.load(open(STATE))["pid"]
    for h, _t in B.windows_of(pid):
        ctypes.windll.user32.PostMessageW(h, 0x0010, 0, 0)                    # WM_CLOSE: its own way out
    t0 = time.time()
    while time.time() - t0 < 40 and str(pid) in subprocess.run(["tasklist", "/fi", "PID eq %d" % pid], capture_output=True, text=True).stdout:
        time.sleep(0.5)
    print("closed after %.0f s" % (time.time() - t0) if time.time() - t0 < 40 else "STILL RUNNING, pid %d" % pid)
    subprocess.run(B.VRBENCH + ["stop"], capture_output=True, text=True)
    os.remove(STATE)
    seen = set()
    for ln in open(CONSOLE, encoding="utf-8", errors="replace"):
        low = ln.lower()
        if any(w in low for w in ("script error", "error:", "unknown", "fatal", "not found", "could not", "body:", "warning")) and low[:60] not in seen:
            seen.add(low[:60])
            print("  LOG:", ln.rstrip()[:200])


if __name__ == "__main__":
    if len(ARGV) < 2 or ARGV[1] not in ("start", "do", "stop"):
        raise SystemExit(__doc__)
    {"start": lambda: start(ARGV[2:]), "do": lambda: do(ARGV[2]), "stop": stop}[ARGV[1]]()
