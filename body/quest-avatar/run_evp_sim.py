"""The first run of the Enhanced VR Presence link in Ashes (ASH-066), on the pretend headset.

    python run_evp_sim.py            -> the engine's half alone (this script plays the window's part), then the real window
    python run_evp_sim.py noapp      -> without starting the real window
    python run_evp_sim.py zones      -> also the zone spheres, the grip zone and the right hip's weapon swap (ASH-065)
    python run_evp_sim.py hold       -> also the off hand's hold on the weapon: starts in the grip zone, the left grip lets go,
                                        the hand reported on the weapon, a long gun two-handed only while held (ASH-054, ASH-055)
    python run_evp_sim.py rules      -> also the hand rules with a real Ashes shotgun: one-handed it sprays (ASH-058), and it
                                        reloads only with both hands on, by B and by the trigger on an empty gun (ASH-060),
                                        and running by a click of the left stick, the left grip no longer running (ASH-068)
    python run_evp_sim.py zones hold noapp   -> modes add up in one start of the game ("rules" has its own helper: alone)
What it checks, in order:
  1. the state file: nothing written before the window's file is there, then four a second, with the weapon's name
  2. the fly camera: with FLY on the head is moved 50 cm and turned 40 degrees; the body pack's own debug line (the arm's
     angles, the body's yaw) must not change, and the picture must show the body from beside it; then the same head move
     with FLY off as the control (the line must change, or the measure proves nothing)
  3. the Game tab's pipe: how many settings are listed, one changed and read back from the console's own log, put back
  4. the real window: its status line names Ashes and the weapon
Pictures, the console log and result.json go to body/quest-avatar/build/sim-evp/. Same engine folder and pack as
run_avatar_sim.py body. The game is closed by its window at the end.
"""
import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bones"))
import run_body_sim as B  # noqa: E402
import run_avatar_sim as A  # noqa: E402

EVP_REPO = os.path.join(HERE, "..", "..", "..", "enhanced-vr-presence")
EYE = B.EYE
HANDS = ((0.20, 1.20, -0.40), (-0.20, 1.20, -0.40))

ZONES_ZS = '''version "4.12"
// A TEST helper, never shipped: nobody hurts the pretend player, and it is handed a second weapon two seconds in,
// so the hip has a "weapon used before" to swap to.
class AvatarSimHandler : EventHandler
{
	bool was;
	override void WorldTick()
	{
		PlayerPawn p = players[consoleplayer].mo;
		if (!p) return;
		if (Level.maptime == 2) p.player.cheats |= CF_NOTARGET | CF_GODMODE;
		// the "hold" run: sim_long 1 plays the weapons mod's part for a long gun, and the engine's word is printed when it changes
		let lg = CVar.FindCVar('sim_long');
		if (lg) p.TwoHandedAim = lg.GetBool();
		if (p.OffhandOnWeapon != was) { was = p.OffhandOnWeapon; Console.Printf("SIM: OffhandOnWeapon %d", was); }
		if (Level.maptime != 70) return;
		Weapon other = null;
		for (Inventory i = p.Inv; i; i = i.Inv) { let w = Weapon(i); if (w && w != p.player.ReadyWeapon) { other = w; break; } }
		for (int k = 0; !other && k < AllActorClasses.Size(); k++)
		{
			let c = (class<Weapon>)(AllActorClasses[k]);
			if (!c || c == "Weapon" || (p.player.ReadyWeapon && c == p.player.ReadyWeapon.GetClass())) continue;
			if (!GetDefaultByType(c).FindState("Ready")) continue;
			p.GiveInventory(c, 1);
			other = Weapon(p.FindInventory(c));
		}
		if (other) { Console.Printf("SIM: second weapon %s", other.GetClassName()); p.player.PendingWeapon = other; }
		else Console.Printf("SIM: no second weapon found");
	}
}
'''

RULES_ZS = '''version "4.12"
// A TEST helper, never shipped: it hands the pretend player the real pump shotgun and pistol, sets how many rounds are
// loaded when asked, and prints what is in hand and loaded. Which gun is long is said by the real add-on (handrules/).
class AvatarSimHandler : EventHandler
{
	int lastAsk;
	override bool InputProcess(InputEvent e)
	{
		if (e.Type == InputEvent.Type_KeyDown && e.KeyScan == InputEvent.Key_Pad_LThumb) Console.Printf("SIM: the stick click reached its key");
		return false;
	}
	override void WorldTick()
	{
		let pl = players[consoleplayer];
		PlayerPawn p = pl.mo;
		if (!p) return;
		if (Level.maptime == 2)
		{
			pl.cheats |= CF_NOTARGET | CF_GODMODE;
			p.GiveInventory("pumpaction", 1);
			p.GiveInventory("Glock", 1);
			p.GiveInventory("Shotgunammo", 40);
			p.GiveInventory("NineMilAmmo", 40);
		}
		if (Level.maptime % 9 == 0)
			Console.Printf("SIM: move fwd %d run %d user2 %d always %d speed %.1f on %d", pl.cmd.forwardmove, (pl.cmd.buttons & BT_RUN) != 0,
				(pl.cmd.buttons & BT_USER2) != 0, CVar.FindCVar('cl_run').GetBool(), p.Vel.XY.Length(), p.OffhandOnWeapon);
		// sim_ask: a running number * 1000 + the gun (0 pump shotgun, 1 pistol) * 100 + rounds loaded
		let cv = CVar.FindCVar('sim_ask');
		int ask = cv ? cv.GetInt() : 0;
		if (ask != lastAsk)
		{
			lastAsk = ask;
			bool pistol = (ask / 100) % 10 == 1;
			int rounds = ask % 100;
			class<Inventory> loaded = pistol ? "GlockLoaded" : "grizzlyfired";
			p.TakeInventory(loaded, 999);
			if (rounds > 0) p.GiveInventory(loaded, rounds);
			let w = Weapon(p.FindInventory(pistol ? "Glock" : "pumpaction"));
			if (w && w != pl.ReadyWeapon) pl.PendingWeapon = w;
		}
		if (Level.maptime % 9 == 0 && pl.ReadyWeapon)
			Console.Printf("SIM: gun %s long %d on %d shells %d rounds %d", pl.ReadyWeapon.GetClassName(), p.TwoHandedAim, p.OffhandOnWeapon,
				p.CountInv("grizzlyfired"), p.CountInv("GlockLoaded"));
	}
}
'''


class Window(threading.Thread):
    """Plays the window's part: evp.json rewritten three times a second with the fly switch as it stands."""
    def __init__(self, folder):
        super().__init__(daemon=True)
        self.path = os.path.join(folder, "evp.json")
        self.fly = False
        self.on = False
        self.open_key = None          # zones_open.json: the row whose sphere is asked for (None = the file is not written)
        self.folder = folder
        self.stop = False

    def run(self):
        while not self.stop:
            if self.on:
                try:
                    with open(self.path, "w") as f:
                        f.write('{"puppet":false,"fly":%s,"lg":false,"move":"","zone":"","step":0}' % ("true" if self.fly else "false"))
                except OSError:
                    pass
                if self.open_key is not None:
                    try:
                        with open(os.path.join(self.folder, "zones_open.json"), "w") as f:
                            f.write('{ "key": "%s", "t": %d }' % (self.open_key, int(time.time())))
                    except OSError:
                        pass
            time.sleep(0.3)


def pipe_ask(pid, commands):
    """One visit to the game's bridge pipe; returns each command's answer lines."""
    name = r"\\.\pipe\mcp-game-bridge-%d" % pid
    out = []
    for _ in range(20):
        try:
            f = open(name, "r+b", buffering=0)
            break
        except OSError:
            time.sleep(0.2)
    else:
        return None
    with f:
        for n, c in enumerate(commands):
            f.write(("%d %s\n" % (n + 1, c)).encode("utf-8"))
            lines, buf = [], b""
            while True:
                ch = f.read(1)
                if not ch:
                    break
                if ch == b"\n":
                    line = buf.decode("utf-8", "replace").rstrip("\r")
                    buf = b""
                    lines.append(line)
                    if re.match(r"^%d \. " % (n + 1), line):
                        break
                else:
                    buf += ch
            out.append(lines)
    return out


def last_lines(path, key, n=2):
    try:
        got = [l.rstrip() for l in open(path, encoding="utf-8", errors="replace") if key in l]
    except OSError:
        return []
    return got[-n:]


def body_line(path):
    """The body pack's own once-a-second line, cut to the part that says where the body and the right arm are."""
    got = last_lines(path, "RSQ_Avatar: pieces", 1)
    if not got:
        return None
    m = re.search(r"yaw (-?\d+) \| arm r upper \(([^)]*)\) fore \(([^)]*)\)", got[0])
    return m.group(0) if m else got[0]


def read_state(state):
    for _ in range(5):
        try:
            return json.load(open(state))
        except (OSError, ValueError):
            time.sleep(0.1)
    return {}


def zones_check(win, evp_dir, state, console, h, out, proc, res):
    """5. zone spheres, the grip zone, the right hip's swap."""
    z = {}
    B.hands(*HANDS)
    B.head(EYE, 0, -30)
    win.open_key = "grip"
    time.sleep(2.0)
    st = read_state(state)
    z["second_weapon"] = last_lines(console, "SIM: ", 1)
    z["gun_at_start"] = st.get("gunname")
    z["grip_row"] = st.get("zones")
    z["hip_row"] = st.get("spots")
    B.mirror_shot(h, os.path.join(out, "5-grip-sphere.png"))
    with open(os.path.join(evp_dir, "zones.json"), "w") as f:
        f.write('{"default": {"grip": {"x": 0.0, "y": 0.05, "z": 0.40, "r": 0.16}}}')
    time.sleep(1.5)
    z["grip_row_from_file"] = read_state(state).get("zones")
    B.mirror_shot(h, os.path.join(out, "6-grip-sphere-from-file.png"))
    os.remove(os.path.join(evp_dir, "zones.json"))
    time.sleep(1.0)
    z["grip_row_file_gone"] = read_state(state).get("zones")
    print("5. grip zone:", z["grip_row"], "| from zones.json:", z["grip_row_from_file"], "| file gone:", z["grip_row_file_gone"])

    win.open_key = "right_hip"
    B.head(EYE, 0, -70)
    time.sleep(2.0)
    B.mirror_shot(h, os.path.join(out, "7-hip-sphere.png"))
    hip = (read_state(state).get("spots") or [{}])[0].get("w")
    print("   hip spot:", hip, "| second weapon:", z["second_weapon"], "| in hand:", z["gun_at_start"])
    # which side is the hip on, by numbers: the head's own right (the room's +x for a head with no turn, turned with it)
    hm = st_now = read_state(state).get("hmd_room")
    if hip and hm:
        x, y, zq, w = hm[3], hm[4], hm[5], hm[6]
        right = (1 - 2 * (y * y + zq * zq), 2 * (x * y + zq * w), 2 * (x * zq - y * w))       # the head's x axis in the room
        side = sum((hip[i] - hm[i]) * right[i] for i in (0, 2))
        z["hip_side_m"] = round(side, 3)
        print("   the hip is %.2f m to the head's %s, %.2f m below it" % (abs(side), "RIGHT" if side > 0 else "LEFT", hm[1] - hip[1]))
    if hip:
        local = B.turned(tuple(hip), -B.FACE)            # the room place as B.hands wants it (it turns it back by FACE)
        swaps = []
        for press in range(2):
            B.hands(local, HANDS[1], squeeze=0.0)
            time.sleep(1.2)
            st = read_state(state)
            dist = (st.get("spots") or [{}])[0].get("hand_m")
            B.hands(local, HANDS[1], squeeze=1.0)
            time.sleep(2.5)
            st2 = read_state(state)
            swaps.append({"hand_m": dist, "before": st.get("gunname"), "after": st2.get("gunname")})
            if press == 0:
                B.mirror_shot(h, os.path.join(out, "8-hand-at-hip.png"))
            B.hands(local, HANDS[1], squeeze=0.0)
            time.sleep(0.8)
        z["swaps"] = swaps
        z["log"] = last_lines(console, "Hip: swap", 4)
        print("   swaps:", json.dumps(swaps), "| log:", z["log"])
    # away from the hip, a grip press must NOT swap
    B.hands(*HANDS, squeeze=0.0)
    time.sleep(1.0)
    before = read_state(state).get("gunname")
    B.hands(*HANDS, squeeze=1.0)
    time.sleep(2.0)
    z["press_away_from_hip"] = {"before": before, "after": read_state(state).get("gunname")}
    B.hands(*HANDS, squeeze=0.0)
    print("   a grip press away from the hip:", z["press_away_from_hip"])
    win.open_key = ""
    B.head(EYE, 0, -30)
    time.sleep(1.5)
    B.mirror_shot(h, os.path.join(out, "9-no-row-open.png"))
    res["zones"] = z


def hands2(right, left, squeeze_r=0.0, squeeze_l=0.0):
    """Both hands, each with its own grip squeeze (B.hands squeezes both)."""
    inp = B.I.Input().mode(poses="set", buttons="set")
    for hand, pos, sq in ((B.S.HAND_RIGHT, right, squeeze_r), (B.S.HAND_LEFT, left, squeeze_l)):
        pose = B.I.pose_from_ypr(B.turned(pos), B.FACE, 0, 0)
        inp.hand(hand, grip=pose, aim=pose, trigger=0.0, squeeze=sq)
    B.I.write(inp)


def hold_check(win, state, console, h, out, proc, res):
    """6. the off hand's hold on the weapon."""
    hd = {"steps": []}

    def grip_line():
        got = last_lines(console, "EVP grip:", 1)
        return got[0].split("EVP grip:")[1].strip() if got else None

    def step(name, want, wait=1.6):
        time.sleep(wait)
        line = grip_line()
        ok = line is not None and all(w in line for w in want)
        hd["steps"].append({"step": name, "line": line, "want": want, "ok": ok})
        print("   %-58s %s  %s" % (name, "ok  " if ok else "FAIL", line))
        return ok

    def setv(key, val):
        a = pipe_ask(proc.pid, ["set %s %s" % (key, val)])
        time.sleep(1.2)
        return a

    print("6. the hold:")
    away = HANDS[1]
    B.head(EYE, 0, -30)
    hands2(HANDS[0], away)
    step("at the start (the rule: on whenever the left grip is up)", ["hold ON"])
    setv("vr.grip_hold_always", 0)
    hands2(HANDS[0], away, squeeze_l=1.0)
    step("zone way; left grip held", ["hold off"])
    hands2(HANDS[0], away)
    step("left grip up again, hand away from the weapon", ["hold off", "reported 0.00"])
    B.mirror_shot(h, os.path.join(out, "10-hold-off.png"))
    zone = ((read_state(state).get("zones") or [{}])[0]).get("w")
    hd["zone"] = zone
    if zone:
        at = B.turned(tuple(zone), -B.FACE)
        hands2(HANDS[0], at)
        time.sleep(1.2)
        # the pretend controller reaches the engine about 10 cm from where it is put: measure that here and aim again
        seen = read_state(state).get("lhand_w")
        if seen:
            err = B.turned(tuple(zone[i] - seen[i] for i in range(3)), -B.FACE)
            hd["pretend_hand_off_by_m"] = round(sum(e * e for e in err) ** 0.5, 3)
            at = tuple(at[i] + err[i] for i in range(3))
            hands2(HANDS[0], at)
        step("left hand into the grip zone", ["hold ON"])
        hd["hand_m_in_zone"] = ((read_state(state).get("zones") or [{}])[0]).get("hand_m")
        hands2(HANDS[0], away)
        time.sleep(1.6)
        line = grip_line() or ""
        m = re.search(r"reported ([\d.]+) m", line)
        gap = float(m.group(1)) if m else None
        hd["docked_gap_m"] = gap
        ok = "hold ON" in line and gap is not None and gap > 0.25
        hd["steps"].append({"step": "hand moved away: still held, reported on the weapon", "line": line, "ok": ok})
        print("   %-58s %s  %s" % ("hand moved away: still held, reported on the weapon", "ok  " if ok else "FAIL", line))
        B.mirror_shot(h, os.path.join(out, "11-hold-on-hand-away.png"))
    hands2(HANDS[0], away, squeeze_l=1.0)
    step("left grip held: lets go", ["hold off", "reported 0.00"])
    B.mirror_shot(h, os.path.join(out, "12-let-go.png"))
    hands2(HANDS[0], away)
    step("left grip up, hand away: stays off (zone way)", ["hold off"])
    setv("vr.grip_hold_always", 1)
    step("the rule again (always): back on by itself", ["hold ON"], wait=0.8)
    hands2(HANDS[0], away, squeeze_l=1.0)
    step("always; left grip held", ["hold off"])
    hands2(HANDS[0], away)
    step("always; left grip up", ["hold ON"])

    # a long gun: the test script plays the weapons mod's part (TwoHandedAim)
    setv("vr.two_handed_debug", 1)
    hd["sim_long_set"] = setv("sim.long", 1)
    step("long gun, held: no hand docking", ["hold ON", "long gun yes", "reported 0.00"], wait=2.5)
    hd["draw_held"] = (last_lines(console, "two-handed DRAW:", 1) or [None])[0]
    B.mirror_shot(h, os.path.join(out, "13-long-gun-held.png"))
    hands2(HANDS[0], away, squeeze_l=1.0)
    step("long gun, left grip held", ["hold off", "long gun yes"], wait=3.5)
    hd["draw_let_go"] = (last_lines(console, "two-handed DRAW:", 1) or [None])[0]
    B.mirror_shot(h, os.path.join(out, "14-long-gun-let-go.png"))
    hands2(HANDS[0], away)
    step("long gun, left grip up", ["hold ON", "long gun yes"], wait=3.5)
    hd["draw_back"] = (last_lines(console, "two-handed DRAW:", 1) or [None])[0]
    print("   the gun drawn along the hand line: held: %s | let go: %s | back: %s" % (hd["draw_held"], hd["draw_let_go"], hd["draw_back"]))
    hd["draw_ok"] = bool(hd["draw_held"] and "DRAW: on" in hd["draw_held"] and hd["draw_let_go"] and "not on the weapon" in hd["draw_let_go"]
                         and hd["draw_back"] and "DRAW: on" in hd["draw_back"])
    setv("sim.long", 0)
    setv("vr.two_handed_debug", 0)
    hd["log"] = last_lines(console, "Grip hold:", 14)
    hd["mod_field"] = last_lines(console, "SIM: OffhandOnWeapon", 14)
    for l in hd["log"]:
        print("   LOG:", l[:120])
    print("   the mod's own read of the field:", [l.split("SIM: ")[1] for l in hd["mod_field"]])
    hd["all_ok"] = all(s["ok"] for s in hd["steps"]) and hd["draw_ok"]
    print("   THE HOLD:", "PASS" if hd["all_ok"] else "FAIL")
    res["hold"] = hd


def rules_check(console, h, out, proc, res):
    """7. the hand rules, with the real shotgun. Every one-handed step has the same step with both hands on as its control."""
    rl = {"steps": []}
    away = HANDS[1]
    asked = [0]

    def press(let_go=False, trigger=0.0, b=False):
        inp = B.I.Input().mode(poses="set", buttons="set")
        for hand, pos in ((B.S.HAND_RIGHT, HANDS[0]), (B.S.HAND_LEFT, away)):
            pose = B.I.pose_from_ypr(B.turned(pos), B.FACE, 0, 0)
            right = hand == B.S.HAND_RIGHT
            inp.hand(hand, grip=pose, aim=pose, trigger=trigger if right else 0.0, squeeze=0.0 if right else float(let_go), b=b and right)
        B.I.write(inp)

    def now():
        m = re.search(r"SIM: gun (\S+) long (\d) on (\d) shells (\d+) rounds (\d+)", (last_lines(console, "SIM: gun", 1) or [""])[0])
        return {"gun": m.group(1).lower(), "long": m.group(2) == "1", "on": m.group(3) == "1", "shells": int(m.group(4)), "rounds": int(m.group(5))} if m else {}

    def load(gun, rounds, let_go):
        """The gun in hand with this many rounds, the left hand as asked, no button down."""
        press(let_go)
        asked[0] += 1
        pipe_ask(proc.pid, ["set sim.ask %d" % (asked[0] * 1000 + gun * 100 + rounds)])
        time.sleep(2.5)
        return now()

    def count(key):
        return len(last_lines(console, key, 100000))

    def step(name, ok, seen):
        rl["steps"].append({"step": name, "ok": bool(ok), "seen": seen})
        print("   %-62s %s  %s" % (name, "ok  " if ok else "FAIL", seen))

    print("7. the hand rules:")
    pipe_ask(proc.pid, ["set vr.handrules_debug 1"])
    B.head(EYE, 0, 0)

    # who is long, and does the left grip let go of it
    s = load(0, 6, False)
    step("the shotgun: long, both hands on", s.get("gun") == "pumpaction" and s["long"] and s["on"] and s["shells"] == 6, s)
    s = load(0, 6, True)
    step("left grip held: the hand is off", s.get("long") and not s["on"], s)

    # ASH-058: one trigger pull each way; six pellets a shot
    def shot(gun, let_go):
        before = load(gun, 6, let_go)
        n = count("One-handed: shot turned")
        press(let_go, trigger=1.0)
        time.sleep(0.25)
        press(let_go)
        time.sleep(1.5)
        lines = last_lines(console, "One-handed: shot turned", 100000)[n:]
        turned = [tuple(float(x) for x in re.search(r"turned (-?[\d.]+), (-?[\d.]+)", l).groups()) for l in lines]
        after = now()
        fired = (before.get("shells", 0) - after.get("shells", 0)) + (before.get("rounds", 0) - after.get("rounds", 0))
        return fired, turned

    n = count("One-handed: shot turned")
    time.sleep(1.5)
    n = count("One-handed: shot turned") - n
    step("one-handed, not firing: the laser sight's ray stays straight", s.get("long") and not s.get("on") and n == 0, {"rays turned": n})
    fired, turned = shot(0, True)
    widest = max((max(abs(a), abs(b)) for a, b in turned), default=0)
    step("shotgun one-handed: every pellet scattered, none past 9.2 degrees", fired >= 1 and len(turned) == 6 * fired and 0 < widest <= 9.2,
         {"fired": fired, "pellets": len(turned), "widest": widest, "turned": turned[:6]})
    B.mirror_shot(h, os.path.join(out, "15-one-handed-shot.png"))
    fired, turned = shot(0, False)
    step("CONTROL both hands on: no scatter", fired >= 1 and not turned, {"fired": fired, "scattered": len(turned)})
    fired, turned = shot(1, True)
    step("the pistol one-handed: fully accurate", fired >= 1 and not turned, {"fired": fired, "scattered": len(turned)})

    # ASH-060: B, then the trigger on an empty gun; a pump reload adds its first shell within about two seconds
    def reload(let_go, rounds, **button):
        load(0, rounds, let_go)
        n = count("Reload: waits")
        press(let_go, **button)
        time.sleep(0.4)
        press(let_go)
        time.sleep(3.0)
        return now().get("shells"), count("Reload: waits") - n

    got, _ = reload(True, 2, b=True)
    step("B one-handed: nothing loaded", got == 2, {"shells": got})
    got, _ = reload(False, 2, b=True)
    step("CONTROL B with both hands on: it reloads", got is not None and got > 2, {"shells": got})
    got, waits = reload(True, 0, trigger=1.0)
    step("trigger on an empty gun, one-handed: one click, stays empty", got == 0 and waits == 1, {"shells": got, "refusals logged": waits})
    got, waits = reload(False, 0, trigger=1.0)
    step("CONTROL the same with both hands on: it reloads", got is not None and got > 0 and waits == 0, {"shells": got, "refusals logged": waits})
    pipe_ask(proc.pid, ["set vr.reload_two_hands 0"])
    time.sleep(1.2)
    got, _ = reload(True, 2, b=True)
    step("the reload setting off: B one-handed reloads", got is not None and got > 2, {"shells": got})
    pipe_ask(proc.pid, ["set vr.reload_two_hands 1", "set vr.handrules_debug 0"])
    press()
    B.head(EYE, 0, -30)
    rl["all_ok"] = all(s["ok"] for s in rl["steps"])
    print("   THE HAND RULES:", "PASS" if rl["all_ok"] else "FAIL")
    res["rules"] = rl


def run_check(console, res):
    """8. running by a click of the left stick; the left grip only lets go of the gun."""
    rn = {"steps": []}

    def put(stick=0.0, click=False, let_go=False, wait=0.9):
        inp = B.I.Input().mode(poses="set", buttons="set")
        for hand, pos in ((B.S.HAND_RIGHT, HANDS[0]), (B.S.HAND_LEFT, HANDS[1])):
            pose = B.I.pose_from_ypr(B.turned(pos), B.FACE, 0, 0)
            left = hand == B.S.HAND_LEFT
            inp.hand(hand, grip=pose, aim=pose, trigger=0.0, squeeze=float(let_go and left), stick=(0.0, stick if left else 0.0),
                     stick_click=click and left)
        B.I.write(inp)
        time.sleep(wait)

    def now():
        m = re.search(r"SIM: move fwd (-?\d+) run (\d) user2 (\d) always (\d) speed ([\d.]+) on (\d)", (last_lines(console, "SIM: move", 1) or [""])[0])
        return dict(zip(("fwd", "run", "user2", "always", "speed", "on"), (float(x) if "." in x else int(x) for x in m.groups()))) if m else {}

    def step(name, ok, seen):
        rn["steps"].append({"step": name, "ok": bool(ok), "seen": seen})
        print("   %-62s %s  %s" % (name, "ok  " if ok else "FAIL", seen))

    def keys():
        return len(last_lines(console, "SIM: the stick click reached its key", 100000))

    print("8. running by the left stick:")
    put()
    k0 = keys()
    put(1.0)
    walk = now()
    step("stick forward, no click: walks", walk.get("fwd", 0) > 0 and not walk["run"], walk)
    put(1.0, click=True, wait=0.15)
    put(1.0)
    s = now()
    step("clicked, then the click let go: runs, twice the push", s.get("run") and s["fwd"] >= 1.8 * walk.get("fwd", 1e9) and not s["always"], s)
    step("  and both hands are still on the gun", s.get("on") == 1, s.get("on"))
    put()
    put(1.0)
    s = now()
    step("stick let go, forward again: walks", s.get("fwd", 0) > 0 and not s["run"], s)
    put(1.0, let_go=True)
    s = now()
    step("the left grip: lets go of the gun, does NOT run (its key is seen)", s.get("fwd", 0) > 0 and not s["run"] and not s["on"] and s["user2"], s)
    put(1.0)
    put(1.0, click=True, wait=0.6)
    put()
    put(1.0)
    s = now()
    step("click held: always-run on, runs without a click", s.get("run") and s["always"], s)
    put(1.0, click=True, wait=0.6)
    put(1.0)
    s = now()
    step("held again: off, walks", s.get("fwd", 0) > 0 and not s["run"] and not s["always"], s)
    step("no click reached the key it is bound to (use item)", keys() == k0, keys() - k0)
    pipe_ask(CONTROL_PID[0], ["set vr.stick_run 0"])
    put(1.0, wait=1.2)
    put(1.0, click=True, wait=0.15)
    put(1.0)
    s = now()
    step("CONTROL the setting off: the click is its old key, no running", s.get("fwd", 0) > 0 and not s["run"] and keys() == k0 + 1, dict(s, keys=keys() - k0))
    pipe_ask(CONTROL_PID[0], ["set vr.stick_run 1"])
    put(wait=1.2)
    B.hands(*HANDS)
    rn["log"] = last_lines(console, "Always run:", 6)
    rn["all_ok"] = all(s["ok"] for s in rn["steps"])
    print("   RUNNING:", "PASS" if rn["all_ok"] else "FAIL")
    res["run"] = rn


CONTROL_PID = [0]


def main():
    modes = set(sys.argv[1:])
    if modes - {"noapp", "zones", "hold", "rules"} or ("rules" in modes and modes & {"zones", "hold"}):
        sys.exit("modes: noapp, zones, hold (these add up), rules (with noapp only)")
    with_app = "noapp" not in modes
    zones = "zones" in modes
    hold = "hold" in modes
    rules = "rules" in modes
    out = os.path.join(HERE, "build", "sim-evp")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".png"):
            os.remove(os.path.join(out, f))
    engine = A.ENGINE
    if not os.path.isdir(engine):
        shutil.copytree(os.path.join(B.DEV, "engine-oc"), engine)
    shutil.copy(os.path.join(B.BUILD_OUT, "gzdoom.exe"), os.path.join(engine, "gzdoomvr.exe"))
    shutil.copy(os.path.join(B.BUILD_OUT, "gzdoom.pk3"), os.path.join(engine, "gzdoom.pk3"))
    exe = os.path.join(engine, "gzdoomvr.exe")
    evp_dir = os.path.join(engine, "evp")
    shutil.rmtree(evp_dir, ignore_errors=True)          # so "the engine makes the folder" is part of the check
    simpack = os.path.join(HERE, "build", "avatarsim.pk3")
    with zipfile.ZipFile(simpack, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("zscript.txt", RULES_ZS if rules else ZONES_ZS if (zones or hold) else A.SIM_PACK_ZS)
        z.writestr("cvarinfo.txt", "server bool sim_long = false;\nserver int sim_ask = 0;\n")
        z.writestr("mapinfo.txt", 'GameInfo\n{\n\tAddEventHandlers = "AvatarSimHandler"\n}\n')
    files = [os.path.join(B.RES, n) for n in ("AshesSAMenu.pk3", "lightmodepatch.pk3", "Ashes2063Enriched2_23.pk3",
                                                "Ashes2063EnrichedFDPatch.pk3")]
    files += [os.path.join(A.FIT, "QuestAvatar_body_fit.pk3")]
    if rules:
        sys.path.insert(0, os.path.join(HERE, "..", "..", "handrules"))
        import build_handrules
        longguns = os.path.join(HERE, "build", "Ashes2063_hand_rules_test.pk3")
        print("long guns:", ", ".join(build_handrules.build(longguns)))
        # the weapons kit's own keys (kit/gz_shotgun.py) come first, as they would with our 3D guns loaded: there the left grip runs
        kitkeys = os.path.join(HERE, "build", "kitkeys.pk3")
        with zipfile.ZipFile(kitkeys, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("keyconf.shotgun", 'alias +tefagrip "+speed; +user2"\nalias -tefagrip "-speed; -user2"\ndefaultbind LShoulder +tefagrip\n')
        files += [kitkeys, longguns]
    files += [simpack]
    cfg = os.path.join(B.DEV, "ashes-sim-questavatar.ini")
    console = os.path.join(out, "console.log")
    if os.path.exists(console):
        os.remove(console)

    print("bench start:", subprocess.run(B.VRBENCH + ["start", exe], capture_output=True, text=True).stdout.strip()[-120:])
    B.hands(*HANDS)
    B.head(EYE, 0, -30)
    args = ["-iwad", os.path.join(B.RES, "freedoom-0.12.1", "freedoom2.wad"), "-file", *files, "-config", cfg,
            "+vr_mode", "10", "+vid_fullscreen", "0", "+win_w", "1280", "+win_h", "720", "+set", "language", "enu",
            "-skill", "3", "+map", "MAP01", "+snd_musicvolume", "0", "+i_pauseinbackground", "0",
            "+vid_activeinbackground", "1", "+use_mouse", "0", "+set", "rsqav_debug", "1", "+set", "rsqav_cull", "0",
            "+vr_evp", "1", "+vr_evp_debug", "1", "+vr_evp_groups", "vr rsqav sim", "+vr_grip_hold", "1", "+vr_grip_hold_always", "1",
            "+logfile", console]
    env = dict(os.environ, XR_RUNTIME_JSON=os.path.join(B.SIM, "openxr_simulator.json"))
    log = open(os.path.join(out, "game.log"), "w")
    front_before = ctypes.windll.user32.GetForegroundWindow()
    proc = subprocess.Popen([exe, *args], cwd=engine, stdout=log, stderr=subprocess.STDOUT, env=env)
    res = {}
    win = Window(evp_dir)
    app = None
    try:
        t0 = time.time()
        h = None
        while time.time() - t0 < 180 and proc.poll() is None:
            lv = [w for w in B.windows_of(proc.pid) if " - " in w[1] and not w[1].startswith("OpenXR Simulator")]
            if lv:
                h = lv[0][0]
                break
            time.sleep(0.5)
        if not h:
            print("no level window; exited:", proc.poll())
            return
        if front_before and ctypes.windll.user32.GetForegroundWindow() != front_before:
            B.g.fg(front_before)
        time.sleep(12)
        state = os.path.join(evp_dir, "evp_state.json")

        # 1. the state file
        res["folder_made"] = os.path.isdir(evp_dir)
        res["state_before_window"] = os.path.exists(state)
        win.start()
        win.on = True
        time.sleep(2.5)
        try:
            st = json.load(open(state))
        except (OSError, ValueError) as e:
            st = {"error": str(e)}
        res["state"] = {k: st.get(k) for k in ("game", "tabs", "gun", "gunname", "fly", "error")}
        res["state_has"] = [k for k in ("cam_w", "hmd_room", "fly_w", "gun_w", "rhand_w", "lhand_w") if k in st]
        m1 = os.path.getmtime(state) if os.path.exists(state) else 0
        time.sleep(1.0)
        m2 = os.path.getmtime(state) if os.path.exists(state) else 0
        res["state_rewritten"] = m2 > m1
        print("1. state:", json.dumps(res["state"]), res["state_has"], "rewritten", res["state_rewritten"],
              "| folder made by the engine:", res["folder_made"], "| written before the window:", res["state_before_window"])

        # 2. the fly camera
        time.sleep(1.5)
        before = body_line(console)
        B.mirror_shot(h, os.path.join(out, "1-before.png"))
        win.fly = True
        time.sleep(1.5)
        x, y, z = B.turned((0.55, EYE, 0.25))
        B.vb_sim.head(x, y, z, 40 + B.FACE, -30)         # half a metre to the side, a little back, turned 40 degrees
        time.sleep(3.0)
        flown = body_line(console)
        B.mirror_shot(h, os.path.join(out, "2-fly-moved.png"))
        try:
            st = json.load(open(state))
        except (OSError, ValueError):
            st = {}
        cam, flyw = st.get("cam_w"), st.get("fly_w")
        res["fly"] = {"state_fly": st.get("fly"), "body_before": before, "body_flown": flown, "same": before == flown and before is not None,
                      "kept_head": cam[:3] if cam else None, "real_head": flyw[:3] if flyw else None}
        if cam and flyw:
            res["fly"]["flown_cm"] = round(100 * sum((a - b) ** 2 for a, b in zip(cam[:3], flyw[:3])) ** 0.5, 1)
        print("2. fly:", json.dumps(res["fly"]))
        print("   ", (last_lines(console, "EVP: fly", 1) or ["(no EVP line)"])[0][:230])
        win.fly = False                                   # the control: the same head, FLY off: the body must follow now
        time.sleep(3.5)
        moved = body_line(console)
        B.mirror_shot(h, os.path.join(out, "3-nofly-moved.png"))
        res["control"] = {"body_moved_head_no_fly": moved, "differs_from_before": moved != before}
        print("   control (FLY off, head still moved):", moved, "| differs:", moved != before)
        B.head(EYE, 0, -30)
        time.sleep(2.5)
        B.mirror_shot(h, os.path.join(out, "4-back.png"))
        res["back"] = body_line(console)
        print("   back:", res["back"])

        # 3. the Game tab's pipe
        ans = pipe_ask(proc.pid, ["list"])
        if ans is None:
            res["pipe"] = "could not open"
            print("3. pipe: could not open")
        else:
            vars_ = [l.split(" ", 2)[2] for l in ans[0] if " + var " in l or l.split(" ", 2)[1:2] == ["+"] and "var " in l]
            names = {}
            for l in ans[0]:
                m = re.match(r"^\d+ \+ var (\S+) (\S+) (\S+) (.*?) \| (.*)$", l)
                if m:
                    names[m.group(1)] = (m.group(2), m.group(4), m.group(5))
            groups = {}
            for n in names:
                groups[n.split(".")[0]] = groups.get(n.split(".")[0], 0) + 1
            res["pipe"] = {"listed": len(names), "groups": groups}
            key = "rsqav.grip_fwd" if "rsqav.grip_fwd" in names else next((n for n in names if names[n][0] == "f32"), None)
            print("3. pipe: %d settings listed, groups %s; trying %s = %s" % (len(names), groups, key, names.get(key)))
            if key:
                pipe_ask(proc.pid, ["set %s 3.5" % key])
                time.sleep(1.5)
                a2 = pipe_ask(proc.pid, ["get %s" % key]) or [[]]
                res["pipe"]["set_3.5_reads"] = a2[0]
                cv = key.replace(".", "_", 1)
                print("   after set 3.5:", a2[0], "| console:", last_lines(console, cv, 1))
                pipe_ask(proc.pid, ["set %s %s" % (key, names[key][1])])
                time.sleep(1.5)
                a3 = pipe_ask(proc.pid, ["get %s" % key]) or [[]]
                res["pipe"]["put_back_reads"] = a3[0]
                print("   put back:", a3[0])
            print("   ", (last_lines(console, "EVP: fly", 1) or ["(no EVP line)"])[0][:230])
        for l in last_lines(console, "EVP: ", 40):
            if "EVP: fly" not in l:
                print("   LOG:", l[:200])

        if zones:
            zones_check(win, evp_dir, state, console, h, out, proc, res)
        if hold:
            hold_check(win, state, console, h, out, proc, res)
        if rules:
            rules_check(console, h, out, proc, res)
            CONTROL_PID[0] = proc.pid
            run_check(console, res)

        # 4. the real window
        win.stop = True
        if with_app:
            time.sleep(2.5)                                # the engine takes the play window for gone
            appexe = os.path.join(EVP_REPO, "dist", "EnhancedVRPresence.exe")
            si = subprocess.STARTUPINFO()
            si.dwFlags = 1
            si.wShowWindow = 7                             # minimised, not activated
            app = subprocess.Popen([appexe, "--game", engine], startupinfo=si)
            time.sleep(8)
            if front_before and ctypes.windll.user32.GetForegroundWindow() != front_before:
                B.g.fg(front_before)
            t = subprocess.run([sys.executable, os.path.join(EVP_REPO, "tools", "texts.py"), "Ashes"], capture_output=True, text=True)
            if zones:
                t2 = subprocess.run([sys.executable, os.path.join(EVP_REPO, "tools", "texts.py"), "grip"], capture_output=True, text=True)
                res["app_grip_texts"] = t2.stdout.strip()[:600]
                print("   the window's texts with 'grip':", res["app_grip_texts"])
            res["app_status"] = (t.stdout.strip() or t.stderr.strip())[:400]
            print("4. the window says:", res["app_status"])
            try:
                res["evp_json_by_app"] = open(os.path.join(evp_dir, "evp.json")).read()[:200]
            except OSError:
                res["evp_json_by_app"] = None
            print("   its evp.json:", res["evp_json_by_app"])
    finally:
        win.stop = True
        if app is not None and app.poll() is None:
            for hw, t in B.g.all_windows():
                p = ctypes.wintypes.DWORD()
                ctypes.windll.user32.GetWindowThreadProcessId(hw, ctypes.byref(p))
                if p.value == app.pid:
                    ctypes.windll.user32.PostMessageW(hw, 0x0010, 0, 0)     # WM_CLOSE: its own way out
            try:
                app.wait(10)
            except subprocess.TimeoutExpired:
                print("the window did not close by itself")
        if proc.poll() is None:
            B.g.quit(proc, timeout=40)
        log.close()
        subprocess.run(B.VRBENCH + ["stop"], capture_output=True, text=True)
        res["exit"] = proc.returncode
        json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1)
        print("exit", proc.returncode)
        for l in last_lines(console, "cript error", 5) + last_lines(console, "rror:", 5):
            print("  LOG:", l[:240])


if __name__ == "__main__":
    main()
