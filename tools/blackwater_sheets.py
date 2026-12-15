"""Picture sheets for Ashes Blackwater's new enemies and guns (2026-12-15, Tefa: "carry on with Blackwater models").
Each prompt was checked against the game's own sprite (overnight 2026-12-15/game refs/blackwater/, list in
blackwater_list.txt). Enemies get four different looks on one sheet (the signal colour by weapon worn clearly, dimmed
later by overnight_make.py --dim); guns get four seeds of one prompt. Then Claude picks (3 looks per enemy, 1 per gun)
and queues overnight_make.py lines, like the overnight run.
Usage: python blackwater_sheets.py [name ...]   (no names = all; a sheet already made is skipped)"""
import os
import subprocess
import sys

OUT = r"D:\Ashes 2063\3D blender\overnight 2026-12-15\blackwater"
PICK = r"D:\ComfyUI models\pick_sheet.py"
PERSON = (", full body standing in A-pose with arms slightly away from the body, empty hands, front view, video game "
          "character, studio photo, plain white background, soft even lighting, no shadow on the floor, whole figure in "
          "frame from head to boots")
MONSTER = (", full body standing with arms slightly away from the body, front view, video game monster, studio photo, "
           "plain white background, soft even lighting, no shadow on the floor, whole figure in frame from head to feet")
SITTING = (", full body sitting on the ground, front view, video game character, studio photo, plain white background, "
           "soft even lighting, no shadow on the floor, whole figure in frame")
GUN = (", whole weapon seen exactly from the side, pointing right, gun only, no hands, no text, studio product photo, "
       "plain white background, soft even lighting, whole object in frame")

MANSLAYER = ("a hulking post-apocalyptic cannibal brute with pink-purple scarred skin and a bald stitched head, ragged "
             "rags and leather straps, a large black police riot shield with a white POLICE label strapped to the left "
             "forearm, %s")
HAMMER = ("a giant armoured mutant cannibal warlord, heavy grey riveted armour plates over the chest and spiked "
          "shoulders, a rocket launcher pod with four tubes mounted on the left shoulder, a heavy steel plate over the "
          "groin, a pink scarred face with a crude mask and an orange crest of hair, a red cloth skirt with chains, "
          "grey-green trousers, huge arms, %s, empty hands")
GOON = ("a post-apocalyptic gang boss, a gas mask with round goggles, a bare muscular chest with crossed leather straps "
        "and ammo bandoliers, olive camouflage cargo trousers, brown leather boots, %s")
GUARD = ("a post-apocalyptic military soldier, a dark grey helmet with a black gas mask and goggles, dark grey-blue "
         "camouflage combat fatigues, %s, chest pouches, knee pads, black boots, worn")
SICK = ("a sick weak man of a hooded cult, a dark grey hood, a gas mask with two glowing yellow eyes, %s, thin grey "
        "bandaged arms resting on the knees, ragged black cloth pooled around him, slumped")

ENEMY = {
    "manslayer_cannibal": [MANSLAYER % x + PERSON for x in (
        "a dark red bandana over the mouth", "a dark red blood-stained butcher apron",
        "dark red war paint over the eyes and dark red wrist wraps", "dark red ragged trousers and red boots")],
    "wendigo": [x + MONSTER for x in (
        "a tall gaunt emaciated humanoid creature with charcoal-black skin stretched over the bones, tall branching deer "
        "antlers growing from its skull, a long thin skull face with hollow white eyes, very long thin arms with long "
        "claws, dark red streaks of blood down its chest",
        "a tall gaunt emaciated humanoid creature with dark grey rotting skin, a bleached deer skull for a head with "
        "branching antlers, glowing white eye holes, very long arms with hooked claws, dark red blood on the hands",
        "a tall starving humanoid creature with ash-black skin and visible ribs, short broken antlers, a gaping fanged "
        "mouth, white pupil-less eyes, very long arms with long black claws, dark red blood streaks",
        "a tall thin hunched humanoid creature with black skin and patches of matted dark fur, curved antlers, a long "
        "skeletal face, white glowing eyes, very long arms with claws, dark red streaks on its legs")],
    "the_hammer_final": [HAMMER % x + MONSTER for x in (
        "rusty grey armour", "dark iron armour with orange warning stripes", "battered grey armour with red rivets",
        "scorched black armour")],
    "goons_boss": [GOON % x + PERSON for x in (
        "a tall dark green mohawk", "a dark green sleeveless jacket", "a dark green bandana on the head and dark green "
        "arm wraps", "dark green shin guards and a dark green belt")],
    "new_guard_commando": [GUARD % x + PERSON for x in (
        "a dark blue armband", "a dark blue scarf", "dark blue shoulder plates", "a dark blue chest rig")],
    "new_guard_shotgunner": [GUARD % x + PERSON for x in (
        "a dark red armband", "a dark red scarf", "dark red shoulder plates", "a dark red chest rig")],
    "new_guard_heavy": [GUARD % x + ", a heavier build with extra armour plates and ammo belts" + PERSON for x in (
        "dark blue shoulder plates", "a dark blue armband and a dark blue helmet stripe", "a dark blue chest plate",
        "dark blue knee pads and a dark blue scarf")],
    "blackwater_sick_1": [SICK % x + SITTING for x in (
        "a dark green scarf round the neck", "a dark green rag over the shoulders", "a dark grey scarf",
        "a moss green shawl")],
    "blackwater_sick_2": [SICK % x + SITTING for x in (
        "a rust orange patch on one shoulder and tan bandages", "brown leather shoulder straps",
        "a tan cloth sash", "rust brown arm wraps")],
}
GUNS = {   # name: (prompt, wide)
    "battle_rifle_2": ("a post-apocalyptic FAL battle rifle with worn wooden furniture, a grey steel receiver, a large "
                       "square red-dot sight on top and a cylindrical flashlight clamped beside the barrel", True),
    "choka_fal": ("a post-apocalyptic FAL battle rifle with dark red-brown wooden furniture, a grey steel receiver, a large "
                  "square red-dot sight on top, a cylindrical flashlight beside the barrel and a long muzzle brake", True),
    "grenade_launcher": ("a post-apocalyptic M79 grenade launcher, a single short fat dark grey steel barrel that breaks "
                         "open, a flip-up leaf sight, a worn wooden stock and fore-end", True),
    "michonne_special": ("a post-apocalyptic Ingram machine pistol with a long magazine, a big flat steel plate bolted on "
                         "its side with a red skull painted on it, scratched grey metal", False),
    "michonne_ultra": ("a post-apocalyptic Ingram machine pistol with a long magazine, a black armoured plate bolted on its "
                       "side with a red horned helmet emblem painted on it, dark gunmetal", False),
    "lazer_gun": ("a sleek retro sci-fi ray rifle with a long rounded dark blue-black body, a thin red line along its side "
                  "and a small sight on top, scratched", True),
}

names = sys.argv[1:] or list(ENEMY) + list(GUNS)
for n in names:
    d = os.path.join(OUT, n)
    if os.path.exists(os.path.join(d, n + "_sheet.png")):
        print(n, "sheet already made"); continue
    if n in ENEMY:
        cmd = [sys.executable, PICK, d, n, "||".join(ENEMY[n]), "4", "1"]
    else:
        p, wide = GUNS[n]
        cmd = [sys.executable, PICK, d, n, p + GUN, "4", "1"] + (["1344", "768"] if wide else [])
    print(n, "...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(n, "exit", r.returncode, (r.stdout + r.stderr).strip()[-200:], flush=True)
