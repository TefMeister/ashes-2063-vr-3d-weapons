"""Writes the three test launchers for the 2026-11-27 Meshy set (one per episode) into the game folder, and their
shortcuts into the desktop "ashes tests" folder (Tefa: every new Ashes test launcher gets one there).
    python m2_launchers.py [ep1 afterglow hardreset ep1new ep1cubes]        (nothing named: the first three)
ep1new = the Episode 1 weapons remade on 2026-12-23 (ep1forge/, ASH-069), every one of them, in their own launcher.
ep1cubes = the same fourteen in big mixed Voxel CubeKit cubes (2026-12-24, ASH-071). Never both sets at once: the models
have the same names inside.
Tefa: "remove all weapons from the game that we have used before, lantern as well": each launcher loads only the new
packs of its own episode (pk3/<episode>/), the new lantern, and the helpers that are not guns (fire lights, VR fixes,
two-handed aim), on our GZDoomVR build (the off-hand lantern needs it). Every first-version weapon of the episode is
given at the start (no upgrades), with plenty of ammunition."""
import glob
import os
import subprocess
import sys

OUT = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "meshy set 2026-11-27")
GAME = os.path.join("C:" + os.sep, "NonSteam", "Ashes 2063 VR")
TESTS = os.path.join(os.path.expanduser("~"), "Desktop", "doom and ashes stuff", "ashes tests")
HELPERS = [os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", p) for p in (
    r"fire lights\Ashes2063_fire_lights_test.pk3", r"vr fixes\Ashes2063_vr_fixes_test.pk3",
    r"two-handed\Ashes2063_two_handed_VR_test.pk3")]
LANTERN = os.path.join(OUT, "pk3", "lantern", "Ashes2063_m2_lantern_VR_test.pk3")
EPISODES = {
    "ep1": dict(title="Ashes 2063", files=[r".\Resources\Ashes2063Enriched2_23.pk3", r".\Resources\Ashes2063EnrichedFDPatch.pk3"],
                give="Crowbar Glock revolver pumpaction SawedOff Ingram JunkerMusket FAL JACKHAMMER NapalmGun pipebomb "
                     "Lantern LanternFound", start="revolver",
                ammo="NineMilAmmo Shotgunammo Slugammo Falammo NapalmAmmo PipeAmmo fortyfiveAmmo Hammergas Chips"),
    "afterglow": dict(title="Afterglow", files=[r".\Resources\AshesAfterglow1_16.pk3"],
                      give="Crowbar Glock revolver pumpaction SawedOff Ingram M16 JunkerMusket JACKHAMMER NapalmGun "
                           "pipebomb Lazergun KillerPig Lantern", start="M16",
                      ammo="NineMilAmmo Shotgunammo SlugAmmo rifleammo NapalmAmmo PipeAmmo fortyfiveammo Hammergas "
                           "LazerAmmo Chips"),
    "hardreset": dict(title="Hard Reset", files=[r".\Resources\AshesHardReset_105.pk3"],
                      give="Crowbar PolicePistol Leveraction HunterShotgun ModRifle1 NapalmGun pipebomb Xbow "
                           "Thumper BowlBallWeapon", start="PolicePistol",
                      ammo="NineMilammo Hollowpointammo Shotgunammo rifleammo XbowAmmo thumperammo thumperloaded "
                           "BowlingAmmo NapalmAmmo PipeAmmo"),
}
EP1NEW = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "ep1 forge 2026-12-23")
EPISODES["ep1new"] = dict(
    EPISODES["ep1"], packs=os.path.join(EP1NEW, "pk3", "ep1"), out=EP1NEW, start="SawedOff",
    give="Crowbar Glock revolver pumpaction pumpaction2 SawedOff Ingram Ingram2 Ingram3 JunkerMusket FAL JACKHAMMER NapalmGun "
         "pipebomb Lantern LanternFound",
    bat="Play Ashes 2063 VR (new Episode 1 guns)", lnk="Ashes 2063 VR - new Episode 1 guns", icon="Ashes2063_VR.ico",
    heading="ALL FOURTEEN EPISODE 1 GUNS, REMADE (2026-12-23)",
    about=["Every gun made again from the game's own pictures, in cubes; no hands yet.",
           "You start with the sawed-off; the others are on their usual slots."],
    extra="+snd_musicvolume 0 ")
EP1CUBES = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "ep1 cubekit 2026-12-24")
EPISODES["ep1cubes"] = dict(
    EPISODES["ep1new"], packs=os.path.join(EP1CUBES, "pk3", "ep1"), out=EP1CUBES,
    bat="Play Ashes 2063 VR (Episode 1 guns in mixed cubes)", lnk="Ashes 2063 VR - Episode 1 guns in mixed cubes",
    heading="ALL FOURTEEN EPISODE 1 GUNS IN MIXED CUBES (2026-12-24)",
    about=["The same guns as the launcher new Episode 1 guns, in bigger cubes of four sizes; no hands yet.",
           "You start with the sawed-off; the others are on their usual slots."])
HANDS = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "hand rules")
# The Scavenger, the first gun set, the hand rules and the hands' holds in one game (ASH-053, ASH-069). Its settings file is the body
# test's, with the gun's tilt Tefa tuned in the headset (-50; the body test still had -40) and the two-handed settings on.
EPISODES["ep1body"] = dict(
    EPISODES["ep1new"], packs=EPISODES["ep1new"]["packs"], bat="Play Ashes 2063 VR (Scavenger and new Episode 1 guns)",
    lnk="Ashes 2063 VR - Scavenger and new Episode 1 guns", engine="gzdoomvr-scavenger", ini="ashes-vr-scavenger.ini",
    ini_from=("ashes-vr-questavatar.ini", {"openvr_weaponRotate": "-50", "vr_two_handed_draw": "true", "vr_two_handed_max_disagree": "180",
                                           "vr_two_handed_min_sep": "0", "vr_weapon_glide": "false", "snd_musicvolume": "0"}),
    after=[os.path.join(EP1NEW, "body", "pack", "scavenger.pk3"), os.path.join(HANDS, "Ashes2063_hand_rules_test.pk3"),
           os.path.join(HANDS, "Ashes2063_hand_holds_test.pk3")],
    heading="THE SCAVENGER'S BODY AND THE NEW EPISODE 1 GUNS (2026-12-24)",
    about=["Your own body, both hands on every gun, and the hands go along with each reload.",
           "The holds are only a start: the finger poses are yours to make, in Enhanced VR Presence (Hand poses).",
           "Left grip lets go of the gun. Click the left stick while pushing forward to run."])


def packs_of(ep):
    """The weapon packs of an episode's set."""
    return sorted(glob.glob(os.path.join(EPISODES[ep].get("packs") or os.path.join(OUT, "pk3", ep), "*.pk3")))


def bat(ep, e):
    packs = HELPERS + [LANTERN] + packs_of(ep) + e.get("after", [])
    names = sorted(os.path.splitext(os.path.basename(p))[0][3:].replace("_", " ") for p in packs_of(ep))
    lines = ["@echo off", 'cd /d "%~dp0"', "setlocal enabledelayedexpansion",
             "echo ============================================================",
             "echo  %s VR - %s" % (e["title"].upper(), e.get("heading", "MESHY SET TEST (2026-11-27)")),
             "echo."]
    lines += ["echo  " + t for t in e.get("about", ["Only the new Meshy cube guns and the new lantern, no hands.",
                                                    "First versions only; the upgrades come later."])]
    lines += ["echo  In here: " + ", ".join(names) + ".",
             "echo.", "echo  PUT THE HEADSET ON AND CONNECT IT FIRST.",
             "echo ============================================================", "echo.", 'set "MISSING="']
    for p in packs:
        lines += ['if not exist "%s" (set "MISSING=1" & echo  *** NOT FOUND: %s)' % (p, p)]
    lines += ["if defined MISSING (", "  echo.", "  echo  A mod file is missing. Nothing was launched.", "  pause",
              "  exit /b 1", ")"]
    gives = " ".join("+give %s" % w for w in e["give"].split()) + " " + \
        " ".join("+give %s 999" % a for a in e["ammo"].split())
    files = " ".join('"%s"' % f for f in [r".\Resources\AshesSAMenu.pk3", r".\Resources\lightmodepatch.pk3"]
                     + e["files"] + packs)
    engine, ini = e.get("engine", "gzdoomvr-tefa"), e.get("ini", "ashes-vr-3dtest.ini")
    lines.append(r'".\%s\gzdoomvr.exe" -iwad ".\Resources\freedoom-0.12.1\freedoom2.wad" -file %s '
                 r'-config ".\%s\%s" +set language "enu" +vr_mode 10 -skill 3 +map MAP01 '
                 r'%s +use %s +set vr_two_handed_min_sep 0 +set vr_two_handed_max_disagree 180 +set vr_weapon_glide 0 '
                 r'%s%%*' % (engine, files, engine, ini, gives, e["start"], e.get("extra", "")))
    lines.append("endlocal")
    return "\r\n".join(lines) + "\r\n"


def shortcut(target, name, icon=None):
    lnk = os.path.join(TESTS, name + ".lnk")
    ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut('%s'); $s.TargetPath='%s'; "
          "$s.WorkingDirectory='%s'; %s$s.Save()"
          % (lnk, target, GAME, "$s.IconLocation='%s,0'; " % os.path.join(GAME, icon) if icon else ""))
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    return lnk


def settings(e):
    """The launcher's own settings file, made once from another one; Tefa's changes in it are never overwritten."""
    folder = os.path.join(GAME, e["engine"])
    out = os.path.join(folder, e["ini"])
    if os.path.exists(out):
        return "kept " + e["ini"]
    lines, left = open(os.path.join(folder, e["ini_from"][0]), encoding="utf-8").read().splitlines(), dict(e["ini_from"][1])
    for i, line in enumerate(lines):
        k = line.partition("=")[0]
        if k in left:
            lines[i] = "%s=%s" % (k, left.pop(k))
    at = next(i for i, line in enumerate(lines) if line.startswith("openvr_weaponRotate=")) + 1
    lines[at:at] = ["%s=%s" % kv for kv in left.items()]
    open(out, "w", encoding="utf-8", newline="\r\n").write("\n".join(lines) + "\n")
    return "made " + e["ini"]


if __name__ == "__main__":
    for ep in sys.argv[1:] or ["ep1", "afterglow", "hardreset"]:
        e = EPISODES[ep]
        if not packs_of(ep):
            continue
        if e.get("ini_from"):
            print(settings(e))
        path = os.path.join(GAME, e.get("bat", "Play %s VR (meshy set 27-11)" % e["title"]) + ".bat")
        with open(path, "w", newline="") as f:
            f.write(bat(ep, e))
        print(path, "->", shortcut(path, e.get("lnk", "meshy set - " + e["title"]), e.get("icon")))
