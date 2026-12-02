#!/usr/bin/env python3
"""G8. (1.16) The window's transforming stages: Castle Siege opened (its own code run for its whole cycle), the Forms
panel (its three forms and the connecting platform, where each is, its lvd file, what it does in game), the timeline's
labelled spans, the viewport drawing one form at a time with its live lvd record, a form switched off and back (undo),
Go to, Mushroom Kingdom U in the middle of an area change, Kalos with one event forced (Preview alone), the bake into
the clone, and the screenshots 77 - 83. Needs PySide6, unicorn and a display (run_all runs it under xvfb-run,
python -I).

  python3 v116_gui_test.py PROJECT WORK CROSS_F.rpx [SHOTS]"""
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
    os.environ.pop('SM4SHEASYSTAGEEDITOR_FRAMES', None)
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, 'settings', '.sm4sheasystageeditor.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        os.unlink(path)
    os.environ['SM4SHEASYSTAGEEDITOR_SETTINGS'] = path
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication, QMessageBox
    app = QApplication(sys.argv[:1])   # noqa: F841

    def box(*a, **_k):
        return QMessageBox.Yes
    for name in ('warning', 'question', 'information', 'critical'):
        setattr(QMessageBox, name, staticmethod(box))
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import settings as SET
    from sm4sheasystageeditor.gui import shots as SH
    from sm4sheasystageeditor.gui.mainwindow import MainWindow
    s = SET.load()
    s['last.exe'] = exe
    SET.save(s)
    w = MainWindow()
    w.resize(1600, 1000)
    w.show()
    SH.pump(300)
    w.open_project_path(project, pick=False)
    SH.pump(300)
    logs = []
    w.log = (lambda f: (lambda t: (logs.append(str(t)), f(t))[1]))(w.log)
    v = w.view

    def shot(name, widget=None):
        SH.pump(300)
        (widget or w).grab().save(os.path.join(shots, name + '.png'))

    def drawn(doc, n, f):
        p = doc.parts.get(n)
        if p is None:
            return None
        pm = RD.PartModel(p)
        return any(m is not None for m in (RD.instance_mats(pm, f) or [None]))

    # ---- Castle Siege: its whole cycle
    w.load_stage('vanilla', 'XEmblem')
    SH.pump(300)
    doc = w.ed.doc
    tr = getattr(doc, 'preview_track', None)
    check('XE Castle Siege opened: its own code run for its whole cycle (%s frames, %s)' % (
        getattr(tr, 'frames', None), getattr(tr, 'status', None)), (tr is not None and tr.frames == 11000,
                                                                   getattr(tr, 'status', None)), (True, 'ok'))
    w.show_forms()
    SH.pump(300)
    fp = w.forms_panel
    rows = [fp.tree.topLevelItem(i).text(1) for i in range(fp.tree.topLevelItemCount())]
    check('XE the Forms panel lists its three forms and the connecting platform (%s)' % rows,
          (len(rows), rows[0].startswith('Castle exterior'), rows[2].startswith('Lava room')), (4, True, True))
    lv = [fp.tree.topLevelItem(i).text(3) for i in range(3)]
    check('XE each form\'s lvd file shown', lv, ['XEmblem00.lvd', 'XEmblem01.lvd', 'XEmblem02.lvd'])
    sp = [e for e in w.timeline.els if e.kind == 'spans']
    check('XE the timeline has the forms as labelled spans (%s)' % [len(e.spans) for e in sp],
          bool(sp) and len(sp[0].spans) == 5 and v.length == 11000)
    v.cam.side = True
    w.act_view3d.setChecked(True)
    v.frame_all()
    names = (('77_castle_siege_exterior', 1200, 'stc_S00_outside_set', 'XEmblem00.lvd'),
             ('78_castle_siege_throne_room', 4000, 'stc_S01_ashiba_set', 'XEmblem01.lvd'),
             ('79_castle_siege_lava_room', 6800, 'stc_S02_hashira_set', 'XEmblem02.lvd'))
    for shot_name, f, part, lvd in names:
        v.seek(f)
        SH.pump(300)
        others = [n for _s, _f, n, _l in names if n != part]
        check('XE frame %d: %s drawn, the other forms\' not, the live lvd %s' % (f, part, lvd),
              (drawn(doc, part, f), [drawn(doc, n, f) for n in others], (getattr(v, 'live_shown', '') or '')
               .split('/')[-1]), (True, [False, False], lvd))
        shot(shot_name)
    v.seek(2620)
    SH.pump(300)
    check('XE frame 2620 (the change): the exterior sinking, the connecting platform shown',
          (drawn(doc, 'dyr_Tsunagi_set', 2620), drawn(doc, 'stc_S00_outside_set', 2620)), (True, True))
    shot('80_castle_siege_changing')
    it = fp.select('form2')
    it.setCheckState(0, Qt.Unchecked)
    SH.pump(300)
    check('XE the lava room switched off in the panel: the playback %d frames shorter, its parts not drawn' % 2778,
          (v.length, drawn(doc, 'stc_S02_hashira_set', 6800)), (11000 - 2778, False))
    shot('81_forms_panel', w)
    w.ed.undo()
    w.after_forms()
    SH.pump(200)
    check('XE undo: the lava room back', v.length, 11000)
    fp.select('form2')
    fp.go_to()
    SH.pump(200)
    check('XE Go to: the lava room\'s first frame', int(v.frame), 5408)
    rep = w.bake_forms(ask=False)
    SH.pump(300)
    check('XE bake into the clone: parts baked, the lvd schedule, the view plays them as the clone will',
          (rep is not None and len(rep['baked']) >= 15, rep['schedule'] if rep else None,
           getattr(doc, 'preview_track', None) is None), (True, [(0, 1), (2757, 2), (5535, 0)], True))
    w.ed.undo()
    # ---- Mushroom Kingdom U: in the middle of its first area change
    os.environ['SM4SHEASYSTAGEEDITOR_FRAMES'] = '3600'
    w.load_stage('vanilla', 'MarioU')
    SH.pump(300)
    doc = w.ed.doc
    tr = doc.preview_track
    check('MU Mushroom Kingdom U opened (%s frames): its area changes (S01 -> S02) at %s' % (
        tr.frames, tr.lvd['record'].f[1:2].tolist() if 'record' in tr.lvd else None),
        [int(x) for x in tr.lvd['record'].f[1:2]] if 'record' in tr.lvd else None, [2703])
    v.frame_all()
    v.seek(2850)
    SH.pump(300)
    check('MU frame 2850: the old area (S01) sinking and the new one (S02) rising, both drawn; Kamek gone',
          (drawn(doc, 'stc_S01_stg_set', 2850), drawn(doc, 'stc_S02_stg_set', 2850), drawn(doc, 'dys_Kameck_set',
                                                                                           2850)),
          (True, True, False))
    shot('82_mushroom_kingdom_u_changing_area')
    v.seek(2450)
    SH.pump(200)
    check('MU frame 2450: Kamek drawn (placed by its code, not at the origin)', drawn(doc, 'dys_Kameck_set', 2450))
    # ---- Kalos: one event forced
    os.environ['SM4SHEASYSTAGEEDITOR_FRAMES'] = '900'
    w.load_stage('vanilla', 'Kalos')
    SH.pump(300)
    doc = w.ed.doc
    w.show_forms()
    w.forms_panel.select('room2_team')
    w.forms_panel.preview_alone()
    SH.pump(300)
    tr = doc.preview_track
    sp = tr.shown_spans('dys_whaloh_set') if tr is not None else []
    check('KA Preview alone: the Water room\'s team forced (a short run of its code, %d words written): Wailord '
          'shown from %s' % (len(tr.pokes) if tr else 0, sp[:1]), bool(sp) and bool(tr.pokes))
    f = sp[0][0] + 240 if sp else 0
    v.seek(tr.played(f) if tr else 0)
    v.cam.side = False
    w.act_view3d.setChecked(False)
    v.frame_all()
    SH.pump(300)
    check('KA at frame %d: Wailord and the water bridges drawn; Ho-Oh, the fire pillars, the steel room\'s hanging '
          'platforms and the Dragon statue not' % f,
          (drawn(doc, 'dys_whaloh_set', f), drawn(doc, 'dyr_W02_joint_bridge_set', f),
           [drawn(doc, n, f) for n in ('dys_houou_set', 'dyr_F01_FIRE_SIDE_set', 'dyr_S03__YAKUMONO_steelA_set',
                                       'dys_D04_DragonStatue_Head_set')]),
          (True, True, [False, False, False, False]))
    shot('83_kalos_water_room_team')
    w.forms_panel.full_cycle()
    SH.pump(200)
    check('KA Full cycle: the stage\'s own run back (no word written)', not doc.preview_track.pokes)
    w.close()
    print('%d failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
