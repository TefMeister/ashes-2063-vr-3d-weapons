# Pack a still cube enemy (cube_enemy.py's .md3 + skin) into a .pk3 the game loads after its own files. 2026-12-11.
#   python pack_still.py <savage|fiend> <folder with the .md3> <out.pk3> [--look <name>]
# The model has four frames: 0 standing, 1 and 2 falling, 3 lying (cube_enemy.py TIPS). Every walking, attacking and
# pain frame shows the standing model until Meshy moves arrive (Tefa 2026-12-11: the beasts get animated once the
# credits are in); the death frames tip it over; the gib frames (an explosion's gore) keep the game's own pictures,
# since a cube body cannot burst. Frames come from the game's Actors/Enemies/Enemies.txt (Ashes2063Enriched2_23.pk3).
import os, sys, zipfile

ENEMIES = {
    'savage': {'name': 'savage', 'path': 'models/cubesavage', 'sprite': 'SARG', 'classes': ('ScabbieSavage',),
               'frames': {0: 'ABCDEFGHVWXYZ', 1: 'IJ', 2: 'KL', 3: 'MN'}},
    'fiend': {'name': 'beast', 'path': 'models/cubefiend', 'sprite': 'TROO', 'classes': ('Pitfiend', 'DeadPitFiend'),
              'frames': {0: 'ABCDEFGH', 1: 'IJ', 2: 'KL', 3: 'VM'}},
}


def main():
    kind, folder, out = sys.argv[1:4]
    E = dict(ENEMIES[kind])
    if '--look' in sys.argv:                 # the second Meshy look of the same enemy (savage2, beast2)
        E['name'] = sys.argv[sys.argv.index('--look') + 1]
        E['path'] = E['path'] + E['name'][-1]
    md3 = os.path.join(folder, E['name'] + '.md3')
    skin = os.path.join(folder, E['name'] + '_skin.png')
    nsurf = int(open(os.path.join(folder, E['name'] + '_surfaces.txt')).read())
    lines = ['// %s in cubes (cube_enemy.py + pack_still.py, 2026-12-11): one still stance, death frames tipped' % kind]
    for cls in E['classes']:
        lines += ['Model %s' % cls, '{', '   Path "%s"' % E['path'], '   Model 0 "%s.md3"' % E['name']]
        lines += ['   SurfaceSkin 0 %d "%s_skin.png"' % (s, E['name']) for s in range(nsurf)]
        lines += ['   Scale 1.0 1.0 1.0', '   AngleOffset 0', '   NOINTERPOLATION']
        for idx, letters in sorted(E['frames'].items()):
            lines += ['   FrameIndex %s %s 0 %d' % (E['sprite'], f, idx) for f in letters]
        lines += ['}', '']
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('modeldef.cube' + kind, '\n'.join(lines))
        z.write(md3, '%s/%s.md3' % (E['path'], E['name']))
        z.write(skin, '%s/%s_skin.png' % (E['path'], E['name']))
    print('pk3', out, nsurf, 'surfaces')


if __name__ == "__main__":
    main()
