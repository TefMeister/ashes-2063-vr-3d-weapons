"""What each Episode 1 weapon looks like, read off the game's own pictures (in-hand frames and the pickup icon), as
picture recipes for the local picture maker. ep1_pictures.py makes them.

Tefa, 2026-12-23: "use all the references from the game sprites, make them more awesome with image creation tools and
get the best 3d model you can".

Each entry: kind (make_pictures.CAMERA), icon (the game's flat side view: folder/class/file under refs), flip (True when
the icon's muzzle points left; ours point right), what, parts in order from the butt to the muzzle with counts, looks.
The game's pictures stay on this PC; only these words are in the repo."""

WORN = ("post-apocalyptic, hand-maintained and heavily used, bare steel on the worn edges, grime in the corners, small "
        "scratches, highly detailed, realistic, matte")

GUNS = {
    "crowbar": dict(                                          # plain words: with its parts listed it came out as axes
        kind="longgun", icon="Crowbar/Crow-bar (Crowbar)/icon_CBARA0.png", flip=False, plain=True,
        what="one single long classic steel crowbar pry bar tool, a hooked gooseneck with a split nail-puller claw at the "
             "left end, a long thin straight bar, a flat chisel tip at the right end",
        parts="", looks="chipped dark red paint on the straight bar, bare dark steel at both ends, worn and scratched, "
                        "highly detailed, realistic, matte"),
    "revolver": dict(
        kind="handgun", icon="Revolver/45 revolver (revolver)/icon_PISTA0.png", flip=False,
        what="one single heavy .45 double-action revolver",
        parts="one curved wooden grip at the left, one exposed hammer above it, one steel frame with one round trigger "
              "guard and one curved trigger, one large fluted six-shot cylinder in the frame, then one thick six inch "
              "barrel with a full-length underlug and a top rib, one rear sight, one front sight at the muzzle",
        looks="dark blued gunmetal, dark brown worn walnut grip with a brass medallion, " + WORN),
    "handgun": dict(
        kind="handgun", icon="Glock/9mm Autoloader (Glock)/icon_GLPSA0.png", flip=False,
        what="one single compact 9mm autoloader service pistol",
        parts="one squared steel slide on top with grip serrations at the rear, one rear sight and one front sight, one "
              "ejection port, one dark frame below it with a short accessory rail under the muzzle, one squared trigger "
              "guard with one trigger, one straight slanted grip at the left with a magazine base at its bottom",
        looks="blackened steel slide with patches of dark red-brown rust, dark grey textured frame, " + WORN),
    "pump_shotgun": dict(
        kind="longgun", icon="Shotgun/Pump-action shotgun (pumpaction)/icon_GRIGB0.png", flip=True,
        what="one single short pump-action shotgun without a stock",
        parts="one curved wooden bird's head pistol grip at the left, one big smooth grey steel receiver with one "
              "ejection port and one trigger guard with one trigger under it, one ribbed wooden pump handle around the "
              "magazine tube, one thick round barrel above the magazine tube, both ending together at the right",
        looks="dark grey parkerized steel, orange-brown worn wood, a strip of dark blue cloth and a brass band wrapped "
              "around the neck of the grip, " + WORN),
    "classic_shotgun": dict(
        kind="longgun", icon="Shotgun/Classic shotgun (pumpaction2)/icon_GRIGA0.png", flip=False,
        what="one single short tuned pump-action shotgun without a stock",
        parts="one curved wooden bird's head pistol grip at the left bound with pale cloth strips, one big blued steel "
              "receiver with one ejection port and one trigger guard with one trigger under it, one ribbed wooden pump "
              "handle around an extended magazine tube, one thick round barrel above the magazine tube",
        looks="dark blue-green blued steel, dark orange-brown wood, a brass band at the neck of the grip, " + WORN),
    "sawed_off": dict(
        kind="longgun", icon="Sawedoff/Sawed-off Shotgun (SawedOff)/icon_SHOTA0.png", flip=False,
        what="one single sawn-off side-by-side double-barrel shotgun",
        parts="one sawn curved wooden pistol grip at the left, one rounded steel break-open action with side plates, two "
              "external hammers on top, one trigger guard with two triggers below, two short thick barrels side by side "
              "cut off square at the right, one slim wooden fore-end under the barrels",
        looks="dark worn steel, reddish-brown wood, a strip of faded blue cloth tied around the grip, " + WORN),
    "machine_pistol": dict(
        kind="handgun", icon="Ingram/Machine Pistol (Ingram)/icon_MPISA0.png", flip=False,
        what="one single compact boxy stamped-steel machine pistol",
        parts="one folded wire stock at the left end, one long rectangular receiver with slanted ribs along its top and "
              "one ejection slot, one cocking knob on top, one straight grip in the middle with one long magazine coming "
              "out of its bottom, one trigger guard with one trigger in front of the grip, one short threaded barrel at "
              "the right, one short leather hand strap hanging under the muzzle",
        looks="dark grey stamped steel with worn bright edges and a little rust, tan leather strap, " + WORN),
    "michonne_ultra": dict(
        kind="side", icon="Ingram/Michonne Ultra (Ingram3)/icon_MPI2A0.png", flip=False,
        what="one single upgraded boxy machine pistol with a long suppressor",
        parts="one folded steel shoulder stock at the left end, one bulky black angular receiver with slanted ribs along "
              "its top and riveted armour plates on its side, one straight grip in the middle with one long magazine "
              "coming out of its bottom, one trigger guard with one trigger, one short front grip strap, then one long "
              "thick round suppressor at the right",
        looks="matte black steel, the suppressor dark blue-green, " + WORN),
    "suppressor": dict(
        kind="side", icon=None, flip=False,
        what="one single long thick round firearm-style metal cylinder tube, a mechanical spare part",
        parts="a narrower ribbed collar at the left end, then one long smooth thick round tube, then a slightly tapered "
              "front end with one round hole at the right",
        looks="dark blue-green painted steel, " + WORN),
    "flamethrower": dict(
        kind="longgun", icon="MBlaster/Master Blaster (NapalmGun)/icon_LAUNA0.png", flip=False,
        what="one single home-made flamethrower built from scrap",
        parts="one round brass pressure gauge with a white dial at the left end, one steel pistol grip with one trigger "
              "below it, one body with dark wooden side panels and riveted steel brackets, one round copper fuel tank "
              "lying under the body, one red spoked valve wheel on the side of the tank, one black hose looping from the "
              "tank to the rear, then one long thin blackened pipe barrel with a vented steel nozzle at the right",
        looks="dark brown wood, tarnished copper and brass, soot-black steel, bright red valve wheel, " + WORN),
    "junker_musket": dict(
        kind="longgun", icon="Musket/Junker Musket (JunkerMusket)/icon_MUSGA0.png", flip=False,
        what="one single long single-shot junk rifle built from scrap",
        parts="one worn wooden shoulder stock at the left, one steel receiver plate with one pale bone-coloured hammer "
              "lever, one trigger guard with one trigger, one long black telescopic scope on top held by two rings and "
              "covered in scratched white doodles, one wooden fore-end bound with yellow-brown rope, then one long thin "
              "steel pipe barrel with one front sight at the right",
        looks="orange-brown oiled wood, dark worn steel, " + WORN),
    "pipe_bomb": dict(
        kind="side", icon="pipebomb/Pipebomb (pipebomb)/pickup_ROCKA0.png", flip=False,
        what="one single cartoonish video game pipe grenade prop",
        parts="one thick grey steel pipe with a screwed cap at the left end, two bands of dark tape around it, one small "
              "box with one red lamp and one yellow knob strapped to its side near the right, one ribbed black cap at "
              "the right end with one curved hook-shaped wire on it",
        looks="dull grey scratched steel, black tape, " + WORN),
    "jackhammer": dict(
        kind="side", icon="Hammer/JackHammer (JACKHAMMER)/icon_JHAMA0.png", flip=False,
        what="one single petrol-powered hand-held jackhammer converted into a melee weapon",
        parts="one red engine housing with a slotted silver cover and one round pull-starter at the left, one tubular "
              "carrying handle wrapped in brown leather arching over the engine, one black guard plate with yellow warning stripes "
              "under the engine, one black rear pistol grip with one trigger below the back of the engine, one second closed "
              "upright steel loop handle standing on the hammer tube in the middle, one thick black steel hammer tube, then one long square steel chisel bit at the right",
        looks="faded red paint, soot-black steel, " + WORN),
    "battle_rifle": dict(
        kind="longgun", icon="FAL/Battle Rifle (FAL)/icon_FICOA0.png", flip=True,
        what="one single Cold War battle rifle",
        parts="one solid wooden shoulder stock at the left, one long slim steel receiver with one pistol grip and one "
              "trigger guard with one trigger below it, one small open reflex sight on a short upright riser on top of the "
              "receiver, just a thin rectangular steel frame around one empty rectangular window, no tube, no scope, one straight box magazine directly in front of the trigger guard, one wooden handguard, one long "
              "thin barrel with one front sight post and one slotted flash hider at the right",
        looks="dark grey steel, warm brown striped wood, " + WORN),
}

# The Scavenger, headless with a neck, hood down, hands apart (body/SCAVENGER-PLAN.md, agreed 2026-12-17). The picture
# maker draws a person whole; the head is taken off the finished model at the neck.
PEOPLE = {
    "scavenger_front": dict(
        kind="person", icon=None, flip=False,
        what="one single lean post-apocalyptic scavenger man",
        parts="a thick oversized dark green hood lying down behind the neck and bunched on the shoulders, a bare neck, a "
              "black worn leather biker jacket closed over the chest with two crossing leather straps, small pouches and "
              "buckles, a wide leather belt with one large brown pouch on the hip, long sleeves with buckled straps, "
              "faded blue jeans, dark grey hard knee pads strapped on both knees, tall black laced combat boots",
        looks="the shoulder straps of a big brown leather backpack over the shoulders, a faded green armband on the left "
              "upper arm, dirty and patched, realistic, highly detailed, matte"),
    "scavenger_back": dict(
        kind="person", icon=None, flip=False,
        what="one single lean post-apocalyptic scavenger man seen from directly behind, his back to the camera",
        parts="a thick oversized dark green hood lying down behind the neck and bunched on the upper back, one big worn "
              "brown leather backpack with a flap and two buckled side pockets and a rolled blanket on top, a black worn "
              "leather biker jacket, long sleeves with buckled straps, a wide leather belt, faded blue jeans, tall "
              "black laced combat boots",
        looks="a faded green armband on the left upper arm, dirty and patched, realistic, highly detailed, matte, back view"),
    "hand_back": dict(
        kind="prop", icon=None, flip=False,
        what="one single adult man's right hand in a fingerless black leather glove, held flat and open, seen from the "
             "back of the hand",
        parts="five straight fingers slightly spread apart and pointing up, the thumb out to the side, the fingers bare "
              "and tanned from the middle knuckle up, a stitched seam across the back of the glove, a buckled wrist "
              "strap, then a thick ribbed black knitted cuff at the bottom",
        looks="worn cracked black leather, dirty tanned skin with short nails, realistic, highly detailed, matte"),
}


# For ep1_redraw.py: the in-hand frame that shows each gun's materials best (folder under refs, frame name).
IN_HAND = {
    "crowbar": "Crowbar/Crow-bar (Crowbar)/hand_CROWA0.png",
    "revolver": "Revolver/45 revolver (revolver)/hand_REVGA0.png",
    "handgun": "Glock/9mm Autoloader (Glock)/hand_GLOKA0.png",
    "pump_shotgun": "Shotgun/Pump-action shotgun (pumpaction)/frames/GRIRW0.png",
    "classic_shotgun": "Shotgun/Classic shotgun (pumpaction2)/frames/GR2RW0.png",
    "sawed_off": "Sawedoff/Sawed-off Shotgun (SawedOff)/hand_SAWNA0.png",
    "machine_pistol": "Ingram/Machine Pistol (Ingram)/frames/INGER0.png",
    "michonne_ultra": "Ingram/Michonne Ultra (Ingram3)/hand_ING3A0.png",
    "suppressor": "Ingram/Silenced Machine Pistol (Ingram2)/frames/ING2S0.png",
    "flamethrower": "MBlaster/Master Blaster (NapalmGun)/hand_NPLMA0.png",
    "junker_musket": "Musket/Junker Musket (JunkerMusket)/hand_MSKTA0.png",
    "pipe_bomb": "pipebomb/Pipebomb (pipebomb)/hand_PIPEA0.png",
    "jackhammer": "Hammer/JackHammer (JACKHAMMER)/hand_HAMMA0.png",
    "battle_rifle": "FAL/Battle Rifle (FAL)/frames/FFARZ0.png",
}
