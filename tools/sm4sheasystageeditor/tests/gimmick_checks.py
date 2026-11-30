"""O. (1.6) Gimmicks: the collision file's gimmick sections (damage shapes, general shapes, general points, enemy
generators) and the damage floors (repository tests: run_all.py calls it).

- every vanilla collision file found under VSTAGES (the stage folders, and VSTAGES/lvd_only/: the game's .lvd files of
  every stage, fetched alone) read whole (every section, the enemy generators too) and written back byte for byte,
  with the stages that have each section counted;
- the editor's constructors (gimmicks.new_rect / new_circle / new_path / new_point / final_smash_point) rebuild the
  game's own entries byte for byte (names, tag ids, start, magic);
- editing: every kind added, moved (its middle, a corner, an end, a radius), typed values, renamed, deleted, under a
  part in the scene tree (moving with it), undo of everything back to the original file byte for byte, redo, saved
  and read back;
- the checks (Final Smash points missing, outside the blast zone, an empty rectangle, a Final Smash point the game
  can't read, damage floors: Hurt works in a new stage, spikes / lava / frostbite don't), the scene's In game status;
- with the executable: the code the editor's statements rest on is v288's (the generic stage's damage floor answers,
  the dispatch, the vtable slots, the Final Smash tags and their reader, the lvd element hooks doing nothing).
"""
import glob
import os
import shutil

from sm4sheasystageeditor import editor as E
from sm4sheasystageeditor import gimmicks as GM
from sm4sheasystageeditor import scene as SC
from sm4sheasystageeditor import stage as ST
import lvd as L


def gimmick_checks(check, work, vstages, bf, rpx=None):
    files = sorted(set(glob.glob(os.path.join(vstages, '**', '*.lvd'), recursive=True)))
    ok, bad, old, have = 0, [], [], {'damage': [], 'shapes': [], 'points': [], 'enemy': [], 'tagged points': []}
    docs = {}
    for f in files:
        d = open(f, 'rb').read()
        rel = os.path.relpath(f, vstages).replace(os.sep, '/')
        if d[4:6] != b'\x0A\x01':
            old.append(rel)                 # Pyrosphere25B_00.lvd: an older layout (header 04 01), not a stage's main
            continue
        v = GM.LVD()
        try:
            v.read(d)
        except Exception as e:              # noqa: BLE001
            bad.append('%s (%s)' % (rel, e))
            continue
        if v.write() != d or v.stop != len(L.SECTIONS):
            bad.append(rel)
            continue
        ok += 1
        name = rel.split('/param/')[0].split('/')[-1] if '/param/' in rel else rel
        for sec in ('damage', 'shapes', 'enemy'):
            if getattr(v, sec):
                have[sec].append(name)
        if any(not GM.kirifuda(p) for p in v.points):
            have['tagged points'].append(name)
        if v.points:
            have['points'].append(name)
        docs[rel] = v
    check('O every vanilla collision file read whole (every section, enemy generators too) and written back byte for '
          'byte (%d files%s)' % (ok, '; older layout skipped: ' + ', '.join(old) if old else ''),
          (bad, ok >= 3), ([], True))
    check('O the gimmick sections are in the game\'s files: damage shapes (%s), general shapes (%s), points other than '
          'the Final Smash ones (%s), enemy generators (%s)' % tuple(
              ', '.join(sorted(set(have[k]))) or 'none here' for k in ('damage', 'shapes', 'tagged points', 'enemy')),
          True, True)
    enough = len(files) > 20
    if enough:
        check('O with the game\'s whole set: damage shapes on 4+ stages, general shapes on 8+, enemy generators in '
              'End_f\'s enemy files', (len(set(have['damage'])) >= 4, len(set(have['shapes'])) >= 8,
                                      sorted(set(have['enemy']))), (True, True, ['End_f']))
    # the constructors rebuild the game's own entries
    same, tried, odd = 0, 0, 0
    for rel, v in docs.items():
        for g in v.shapes:
            s = g.shape
            if s.type == 3:
                n = GM.new_rect(g.subname, *s.v, code=None)
            elif s.type == 2:
                n = GM.new_circle(g.subname, s.v[0], s.v[1], s.v[2], code=None)
            elif s.type == 4 and s.points and g.name.startswith('GeneralPath'):   # (Mario Maker names 2 others so)
                n = GM.new_path(g.subname, s.points)
            else:
                continue
            n.id = g.id
            close = all(abs(u - w) < 1e-3 for u, w in zip(n.start, g.start))
            n.start = list(g.start)              # the game's exporter's float noise (1e-14) / a path's own start
            for attr in ('raw_name', 'raw_subname', 'raw_bone'):     # leftover bytes after the names' ends
                if hasattr(g, attr):
                    setattr(n, attr, getattr(g, attr))
            tried += 1
            odd += not close and s.type != 4
            same += n.write() == g.write()
        for p in v.points:
            if GM.kirifuda(p):
                n = GM.final_smash_point(GM.kirifuda(p), p.x, p.y)
                n.z = p.z
                close = all(abs(u - w) < 1e-3 for u, w in zip(n.start, p.start))
                n.start = list(p.start)
                for attr in ('raw_name', 'raw_subname', 'raw_bone'):
                    if hasattr(p, attr):
                        setattr(n, attr, getattr(p, attr))
                odd += not close
                tried += 1
                same += n.write() == p.write()
    check('O the editor\'s rectangles, circles, paths and Final Smash points are the game\'s own entries byte for byte '
          '(%d of %d: names, magic, tag ids; the bytes the game\'s exporter left after the names\' ends aside; the '
          'editor puts the start at the middle, as %d of them have it: the game reads x / y, not the start)'
          % (same, tried, tried - odd), (tried > 0, same, odd < tried * 0.05), (True, tried, True))
    # Cave's tag ids follow the tag (AIR0001 -> 0x014C8001)
    check('O the game\'s tag ids: AIR0001 = 0x014C8001, GEN0001 = 0x072B8001, ____ = 0',
          (GM.tag_id('AIR', 1), GM.tag_id('GEN', 1), GM.tag_id('____', 0)), (0x014C8001, 0x072B8001, 0))

    # ---- editing (Battlefield's folder with a gimmick-rich collision file when there is one)
    src = next((f for f in files if f.endswith('/Cave_00.lvd') or f.endswith('\\Cave_00.lvd')), None)
    wd = os.path.join(work, 'gimmicks')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    folder = os.path.join(wd, 'BattleField_f')
    shutil.copytree(bf, folder)
    if src:
        lvdname = next(n for n in os.listdir(os.path.join(folder, 'param')) if n.endswith('.lvd'))
        shutil.copy(src, os.path.join(folder, 'param', lvdname))
    doc = ST.StageDoc.load(folder)
    ed = E.Editor(doc, log=lambda *a: None)
    raw = doc.lvd.write()
    n0 = {k: len(SC._items(doc, k)) for k in SC.GIMMICK_KINDS}
    st = {SC.kind(n): doc.scene.status(doc, n)[0] for n in SC.all_ids(doc) if SC.kind(n) in SC.GIMMICK_KINDS
          and not (SC.kind(n) == 'gpt' and GM.kirifuda(SC._items(doc, 'gpt')[int(SC.key(n))]))}
    fs = [n for n in SC.all_ids(doc) if SC.kind(n) == 'gpt' and GM.kirifuda(SC._items(doc, 'gpt')[int(SC.key(n))])]
    check('O the scene\'s In game status: Final Smash points live, the other gimmick elements stage code only',
          ({doc.scene.status(doc, n)[0] for n in fs}, set(st.values()) <= {'code'}), ({'live'}, True))
    added = {}
    for what in ('rect', 'circle', 'path', 'point', 'damager-sphere', 'damagee-capsule'):
        added[what] = ed.add_gimmick(what, 10, 40)
    check('O every kind added, selected, named as the game names them',
          (ed.sel, doc.lvd.shapes[added['rect'][1]].name.startswith('GeneralRect__tag_EDT'),
           doc.lvd.damage[added['damagee-capsule'][1]].name.startswith('DamageeCapsule_'),
           doc.lvd.points[added['point'][1]].name.startswith('GeneralPoint3D__tag_EDP')),
          (added['damagee-capsule'], True, True, True))
    k, i = added['rect']
    g = doc.lvd.shapes[i]
    ed.begin()
    GM.drag(k, g, 'rt', 50, 70)
    ed.commit('corner')
    check('O a rectangle\'s corner dragged: the opposite corner kept, its start at its middle',
          (g.shape.v, g.start), ([-10.0, 50.0, 30.0, 70.0], [20.0, 50.0, 0.0]))
    ed.set_gimmick(k, i, width=100, x=0)
    check('O typed width 100 and x 0: the rectangle about its middle', g.shape.v, [-50.0, 50.0, 30.0, 70.0])
    k2, i2 = added['damagee-capsule']
    ed.begin()
    GM.drag(k2, doc.lvd.damage[i2], 'e', 30, 80)
    ed.commit('end')
    ed.set_gimmick(k2, i2, radius=6)
    dv = doc.lvd.damage[i2].v
    check('O a capsule\'s end dragged and its radius typed', (dv[3], dv[4], dv[6]), (20.0, 40.0, 6.0))
    ed.set_gimmick('shape', added['path'][1], name='_tag_EDT0099_00_Floor')
    check('O renamed: its name follows (the game\'s 31 characters)',
          (doc.lvd.shapes[added['path'][1]].subname, doc.lvd.shapes[added['path'][1]].name),
          ('_tag_EDT0099_00_Floor', 'GeneralPath__tag_EDT0099_00_Flo'))
    # under a part: moves with it
    part = sorted(doc.parts)[0]
    nid = '%s:%d' % added['point']
    ed.set_parent([nid], 'part:' + part)
    import numpy as np
    m = np.eye(4)
    m[0, 3], m[1, 3] = 5.0, -3.0
    before = GM.center('gpt', doc.lvd.points[added['point'][1]])
    ed.transform_part(part, m)
    after = GM.center('gpt', doc.lvd.points[added['point'][1]])
    check('O under a part in the scene tree: it moves with the part (written where it is)',
          (round(after[0] - before[0], 4), round(after[1] - before[1], 4), doc.scene.status(doc, nid)[0]),
          (5.0, -3.0, 'code'))
    ed.delete_gimmick('dmg', added['damager-sphere'][1])
    check('O deleted', len(doc.lvd.damage), n0['dmg'] + 1)
    edited = doc.lvd.write()
    steps = len(ed.undo_stack)
    while ed.undo_stack:
        ed.undo()
    check('O undo of all %d steps: the collision file byte for byte as it was' % steps, doc.lvd.write() == raw, True)
    while ed.redo_stack:
        ed.redo()
    check('O redo: the edited file again', doc.lvd.write() == edited, True)
    out = os.path.join(wd, 'saved')
    doc.save(out)
    back = ST.StageDoc.load(out)
    check('O saved and read back: the gimmicks as edited (the collision file byte for byte)',
          (back.lvd.write() == edited, len(back.lvd.shapes), len(back.lvd.damage), len(back.lvd.points)),
          (True, n0['shape'] + 3, n0['dmg'] + 1, n0['gpt'] + 1))

    # ---- the checks
    lv = back.lvd

    def texts():
        return [(i.severity, i.text) for i in ed2.checks()]
    ed2 = E.Editor(back, log=lambda *a: None)
    base = texts()
    ed2.set_gimmick('shape', added['rect'][1], x=100000)
    t1 = [t for t in texts() if t not in base]
    check('O check: an area outside the blast zone', any(s == 'warning' and 'outside the blast zone' in x for s, x in t1),
          True)
    ed2.undo()
    lv = back.lvd                           # (undo puts a copy of the file in place)
    sh = lv.shapes[added['rect'][1]]
    sh.shape.v = [10.0, 0.0, 0.0, 10.0]
    t2 = [t for t in texts() if t not in base]
    check('O check: an empty or upside-down rectangle is an error', any(s == 'error' and 'rectangle' in x
                                                                        for s, x in t2), True)
    sh.shape.v = [-50.0, 50.0, 30.0, 70.0]
    kept = list(lv.points)
    lv.points[:] = [p for p in lv.points if not GM.kirifuda(p)]
    t3 = [t for t in texts() if t not in base]
    check('O check: no Final Smash points (info, with the fix)', sum(1 for s, x in t3 if s == 'info' and
                                                                   'Final Smash point' in x), 3)
    want = ed2.add_final_smash_points()
    check('O Stage > Add gimmick > Add Final Smash points: Pikmin, Ike1, Ness added, live, readable',
          (want, sorted(GM.kirifuda(p) for p in lv.points if GM.kirifuda(p)), [p.type for p in lv.points
                                                                                if GM.kirifuda(p)]),
          (['Pikmin', 'Ike1', 'Ness'], ['Ike1', 'Ness', 'Pikmin'], [4, 4, 4]))
    ed2.undo()
    lv = back.lvd
    lv.points[:] = kept
    q = next(p for p in lv.points if GM.kirifuda(p))
    q.type = 1
    check('O check: a Final Smash point the game can\'t read (not a 3D point) is an error',
          any(s == 'error' and 'only as a 3D point' in x for s, x in texts()), True)
    q.type = 4
    c0 = lv.collisions[0]
    keep = bytes(c0.mats[0])
    for kind, sev in ((0x13, 'warning'), (0x12, 'warning'), (0x14, 'warning'), (0x1F, 'info')):
        c0.mats[0][L.MAT_KIND] = kind
        found = [(s, x) for s, x in texts() if GM.DAMAGE_FLOORS[kind][1] + ' line(s)' in x]
        check('O check: a %s line (0x%02X) is a %s (%s in a new stage slot)' % (
            GM.DAMAGE_FLOORS[kind][1], kind, sev, 'hurts' if kind == 0x1F else 'doesn\'t hurt'),
            [s for s, _x in found][:1], [sev])
    c0.mats[0][:] = keep

    # ---- the game's code behind it
    if rpx:
        from sm4shclonetool.rpx import Rpx
        x = Rpx(rpx)
        vt = 0x1011D27C

        def words(a, n):
            return [x.r32(a + 4 * k) for k in range(n)]
        hurt_default = words(0x0314C330, 0x47)
        floor_default = words(0x0314C218, 0x46)
        check('O v288: the generic stage\'s vtable slots: notify / filter lvd element (+0x34C 0x0314B9C8 blr, +0x354 '
              '0x0314B9CC li r3, 1), damage floor data (+0x35C 0x0314C218, +0x364 0x0314C330)',
              (x.r32(vt + 0x34C), x.r32(vt + 0x354), x.r32(vt + 0x35C), x.r32(vt + 0x364), x.r32(0x0314B9C8),
               words(0x0314B9CC, 2)),
              (0x0314B9C8, 0x0314B9CC, 0x0314C218, 0x0314C330, 0x4E800020, [0x38600001, 0x4E800020]))
        check('O v288: spikes / lava / frostbite (types 1-3) get no attack from the generic stage (0x0314C218 ends '
              'li r12, 0 ... mr r3, r12; blr), hurt (type 4) gets one (0x0314C330 ends li r0, 1 ... mr r3, r0; blr)',
              (0x39800000 in floor_default[:4], floor_default[0x3B:0x3C] == [0x7D836378], floor_default[-1],
               0x38000001 in hurt_default, 0x7C030378 in hurt_default, hurt_default[-1]),
              (True, True, 0x4E800020, True, True, 0x4E800020))
        check('O v288: the fighter\'s damage floor call (0x02C3895C bl 0x03142764), which sends types 1-3 to +0x35C '
              'and 4 to +0x364',
              (x.r32(0x02C3895C), x.r32(0x0314279C), x.r32(0x031427B0)),
              (0x48000001 | (0x03142764 - 0x02C3895C), 0x800C035C, 0x800C0364))
        tags = []
        for a in (0x1016C5A4, 0x1016C5C0, 0x1016C5DC, 0x1016C5F8, 0x1016C614):
            b = b''.join(x.r32(a + 4 * j).to_bytes(4, 'big') for j in range(8))
            tags.append(b.split(b'\0')[0].decode())
        check('O v288: the Final Smash tags StageBase reads (0x03160E78 from the lvd setup 0x0314B458)',
              (tags, x.r32(0x0314B458)), ([GM.KIRIFUDA_TAG + w for w, _ in GM.KIRIFUDA], 0x48015A21))
    shutil.rmtree(wd, ignore_errors=True)
    return doc


def gimmick_gui(check, work, vstages, bf):
    """the window's side of it (gimmicks_gui_test.py, under xvfb-run): Battlefield's folder with the Great Cave
    Offensive's collision file (or Battlefield's own when the game's .lvd files aren't there)"""
    import subprocess
    import sys
    wd = os.path.join(work, 'gimmicks_gui')
    if os.path.exists(wd):
        shutil.rmtree(wd)
    folder = os.path.join(wd, 'BattleField_f')
    shutil.copytree(bf, folder)
    src = next(iter(glob.glob(os.path.join(vstages, '**', 'Cave_00.lvd'), recursive=True)), None)
    if src is None:
        check('O the window test needs a collision file with gimmicks (VSTAGES/lvd_only/melee/Cave/param/Cave_00.lvd)',
              False)
        return
    lvdname = next(n for n in os.listdir(os.path.join(folder, 'param')) if n.endswith('.lvd'))
    shutil.copy(src, os.path.join(folder, 'param', lvdname))
    env = dict(os.environ, HOME=wd)
    cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gimmicks_gui_test.py'), folder,
           wd]
    if shutil.which('xvfb-run'):
        cmd = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24'] + cmd
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=900)
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(cmd, -1, e.stdout if isinstance(e.stdout, str) else '', 'timed out')
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(('ok  ', 'FAIL'))]
    for ln in lines:
        check(ln[5:].split(': ')[0] if ln.startswith('FAIL') else ln[5:], ln.startswith('ok  '))
    check('O the gimmicks window test ran to its end (exit %d)%s' % (r.returncode, '' if r.returncode == 0 else
                                                                    ': ' + r.stderr[-600:]),
          (r.returncode, ', 0 failed' in r.stdout, len(lines) >= 14), (0, True, True))
    shutil.rmtree(wd, ignore_errors=True)
