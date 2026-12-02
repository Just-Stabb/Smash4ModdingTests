#!/usr/bin/env python3
"""G6. (1.14) The window's 1.14: a game stage's own code run for its preview when it opens (75m: its lifts, their
collisions, Donkey Kong, its fire and digits; Kalos: the hall platforms rising), the timeline's element, Settings' switch,
the gimmick looks (Stage > Add gimmick > Water / Ladder: the dialog, "No model" first, a look previewed fitted to the
gimmick, added and attached), enemy spawns (Stage > Add gimmick > Enemies: Properties' values) and the screenshots 61 -
66. Needs PySide6, unicorn and a display (run_all runs it under xvfb-run, python -I).

  python3 v114_gui_test.py PROJECT WORK CROSS_F.rpx [SHOTS]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)
sys.path.insert(0, HERE)
FAILS = []


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    project, work, exe = sys.argv[1:4]
    shots = sys.argv[4] if len(sys.argv) > 4 else os.path.join(work, 'shots')
    os.makedirs(shots, exist_ok=True)
    os.environ['SM4SHEASYSTAGEEDITOR_SYNC'] = '1'
    os.environ['SM4SHEASYSTAGEEDITOR_EMULATE'] = '1'
    os.environ['SM4SHEASYSTAGEEDITOR_FRAMES'] = '900'
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    from PySide6.QtWidgets import QApplication, QMessageBox
    app = QApplication(sys.argv[:1])

    def box(*a, **_k):
        return QMessageBox.Yes
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(box))
    from sm4sheasystageeditor import hazardview as HV
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import settings as SET
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    s = SET.load()
    s['last.exe'] = exe
    SET.save(s)
    w = MainWindow()
    w.resize(1500, 950)
    w.show()
    SH.pump(300)
    w.open_project_path(project, pick=False)
    SH.pump(300)
    logs = []
    w.log = (lambda f: (lambda t: (logs.append(str(t)), f(t))[1]))(w.log)
    v = w.view

    def shot(name, widget=None):
        SH.pump(250)
        (widget or w).grab().save(os.path.join(shots, name + '.png'))

    have = set(w.project.vanilla_stages('melee'))
    # ---- 75m: its code run when it opens
    if 'XDonkey' in have:
        w.load_stage('vanilla', 'XDonkey')
        SH.pump(300)
        doc = w.ed.doc
        tr = getattr(doc, 'preview_track', None)
        check('XD 75m opened: its own code run for its preview (%s frames, %s)' % (
            getattr(tr, 'frames', None), getattr(tr, 'status', None)), (tr is not None and tr.frames == 900,
                                                                       getattr(tr, 'status', None)), (True, 'ok'))
        line = [x for x in logs if 'the stage\'s own code (emulated' in x]
        check('XD the log says what it did', bool(line))
        el = [e for e in w.timeline.els if e.label.startswith('Stage code (emulated)')]
        check('XD the timeline lists it (%s), the playbar as long' % (el[0].label if el else None),
              bool(el) and v.length >= 900)
        lift = doc.parts['stc_StgDonkey_Elevator_set']
        pm = RD.PartModel(lift)
        a, b = RD.instance_mats(pm, 30), RD.instance_mats(pm, 330)
        check('XD the six lifts drawn where its code has them, moving (frame 30 / 330)',
              (len(a), len(b), [round(float(m[1, 3]), 1) for m in a] != [round(float(m[1, 3]), 1) for m in b]),
              (6, 6, True))
        hid = {n for n in doc.parts if doc.scene.hidden('part:' + n)}
        check('XD its fire and its digits shown now (its code moves them), nothing stacked at the origin',
              {'dyr_StgDonkey_Fireball_set', 'stc_StgDonkey_Suuji_set'} & hid, set())
        check('XD the lifts\' collisions in the view', len([i for i in HV.items(doc, 100) if i['group'] == HV.GROUNDS]),
              6)
        v.cam.side = True
        w.act_view3d.setChecked(True)
        v.frame_all()
        v.seek(240)
        v.update()
        shot('61_75m_moved_by_its_code')
        v.seek(0)
        w.set_emulate(False)
        check('XD Settings > Run the stages\' own code off: the track dropped, 1.13\'s view',
              getattr(w.ed.doc, 'preview_track', 'x'), None)
        w.set_emulate(True)
        check('XD on again: from the cache', getattr(w.ed.doc, 'preview_track', None) is not None)
    else:
        check('XD 75m (skipped: not in the data folder)', True)
    # ---- Kalos: the hall platforms
    if 'Kalos' in have:
        w.load_stage('vanilla', 'Kalos')
        SH.pump(300)
        doc = w.ed.doc
        p = doc.parts.get('stc_B00_YAKUMONO_bighall_surinuke_set')
        pm = RD.PartModel(p) if p is not None else None
        y = [float(RD.instance_mats(pm, f)[0][1, 3]) if pm is not None and RD.instance_mats(pm, f) else None
             for f in (500, 700, 860)]
        check('KA Kalos: its hall platforms still at frame 500, rising at 700, up at 860 (%s)' % y,
              y[0] == 0.0 and 0.0 < (y[1] or 0) < (y[2] or 0))
        v.cam.side = False
        w.act_view3d.setChecked(False)
        v.frame_all()
        v.seek(700)
        v.update()
        shot('62_kalos_platforms_rising')
        v.seek(0)
    else:
        check('KA Kalos (skipped)', True)
    # ---- gimmick looks
    w.load_stage('vanilla', 'BattleField_f')
    SH.pump(300)
    doc = w.ed.doc
    os.environ['SM4SHEASYSTAGEEDITOR_LOOK'] = 'water.xdolpic'
    n0 = len(doc.parts)

    def place_here():
        # (1.17) a gimmick with a look follows the mouse until a click: one click at the view's middle, then stop
        if v.ghost is not None:
            t = v.cam.target
            w.place_ghost((round(float(t[0])), round(float(t[1]))))
            w.end_placement()
    v.cam.target[:] = [0.0, -20.0, 0.0]
    w.add_gimmick('water')
    SH.pump(400)
    place_here()
    dlg = getattr(w, '_look_dialog', None)
    if dlg is not None:
        check('PR the look dialog: "No model (gimmick only)" first, then the stages\' looks',
              [dlg.list.item(0).text(), dlg.list.count() > 1], ['No model (gimmick only)', True])
        SH.pump(600)
        shot('63_gimmick_look_dialog', dlg)
        dlg.close()
    added = [n for n in doc.parts if n not in ('stc_XDolpic_Suimen_set',)][:0]
    check('PR water with Delfino Plaza\'s sea: its model added and the water attached to it',
          ('stc_XDolpic_Suimen_set' in doc.parts, doc.scene.parent('shape:%d' % (len(doc.lvd.shapes) - 1))),
          (True, 'part:stc_XDolpic_Suimen_set'))
    _ = added
    os.environ['SM4SHEASYSTAGEEDITOR_LOOK'] = 'ladder.75m'
    v.cam.target[:] = [-60.0, 0.0, 0.0]
    w.add_gimmick('ladder')
    SH.pump(300)
    place_here()
    if getattr(w, '_look_dialog', None) is not None:
        w._look_dialog.close()
    check('PR a ladder with 75m\'s look', len(doc.parts), n0 + 2)
    os.environ['SM4SHEASYSTAGEEDITOR_LOOK'] = 'none'
    w.add_gimmick('spring')
    place_here()
    if getattr(w, '_look_dialog', None) is not None:
        w._look_dialog.close()
    check('PR a spring with no model (the default)', len(doc.parts), n0 + 2)
    del os.environ['SM4SHEASYSTAGEEDITOR_LOOK']
    v.cam.side = True
    w.act_view3d.setChecked(True)
    v.frame_all()
    v.update()
    shot('64_gimmicks_with_looks')
    # ---- enemies
    v.cam.target[:] = [-30.0, 10.0, 0.0]
    acts = {a.text(): a for a in w.enemy_acts}
    acts['Stalfos (Master Fortress)'].trigger()
    SH.pump(300)
    sel = w.ed.sel
    e = doc.lvd.points[sel[1]] if sel and sel[0] == 'gpt' else None
    check('EN Stage > Add gimmick > Enemies > Stalfos: a spawn selected', e is not None and
          (e.subname or '').startswith('_tag_ENM'))
    props = w.props
    spins = props.gim_spins
    check('EN Properties shows its values (interval, at most, first after, facing)',
          all(spins[f].isVisibleTo(props) for f in ('interval', 'most', 'first', 'facing')))
    spins['most'].setValue(3)
    SH.pump(100)
    from sm4sheasystageeditor import gimmicks as GM
    check('EN "At most" set in Properties', GM.enemy_values(doc.lvd, e)['most'] if e is not None else None, 3.0)
    shot('65_enemy_spawn_properties')
    acts['Ridley (Pyrosphere)'].trigger()
    SH.pump(200)
    w.run_checks()
    SH.pump(200)
    errs = [i for i in w.ed.checks() if i.severity == 'error' and 'enemy' in i.text]
    check('EN a boss with the minions: the checks say why', len(errs), 1)
    shot('66_enemy_checks')
    w.ed.undo()
    w.close()
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
