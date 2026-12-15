# Overnight 2026-12-15: 3D models for every episode, guns and enemies

Tefa, 2026-12-15 ~01:00, going to sleep: *"make ashes 2063 3d models for every episode, including guns and enemies ...
once they are all done, then we will go through each one by one, some will get scrapped, some will need tweaking and
some re doing ... for guns and enemies, please make 1 variant of the weapons we still need in the game and 3 variants
of each enemy."*

Make, do not polish. Claude picks from each picture sheet (Tefa asleep) and writes down which number and why.
Free local tools only (ComfyUI FLUX -> TRELLIS.2 -> Voxel CubeKit), no Meshy. Nothing goes into the game tonight.

Files: `D:\Ashes 2063\3D blender\overnight 2026-12-15\<episode>\<thing>\` (pictures `<thing>_N.png` = sheet slot N,
`<thing>_sheet.png`, smooth `.glb`, `cubes\` with the cube model and its pictures, `cubes_sheet.png`).
Maker: `tools/overnight_make.py` (enemies through `enemies/cube_enemy.py` with the face pass; guns through
`world/cube_prop.py` painted from the picture). Every item has its ASH-IMG / ASH-MDL / ASH-CUB ID (asset_ids.py).

## Signal colours by weapon (human enemies; ASH-033)

| Weapon the enemy carries (what it drops) | Colour | Whose |
| --- | --- | --- |
| shotgun | RED | Tefa's (2026-12-13) |
| revolver (.45) | GREEN | Tefa's (2026-12-13) |
| 9mm pistol, one or two (Autoloader, NinemilAmmo) | YELLOW | **Claude's pick tonight, for Tefa's yes** |
| machine pistol (Ingram) | ORANGE | **Claude's pick tonight, for Tefa's yes** |
| rifle (AR15 / rifle ammo) | BLUE | **Claude's pick tonight, for Tefa's yes** |
| crossbow (xbow pack) | PURPLE | **Claude's pick tonight, for Tefa's yes** |
| flamethrower (napalm ammo) | WHITE | **Claude's pick tonight, for Tefa's yes** |

Read from the game's own enemy files (obituaries and drops). Note: the existing 9mm Vulture Thug has a GREEN mohawk,
which is the revolver colour; his new looks wear YELLOW, and his old look may want recolouring (Tefa to say).

## Work list, in play order

Enemies: three looks each. Weapons: one model each. Heights from the Desktop list's descriptions.

### Episode 1 - Ashes 2063 (no weapons left to make: all guns and the three upgrades are in the game)

| # | Enemy (game class) | Weapon / colour | Height | Kind |
| --- | --- | --- | --- | --- |
| 1 | Ripper Private (RipperThug) | .45 revolver, GREEN | 1.65 | person |
| 2 | Ripper Corporal (AkimboRipper) | two 9mm, YELLOW | 1.65 | person |
| 3 | Ripper Sergeant (shotgunripper) | shotgun, RED | 1.65 | person |
| 4 | Rad Roach | - | 0.5 | beast |
| 5 | Gasbag | - | 1.4 | beast |
| 6 | Gasbag Nursery (GasBagNursery) | - | 1.2 | beast |
| 7 | Trash Hag (Lurker) | - | 0.8 | beast |
| 8 | Haunt | - | 2.0 | person |
| 9 | Cannibal Master (Master) | - | 2.2 | person |
| 10 | Cannibal Warlord (Gemini) | - | 3.0 | person |
| 11 | more looks for enemies already in cubes, up to three: Vulture Thug 9mm +2 (YELLOW), revolver Vulture Thug +2 (GREEN), Vulture Outlaw +2 (RED), Savage Cannibal +1, Pitfiend +1 | | | |

### Episode 2 - Afterglow

Weapons (one each): Killer P.I.G., Extended Revolver, Custom Revolver, Tacticool Autoloader, Tacticool Burstfire
Autoloader, Gold Crow-bar, Bladed Pump, Desert Pump, Super Sawed-off, SuperDuper Sawed-off (the game calls both
"triple boomstick"), Heavy Rifle, Wasteland Commando, Master Blaster MkII, Master Blaster MkIII, Junker Repeater,
Junker Driver, Barbecue P.I.G., Turbo P.I.G., SmackHammer, Got-Your-BackHammer, Green Lazer Gun, Super-Lazer Gun.

| # | Enemy (game class) | Weapon / colour | Height | Kind |
| --- | --- | --- | --- | --- |
| 1 | Vulture Raider (GrrlThug) | machine pistol, ORANGE | 1.7 | person |
| 2 | Matango | - | 1.4 | beast |
| 3 | Laughing Tom | - | 1.3 | beast |
| 4 | Cannibal Overseer (Overseer) | - | 2.1 | person |
| 5 | Destroyer | flamethrower, WHITE | 1.9 | person |
| 6 | New Guard trooper (NewGuardTrooper) | rifle, BLUE | 1.8 | person |
| 7 | Spore Mortar | - | 1.2 | beast |
| 8 | Gasbag Colony | - | 2.0 | beast |
| 9 | Phantom | - | 1.8 | person |
| 10 | Vinaya (boss) | - | 1.75 | person |
| 11 | Motopunk (rival racer, with the bike) | - | 1.6 | beast |
| 12 | Major Meltdown (armoured truck) | - | 3.0 | beast |
| 13 | AEGIS turret | - | 1.0 | beast |

### Episode 3 - Hard Reset

Weapons (one each): Suppressed Pistol, Hi-Cap Pistol, Hush Puppy, Hammer-bar, Rapid Action Shotgun, Stacked Hunter
Shotgun, Tactical Shotgun, Stacked Tactical Shotgun, the eight Modular Rifle builds (CQB/Marksman x Support/Commando x
Rifle/MG), Twin Boltcaster, Power Boltcaster. Mega-Blaster and Hyper-Blaster: the Master Blaster MkII / MkIII models
(the Desktop list's note), made on their own only if time is left.

| # | Enemy (game class) | Weapon / colour | Height | Kind |
| --- | --- | --- | --- | --- |
| 1 | Searchlight Vulture (SearchlightThug) | 9mm, YELLOW | 1.75 | person |
| 2 | Empty | - | 1.8 | person |
| 3 | Empty (crawling) | - | 0.8 | beast |
| 4 | Withered (EmptyWithered) | - | 1.8 | person |
| 5 | Black Water Collector (BlackwaterPistol) | 9mm, YELLOW | 1.75 | person |
| 6 | Black Water Bully (BlackwaterShotgun) | shotgun, RED | 1.85 | person |
| 7 | Black Water Assassin (BlackwaterCrossbow) | crossbow, PURPLE | 1.75 | person |
| 8 | Black Water Boss (BlackwaterBoss) | rifle, BLUE | 1.9 | person |
| 9 | Cannibal Gladiator | - | 2.2 | person |
| 10 | Possessor Worm | - | 1.0 | beast |
| 11 | Choka Tom | crossbow, PURPLE | 1.7 | person |
| 12 | The Hammer (boss) | - | 2.5 | person |
| 13 | Murphy, Mordekai, Angry Chef (story fights) | - | 1.8 | person |

Last, if time is left: Afterglow's story fighters (Walker, Larry, Jack Miller, Badlands Sheriff, Porcelain, General
Gray). Friendly townsfolk are not enemies and are not in tonight's job.

## Checked against the game's own sprites (tools/enemy_refs.py; the variant guns from TEXTURES.txt)

Tefa mid-night: *"prioritize accuracy and attention to detail over speed"*. Every enemy and gun prompt was checked
against the game's own pictures first (pictures kept on this PC in `overnight 2026-12-15\game refs\`). Where the
Desktop list was wrong:
- **Motopunk (RivalRiderOne)** rides a big tan dog-beast, not a motorcycle.
- **Vinaya** is pink-skinned with brown dreadlocks, a ragged brown dress and a magenta energy glow (not a see-through
  glowing woman).
- **Lucy** and the **rogue bug dogs (Minilucy)** were missing from the list: a huge muscular tan mastiff-beast with a
  machine strapped on its back; the bug dogs are the same sprite at 0.8 size, so they share Lucy's three looks.
- **Gasbag Colony** is Afterglow's GasBagNursery class (CLNY): a tan sac mass with a body sunk in its front.
- **AEGIS turret** is khaki, not grey. **Crawling Empty** has a dragging yellow worm tail for legs.
- **Black Water men** already wear colours in the game (Collector rust shoulder, Bully red trousers and mask, Assassin
  green scarf); tonight's looks follow Tefa's weapon-colour rule instead (pistol YELLOW, shotgun RED, crossbow PURPLE).
- **Afterglow gun upgrades**, from their in-hand sprites: the Bladed and Desert Pump have the blade at the muzzle (the
  Desert Pump in tan-white camo); the Super and SuperDuper Sawed-off are triple barrels, the SuperDuper with brass
  rods; the Heavy Rifle and Wasteland Commando are carry-handle assault rifles (the Commando with a flag patch), not a
  bipod drum rifle and a grenade-launcher carbine; the Master Blaster Mk2/Mk3 have a blue tank, a red valve wheel and a
  pressure gauge (Mk3 a coil spring round the nozzle), not two and three tanks; the P.I.G.s are grey meat-processing
  machines with a rusty drum (Barbecue: a grill cage and twin nozzles; Turbo: an orange hose and a pink canister), not
  pink pigs; the Lazers are sleek blue-black ray guns with a green line (Super: magenta chevrons); the SmackHammer has
  a spiral drill bit, the Got-Your-BackHammer adds an orange tank on its side; the Gold Crow-bar is orange-gold.

## Picture prompts

Enemies: the Desktop list's description, each look changed (hair, clothes, build) with the signal colour worn clearly,
then `, full body standing in A-pose with arms slightly away from the body, empty hands, front view, video game
character, studio photo, plain white background, soft even lighting, whole figure in frame from head to boots`.
Guns: the Desktop list's description, then `, whole weapon seen exactly from the side, gun only, no hands, no text,
studio product photo, plain white background, soft even lighting, whole object in frame`.


## Morning list (written 2026-12-15 ~03:20)

### How the night went
- At about 03:10 Claude Code stopped every background job because the PC ran critically low on memory. That was
  Claude's doing: a TRELLIS.2 server, a second TRELLIS.2 process and the FLUX picture maker were all loaded at once.
  The rule after such a stop is that the jobs are started again only on Tefa's word, so nothing ran after that.
- Done: every enemy of all three episodes and every missing weapon upgrade has its picture chosen (checked against
  the game's own sprites). The last ten Hard Reset gun sheets were made in the morning (Marksman Commando Rifle 2, the
  four MGs slot 1 (the only ones with the belt box attached), CQB Commando Rifle 4, Mega-Blaster 2, Hyper-Blaster 2
  (a small flame at the tip: flagged), Twin Boltcaster 1, Power Boltcaster 1).
- 3D and cubes made: the Episode 1 enemies (38 cube models). Waiting in the queue: 76 jobs (all of Afterglow and
  Hard Reset, the rebuilds below, nine remakes).
- Overview: `D:\Ashes 2063\3D blender\overnight 2026-12-15\episode 1\Episode 1 - overnight 2026-12-15 - IDs 1.png` and `2.png`.

The chosen slots for every Afterglow and Hard Reset item are the names in `queue.txt` (e.g. `vulture_raider_1 _2 _4`
= slots 1, 2, 4 of `vulture_raider_sheet.png`); why each pick was made is in this night's chat and above.

### To resume (Tefa's word needed)
    cd ~/github-backups/ashes-2063-weapons
    python -u tools/overnight_queue.py "D:/Ashes 2063/3D blender/overnight 2026-12-15/queue.txt"
One job at a time with its own TRELLIS.2 process; the queue skips finished jobs. Do NOT run the picture maker or a
second TRELLIS at the same time (that is what ran the memory out). About 3-4 hours for the 76 jobs.

### Episode 1: made tonight (sheet slot = the number on the picture sheet)
- cannibal_master_1 (slot 1): picture ASH-IMG-0213, 3D ASH-MDL-0284, cubes ASH-CUB-0872
- cannibal_master_2 (slot 2): picture ASH-IMG-0214, 3D ASH-MDL-0286, cubes ASH-CUB-0883
- cannibal_master_3 (slot 3): picture ASH-IMG-0215, 3D ?, cubes ASH-CUB-0878
- cannibal_warlord_2 (slot 2): picture ASH-IMG-0218, 3D ?, cubes ASH-CUB-0891
- cannibal_warlord_3 (slot 3): picture ASH-IMG-0219, 3D ?, cubes ASH-CUB-0890
- cannibal_warlord_4 (slot 4): picture ASH-IMG-0220, 3D ASH-MDL-0287, cubes ASH-CUB-0889
- gasbag2_1 (slot 1): picture ASH-IMG-0200, 3D ASH-MDL-0270, cubes ASH-CUB-0769
- gasbag2_2 (slot 2): picture ASH-IMG-0201, 3D ASH-MDL-0271, cubes ASH-CUB-0772
- gasbag_1 (slot 1): picture ASH-IMG-0176, 3D ASH-MDL-0269, cubes ASH-CUB-0766
- gasbag_nursery_1 (slot 1): picture ASH-IMG-0204, 3D ASH-MDL-0272, cubes ASH-CUB-0807
- gasbag_nursery_3 (slot 3): picture ASH-IMG-0207, 3D ASH-MDL-0273, cubes ASH-CUB-0808
- gasbag_nursery_4 (slot 4): picture ASH-IMG-0208, 3D ASH-MDL-0274, cubes ASH-CUB-0809
- haunt_1 (slot 1): picture ASH-IMG-0209, 3D ASH-MDL-0281, cubes ASH-CUB-0822
- haunt_2 (slot 2): picture ASH-IMG-0210, 3D ?, cubes ASH-CUB-0823
- haunt_3 (slot 3): picture ASH-IMG-0211, 3D ?, cubes ASH-CUB-0824
- pitfiend_1 (slot 1): picture ASH-IMG-0237, 3D ASH-MDL-0297, cubes ASH-CUB-1100
- rad_roach_1 (slot 1): picture ASH-IMG-0188, 3D ASH-MDL-0280, cubes ASH-CUB-0818
- rad_roach_2 (slot 2): picture ASH-IMG-0189, 3D ?, cubes ASH-CUB-0817
- rad_roach_3 (slot 3): picture ASH-IMG-0190, 3D ASH-MDL-0278, cubes ASH-CUB-0816
- ripper_corporal_1 (slot 1): picture ASH-IMG-0164, 3D ASH-MDL-0277, cubes ASH-CUB-0815
- ripper_corporal_2 (slot 2): picture ASH-IMG-0165, 3D ASH-MDL-0276, cubes ASH-CUB-0814
- ripper_corporal_4 (slot 4): picture ASH-IMG-0167, 3D ASH-MDL-0275, cubes ASH-CUB-0813
- ripper_private_1 (slot 1): picture ASH-IMG-0160, 3D ASH-MDL-0254, cubes ASH-CUB-0812
- ripper_private_2 (slot 2): picture ASH-IMG-0161, 3D ASH-MDL-0255, cubes ASH-CUB-0811
- ripper_private_4 (slot 4): picture ASH-IMG-0163, 3D ASH-MDL-0259, cubes ASH-CUB-0810
- ripper_sergeant_2 (slot 2): picture ASH-IMG-0169, 3D ASH-MDL-0260, cubes ASH-CUB-0821
- ripper_sergeant_3 (slot 3): picture ASH-IMG-0170, 3D ASH-MDL-0261, cubes ASH-CUB-0820
- ripper_sergeant_4 (slot 4): picture ASH-IMG-0171, 3D ASH-MDL-0262, cubes ASH-CUB-0819
- savage_cannibal_3 (slot 3): picture ASH-IMG-0235, 3D ASH-MDL-0296, cubes ASH-CUB-1099
- trash_hag_1 (slot 1): picture ASH-IMG-0196, 3D ASH-MDL-0266, cubes ASH-CUB-0740
- trash_hag_2 (slot 2): picture ASH-IMG-0197, 3D ?, cubes ASH-CUB-0741
- trash_hag_3 (slot 3): picture ASH-IMG-0198, 3D ?, cubes ASH-CUB-0742
- vulture_outlaw_2 (slot 2): picture ASH-IMG-0230, 3D ASH-MDL-0294, cubes ASH-CUB-0896
- vulture_outlaw_3 (slot 3): picture ASH-IMG-0231, 3D ASH-MDL-0295, cubes ASH-CUB-0897
- vulture_thug_9mm_1 (slot 1): picture ASH-IMG-0221, 3D ASH-MDL-0290, cubes ASH-CUB-0892
- vulture_thug_9mm_2 (slot 2): picture ASH-IMG-0222, 3D ?, cubes ASH-CUB-0893
- vulture_thug_revolver_1 (slot 1): picture ASH-IMG-0225, 3D ASH-MDL-0292, cubes ASH-CUB-0894
- vulture_thug_revolver_4 (slot 4): picture ASH-IMG-0228, 3D ASH-MDL-0293, cubes ASH-CUB-0895

"3D ?" = its 3D model was set aside (`old sheets\<thing> 3D with halo or shadow`) to be remade from a cleaner
picture; the remake is in the queue. Its cube model in `cubes\` is still the one from the old 3D model.
The ripper, gasbag, nursery, roach, hag and haunt cube models were built before two clean-up fixes; their rebuild
(cubes only, 3D kept) is in the queue too.

(The list above is as it stood at 03:20; the "3D ?" items were remade during the day: the final IDs are in "IDs of every model" below.)

### Colours for new weapon types: Tefa's answer 2026-12-15 morning
*"no green should stay green, but these colours have to be dimmer, not bright"*: the 9mm thug keeps his green
mohawk; the five new colours stay but dimmer. Done with `tools/overnight_make.py --dim <colour>` (strong, saturated
pixels of that hue kept at 55 % saturation and 80 % brightness; white to 80 % brightness), on the picture before the 3D
step. Jobs for the Raider, Destroyer, New Guard, Searchlight Vulture and the Black Water four and Choka Tom carry it;
the Ripper Corporals and the new 9mm thugs (made bright) are set aside and remade dimmed. Red and green were not
named: still bright until Tefa says.

(The question as asked:)
9mm pistol YELLOW, machine pistol ORANGE, rifle BLUE, crossbow PURPLE, flamethrower WHITE (shotgun RED and revolver
GREEN are Tefa's). The existing 9mm Vulture Thug wears a GREEN mohawk (the revolver colour): recolour?

### Flagged weak or off (look first)
- Cannibal Master: the two tanks on his back cannot show in a front picture; the 3D model made up its back.
- Cannibal Gladiator: FLUX gave most of them a lizard tail the game's sprite does not have.
- Possessor Worm: small feet FLUX would not leave out, even asked twice.
- Rad Roach: blocky at the game's small size (0.47 m), antennae as stubs.
- Haunt 2 / 3, Warlord 2 / 3: built from pictures with a grey backdrop halo: pale sheets in the cubes; remakes queued.
- Guns: FLUX schnell is poor at exact gun shapes. SuperDuper Sawed-off (barrels too long), Hi-Cap Pistol (magazine
  in front of the grip), Stacked Hunter / Tactical / Stacked Tactical (angled pictures), CQB and Marksman Support
  Rifle (no bipod), Master Blaster Mk2 (a flame at the nozzle tip will be part of the model).

### Earlier models cleaned (Tefa's mid-night ask), nothing in the game changed
- 60 pickups of 2026-12-14 rebuilt with the clean-up from their recipes: `trellis props 2026-12-14\<thing>\cubes
  clean 2026-12-15\` (366 loose cubes away, 119 see-through holes filled where the picture shows solid, 1,241 shut-in
  cavity cells filled). Each folder has a `clean report.txt`.
- 256 older cube models whose build options were never written down (12-13 props, the cube enemies with moves, the
  chairs, the 12-01 props, the Meshy-set guns): loose cubes taken off the finished files (`tools/md3_unloose.py`), into
  an `unloose 2026-12-15` folder beside each; 201 had loose bits (47,276 triangles). Holes in these need a rebuild
  from their 3D models with their options: not done.
- Still a known flaw in the 12-14 pickups: some 3D models carry a floor slab from their picture's shadow (fuel
  canister 4, 9mm magazines 1); the fix is a 3D remake from the shadow-cut picture.

### Nothing needed Meshy
Every item tonight was made with the free local tools.

## The day run (2026-12-15, 08:43 to 14:00): the queue finished, every model checked against its picture

Tefa's word to resume was given in the morning (*"resume ashes queue"*). The worker ran alone (one heavy maker at a
time, F-456's rule): every Afterglow and Hard Reset enemy (3 looks each) and gun (1 each), the Episode 1 remakes, then
one final cubes-only pass that rebuilt every model with the finished tools. 167 cube models in all (Episode 1 38,
Afterglow 64, Hard Reset 65), each with its picture, 3D and cube IDs. No job failed; no Meshy credit used; nothing
in the game. Overviews: `D:\Ashes 2063\3D blender\overnight 2026-12-15\<episode>\<Episode> - overnight 2026-12-15 -
IDs <n>.png` (Episode 1 two pages, Afterglow three, Hard Reset three). The smooth models are in the model library.

### What checking each result against its picture turned up, and the tool fixes (all in `enemies/cube_enemy.py`,
`world/cube_prop.py`, `tools/overnight_make.py`; every one tested on the models it was found on before it went live)
- Front-on beasts were turned round (the Trash Hags faced backwards: the "higher end is the head" test read the
  cloak's hump); a round-bodied beast (Matango 3) was turned 70 degrees off. Now: the end nearer the picture's camera
  is the head; round bodies keep the pictured facing; only side-on beasts use the height test.
- Colours: one brightness gain for all three channels (per channel, the Destroyer's grey hood went tan and the
  Pitfiend bleached); the gain compares the picture's solid core with the model's surface seen from the picture's
  side (the whole texture sheet and the picture's soft edges both skewed it: Gasbag Colony 3 brightened 1.6x instead
  of 0.74x); texture colours no stronger than the picture's own (the Hag's slate cloak came out teal).
- Picture colours reach thin bodies (the fit test got one cell of slack: Phantom 1's red eye, the Pitfiend's red),
  and the backdrop's pale halo is no longer painted on (white patches on the Withered).
- Dark floor slabs cut by shape (the Major Meltdown trucks stood on shadow slabs).
- Guns are laid across their picture by their own long axis, the way round their outline matches (the 3D maker
  handed some back lying lengthwise or turned half round: the Custom Revolver's picture went onto its muzzle end, the
  Master Blaster Mk II and the SuperDuper Sawed-off were mirrored); a three-quarter picture is not painted on.
- A person handed back sideways gets `--fixturn` (Black Water Bully 1); the log warns when a person is deeper than
  wide. The maker now reports FAILED when a build leaves only an older cube model. The review sheet shows whole
  bodies. `tools/overnight_rebuild_lines.py` writes the final pass; `overnight_overview.py --list` the ID lines.
- Tried and dropped: levelling guns pictured tilted (the model's tilt does not follow the picture's).

### For Tefa's review: scrap / tweak / redo, by name (IDs in the lists below)
**Redo candidates (look first):**
- Rad Roach 1/2/3: too small for the cube size to read; Roach 3's shell blue-grey (picture black), pale crumbs.
- Cannibal Warlord 4: both 3D attempts built a pale backdrop sheet beside him (another seed or another picture).
- AEGIS turret 1 and 3: see-through frame bases; all three tan-brown rather than khaki (Aegis 2 is good).
- Guns pictured tilted, so the paint smears: Stacked Hunter Shotgun 4, Tactical Shotgun 4, Stacked Tactical Shotgun 4,
  Super Sawed-off 4 (two barrels; the game's has three), SuperDuper Sawed-off 4, Hammer-bar 1.
- Mega-Blaster 2 (its prongs built sideways, an X from above); Twin and Power Boltcaster (pictured three-quarter with
  the bow across: messy, the Power Boltcaster a dark blob).

**Signal colours that clash or read weakly:**
- Vulture Raiders: bright blue hair (blue is now the rifle colour). Black Water Bosses: olive-green greatcoats (green
  = revolver). New Guard Trooper 4: green helmet. Motopunk riders 1/2: green mohawks. Choka Toms: big red hoods (red =
  shotgun) with purple only on arms and scarf. The Hammer: big red sashes (fine for a boss?).
- Once dimmed, yellow reads weakly on Black Water Collector 1 and 2 (3 is fine); Black Water Boss 2's blue is only
  the helmet stripe and eyes; New Guard Trooper 3's blue only a visor stripe.

**Small things (tweaks):** Laughing Tom 1's grin lost under the hood; Matango 1's drool red (picture magenta), Matango
3's spots red-brown (picture navy); Phantom 2's robe wine-red (picture dark purple); Vinaya's magenta hand glow lost
(Vinaya 3's arms pale), Vinaya 2 has black hair (the game's has brown dreadlocks); Empty 1 and 3 lost their pale
heads; Crawling Empty 2 blurry, 4's head beige (picture grey-blue); Motopunk 3's mohawk lost; Overseer 1's head pale;
Haunts lost the green eye glow; Ripper Sergeant 3/4 blotchy skin; Chef 3 skin speckles on his trousers; Gladiator 4's
chest plate lost; Spore Mortar 4's glow spots lost; Lucy 4 blotchy; a few pale cubes by the feet of Overseer 2,
Gladiator 2, Collector 2, Boss 2 and a pink plate by Hammer 2; Meltdown 2 a thin pale ring on the floor; the trucks
come out short (front-on pictures); Custom Revolver's gold cylinder only specks; the Lazers' glow lines thin; the Mk
III's yellow coil a blotch; Hi-Cap Pistol's turn was a close call (check which way it points).

**Good as they are (my read):** Ripper Privates, Corporals (remade, dimmed yellow) and Sergeant 2, the Trash Hags
(rebuilt, facing forward now), Gasbags, Nurseries, Haunts, Cannibal Masters, Warlords 2/3, Vulture thugs and outlaws,
Destroyers, Overseers, New Guard 2, Spore Mortars, Gasbag Colonies, Murphy, Mordekai, Angry Chef, Searchlight
Vultures, Black Water Assassins and Bullies, Withered, Cannibal Gladiators, Possessor Worms, Motopunks 1/2, Major
Meltdowns; guns: Extended Revolver, both Pumps, Gold Crow-bar, Heavy Rifle, Wasteland Commando, both Junkers, the
P.I.G.s, both Hammers, the Lazers, Suppressed Pistol, Hush Puppy, Rapid Action Shotgun, the Modular Rifles and MGs,
the Hyper-Blaster, Master Blaster Mk II/III, both Tacticools.

### Questions for Tefa
1. Red and green were not named in "these colours have to be dimmer": dim them too, or keep them bright?
2. Triangles (VR performance): most enemies ~61,000; the Warlords, The Hammer and Gasbag Colony 3 340,000 to
   425,000; the three Major Meltdown trucks 0.84 to 1.5 million. Every model uses the same cube size, so big ones get
   many cubes. Bigger cubes on big enemies (chunkier, each near 100,000)? Not changed without your word.
3. For wiring later: each gun's muzzle points the way its picture did (left on about a third: the Master Blasters,
   CQB Support Rifle, Marksman Support MG, CQB Support MG ...). Flip those to match the rest first?

### IDs of every model (current: after the darker colours and the picture-for-all rebuilds, 2026-12-15 ~16:30)

**Episode 1**
- cannibal_master_1 (slot 1): picture ASH-IMG-0213, 3D ASH-MDL-0284, cubes ASH-CUB-1284
- cannibal_master_2 (slot 2): picture ASH-IMG-0214, 3D ASH-MDL-0286, cubes ASH-CUB-1285
- cannibal_master_3 (slot 3): picture ASH-IMG-0215, 3D ASH-MDL-0383, cubes ASH-CUB-1207
- cannibal_warlord_2 (slot 2): picture ASH-IMG-0218, 3D ASH-MDL-0381, cubes ASH-CUB-1204
- cannibal_warlord_3 (slot 3): picture ASH-IMG-0219, 3D ASH-MDL-0382, cubes ASH-CUB-1205
- cannibal_warlord_4 (slot 4): picture ASH-IMG-0220, 3D ASH-MDL-0440, cubes ASH-CUB-1266
- gasbag2_1 (slot 1): picture ASH-IMG-0200, 3D ASH-MDL-0270, cubes ASH-CUB-1275
- gasbag2_2 (slot 2): picture ASH-IMG-0201, 3D ASH-MDL-0271, cubes ASH-CUB-1276
- gasbag_1 (slot 1): picture ASH-IMG-0176, 3D ASH-MDL-0269, cubes ASH-CUB-1274
- gasbag_nursery_1 (slot 1): picture ASH-IMG-0204, 3D ASH-MDL-0272, cubes ASH-CUB-1466
- gasbag_nursery_3 (slot 3): picture ASH-IMG-0207, 3D ASH-MDL-0273, cubes ASH-CUB-1278
- gasbag_nursery_4 (slot 4): picture ASH-IMG-0208, 3D ASH-MDL-0274, cubes ASH-CUB-1279
- haunt_1 (slot 1): picture ASH-IMG-0209, 3D ASH-MDL-0281, cubes ASH-CUB-1283
- haunt_2 (slot 2): picture ASH-IMG-0210, 3D ASH-MDL-0344, cubes ASH-CUB-1202
- haunt_3 (slot 3): picture ASH-IMG-0211, 3D ASH-MDL-0345, cubes ASH-CUB-1203
- pitfiend_1 (slot 1): picture ASH-IMG-0237, 3D ASH-MDL-0297, cubes ASH-CUB-1291
- rad_roach_1 (slot 1): picture ASH-IMG-0188, 3D ASH-MDL-0280, cubes ASH-CUB-1271
- rad_roach_2 (slot 2): picture ASH-IMG-0189, 3D ASH-MDL-0346, cubes ASH-CUB-1462
- rad_roach_3 (slot 3): picture ASH-IMG-0190, 3D ASH-MDL-0278, cubes ASH-CUB-1272
- ripper_corporal_1 (slot 1): picture ASH-IMG-0164, 3D ASH-MDL-0486, cubes ASH-CUB-1476
- ripper_corporal_2 (slot 2): picture ASH-IMG-0165, 3D ASH-MDL-0487, cubes ASH-CUB-1477
- ripper_corporal_4 (slot 4): picture ASH-IMG-0167, 3D ASH-MDL-0488, cubes ASH-CUB-1478
- ripper_private_1 (slot 1): picture ASH-IMG-0160, 3D ASH-MDL-0454, cubes ASH-CUB-1396
- ripper_private_2 (slot 2): picture ASH-IMG-0161, 3D ASH-MDL-0485, cubes ASH-CUB-1461
- ripper_private_4 (slot 4): picture ASH-IMG-0163, 3D ASH-MDL-0456, cubes ASH-CUB-1398
- ripper_sergeant_2 (slot 2): picture ASH-IMG-0169, 3D ASH-MDL-0462, cubes ASH-CUB-1406
- ripper_sergeant_3 (slot 3): picture ASH-IMG-0170, 3D ASH-MDL-0463, cubes ASH-CUB-1407
- ripper_sergeant_4 (slot 4): picture ASH-IMG-0171, 3D ASH-MDL-0464, cubes ASH-CUB-1408
- savage_cannibal_3 (slot 3): picture ASH-IMG-0235, 3D ASH-MDL-0296, cubes ASH-CUB-1290
- trash_hag_1 (slot 1): picture ASH-IMG-0196, 3D ASH-MDL-0266, cubes ASH-CUB-1464
- trash_hag_2 (slot 2): picture ASH-IMG-0197, 3D ASH-MDL-0299, cubes ASH-CUB-1465
- trash_hag_3 (slot 3): picture ASH-IMG-0198, 3D ASH-MDL-0298, cubes ASH-CUB-1209
- vulture_outlaw_2 (slot 2): picture ASH-IMG-0230, 3D ASH-MDL-0465, cubes ASH-CUB-1419
- vulture_outlaw_3 (slot 3): picture ASH-IMG-0231, 3D ASH-MDL-0466, cubes ASH-CUB-1420
- vulture_thug_9mm_1 (slot 1): picture ASH-IMG-0221, 3D ASH-MDL-0489, cubes ASH-CUB-1482
- vulture_thug_9mm_2 (slot 2): picture ASH-IMG-0222, 3D ASH-MDL-0490, cubes ASH-CUB-1483
- vulture_thug_revolver_1 (slot 1): picture ASH-IMG-0225, 3D ASH-MDL-0460, cubes ASH-CUB-1402
- vulture_thug_revolver_4 (slot 4): picture ASH-IMG-0228, 3D ASH-MDL-0461, cubes ASH-CUB-1403

**Afterglow**
- aegis_turret_1 (slot 1): picture ASH-IMG-0289, 3D ASH-MDL-0336, cubes ASH-CUB-1328
- aegis_turret_2 (slot 2): picture ASH-IMG-0290, 3D ASH-MDL-0337, cubes ASH-CUB-1329
- aegis_turret_3 (slot 3): picture ASH-IMG-0291, 3D ASH-MDL-0338, cubes ASH-CUB-1330
- barbecue_pig_4 (slot 4): picture ASH-IMG-0453, 3D ASH-MDL-0409, cubes ASH-CUB-1380
- bladed_pump_2 (slot 2): picture ASH-IMG-0333, 3D ASH-MDL-0349, cubes ASH-CUB-1170
- cannibal_overseer_1 (slot 1): picture ASH-IMG-0253, 3D ASH-MDL-0309, cubes ASH-CUB-1301
- cannibal_overseer_2 (slot 2): picture ASH-IMG-0254, 3D ASH-MDL-0310, cubes ASH-CUB-1302
- cannibal_overseer_3 (slot 3): picture ASH-IMG-0255, 3D ASH-MDL-0311, cubes ASH-CUB-1303
- custom_revolver_2 (slot 2): picture ASH-IMG-0312, 3D ASH-MDL-0343, cubes ASH-CUB-1334
- desert_pump_2 (slot 2): picture ASH-IMG-0345, 3D ASH-MDL-0350, cubes ASH-CUB-1171
- destroyer_1 (slot 1): picture ASH-IMG-0257, 3D ASH-MDL-0482, cubes ASH-CUB-1455
- destroyer_2 (slot 2): picture ASH-IMG-0258, 3D ASH-MDL-0483, cubes ASH-CUB-1456
- destroyer_3 (slot 3): picture ASH-IMG-0259, 3D ASH-MDL-0484, cubes ASH-CUB-1457
- extended_revolver_2 (slot 2): picture ASH-IMG-0304, 3D ASH-MDL-0342, cubes ASH-CUB-1146
- gasbag_colony_1 (slot 1): picture ASH-IMG-0269, 3D ASH-MDL-0321, cubes ASH-CUB-1313
- gasbag_colony_2 (slot 2): picture ASH-IMG-0270, 3D ASH-MDL-0322, cubes ASH-CUB-1314
- gasbag_colony_3 (slot 3): picture ASH-IMG-0271, 3D ASH-MDL-0323, cubes ASH-CUB-1315
- gold_crowbar_3 (slot 3): picture ASH-IMG-0388, 3D ASH-MDL-0351, cubes ASH-CUB-1172
- got_your_backhammer_3 (slot 3): picture ASH-IMG-0475, 3D ASH-MDL-0412, cubes ASH-CUB-1386
- green_lazer_1 (slot 1): picture ASH-IMG-0477, 3D ASH-MDL-0413, cubes ASH-CUB-1239
- heavy_rifle_2 (slot 2): picture ASH-IMG-0380, 3D ASH-MDL-0354, cubes ASH-CUB-1338
- junker_driver_3 (slot 3): picture ASH-IMG-0435, 3D ASH-MDL-0407, cubes ASH-CUB-1233
- junker_repeater_3 (slot 3): picture ASH-IMG-0427, 3D ASH-MDL-0406, cubes ASH-CUB-1232
- killer_pig_3 (slot 3): picture ASH-IMG-0443, 3D ASH-MDL-0408, cubes ASH-CUB-1234
- laughing_tom_1 (slot 1): picture ASH-IMG-0249, 3D ASH-MDL-0306, cubes ASH-CUB-1298
- laughing_tom_2 (slot 2): picture ASH-IMG-0250, 3D ASH-MDL-0307, cubes ASH-CUB-1299
- laughing_tom_3 (slot 3): picture ASH-IMG-0251, 3D ASH-MDL-0308, cubes ASH-CUB-1300
- lucy_1 (slot 1): picture ASH-IMG-0293, 3D ASH-MDL-0339, cubes ASH-CUB-1331
- lucy_2 (slot 2): picture ASH-IMG-0294, 3D ASH-MDL-0340, cubes ASH-CUB-1332
- lucy_4 (slot 4): picture ASH-IMG-0296, 3D ASH-MDL-0341, cubes ASH-CUB-1333
- major_meltdown_1 (slot 1): picture ASH-IMG-0285, 3D ASH-MDL-0333, cubes ASH-CUB-1325
- major_meltdown_2 (slot 2): picture ASH-IMG-0286, 3D ASH-MDL-0334, cubes ASH-CUB-1326
- major_meltdown_4 (slot 4): picture ASH-IMG-0288, 3D ASH-MDL-0335, cubes ASH-CUB-1327
- master_blaster_mk2_3 (slot 3): picture ASH-IMG-0408, 3D ASH-MDL-0356, cubes ASH-CUB-1389
- master_blaster_mk3_3 (slot 3): picture ASH-IMG-0419, 3D ASH-MDL-0405, cubes ASH-CUB-1390
- matango_1 (slot 1): picture ASH-IMG-0245, 3D ASH-MDL-0303, cubes ASH-CUB-1467
- matango_2 (slot 2): picture ASH-IMG-0246, 3D ASH-MDL-0304, cubes ASH-CUB-1296
- matango_3 (slot 3): picture ASH-IMG-0247, 3D ASH-MDL-0305, cubes ASH-CUB-1297
- motopunk_1 (slot 1): picture ASH-IMG-0281, 3D ASH-MDL-0330, cubes ASH-CUB-1322
- motopunk_2 (slot 2): picture ASH-IMG-0282, 3D ASH-MDL-0331, cubes ASH-CUB-1469
- motopunk_3 (slot 3): picture ASH-IMG-0283, 3D ASH-MDL-0332, cubes ASH-CUB-1324
- new_guard_trooper_2 (slot 2): picture ASH-IMG-0262, 3D ASH-MDL-0470, cubes ASH-CUB-1431
- new_guard_trooper_3 (slot 3): picture ASH-IMG-0263, 3D ASH-MDL-0471, cubes ASH-CUB-1432
- new_guard_trooper_4 (slot 4): picture ASH-IMG-0264, 3D ASH-MDL-0472, cubes ASH-CUB-1433
- phantom_1 (slot 1): picture ASH-IMG-0273, 3D ASH-MDL-0324, cubes ASH-CUB-1316
- phantom_2 (slot 2): picture ASH-IMG-0274, 3D ASH-MDL-0325, cubes ASH-CUB-1468
- phantom_3 (slot 3): picture ASH-IMG-0275, 3D ASH-MDL-0326, cubes ASH-CUB-1318
- smackhammer_2 (slot 2): picture ASH-IMG-0465, 3D ASH-MDL-0411, cubes ASH-CUB-1237
- spore_mortar_1 (slot 1): picture ASH-IMG-0265, 3D ASH-MDL-0318, cubes ASH-CUB-1310
- spore_mortar_3 (slot 3): picture ASH-IMG-0267, 3D ASH-MDL-0319, cubes ASH-CUB-1311
- spore_mortar_4 (slot 4): picture ASH-IMG-0268, 3D ASH-MDL-0320, cubes ASH-CUB-1312
- super_lazer_1 (slot 1): picture ASH-IMG-0488, 3D ASH-MDL-0414, cubes ASH-CUB-1240
- super_sawedoff_4 (slot 4): picture ASH-IMG-0403, 3D ASH-MDL-0352, cubes ASH-CUB-1391
- superduper_sawedoff_4 (slot 4): picture ASH-IMG-0415, 3D ASH-MDL-0353, cubes ASH-CUB-1337
- tacticool_autoloader_1 (slot 1): picture ASH-IMG-0355, 3D ASH-MDL-0347, cubes ASH-CUB-1393
- tacticool_burstfire_1 (slot 1): picture ASH-IMG-0368, 3D ASH-MDL-0348, cubes ASH-CUB-1394
- turbo_pig_3 (slot 3): picture ASH-IMG-0459, 3D ASH-MDL-0410, cubes ASH-CUB-1395
- vinaya_1 (slot 1): picture ASH-IMG-0277, 3D ASH-MDL-0327, cubes ASH-CUB-1319
- vinaya_2 (slot 2): picture ASH-IMG-0278, 3D ASH-MDL-0328, cubes ASH-CUB-1320
- vinaya_3 (slot 3): picture ASH-IMG-0279, 3D ASH-MDL-0329, cubes ASH-CUB-1321
- vulture_raider_1 (slot 1): picture ASH-IMG-0241, 3D ASH-MDL-0497, cubes ASH-CUB-1498
- vulture_raider_2 (slot 2): picture ASH-IMG-0242, 3D ASH-MDL-0498, cubes ASH-CUB-1499
- vulture_raider_4 (slot 4): picture ASH-IMG-0244, 3D ASH-MDL-0499, cubes ASH-CUB-1500
- wasteland_commando_2 (slot 2): picture ASH-IMG-0393, 3D ASH-MDL-0355, cubes ASH-CUB-1339

**Hard Reset**
- angry_chef_1 (slot 1): picture ASH-IMG-0468, 3D ASH-MDL-0402, cubes ASH-CUB-1228
- angry_chef_2 (slot 2): picture ASH-IMG-0470, 3D ASH-MDL-0403, cubes ASH-CUB-1229
- angry_chef_3 (slot 3): picture ASH-IMG-0472, 3D ASH-MDL-0404, cubes ASH-CUB-1230
- blackwater_assassin_1 (slot 1): picture ASH-IMG-0398, 3D ASH-MDL-0476, cubes ASH-CUB-1443
- blackwater_assassin_2 (slot 2): picture ASH-IMG-0401, 3D ASH-MDL-0477, cubes ASH-CUB-1444
- blackwater_assassin_3 (slot 3): picture ASH-IMG-0404, 3D ASH-MDL-0478, cubes ASH-CUB-1445
- blackwater_boss_2 (slot 2): picture ASH-IMG-0413, 3D ASH-MDL-0473, cubes ASH-CUB-1437
- blackwater_boss_3 (slot 3): picture ASH-IMG-0416, 3D ASH-MDL-0474, cubes ASH-CUB-1438
- blackwater_boss_4 (slot 4): picture ASH-IMG-0418, 3D ASH-MDL-0475, cubes ASH-CUB-1439
- blackwater_bully_1 (slot 1): picture ASH-IMG-0386, 3D ASH-MDL-0469, cubes ASH-CUB-1429
- blackwater_bully_2 (slot 2): picture ASH-IMG-0389, 3D ASH-MDL-0467, cubes ASH-CUB-1425
- blackwater_bully_3 (slot 3): picture ASH-IMG-0392, 3D ASH-MDL-0468, cubes ASH-CUB-1426
- blackwater_collector_1 (slot 1): picture ASH-IMG-0373, 3D ASH-MDL-0494, cubes ASH-CUB-1492
- blackwater_collector_2 (slot 2): picture ASH-IMG-0376, 3D ASH-MDL-0495, cubes ASH-CUB-1493
- blackwater_collector_3 (slot 3): picture ASH-IMG-0379, 3D ASH-MDL-0496, cubes ASH-CUB-1494
- cannibal_gladiator_1 (slot 1): picture ASH-IMG-0420, 3D ASH-MDL-0384, cubes ASH-CUB-1210
- cannibal_gladiator_2 (slot 2): picture ASH-IMG-0422, 3D ASH-MDL-0385, cubes ASH-CUB-1211
- cannibal_gladiator_4 (slot 4): picture ASH-IMG-0426, 3D ASH-MDL-0386, cubes ASH-CUB-1212
- choka_tom_1 (slot 1): picture ASH-IMG-0444, 3D ASH-MDL-0479, cubes ASH-CUB-1449
- choka_tom_2 (slot 2): picture ASH-IMG-0446, 3D ASH-MDL-0480, cubes ASH-CUB-1450
- choka_tom_3 (slot 3): picture ASH-IMG-0448, 3D ASH-MDL-0481, cubes ASH-CUB-1451
- cqb_commando_mg_1 (slot 1): picture ASH-IMG-0561, 3D ASH-MDL-0433, cubes ASH-CUB-1259
- cqb_commando_rifle_4 (slot 4): picture ASH-IMG-0572, 3D ASH-MDL-0435, cubes ASH-CUB-1382
- cqb_support_mg_1 (slot 1): picture ASH-IMG-0557, 3D ASH-MDL-0432, cubes ASH-CUB-1384
- cqb_support_rifle_4 (slot 4): picture ASH-IMG-0544, 3D ASH-MDL-0423, cubes ASH-CUB-1385
- empty_1 (slot 1): picture ASH-IMG-0338, 3D ASH-MDL-0360, cubes ASH-CUB-1344
- empty_2 (slot 2): picture ASH-IMG-0341, 3D ASH-MDL-0361, cubes ASH-CUB-1470
- empty_3 (slot 3): picture ASH-IMG-0344, 3D ASH-MDL-0362, cubes ASH-CUB-1345
- empty_crawling_2 (slot 2): picture ASH-IMG-0352, 3D ASH-MDL-0363, cubes ASH-CUB-1471
- empty_crawling_3 (slot 3): picture ASH-IMG-0354, 3D ASH-MDL-0364, cubes ASH-CUB-1472
- empty_crawling_4 (slot 4): picture ASH-IMG-0357, 3D ASH-MDL-0365, cubes ASH-CUB-1473
- hammer_bar_1 (slot 1): picture ASH-IMG-0504, 3D ASH-MDL-0418, cubes ASH-CUB-1244
- hicap_pistol_3 (slot 3): picture ASH-IMG-0513, 3D ASH-MDL-0416, cubes ASH-CUB-1242
- hush_puppy_3 (slot 3): picture ASH-IMG-0524, 3D ASH-MDL-0417, cubes ASH-CUB-1387
- hyper_blaster_2 (slot 2): picture ASH-IMG-0578, 3D ASH-MDL-0437, cubes ASH-CUB-1263
- marksman_commando_mg_1 (slot 1): picture ASH-IMG-0565, 3D ASH-MDL-0434, cubes ASH-CUB-1260
- marksman_commando_rifle_2 (slot 2): picture ASH-IMG-0550, 3D ASH-MDL-0430, cubes ASH-CUB-1256
- marksman_support_mg_1 (slot 1): picture ASH-IMG-0553, 3D ASH-MDL-0431, cubes ASH-CUB-1388
- marksman_support_rifle_2 (slot 2): picture ASH-IMG-0546, 3D ASH-MDL-0424, cubes ASH-CUB-1250
- mega_blaster_2 (slot 2): picture ASH-IMG-0574, 3D ASH-MDL-0436, cubes ASH-CUB-1262
- mordekai_1 (slot 1): picture ASH-IMG-0460, 3D ASH-MDL-0399, cubes ASH-CUB-1225
- mordekai_2 (slot 2): picture ASH-IMG-0462, 3D ASH-MDL-0400, cubes ASH-CUB-1226
- mordekai_4 (slot 4): picture ASH-IMG-0466, 3D ASH-MDL-0401, cubes ASH-CUB-1227
- murphy_1 (slot 1): picture ASH-IMG-0452, 3D ASH-MDL-0396, cubes ASH-CUB-1222
- murphy_2 (slot 2): picture ASH-IMG-0454, 3D ASH-MDL-0397, cubes ASH-CUB-1350
- murphy_3 (slot 3): picture ASH-IMG-0456, 3D ASH-MDL-0398, cubes ASH-CUB-1224
- possessor_worm_1 (slot 1): picture ASH-IMG-0478, 3D ASH-MDL-0394, cubes ASH-CUB-1474
- possessor_worm_2 (slot 2): picture ASH-IMG-0480, 3D ASH-MDL-0395, cubes ASH-CUB-1475
- possessor_worm_4 (slot 4): picture ASH-IMG-0487, 3D ASH-MDL-0393, cubes ASH-CUB-1219
- power_boltcaster_1 (slot 1): picture ASH-IMG-0585, 3D ASH-MDL-0439, cubes ASH-CUB-1265
- rapid_action_shotgun_1 (slot 1): picture ASH-IMG-0529, 3D ASH-MDL-0420, cubes ASH-CUB-1246
- searchlight_vulture_1 (slot 1): picture ASH-IMG-0326, 3D ASH-MDL-0491, cubes ASH-CUB-1486
- searchlight_vulture_2 (slot 2): picture ASH-IMG-0329, 3D ASH-MDL-0492, cubes ASH-CUB-1487
- searchlight_vulture_3 (slot 3): picture ASH-IMG-0332, 3D ASH-MDL-0493, cubes ASH-CUB-1488
- stacked_hunter_shotgun_4 (slot 4): picture ASH-IMG-0525, 3D ASH-MDL-0419, cubes ASH-CUB-1245
- stacked_tactical_shotgun_4 (slot 4): picture ASH-IMG-0540, 3D ASH-MDL-0422, cubes ASH-CUB-1248
- suppressed_pistol_3 (slot 3): picture ASH-IMG-0494, 3D ASH-MDL-0415, cubes ASH-CUB-1392
- tactical_shotgun_4 (slot 4): picture ASH-IMG-0532, 3D ASH-MDL-0421, cubes ASH-CUB-1247
- the_hammer_1 (slot 1): picture ASH-IMG-0436, 3D ASH-MDL-0387, cubes ASH-CUB-1213
- the_hammer_2 (slot 2): picture ASH-IMG-0438, 3D ASH-MDL-0388, cubes ASH-CUB-1214
- the_hammer_3 (slot 3): picture ASH-IMG-0440, 3D ASH-MDL-0389, cubes ASH-CUB-1215
- twin_boltcaster_1 (slot 1): picture ASH-IMG-0581, 3D ASH-MDL-0438, cubes ASH-CUB-1264
- withered_1 (slot 1): picture ASH-IMG-0361, 3D ASH-MDL-0366, cubes ASH-CUB-1346
- withered_2 (slot 2): picture ASH-IMG-0364, 3D ASH-MDL-0367, cubes ASH-CUB-1347
- withered_4 (slot 4): picture ASH-IMG-0370, 3D ASH-MDL-0368, cubes ASH-CUB-1348

## The afternoon (2026-12-15): Tefa's answers, red and green dimmed, guns flipped, the picture test

Tefa's answers: *"red and green should be dark colours as well, not bright"*; bigger cubes on the huge enemies
*"yes, if the framerate impact is noticable"* (measure in the game first); flip the left-pointing guns *"yes please"*;
the review is *"a long process we need to do together"*.
- **Red and green dimmed:** the ten red and green Episode 1 looks remade from dimmed pictures (Ripper Private 1/2/4,
  Vulture revolver thug 1/4 green; Ripper Sergeant 2/3/4, Vulture Outlaw 2/3 red); the bright ones kept in
  `old sheets\<thing> before red-green dimming`. The three Black Water Bullies (red) wait: Tefa asked to stop after
  the first ten things made. The older cube enemies already in the game (the red and green thugs) are not touched.
- **Guns flipped:** the 14 guns whose picture pointed left now point right like the rest (`cube_prop.py --flip`, the
  finished model turned half round, colours kept): Barbecue and Turbo P.I.G., Got-Your-BackHammer, Master Blaster
  Mk II and Mk III, Super Sawed-off, both Tacticools, Hush Puppy, Suppressed Pistol, CQB Support MG, CQB Support Rifle,
  CQB Commando Rifle, Marksman Support MG. The melee pieces (Gold Crow-bar, Hammer-bar) have no muzzle: left as made.
- **The picture test (Tefa: "do the first 10 things you make twice with cubekit, 10 without the reference picture in
  Blender and the same 10 with the reference picture"):** the cube maker already runs inside Blender with the picture
  loaded as its reference (front colours painted from it, holes the picture shows solid filled, the fit checked). The
  same ten models were built with it switched off (`<thing>\cubes test without picture\`). Sheets:
  `episode 1\AB test - without and with the picture 1.png` and `2.png`. What it shows: the shape is the same either
  way; the picture changes the front colours, mostly closer to the picture (Sergeant 3's olive top and skin, the
  revolver thug 4's helmet and camo, Private 1's waistcoat), without it the colours drift darker and redder; once
  worse (Sergeant 4's gas mask picks up pale patches). A small difference, not a large one.
- **Found by the test: the dimming makes pastels, not dark colours.** It kept brightness at 80 % and cut colour
  strength to 55 %: red turned pink (the Outlaw's mohawk), green yellowish, yellow khaki, orange tan. Swatches:
  `overnight 2026-12-15\signal colours - bright, now, darker.png`. Proposed instead: colour strength 90 %,
  brightness 55 % (deep red, forest green, mustard, brown-orange, navy, deep purple, mid grey). Waits for Tefa's
  pick; a change means remaking every dimmed enemy (about 45 looks) from re-dimmed pictures.
- **Not done, asked first:** the two Ashes downloads of 2026-12-15 (Ashes: Nomad, an add-on on top of Afterglow, and
  Ashes: Blackwater, a standalone game). Tefa: "are all game sprite assets really turned 3d? if yes, please install
  the ones i downloaded". Not yet: enemies and the missing gun upgrades are made (and some 70 pickups and props
  earlier), but not every sprite (most props and decorations, gore, fire and effects, projectiles, Afterglow's story
  fighters), and none of the overnight models is in the game yet.

## Later in the afternoon: the darker colours settled, the picture used for every model

- **Colours chosen on swatches (Tefa):** red, white, blue, purple and green *darker* (colour strength 0.9, brightness
  0.55; white 0.62); yellow and orange *"needs to look like dark yellow, same with orange"*: Tefa picked **D**
  (full strength, brightness 0.78, hue turned 4 degrees towards red: dark yellow 187,144,15; dark orange 191,81,15).
  Swatches: `overnight 2026-12-15\signal colours - bright, now, darker.png` and `... - yellow and orange tries.png`.
  Green now starts at 60 degrees (Ripper Private 2's lime top was missed). Every signal-coloured look remade from a
  re-dimmed picture, 42 in all: Ripper Privates, Corporals and Sergeants, the 9mm, revolver and outlaw Vultures,
  Vulture Raiders, New Guard, Destroyers, Searchlight Vultures and the four Black Water kinds, Choka Toms. Earlier
  versions kept in `old sheets\<thing> before red-green dimming` / `before darker dimming`.
- **The picture test again, with the darker colours:** `episode 1\AB test darker colours - without and with the
  picture 1.png` (green) and `2.png` (red). Tefa on the first test: *"all models need to be done this way ... the
  attention to detail is much better in WITH images"*.
- **WITH for everything:** every model was already built with its picture, except 13 where the 3D shape did not
  line up with it and the tool kept the 3D model's own colours. Forced on, the picture was equal or better each time
  (Matango 1's magenta drool, Phantom 2's red eye, Possessor Worm 2's open mouth, Crawling Empty 4's grey-blue head),
  so the bar is now 0.40 (`cube_enemy.py --pic-min`) and the 13 were rebuilt with it.
- Still a tweak: the revolver thug 1's scarf sits between yellow and green and reads yellowish-lime.
- **Next, in a new window (game running):** the red and green thugs already in the game remade darker with their
  reference pictures (Tefa: yes), Ashes Nomad and Ashes Blackwater installed and checked in VR with the pretend
  headset (Tefa: *"yes please, just to make sure they actually work in vr"*), the frame rate of the huge enemies
  measured on the pretend headset (Tefa: *"ok, if you can please do it on the pretend headset"*), then the review
  together.
