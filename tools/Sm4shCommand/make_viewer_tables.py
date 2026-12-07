#!/usr/bin/env python3
"""Writes the Hitbox Viewer's dummy tables (Sm4shCommand v1.7.38).

  python3 tools/Sm4shCommand/make_viewer_tables.py --fighters
  python3 tools/Sm4shCommand/make_viewer_tables.py --stages STAGE_ROOT   (a dump's stage/ folder: its melee/NAME/param/*.lvd)

--fighters: SM4SHCommand/Viewer/Fighters.txt from reference/fighter_param_attributes.csv (the game's fighter_param, Sammi
  Husky's table): weight (0x03000021), gravity (0x03000018), max fall speed (0x03000019), fast fall speed (0x0300001B),
  ground friction / traction (0x03000007), and the dummy's hurtbox: height = Camera Size Top - Camera Size Bottom
  (0x03000078 / 0x03000079), radius = 0.27 x height (an approximation: the fighters' own hurtboxes are in their vl
  files, not read here).
--stages: SM4SHCommand/Viewer/Stages.txt from each stage's .lvd (tools/lvd.py): the blast zone (section 5, DEATH_00:
  left, right, top, bottom) and the main floor (the run of upward-facing lines of a solid (not drop-through) collision
  under x = 0 nearest height 0, else the widest: its left / right x and its mean height).
"""
import csv
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, '..', '..')
VIEWER = os.path.join(HERE, 'SM4SHCommand', 'Viewer')

# the viewer's names (kept from v1.4's list) -> fighter_param_attributes.csv's
NAMES = {'Bowser Jr': 'Bowser Jr.', 'Duck Hunt': 'Duckhunt', 'Game And Watch': 'Mr. Game and Watch',
         'Meta Knight': 'Metaknight', 'Olimar': 'Pikmin and Olimar', 'PAC-MAN': 'Pac-man', 'R.O.B': 'R.O.B.',
         'Rosalina And Luma': 'Rosalina and Luma'}
VIEWER_NAMES = ['Bayonetta', 'Bowser Jr', 'Bowser', 'Captain Falcon', 'Charizard', 'Cloud', 'Corrin', 'Dark Pit',
                'Diddy Kong', 'Donkey Kong', 'Dr. Mario', 'Duck Hunt', 'Falco', 'Fox', 'Game And Watch', 'Ganondorf',
                'Greninja', 'Ike', 'Jigglypuff', 'King Dedede', 'Kirby', 'Link', 'Little Mac', 'Lucario', 'Lucas',
                'Lucina', 'Luigi', 'Mario', 'Marth', 'Mega Man', 'Meta Knight', 'Mewtwo', 'Mii Brawler', 'Mii Gunner',
                'Mii Swordfighter', 'Ness', 'Olimar', 'PAC-MAN', 'Palutena', 'Peach', 'Pikachu', 'Pit', 'R.O.B', 'Robin',
                'Rosalina And Luma', 'Roy', 'Ryu', 'Samus', 'Sheik', 'Shulk', 'Sonic', 'Toon Link', 'Villager', 'Wario',
                'Wii Fit Trainer', 'Yoshi', 'Zelda', 'Zero Suit Samus', 'Giga Bowser', 'Warioman', 'Giga Mac',
                'Mega Lucario']


def fighters():
    rows = list(csv.reader(open(os.path.join(REPO, 'reference', 'fighter_param_attributes.csv'), encoding='utf-8')))
    ids = rows[1]
    col = {v: i for i, v in enumerate(ids) if v.startswith('0x')}
    table = {}
    for r in rows[3:]:
        if r and r[0] and r[0] not in table and len(r) > col['0x03000079']:
            table[r[0]] = r
    f = lambda r, k: float(r[col[k]])
    out = ['# Fighter attributes for the Hitbox Viewer (calculator and dummy): name, weight, gravity, max fall speed, fast',
           '# fall speed, traction, hurtbox height, hurtbox radius. Written by make_viewer_tables.py --fighters from',
           '# reference/fighter_param_attributes.csv (the game\'s fighter_param: 0x03000021, 0x03000018, 0x03000019,',
           '# 0x0300001B, 0x03000007); height = Camera Size Top - Bottom (0x03000078 / 79), radius 0.27 x height',
           '# (approximated hurtbox). Add or edit lines freely (the last two columns are optional).']
    for name in VIEWER_NAMES:
        r = table[NAMES.get(name, name)]
        h = f(r, '0x03000078') - f(r, '0x03000079')
        vals = [f(r, '0x03000021'), f(r, '0x03000018'), f(r, '0x03000019'), f(r, '0x0300001b'), f(r, '0x03000007'),
                h, round(0.27 * h, 3)]
        out.append('\t'.join([name] + ['%g' % v for v in vals]))
    open(os.path.join(VIEWER, 'Fighters.txt'), 'w', newline='\r\n').write('\n'.join(out) + '\n')
    print(len(VIEWER_NAMES), 'fighters')


STAGES = [('Battlefield', 'BattleField_f'), ('Final Destination', 'End_f'), ('Smashville', 'XVillage'),
          ('Town and City', 'Village2'), ('Lylat Cruise', 'XStarfox'), ('Dream Land 64', 'Pupupuland64_f'),
          ('Duck Hunt', 'DuckHunt'), ('Kalos Pokemon League', 'Kalos'), ('Umbra Clock Tower', 'Umbra_f'),
          ('Castle Siege', 'XEmblem'), ('Delfino Plaza', 'XDolpic'), ('Wuhu Island', 'Wufu'),
          ('Pokemon Stadium 2', 'XStadium'), ('Halberd', 'XHalberd'), ('Skyloft', 'Skyward'),
          ('Big Battlefield', 'BattleFieldL_f')]     # (stages whose main floor this finds; moving parts not followed)


def stages(root):
    sys.path.insert(0, os.path.join(REPO, 'tools'))
    import lvd
    out = ['# Stages for the Hitbox Viewer\'s dummy and stage view. "stage": name, blast zone left, right, top, bottom, main',
           '# floor left, right, height, camera bounds left, right, top, bottom, the .lvd read; then its collisions ("solid" /',
           '# "platform": x,y points). Written by make_viewer_tables.py --stages from each stage\'s .lvd (section 5 DEATH_00,',
           '# section 4 the camera, section 1 the collisions, at their rest place: one rigged to a moving part isn\'t followed). Add or edit freely.']
    for name, folder in STAGES:
        files = [p for p in sorted(glob.glob(os.path.join(root, 'melee', folder, 'param', '*.lvd')))
                 if not any(k in os.path.basename(p) for k in ('Hit', 'enemy'))]
        if not files:
            print('no lvd for', folder)
            continue
        L = lvd.LVD(files[0])
        if not L.blast:
            print('no blast zone in', files[0])
            continue
        b = L.blast[0]
        runs = []           # runs of consecutive floor segments (normal up) of each solid collision
        for c in L.collisions:
            if len(c.flags) > 3 and c.flags[3]:     # flag4: drop-through (a platform)
                continue
            run = None
            for k in range(len(c.verts) - 1):
                n = c.normals[k] if k < len(c.normals) else (0, 0)
                (x1, y1), (x2, y2) = c.verts[k], c.verts[k + 1]
                if n[1] >= 0.7:
                    if run is None:
                        run = [min(x1, x2), max(x1, x2), [y1, y2]]
                        runs.append(run)
                    else:
                        run[0], run[1] = min(run[0], x1, x2), max(run[1], x1, x2)
                        run[2] += [y1, y2]
                else:
                    run = None
        # the main floor: the run under x = 0 nearest height 0, else the widest
        under = [r for r in runs if r[0] <= 0 <= r[1]]
        best = None
        if under:
            r = min(under, key=lambda r: abs(sum(r[2]) / len(r[2])))
            best = (0, r[0], r[1], sum(r[2]) / len(r[2]))
        elif runs:
            r = max(runs, key=lambda r: r[1] - r[0])
            best = (0, r[0], r[1], sum(r[2]) / len(r[2]))
        if best is None:
            best = (0, 0, 0, 0)
        cam = L.camera[0] if L.camera else None
        cv = (cam.left, cam.right, cam.top, cam.bottom) if cam else (0, 0, 0, 0)
        out.append('\t'.join(['stage', name] + ['%g' % round(v, 3) for v in
                                                (b.left, b.right, b.top, b.bottom, best[1], best[2], best[3]) + cv]
                              + [os.path.basename(files[0])]))
        for c in L.collisions:
            kind = 'platform' if len(c.flags) > 3 and c.flags[3] else 'solid'
            out.append(kind + '\t' + ' '.join('%g,%g' % (round(x, 2), round(y, 2)) for x, y in c.verts))
    open(os.path.join(VIEWER, 'Stages.txt'), 'w', newline='\r\n').write('\n'.join(out) + '\n')
    print(sum(1 for x in out if x.startswith('stage\t')), 'stages')


if __name__ == '__main__':
    if '--fighters' in sys.argv:
        fighters()
    if '--stages' in sys.argv:
        stages(sys.argv[sys.argv.index('--stages') + 1])
