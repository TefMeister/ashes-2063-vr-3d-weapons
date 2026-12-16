"""Picture sheets for the Ashes non-enemy people: townsfolk, traders, guards and named characters of every episode
(2026-12-16, Tefa: "make the non enemy people who populate the Wall and other towns ... throughout all the games and
episodes combined"). The list is AshesBlackwater.pk3 Actors/NPC/npcs.txt, which holds Episode 1's, Afterglow's and Hard
Reset's people too (Nomad adds none). Each prompt was written against the game's own sprite (game refs/townsfolk/,
_all_townsfolk.png). Classes that share one sprite are made once (TownMilitia = MilitiaLeader = RJTownMilitia;
PorcelainFriendly = PorcelainCutscene); MILLERWOUNDED (lying down) is left out.
One look per person (4 seeds of the one prompt, Claude picks 1): each is a named character or one sprite of a set that
already varies. TownMilitia, the guard seen everywhere, gets four different looks (Claude picks 3).
No signal colours: these people are not enemies.
Usage: python townsfolk_sheets.py [name ...]   (no names = all; a sheet already made is skipped)
Then: python townsfolk_sheets.py --queue <picks.txt>  writes queue lines (picks.txt: "<name> <n> [<n> <n>]" per line)."""
import os
import subprocess
import sys

OUT = r"D:\Ashes 2063\3D blender\overnight 2026-12-15\townsfolk"
PICK = r"D:\ComfyUI models\pick_sheet.py"
STAND = (", full body standing in A-pose with arms slightly away from the body, empty hands, front view, video game "
         "character, post-apocalyptic wasteland town, studio photo, plain white background, soft even lighting, no shadow "
         "on the floor, whole figure in frame from head to boots")
SIT = (", full body sitting on an old black office chair, hands resting on the knees, empty hands, front view, video game "
       "character, post-apocalyptic wasteland trader, studio photo, plain white background, soft even lighting, no shadow "
       "on the floor, whole figure and chair in frame")
KNEEL = (", full body kneeling on one knee, empty hands, front view, video game character, studio photo, plain white "
         "background, soft even lighting, no shadow on the floor, whole figure in frame")
ANIMAL = (", whole animal standing on four legs, side view, studio photo, plain white background, soft even lighting, no "
          "shadow on the floor, whole animal in frame")
MONSTER = (", full body standing with arms slightly away from the body, empty hands, front view, video game character, "
           "studio photo, plain white background, soft even lighting, no shadow on the floor, whole figure in frame")

# name: (prompt, pose suffix, height in metres, kind)
P = {
    "angry_chef": ("a burly bald cook with a dark beard and a white cook's cap, a white sleeveless undershirt, black "
                   "trousers, black boots", STAND, 1.80, "person"),
    "badlands_armorer": ("a wasteland militia armourer with short dark hair, a grey-brown combat vest with many pouches "
                         "over a camouflage shirt, brown cargo trousers, worn boots", STAND, 1.78, "person"),
    "badlands_guard_2": ("a bearded wasteland militia guard with short dark hair, a dark brown combat vest with pouches, a "
                         "dark red cloth at the waist, olive-grey cargo trousers, worn boots", STAND, 1.78, "person"),
    "badlands_guard_3": ("a wasteland militia guard with a blue knit cap and dark goggles, a short beard, a dark brown "
                         "combat vest with pouches, olive-grey cargo trousers, worn boots", STAND, 1.78, "person"),
    "badlands_guard_4": ("a dark-skinned wasteland militia guard with short black hair, a dark brown combat vest with "
                         "pouches, a dark green hood hanging on the back, olive-grey cargo trousers, worn boots",
                         STAND, 1.78, "person"),
    "badlands_sheriff": ("a wasteland town sheriff with a grey beard and a grey cowboy hat, a tan combat vest with a gold "
                         "sheriff star badge, dark trousers, worn boots", STAND, 1.80, "person"),
    "baker": ("a thin old man with grey hair and a grey moustache, a long dirty beige trench coat over a grey shirt, dark "
              "trousers, worn shoes", STAND, 1.76, "person"),
    "barkeep_kurt": ("a burly barkeeper with a red-brown beard and short hair, a black sleeveless vest, bare muscular arms, "
                     "brown cargo trousers, dark knee guards, worn boots", STAND, 1.82, "person"),
    "battery_cat": ("a scruffy brown and grey tabby cat", ANIMAL, 0.30, "beast"),
    "beastmaster": ("a wasteland animal handler with a grey wide-brimmed hat and goggles, a dark grey coat, thick "
                    "yellow-green rubber trousers with dark stripes, heavy boots", STAND, 1.80, "person"),
    "blackwater_survivor": ("a man of a hooded cult, a dark grey hood, a gas mask with two glowing yellow eyes, grey "
                            "bandaged sleeves, a dark grey ragged tunic, dark grey trousers, worn boots",
                            STAND, 1.78, "person"),
    "doc": ("an old doctor with long straggly grey-blond hair and a beard, a dirty white lab coat over dark clothes, dark "
            "trousers, worn boots", STAND, 1.78, "person"),
    "doc_2": ("a woman doctor with long dark hair in a ponytail, a brown leather coat over a beige shirt, a white medical "
              "satchel with a green cross at her hip, dark trousers, brown boots", STAND, 1.70, "person"),
    "fortune": ("a wasteland fortune teller woman with dark hair tied up, a dark green scarf and shawl, a dark leather "
                "corset, a dark green skirt over trousers, worn boots", STAND, 1.68, "person"),
    "garavito": ("a muscular wasteland warlord with a grey beard, spiked metal shoulder armour, a chest plate with a red "
                 "star painted on it, a red cloth hanging from the belt, brown trousers, heavy boots",
                 STAND, 1.85, "person"),
    "gasmask_npc": ("a man in a white gas mask, a dark grey hooded jacket over a blue-grey shirt, a brown cloth bag on the "
                    "belt, dark grey trousers, worn boots", STAND, 1.78, "person"),
    "hauer": ("a raider with a red headband and a short beard, a dark leather jacket with pouches and a bandolier, brown "
              "trousers, worn boots", STAND, 1.80, "person"),
    "kyle": ("a young man with short ash-blond hair and a white headband, an orange vest over a white shirt, brown trousers "
             "with orange patches, worn boots", STAND, 1.76, "person"),
    "larry": ("a friendly hulking pink mutant with a big bald head, small eyes, a wide grinning mouth with crooked teeth, a "
              "hunched heavy body, ragged purple-blue clothes", MONSTER, 1.90, "person"),
    "leather_worker": ("a bald man with a moustache, a tan leather apron over a dark shirt, dark green trousers, worn "
                       "boots", STAND, 1.78, "person"),
    "loser_1": ("a young man with a black knit cap, a loose olive-beige field jacket, olive green trousers, worn boots",
                STAND, 1.76, "person"),
    "loser_2": ("a young man with long shaggy hair under a black knit cap, a dark olive jacket, grey trousers, worn boots",
                STAND, 1.76, "person"),
    "mel": ("a woman with long curly brown hair, a blue denim jacket over a dark top, light blue jeans, brown boots",
            STAND, 1.68, "person"),
    "miller": ("a short stocky man with a grey knit cap and a grey beard, an olive green parka, dark blue trousers, black "
               "boots", STAND, 1.55, "person"),
    "npc_pig": ("a pink farm pig", ANIMAL, 0.80, "beast"),
    "old_coot": ("an old man with a long white beard and a red knit cap, a ragged grey-brown poncho, green trousers, worn "
                 "boots", STAND, 1.70, "person"),
    "old_man_moose": ("an old man with a grey beard and a dark brown wide-brimmed hat, a long brown leather duster coat, "
                      "dark trousers, worn boots", STAND, 1.78, "person"),
    "patch": ("a bald mechanic with a dark beard, a sleeveless olive tank top, brown cargo trousers, a tool belt, worn "
              "boots", STAND, 1.80, "person"),
    "porcelain": ("a young woman with a long brown braid, a white porcelain face mask with pale blue eyes, a green tunic "
                  "with a belt, brown leather straps and bracers, brown leggings and boots", STAND, 1.68, "person"),
    "rigs": ("a muscular man with a dark red bandana on the head and a short beard, a sleeveless dark grey top, black "
             "gloves, dark grey cargo trousers, worn boots", STAND, 1.82, "person"),
    "rigs_enriched": ("a big bearded man with a black knit cap, a brown coat with a thick fur collar, black trousers",
                      SIT, 1.30, "person"),
    "refugee_1": ("a hunched refugee in a blue hooded padded parka, green trousers, worn boots", STAND, 1.72, "person"),
    "refugee_2": ("a refugee with a white dust mask over the mouth and a black knit cap, a dark navy padded jacket, dark "
                  "green trousers, worn boots", STAND, 1.74, "person"),
    "refugee_3": ("a man with short dark hair, a dark blue jacket over a grey shirt, grey trousers, worn boots",
                  STAND, 1.76, "person"),
    "rufus": ("an old bald man with a grey beard and round goggles on the forehead, a long grey-brown coat, green "
              "trousers, worn boots", STAND, 1.74, "person"),
    "silver": ("a tall woman in a dark hooded cloak, a black face mask, dark leather armour, a blue-green sash at the "
               "waist, dark boots", STAND, 1.90, "person"),
    "smiley_enriched": ("a fat bald man with a big wide grin, a tan leather vest over bare arms, a bandolier, brown "
                        "camouflage trousers, worn boots", SIT, 1.30, "person"),
    "smiley_prison": ("a fat man with a big wide grin and a short beard, a dark green cap, a brown vest over a dirty "
                      "shirt, brown camouflage trousers, worn boots", SIT, 1.30, "person"),
    "shady_dealer": ("a figure in a long olive-grey hooded cloak, two small glowing eyes in the dark hood, dark trousers, "
                     "worn boots", STAND, 1.78, "person"),
    "shady_trader_1": ("a man with a wide-brimmed hat and a gas mask, a brown camouflage coat, a big backpack, camouflage "
                       "trousers, worn boots", SIT, 1.30, "person"),
    "shady_trader_2": ("a man with a purple wide-brimmed hat and a red bandana over the face, a bare muscular chest with "
                       "leather straps, camouflage trousers, worn boots", SIT, 1.30, "person"),
    "shady_trader_enriched": ("a figure in a hooded dark brown robe, two small glowing eyes in the dark hood, dark purple "
                              "trousers, worn boots", STAND, 1.78, "person"),
    "the_general": ("an old military general with a peaked officer cap, a long dark olive military greatcoat, a red "
                    "armband, dark trousers, polished black boots", STAND, 1.80, "person"),
    "town_militia": None,   # four looks, below
    "trader_sitting_1": ("a bearded man with short hair, a purple-grey shirt, a big brown backpack, brown trousers, worn "
                         "boots", SIT, 1.30, "person"),
    "trader_sitting_1_enriched": ("a bald muscular man with a red bandana over the mouth, a fur collar, bare arms, black "
                                  "trousers, worn boots", SIT, 1.30, "person"),
    "trader_sitting_2": ("a bearded man with a red cap, a dark grey jacket, dark blue camouflage trousers, black boots",
                         SIT, 1.30, "person"),
    "trader_sitting_2_enriched": ("a bearded man with a dark green scarf, a black sleeveless shirt, muscular arms, dark "
                                  "trousers, worn boots", SIT, 1.30, "person"),
    "trader_sitting_3": ("an old woman with wild white hair, a grey-white fur coat, bare legs, black boots",
                         SIT, 1.25, "person"),
    "violet": ("a slim woman with dark hair in a bun, a purple top, black trousers, black boots", STAND, 1.66, "person"),
    "violet_enriched": ("a woman with brown hair in two buns, a white blouse with a purple bodice, a long green skirt, "
                        "brown boots", STAND, 1.66, "person"),
    "victor": ("a man with short dark hair, a dark blue-grey jacket over a green shirt, olive trousers, worn boots",
               STAND, 1.78, "person"),
    "walker": ("a man in a hood with a black and white skull face mask, a long dark brown coat, dark trousers, worn boots",
               STAND, 1.80, "person"),
    "water_baron": ("a thin old man with grey hair, a long off-white coat over a grey vest and shirt, dark trousers, dark "
                    "shoes", STAND, 1.76, "person"),
    "weirdo": ("a man with a gaunt skull-like face, a ragged mustard-yellow hooded cloak, brown trousers, worn boots",
               STAND, 1.76, "person"),
    "welding_raider": ("a raider with a welding mask pushed up on the head, a brown leather jacket, olive trousers, heavy "
                       "boots", KNEEL, 1.15, "person"),
    "wheeler": ("a man with curly brown hair, a red short-sleeved shirt with green palm leaves, khaki shorts, sneakers, "
                "leaning back with his legs stretched out", SIT, 1.25, "person"),
}
MILITIA = ("a town militia soldier, a black full-face helmet with a dark visor, black body armour plates over a brown "
           "leather jacket, %s, brown trousers, knee pads, heavy boots")
MILITIA_LOOKS = ["brown leather shoulder pads", "grey shoulder plates and a grey belt", "rust-brown leather sleeves and "
                 "a rust-brown scarf", "dark olive chest pouches and an olive armband"]


def sheet(n):
    d = os.path.join(OUT, n)
    if os.path.exists(os.path.join(d, n + "_sheet.png")):
        print(n, "sheet already made", flush=True)
        return
    if n == "town_militia":
        prompt = "||".join(MILITIA % x + STAND for x in MILITIA_LOOKS)
    else:
        text, pose, _, _ = P[n]
        prompt = text + pose
    print(n, "...", flush=True)
    r = subprocess.run([sys.executable, PICK, d, n, prompt, "4", "1"], capture_output=True, text=True)
    print(n, "exit", r.returncode, (r.stdout + r.stderr).strip()[-200:], flush=True)


def free_comfy():
    """Unload FLUX from ComfyUI (F-464, 2026-12-16: its server held ~32 GB and Claude Code stopped the job for low
    memory at 55 of 57 sheets). Every 20 sheets and at the end; harmless when the server is down."""
    import urllib.request
    try:
        req = urllib.request.Request("http://127.0.0.1:8188/free", data=b'{"unload_models":true,"free_memory":true}',
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)
        print("ComfyUI memory freed", flush=True)
    except Exception as e:
        print("ComfyUI free skipped:", e, flush=True)


def queue(picks):
    """Queue lines in overnight_queue.py's enemy form: <folder> | enemy | <height> | <kind> | <pictures>."""
    for line in open(picks):
        parts = line.split()
        if not parts or parts[0].startswith("#"):
            continue
        n, nums = parts[0], parts[1:]
        h, kind = (1.80, "person") if n == "town_militia" else (P[n][2], P[n][3])
        pics = " ".join("%s_%s" % (n, k) for k in nums)
        print("%s | enemy | %.2f | %s | %s" % (os.path.join(OUT, n).replace("\\", "/"), h, kind, pics))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--queue"]:
        queue(sys.argv[2])
    else:
        for i, name in enumerate(sys.argv[1:] or list(P), 1):
            sheet(name)
            if i % 20 == 0:
                free_comfy()
        free_comfy()
