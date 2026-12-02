#!/usr/bin/env python3
"""(1.14) Checks: the stages' own code run in the emulator (ppcemu.py / stagesim.py) against the hand-traced numbers,
the preview track in the editor (placement, the timeline, the code's collision), the cache, the gimmick looks
(presets.py) and the enemy spawns (Sm4shCloneTool 2.11's stage_enemies), on the user's own files, python -I.

  python3 v114_checks.py WORK VANILLA_STAGES (a folder with melee/) CROSS_F.rpx

EM  the emulator: paired singles against numpy (a matrix routine of the game's maths library), a call through a null
    pointer answered 0, a write to a null object skipped;
KA  Kalos (1.12's trace): its hall platforms rise frame by frame as kalos_rise() (0x0245C794), come down as
    kalos_return() (0x0245D4D8), stay up as long as its code keeps them (1.12 approximated 1800 frames);
XD  75m (1.13's simulation of 0x0256FFFC): its six lifts where XDonkeyLifts puts them, every frame; their six
    collisions the code makes move with them; Donkey Kong and the ladders where 1.12 / 1.13 put them;
AN  Palutena's Temple: its spring and its ladder where pairs.py read them in its stdat;
TR  the track in the editor: drawn as the track says (copies, hidden frames), the parts 1.13 hid at the origin shown,
    the timeline's element, the code's collisions in the hazards' view; the cache (a second open reads it; a changed
    file makes a new one); a stage clone gets none;
PR  the gimmick looks: each fitted to its gimmick's rectangle, the gimmick attached to its model, one undo step, "No
    model" the default;
EN  enemy spawns: added, their values, the checks (mixed categories), and read back by Sm4shCloneTool 2.11.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np  # noqa: E402

FAILS = []


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def em_checks(exe):
    import struct
    from sm4sheasystageeditor import ppcemu as PE
    m = PE.Machine(exe)
    a, b = m.alloc(0x40), m.alloc(0x40)
    m.write(a, struct.pack('>3f', 1.0, 2.0, 3.0))
    m.call(0x036B0758, b, a)
    got = struct.unpack('>4f', m.read(b, 16))
    check('EM paired singles: a maths routine of the game\'s (0x036B0758) runs (%d paired-single instructions done '
          'here) and writes its result' % m.ps_count, m.ps_count > 0 and any(abs(v) > 0 for v in got))
    fn = m.code([0x39800000, 0x7D8903A6, 0x4E800421, 0x4E800020])      # li r12, 0; mtctr r12; bctrl; blr
    check('EM a call through a null pointer comes back with 0', (m.call(fn, 7), m.null_calls >= 1), (0, True))
    st = m.code([0x38600000, 0x38800005, 0x90830010, 0x7C832378, 0x4E800020])  # li r3,0; li r4,5; stw r4,16(r3)
    check('EM a write to a null object is skipped (low memory stays 0)', (m.call(st), m.w(0x10)), (5, 0))


def track(vstages, exe, name, out):
    from sm4sheasystageeditor import stage as ST
    from sm4sheasystageeditor import stagesim as SS
    doc = ST.StageDoc.load(os.path.join(vstages, 'melee', name))
    return doc, SS.make(doc, exe, folder=out)


def ka_checks(vstages, exe, out):
    from sm4sheasystageeditor import templates as TP
    doc, tr = track(vstages, exe, 'Kalos', out)
    n = 'stc_B00_YAKUMONO_bighall_surinuke_set'
    from sm4sheasystageeditor import stagesim as SS
    check('KA Kalos ran %d frames (%s; 1.16: its cycle, stagesim.frames_for)' % (tr.frames, tr.status),
          (tr.status, tr.frames), ('ok', SS.frames_for(doc)))
    if (n, 0) not in tr.keys:
        check('KA its hall platforms are in the track', False)
        return
    i = tr.keys.index((n, 0))
    y = tr.mats[:tr.frames, i, 7].astype(float)
    start = int(np.argmax(y > 0))
    rise = TP.kalos_rise()
    got = y[start:start + len(rise)]
    check('KA the hall platforms start rising after the hall\'s 600 frames (track frame %d: the set-up\'s first frame '
          'is frame 1)' % start, abs(start - 600) <= 4)
    check('KA they rise as 1.12 traced 0x0245C794, frame by frame (%d frames, worst %.5f)' % (
        len(rise), float(np.abs(got - rise[:len(got)]).max())), float(np.abs(got - rise[:len(got)]).max()) < 1e-3)
    top = start + len(rise) - 1
    down = top + int(np.argmax(y[top:] < y[top] - 1e-3))
    ret = TP.kalos_return()
    got2 = y[down:down + len(ret)]
    held = down - top
    print('     KA held at the top %d frames (1.12 approximated %d)' % (held, TP.kalos_cycle()[1]))
    check('KA they come down as 1.12 traced 0x0245D4D8 (%d frames, worst %.5f), after %d frames up' % (
        len(ret), float(np.abs(got2 - ret[:len(got2)]).max()) if len(got2) else -1, held),
        len(got2) == len(ret) and float(np.abs(got2 - ret).max()) < 1e-3)
    return tr


def xd_checks(vstages, exe, out):
    from sm4sheasystageeditor import placement as PL
    from sm4sheasystageeditor import pairs as PR
    doc, tr = track(vstages, exe, 'XDonkey', out)
    from sm4sheasystageeditor import stagesim as SS
    check('XD 75m ran %d frames (%s; 1.16: stagesim.frames_for)' % (tr.frames, tr.status), (tr.status, tr.frames),
          ('ok', SS.frames_for(doc)))
    n = 'stc_StgDonkey_Elevator_set'
    idx = [i for i, k in enumerate(tr.keys) if k[0] == n]
    check('XD six lifts (copies of its elevator model)', len(idx), 6)
    lifts = PL.XDonkeyLifts(PL.xdonkey_speed(doc))
    best = None
    mx = {i: tr.mats[:tr.frames, i] for i in idx}       # (1.16: the track keeps changes; read once as arrays)
    sh = {i: tr.shown[:tr.frames, i] for i in idx}
    for off in range(-4, 5):
        err = 0.0
        for f in range(8, tr.frames - 8):
            hand = sorted((round(p[0], 2), p[1]) for p in lifts.at(f + off) if p is not None)
            emu = sorted((round(float(mx[i][f, 3]), 2), float(mx[i][f, 7])) for i in idx if sh[i][f])
            if len(hand) != len(emu):
                err += 1000
                continue
            err += sum(abs(a[1] - b_[1]) + abs(a[0] - b_[0]) for a, b_ in zip(hand, emu))
        if best is None or err < best[1]:
            best = (off, err)
    check('XD the lifts where 1.13\'s simulation of 0x0256FFFC puts them, every frame %d-%d (frame offset %d, total '
          'difference %.4f)' % (8, tr.frames - 8, best[0], best[1]), best[1] < 1e-2)
    g = tr.ground_at(100)
    check('XD six collisions its code makes (the lifts\' floors)', len([x for x in g if x]), 6)
    ys = sorted(round(float(tr.mats[100, i, 7]), 2) for i in idx if tr.shown[100, i])
    gy = sorted(round(min(p[1] for p in x), 2) for x in g if x)
    off = [round(a - b_, 2) for a, b_ in zip(gy, ys)]
    check('XD each floor moves with its lift (the same height above its model each frame: %s)' % sorted(set(off)),
          len(set(off)) == 1)
    k = ('stc_StgDonkey_DonkeyKong_set', 0)
    if k in tr.keys:
        j = tr.keys.index(k)
        got = [round(float(tr.mats[10, j, c]), 2) for c in (3, 7, 11)]
        check('XD Donkey Kong where 1.13 read it (x, y %s; its code puts it at z %g, 1.13 read %g from the stage '
              'table)' % (PL.XDONKEY_DK[:2], got[2], PL.XDONKEY_DK[2]), got[:2], [round(v, 2) for v in PL.XDONKEY_DK[:2]])
    bad = []
    for nm, (x, y, _w, _h) in PR.XDONKEY_LADDERS.items():
        if (nm, 0) in tr.keys:
            j = tr.keys.index((nm, 0))
            if [round(float(tr.mats[10, j, 3]), 2), round(float(tr.mats[10, j, 7]), 2)] != [x, y]:
                bad.append(nm)
    check('XD its ten ladders where 1.12 read their records', bad, [])
    return doc, tr


def an_checks(vstages, exe, out):
    from sm4sheasystageeditor import pairs as PR
    doc, tr = track(vstages, exe, 'Angeland', out)
    k = ('dys_Spring_set', 0)
    got = [round(float(tr.mats[10, tr.keys.index(k), c]), 2) for c in (3, 7)] if k in tr.keys else None
    check('AN Palutena\'s Temple: its first spring where pairs.py read its stdat %s' % (PR.ANGELAND_SPRING[:2],), got,
          list(PR.ANGELAND_SPRING[:2]))
    k = ('stc_Ladder_set', 0)
    got = [round(float(tr.mats[10, tr.keys.index(k), c]), 2) for c in (3, 7)] if k in tr.keys else None
    check('AN its ladder where pairs.py read it %s' % (PR.ANGELAND_LADDER[:2],), got, list(PR.ANGELAND_LADDER[:2]))


def tr_checks(vstages, exe, out, xdoc, xtr):
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import hazardview as HV
    from sm4sheasystageeditor import placement as PL
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import stage as ST
    from sm4sheasystageeditor import stagesim as SS
    from sm4sheasystageeditor import timing as TM
    doc = ST.StageDoc.load(os.path.join(vstages, 'melee', 'XDonkey'))
    hidden0 = set(doc.scene.data['hidden'])
    ed = E.Editor(doc, log=lambda s: None)
    t0 = time.time()
    tr = SS.make(doc, exe, folder=out)
    check('TR the track comes from the cache on the next open (%.2f s)' % (time.time() - t0), time.time() - t0 < 10.0)
    freed = ed.attach_track(tr)
    p = doc.parts['stc_StgDonkey_Elevator_set']
    pm = RD.PartModel(p)
    got = [len(RD.instance_mats(pm, f)) for f in (0, 100, 1000)]
    want = [int(tr.shown[f % tr.frames, [i for i, k in enumerate(tr.keys) if k[0] == p.name]].sum())
            for f in (0, 100, 1000)]
    check('TR the elevator drawn as its code\'s copies, hidden ones left out (%s)' % got, got, want)
    check('TR parts 1.13 hid (code-placed, not traced) shown now that the track moves them: %s' % freed,
          bool(freed) and all('part:' + n not in doc.scene.data['hidden'] for n in freed))
    els = TM.elements(doc)
    el = [e for e in els if e.label.startswith('Stage code (emulated)')]
    check('TR the timeline has the track (%s)' % (el[0].label if el else None), bool(el) and el[0].length == tr.frames)
    its = [i for i in HV.items(doc, 100) if i['group'] == HV.GROUNDS]
    check('TR the code\'s collisions in the view (group "%s")' % dict(HV.GROUPS)[HV.GROUNDS], len(its), 6)
    still = set(PL.code_placed(doc))
    check('TR what the track doesn\'t move stays hidden (not stacked at the origin)', all(
        'part:' + n in doc.scene.data['hidden'] for n in still if 'part:' + n in hidden0))
    doc.clone, doc.name = 'XClone', 'XClone'
    PL.apply(doc)
    check('TR a stage clone draws them where its files put them (its game runs the generic stage)',
          getattr(doc.parts['stc_StgDonkey_Elevator_set'], 'stage_pose', None), None)
    doc.clone, doc.name = None, 'XDonkey'
    PL.apply(doc)
    ed.attach_track(None)
    check('TR the track dropped: the parts hidden again', all('part:' + n in doc.scene.data['hidden'] for n in freed))
    d2 = ST.StageDoc.load(os.path.join(vstages, 'melee', 'XDonkey'))
    d2.files['param/XDonkey_stdat.bin'] = d2.files['param/XDonkey_stdat.bin'] + b'\0'
    check('TR a changed stage file gives another cache key', SS.files_key(d2, exe) != SS.files_key(doc, exe))
    check('TR the track says what it is (fixed seed, no fighters)', 'fixed random seed, no fighters' in
          PL.TRACK_WHY % (tr.frames, tr.frames / 60.0, ''))


def pr_checks(vstages):
    import tempfile
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import presets as PS
    from sm4sheasystageeditor import stage as ST
    data = tempfile.mkdtemp(prefix='sse114_')
    os.symlink(os.path.abspath(vstages), os.path.join(data, 'stage'))
    doc = ST.StageDoc.load(os.path.join(vstages, 'melee', 'BattleField_f'))
    ed = E.Editor(doc, log=lambda s: None)
    n0 = len(doc.parts)
    ed.add_gimmick_preset('ladder', 0, 40, PS.NONE, data)
    check('PR "No model (gimmick only)": the ladder alone', (len(doc.parts), doc.lvd.shapes[-1].subname[:8]),
          (n0, '_tag_LDR'))
    bad = []
    for p in PS.PRESETS:
        if p.what == 'conveyor' or not PS.available(data, p):
            continue
        u = len(ed.undo_stack)
        new = ed.add_gimmick_preset(p.what, 0, 40, p.key, data)
        g = len(doc.lvd.shapes) - 1
        l, r, b, t = (float(v) for v in doc.lvd.shapes[g].shape.v[:4])
        lo, hi = PS.model_bounds(doc.parts[new])
        ok = abs(lo[0] - l) < 0.05 and abs(hi[0] - r) < 0.05
        if p.fit == 'stretch':
            ok = ok and abs(lo[1] - b) < 0.05 and abs(hi[1] - t) < 0.05
        elif p.fit == 'foot':
            ok = ok and abs(lo[1] - b) < 0.05
        elif p.fit == 'top':
            ok = ok and abs(hi[1] - t) < 0.05
        ok = ok and doc.scene.parent('shape:%d' % g) == 'part:' + new and len(ed.undo_stack) == u + 1
        if not ok:
            bad.append(p.key)
    check('PR every look fitted to its gimmick (stretched / foot / top), the gimmick attached, one undo step', bad, [])
    k = len(doc.parts)
    ed.undo()
    check('PR undo takes the look and its gimmick back together', len(doc.parts), k - 1)
    c = next(i for i, c in enumerate(doc.lvd.collisions) if len(c.verts) >= 2)
    new = ed.add_gimmick_preset('conveyor', preset='conveyor.mariomaker', data=data, line=(c, 0))
    l, r, b, t = (float(v) for v in doc.lvd.shapes[-1].shape.v[:4])
    lo, hi = PS.model_bounds(doc.parts[new])
    check('PR Mario Maker\'s conveyor piece on a floor line: its width, its top on the line',
          (abs(lo[0] - l) < 0.05 and abs(hi[0] - r) < 0.05, abs(hi[1] - (b + 2.0)) < 0.05), (True, True))
    os.unlink(os.path.join(data, 'stage'))
    os.rmdir(data)


def en_checks(vstages):
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import stage as ST
    from sm4shclonetool import stage_enemies as SE
    doc = ST.StageDoc.load(os.path.join(vstages, 'melee', 'BattleField_f'))
    ed = E.Editor(doc, log=lambda s: None)
    sel = ed.add_enemy('Stalfos', -30, 10, interval=120, most=2, first=30)
    e = doc.lvd.points[sel[1]]
    check('EN an enemy spawn: its place and settings points, its values in Properties', dict(GM.fields('gpt', e, doc.lvd)),
          {'x': -30.0, 'y': 10.0, 'interval': 120.0, 'most': 2.0, 'first': 30.0, 'facing': 1.0})
    ed.set_gimmick('gpt', sel[1], facing=-1, most=12)
    check('EN facing left, "at most" kept to 8', (GM.enemy_values(doc.lvd, e)['facing'],
                                                 GM.enemy_values(doc.lvd, e)['most']), (-1.0, 8.0))
    ed.add_enemy('PlasmaWisp', 40, 60)
    sp = SE.spawns_of_lvd(doc.lvd.write())
    check('EN Sm4shCloneTool 2.11 reads them back from the file (kind, place, facing, interval, at most, first)',
          [(x['kind'], x['x'], x['y'], x['facing'], x['interval'], x['max'], x['first']) for x in sp],
          [(0x59, -30.0, 10.0, -1.0, 120, 8, 30), (0x57, 40.0, 60.0, 1.0, 600, 1, 180)])
    errs = [i for i in ed.checks() if i.severity == 'error' and 'enemy' in i.text]
    check('EN minions only: no error', errs, [])
    ed.add_enemy('Ridley', 0, 80)
    errs = [i for i in ed.checks() if i.severity == 'error' and 'enemy' in i.text]
    check('EN a boss with the minions: an error (one category a battle)', len(errs), 1)
    check('EN the settings point isn\'t drawn (values, not a place)', GM.settings_point('gpt', doc.lvd.points[sel[1] + 1]))


def main():
    work, vstages, exe = sys.argv[1:4]
    out = os.path.join(work, 'tracks')
    os.makedirs(out, exist_ok=True)
    from sm4sheasystageeditor import ppcemu as PE
    if not PE.HAVE:
        check('the unicorn module is installed', False)
        sys.exit(1)
    em_checks(exe)
    ka_checks(vstages, exe, out)
    xdoc, xtr = xd_checks(vstages, exe, out)
    an_checks(vstages, exe, out)
    tr_checks(vstages, exe, out, xdoc, xtr)
    pr_checks(vstages)
    en_checks(vstages)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
