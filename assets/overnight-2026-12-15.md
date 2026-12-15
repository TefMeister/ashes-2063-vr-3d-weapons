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

## Made (filled in as it goes)

See the morning list at the end of this file.
