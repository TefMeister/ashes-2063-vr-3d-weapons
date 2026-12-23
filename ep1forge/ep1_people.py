"""The Scavenger's pictures for the body, drawn from the game's own (2026-12-23, ASH-053 / ASH-069), with FLUX.2 klein 4B:

    python ep1_people.py "<work folder>" front [--n 6]           from the standing sprite and his gloves
    python ep1_people.py "<work folder>" hood [--n 4]            the best front (people/up_pick.png) with the hood taken down
    python ep1_people.py "<work folder>" closed|closed2 [--n 6]  the picked front, shut up to the throat, no hood in front
    python ep1_people.py "<work folder>" back|side [--n 4]       the PICKED closed front turned round, with the sprite's back
    python ep1_people.py "<work folder>" sidefix [--n 4]         the PICKED side with the collar black all round, hood behind it
    python ep1_people.py "<work folder>" hand|palm [--n 6]       the right hand, from the in-hand frames

The picked front is <work folder>/people/front_pick.png, the picked hand people/hand_pick.png (copied there by hand). Every
picture goes to Tefa before any 3D (body/SCAVENGER-PLAN.md). His head is on in the pictures and comes off the finished
model at the neck; the hood is DOWN, because the player's own eyes are where the face would be. Tefa 2026-12-23, on the first
sheet: "the front has to be covered all the way up to yhe neck, to be sheilded from harsh enviroments and the hood looks more
like a scarf, needs to be more at the back and not even seen around the neck": hence `closed`, and the hood only in back and
side (the pictures of the first sheet are seeds 21 to 26, the ones after that word start at 31)."""
import os
import sys
import time

from PIL import Image

import ep1_pictures as P
from ep1_redraw import big, true_pixels, workflow

REFS = os.path.join("D:" + os.sep, "Ashes 2063", "3D blender", "scavenger refs")
SPRITE, HANDS = os.path.join(REFS, "Ashes2063Enriched2_23"), os.path.join(REFS, "first person")
CLOTHES = ("a worn black leather biker jacket, zipped, with two leather straps crossing the chest, small pouches and "
           "buckles, buckled straps on the sleeves and a faded green cloth band on the left upper arm; a thick, oversized "
           "dark green cloth hood pulled DOWN, lying in heavy folds behind the neck and on the shoulders; the shoulder "
           "straps of a big brown leather backpack; a wide leather belt with a brown pouch on each hip; faded blue jeans; "
           "hard dark grey knee pads strapped on both knees; tall black laced combat boots; black leather fingerless "
           "gloves with knitted black cuffs, bare tanned fingertips")
POSE = ("standing upright in a symmetrical A-pose, both arms straight and held well away from the body at 45 degrees, "
        "palms facing the thighs, fingers straight and slightly spread, legs slightly apart, empty hands, no weapon")
CLEAN = ("The whole figure from head to boots in the picture with space around it, camera level at chest height, no "
         "perspective, on a seamless pure white background, flat even light, no shadow on the floor, no text, realistic, "
         "highly detailed worn materials, matte, no pixels.")
GLOVE = ("a worn black leather FINGERLESS glove: the leather ends at the middle knuckles, the finger ends and thumb tip are "
         "bare tanned dirty skin with short nails; a stitched seam across the back, a buckled wrist strap, and a thick "
         "ribbed black knitted cuff round the wrist")
OPEN = ("The hand is flat and open, the four fingers straight and clearly apart from each other, the thumb held out to the "
        "side, fingers pointing up, the forearm cut off straight just below the cuff.")
SHUT = ("the black leather jacket is zipped shut all the way up the middle to the throat, with a tall, stiff, padded stand-up "
        "leather collar closed by a buckled strap, standing snug round the whole neck right up under the jaw, like a jacket "
        "for dust storms. Chest, shoulders and collar are plain black worn leather, no cloth on them, nothing green round the "
        "neck.")
HOOD = ("The dark green cloth hood is a jacket hood, sewn on at the back of the collar, and hangs DOWN empty behind the neck")
ASKS = {
    "front": ("Image 1 is a small pixel art game character, a lean post-apocalyptic scavenger man; image 2 shows his gloves "
              "close up. Redraw him as one real, finished, highly detailed video game character, seen exactly from the "
              "front, " + POSE + ". He wears " + CLOTHES + ". His short dark hair and bearded face are visible because the "
              "hood is down. " + CLEAN, ["sprite:PLAYA1", "hand:machand2"], (896, 1184)),
    "hood": ("Image 1 is a video game character. Show the same man in the same picture, unchanged in every way: the same pose, "
             "size, place, face, clothes, colours and wear, with ONE change: his hood is taken off his head and pulled DOWN. "
             "The dark green cloth lies in thick heavy folds behind his neck and round his shoulders like a loose scarf, his "
             "head is bare, his short dark hair and both ears show, and the front of his bare neck shows. " + CLEAN,
             ["pick:up"], (896, 1184)),
    "closed": ("Image 1 is a video game character. Show the same man in the same picture, unchanged in every way: the same pose, "
               "size, place, face, trousers, boots, gloves, straps, colours and wear, with ONE change: the green scarf is gone "
               "completely and " + SHUT + " The zip runs closed in one straight line from the belt to the collar, no gap, no "
               "opening, no skin and no shirt anywhere below the jaw. Both brown shoulder straps of the backpack, the brown strap "
               "across the chest, the two small chest pockets and the green bands on the sleeves stay exactly as they are. "
               + CLEAN, ["pick:front"], (896, 1184)),
    "closed2": ("Image 1 is a video game character. Show the same man in the same picture, unchanged in every way: the same "
                "pose, size, place, face, trousers, boots, gloves, straps, colours and wear, with ONE change: the green scarf is "
                "gone completely and " + SHUT + " Inside the collar a tight charcoal grey knitted neck gaiter fills the gap up to "
                "the jaw, so not one bit of bare neck shows. " + CLEAN, ["pick:front"], (896, 1184)),
    "back": ("Image 1 is a video game character from the front, image 2 is a small pixel art picture of him from behind. Show "
             "the same man of image 1 seen exactly from BEHIND, his back to the camera, the same size and the same A-pose, "
             "his short dark hair on the back of his bare head, the tall black leather collar round his neck. " + HOOD + ", flat "
             "over the top of one big worn brown leather backpack with a flap and two buckled side pockets; it is only as wide as "
             "his head and does not lie on the shoulders, which are plain black leather. All clothes, colours and wear the same as in image 1. "
             + CLEAN, ["pick:closed", "sprite:PLAYA5"], (896, 1184)),
    "side": ("Image 1 is a video game character from the front. Show the same man seen exactly from his LEFT SIDE, facing "
             "left, standing upright, the arm hanging straight down beside the body, the big brown leather backpack on his "
             "back. The jacket is zipped up to the throat, the tall black leather collar stands round his neck up to the jaw. "
             + HOOD + ", between the collar and the backpack, only at the back: no green cloth at the front or the side of the "
             "neck. All clothes, colours and wear the same as in image 1. "
             + CLEAN, ["pick:closed", "sprite:PLAYA3"], (896, 1184)),
    "sidefix": ("Image 1 is a video game character seen from his left side; image 2 is the same man from behind. Show image 1 "
                "again, unchanged in every way: the same pose, size, place, face, hair, clothes, backpack and wear, with ONE "
                "change at the neck: the tall stand-up collar is plain BLACK LEATHER all the way round, from the buckle under "
                "the chin past the ear to the nape, the full height of the neck, with nothing green on it. The green cloth hood "
                "is a small separate empty bag of cloth that hangs down BEHIND the collar only, from the nape onto the top of "
                "the backpack, further back than the ear; in front of the shoulder strap and beside the neck there is only "
                "black leather. " + CLEAN, ["pick:side", "pick:back"], (896, 1184)),
    "hand": ("Images 1 and 2 show the gloved hands of a video game character in pixel art. Redraw one single RIGHT hand as a "
             "real, finished, highly detailed object, seen exactly from the BACK of the hand, in " + GLOVE + ". " + OPEN +
             " " + CLEAN.replace("The whole figure from head to boots", "The whole hand").replace("at chest height", "with it"),
             ["hand:machand2", "hand:PUNGB"], (896, 1184)),
    "palm": ("Image 1 is a right hand in a fingerless glove seen from the back. Show the same hand turned over, seen exactly "
             "from the PALM side, the same size and pose, the thumb on the other side now, in " + GLOVE + "; the palm is worn "
             "bare leather with creases. " + OPEN + " " +
             CLEAN.replace("The whole figure from head to boots", "The whole hand").replace("at chest height", "with it"),
             ["pick:hand"], (896, 1184)),
}


def reference(what, out, folder):
    """A reference picture ready for the maker: the game's sprites in big pixels on white, our picks as they are."""
    kind, name = what.split(":")
    if kind == "pick":
        return os.path.join(out, "people", name + "_pick.png")
    dst = os.path.join(folder, "ref_%s.png" % name)
    src = os.path.join(SPRITE if kind == "sprite" else HANDS, name + ".png")
    w, h = (704, 1184) if kind == "sprite" else (1024, 1024)
    big(true_pixels(src), w, h).save(dst)
    return dst


def main():
    args, n, seed = sys.argv[1:], 6, 21
    for k in ("--n", "--seed"):
        if k in args:
            i = args.index(k)
            n, seed = (int(args[i + 1]), seed) if k == "--n" else (n, int(args[i + 1]))
            del args[i:i + 2]
    out, low = args[0], [99.0, 99.0]
    for what in args[1:]:
        ask, refs, (w, h) = ASKS[what]
        folder, t0 = os.path.join(out, "people", what), time.time()
        os.makedirs(folder, exist_ok=True)
        pics = [reference(r, out, folder) for r in refs]
        missing = [p for p in pics if not os.path.exists(p)]
        if missing:
            raise SystemExit("STOPPED %s: pick first: %s" % (what, ", ".join(os.path.basename(p) for p in missing)))
        files = [os.path.join(folder, "%s%d.png" % (what, seed + i)) for i in range(n)]
        todo = [(f, seed + i) for i, f in enumerate(files) if not os.path.exists(f)]
        up = [P.upload(p) for p in pics] if todo else []
        P.make(what, [(f, workflow(ask, s, w, h, "ep1p_" + what, up),
                       dict(made_by="ComfyUI FLUX.2 klein 4B fp8 (Apache 2.0)", tool="ep1_people.py", prompt=ask, seed=s,
                            references=refs)) for f, s in todo], low)
        ok, made = P.checked_sheet("scavenger " + what, "person" if h > w and what in ("front", "hood", "closed", "closed2", "back", "side", "sidefix") else "prop",
                                   files, pics[0], os.path.join(out, "people", what + "_sheet.png"))
        print("SHEET %s: %d of %d passed, %.0f s, least free %.1f GB (%.1f with the page file)" % (
            what, ok, made, time.time() - t0, low[0], low[1]), flush=True)
    P.let_go()
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
