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
