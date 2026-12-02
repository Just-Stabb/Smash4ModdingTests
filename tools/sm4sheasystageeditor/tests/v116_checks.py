#!/usr/bin/env python3
"""(1.16) Checks: transforming / travelling stages (stagesim 1.16, forms.py, bake.py, Sm4shCloneTool 2.12's
stage_forms) and the copied rigged parts' fix, on the user's own files, python -I.

  python3 v116_checks.py WORK VANILLA_STAGES (a folder with melee/) CROSS_F.rpx

SC  Castle Siege's own code (stagesim 1.16: generator 0 seeded, GO, the motion stand-in, what is drawn, the lvd hooks):
    its form swaps at the research's frames (2651, 5408, 8186, 10959: the lvd record, the collision mask 1 << n, its
    form word +0x11D8), the connecting platform shown around each; forced (+0x11E0 = 1.0 at frames 10 and 600): form 1
    at 303, form 2 at 842;
KA  Kalos forced (the deck: Dragon first, the hall's counter, the legendary byte): the Dragon room at 330, Rayquaza shown
    from 771; the full run's rooms (Fire 911, Dragon 4093, Water 7391, Steel 10672) and its four legendaries;
MU  Mushroom Kingdom U forced: area S03 at 373 (its deck and timer), event 3 at 10; Pokemon Stadium 2 forced: Ground
    (record 4) at 554;
TR  the track's format: saved and read back the same, 1.14's arrays (mats / shown) as at() says, the spans left out of
    the playback (real / played frames), a part shown only while its form is;
FO  the forms of Castle Siege (3 forms, the platform), their spans, their lvd files, the bake's window (2651, 10959);
ED  the editor: a form switched off (its parts not drawn, its frames left out of the playback, the playback shorter),
    undo, the live lvd record at a frame, Go to;
BK  the bake (Castle Siege): parts baked into keys / their own .omo merged, a baked part drawn where the track has it,
    hidden where it is, the lvd schedule as general points read back;
GE  a stage clone of Castle Siege (the game's generic stage, StageBaseCafe, on its folder) with Sm4shCloneTool 2.12's
    forms part written in: the schedule switches the lvd record through the game's own calls (blast zone, camera range,
    only that record's collisions) and hands its boxes to the camera manager (a stand-in object with the game's vtable
    0x1011E1C8: its own setters and getters run; what the out-of-bounds checks read), every record's collisions on
    before it (the generic set-up's), vanilla Castle Siege untouched by the part;
CP  the user's report (copied animated parts stretched): two Kalos Pokemon and another stage's rigged animated part
    copied into Smashville at a click: every frame's posed vertices = the source's + the move (1.11 - 1.15 moved the
    vertices only), and the same from the files written and read back;
WA  the "can't be resolved" warnings on Castle Siege, Kalos and Mushroom Kingdom U: without the track (a clone's / 1.13's
    view), with 1.14's way (no track parts placed), with 1.16's track.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np  # noqa: E402

FAILS = []
CAVE = 0x01800000                   # (GE) a free page within a branch's reach of the game's code
CAM_PTR, CAM_VT = 0x10352470, 0x1011E1C8    # (GE) the camera manager's pointer and its vtable
CAM_RANGE, CAM_BLAST = 0x02D2AD24, 0x02D2AD9C   # its getters (+0xF4 the camera range, +0x10C blast zone i)


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def load(vstages, name):
    from sm4sheasystageeditor import stage as ST
    return ST.StageDoc.load(os.path.join(vstages, 'melee', name))


def series(s):
    return list(zip([int(f) for f in s.f], [int(v) for v in s.v]))


def sc_checks(vstages, exe, out):
    from sm4sheasystageeditor import stagesim as SS
    doc = load(vstages, 'XEmblem')
    tr = SS.make(doc, exe, folder=out)
    check('SC Castle Siege ran its cycle (%d frames, %s, %.0f s)' % (tr.frames, tr.status, tr.seconds),
          (tr.status, tr.frames), ('ok', SS.frames_for(doc)))
    check('SC its lvd record switched at the research\'s frames (0x0314AF98)', series(tr.lvd['record']),
          [(0, 0), (2651, 1), (5408, 2), (8186, 0), (10959, 1)])
    check('SC only that record\'s collisions on (0x0314B9D4: 1 << n)', series(tr.lvd['mask']),
          [(0, 1), (2651, 2), (5408, 4), (8186, 1), (10959, 2)])
    check('SC its form word +0x11D8 the same', series(tr.fields['form']),
          [(0, 0), (2651, 1), (5408, 2), (8186, 0), (10959, 1)])
    ts = tr.shown_spans('dyr_Tsunagi_set')
    check('SC the connecting platform shown around each swap (from ~100 before to ~125 after: %s)' % ts[:3],
          all(any(a < f < b and 80 <= f - a <= 120 and 100 <= b - f <= 140 for a, b in ts) for f in (2651, 5408, 8186)))
    s0 = tr.shown_spans('stc_S00_outside_set')
    check('SC the exterior shown in form 0 only (and while it sinks / rises: %s)' % s0, s0[0][0] == 0 and
          2651 <= s0[0][1] <= 2700 and len(s0) == 2)
    ft = SS.make(doc, exe, folder=out, frames=1200, pokes=[(10, 0x11E0, 0x3F800000), (600, 0x11E0, 0x3F800000)])
    check('SC forced (+0x11E0 = 1.0 at frames 10 and 600): form 1 at 303, form 2 at 842', series(ft.lvd['record']),
          [(0, 0), (303, 1), (842, 2)])
    return doc, tr


def ka_checks(vstages, exe, out):
    from sm4sheasystageeditor import forms as FO
    from sm4sheasystageeditor import stagesim as SS
    doc = load(vstages, 'Kalos')
    e = next(x for x in FO.entries(doc, SS.Track()) if x.key == 'room4_legend')
    ft = SS.make(doc, exe, folder=out, frames=1200, pokes=e.force)
    check('KA Kalos forced (the deck: Dragon first, the hall\'s counter at 600, the legendary byte +0x1AD6): the Dragon '
          'room at 330, Rayquaza from 771', (series(ft.fields['room'])[:2], ft.shown_spans('dys_rayquaza_set')[0][0],
                                            ft.shown_spans('stc_D04_DRAGONROOM_BG_set')[0][0]),
          ([(0, 0), (330, 4)], 771, 330))
    tr = SS.make(doc, exe, folder=out)
    rooms = series(tr.fields['room'])
    check('KA the full run (%d frames, seed 0x%08X): Fire at 911, Dragon at 4093, Water at 7391, Steel at 10672 (the '
          'research\'s)' % (tr.frames, tr.seed), rooms[1:8:2], [(911, 1), (4093, 4), (7391, 2), (10672, 3)])
    got = {p: (tr.shown_spans(p) or [(None,)])[0][0] for p in ('dys_houou_set', 'dys_manaphy_set', 'dys_registeel_set',
                                                                 'dys_rayquaza_set')}
    check('KA its four legendaries each shown in the run (Ho-Oh, Manaphy, Registeel, Rayquaza: %s)' % got,
          all(v is not None for v in got.values()))
    team = tr.shown_spans('dys_whaloh_set')
    check('KA Wailord (the Water room\'s team) shown only in the Water room (%s)' % team[:3],
          bool(team) and all(any(a <= x and y <= b for a, b in tr.fields['room'].spans(lambda v: v == 2, tr.frames))
                             for x, y in team))
    return doc, tr


def mu_checks(vstages, exe, out):
    from sm4sheasystageeditor import forms as FO
    from sm4sheasystageeditor import stagesim as SS
    doc = load(vstages, 'MarioU')
    es = {e.key: e for e in FO.entries(doc, SS.Track())}
    ft = SS.make(doc, exe, folder=out, frames=1500, pokes=es['area3'].force)
    check('MU Mushroom Kingdom U forced (its area deck, its timer +0x1140 = 1.0 after GO): S03 at 373',
          series(ft.fields['area']), [(0, 1), (373, 3)])
    ft = SS.make(doc, exe, folder=out, frames=600, pokes=es['event3'].force)
    check('MU its event 3 (icicles) forced (the event deck, the timer +0x1144): at frame 10', series(ft.fields['event'])
          [:2], [(0, 0), (10, 3)])
    xd = load(vstages, 'XStadium')
    xe = {e.key: e for e in FO.entries(xd, SS.Track())}
    ft = SS.make(xd, exe, folder=out, frames=1200, pokes=xe['type4'].force)
    check('MU Pokemon Stadium 2 forced (its type deck, the Normal timer +0x1B88): Ground (record 4) at 554',
          series(ft.lvd['record']), [(0, 0), (554, 4)])


def tr_checks(tr, out):
    from sm4sheasystageeditor import stagesim as SS
    p = os.path.join(out, 'roundtrip.npz')
    tr.save(p)
    t2 = SS.Track.load(p)
    same = (t2.keys == tr.keys and t2.frames == tr.frames and series(t2.lvd['record']) == series(tr.lvd['record']) and
            all(np.array_equal(a, b) for a, b in zip(t2.mv, tr.mv)) and len(t2.grounds) == len(tr.grounds) and
            t2.ground_at(3000) == tr.ground_at(3000))
    check('TR the track saved and read back the same (keys, matrices, lvd records, grounds)', same)
    k = tr.keys.index(('stc_S01_ashiba_set', 0))
    fr = [0, 2700, 2800, 4000, 9000]
    a = [tr.at('stc_S01_ashiba_set', f) for f in fr]
    b = [None if not tr.shown[f, k] else tr.mats[f, k] for f in fr]
    check('TR 1.14\'s arrays (mats / shown) read from the changes as at() says',
          all((x[0] is None) == (y is None) and (y is None or np.allclose(x[0][:3, :4].ravel(), y)) for x, y in
              zip(a, b)))
    tr.set_skip([(5408, 8186)])
    check('TR a span left out of the playback: length %d, played 5408 shows recorded 8186, recorded 9000 is played %d'
          % (tr.length, tr.played(9000)), (tr.length, tr.real(5408), tr.played(9000), tr.real(tr.played(9000))),
          (tr.frames - 2778, 8186, 9000 - 2778, 9000))
    tr.set_skip([])


def fo_checks(doc, tr):
    from sm4sheasystageeditor import forms as FO
    es = FO.entries(doc, tr)
    check('FO Castle Siege: three forms and the connecting platform, their lvd files',
          [(e.key, e.kind, (FO.lvd_name(doc, e.lvd) or '').split('/')[-1]) for e in es],
          [('form0', 'form', 'XEmblem00.lvd'), ('form1', 'form', 'XEmblem01.lvd'), ('form2', 'form', 'XEmblem02.lvd'),
           ('tsunagi', 'transition', '')])
    check('FO their spans (recorded frames)', [e.spans[:2] for e in es[:3]],
          [[(0, 2651), (8186, 10959)], [(2651, 5408), (10959, 11000)], [(5408, 8186)]])
    check('FO the bake\'s window: one seamless cycle (into the throne room to the next time)', FO.bake_window(tr, es),
          (2651, 10959))
    return es


def ed_checks(doc, tr):
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import placement as PL
    ed = E.Editor(doc, log=lambda *a: None)
    ed.attach_track(tr)
    n0 = len(ed.undo_stack)
    ed.set_form_shown('form2', False)
    sp = doc.parts['stc_S02_hashira_set'].stage_pose
    check('ED the lava room switched off: its parts not drawn, its frames left out (playback %d frames), one undo step'
          % tr.length, (tr.length, 'stc_S02_hashira_set' in doc.forms_hidden,
                        all(m is None for m in sp['instances'](6000)), len(ed.undo_stack) - n0),
          (11000 - 2778, True, True, 1))
    check('ED the playback goes from the throne room to the castle where the lava room was (played 5407 / 5408: forms '
          '%s / %s)' % (tr.field_at('form', 5407), tr.field_at('form', 5408)),
          (tr.field_at('form', 5407), tr.field_at('form', 5408)), (1, 0))
    ed.undo()
    check('ED undo: the lava room back (the playback whole again)', (tr.length, 'stc_S02_hashira_set' in
                                                                       doc.forms_hidden), (11000, False))
    lv = ed.live_layout(3000)
    check('ED the live lvd record at frame 3000: XEmblem01.lvd (the throne room\'s camera, blast zone, collisions)',
          (lv['record'], lv['file'].split('/')[-1]), (1, 'XEmblem01.lvd'))
    check('ED Go to: the lava room\'s first frame', ed.form_frame('form2'), 5408)
    check('WA Castle Siege\'s warnings with the track: none', sorted(PL.unresolved(doc)), [])
    return ed


def bk_checks(ed, tr, vstages, exe):
    from sm4sheasystageeditor import bake as BK
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import placement as PL
    doc = ed.doc
    rep = BK.bake(ed)
    print('     BK %s' % BK.describe(rep)[:400])
    check('BK Castle Siege baked: 15 parts over its 8308-frame cycle, the schedule (records 1, 2, 0)',
          (len(rep['baked']) >= 15, rep['frames'], rep['schedule']), (True, 8308, [(0, 1), (2757, 2), (5535, 0)]))
    check('BK the schedule written as general points and read back', BK.read_schedule(doc.lvd),
          (8308, [(0, 1), (2757, 2), (5535, 0)]))
    fr = BK.frames_of(tr, doc)
    bad = []
    for name, src in (('dyr_S01_ashiba_set', 'stc_S01_ashiba_set'), ('dyr_S00_sun_set', 'dyr_S00_sun_set'),
                      ('dyr_S02_hashira_set', 'stc_S02_hashira_set')):
        p = doc.parts.get(name)
        if p is None:
            bad.append('%s missing' % name)
            continue
        pm = RD.PartModel(p)
        for k in (0, 60, 2700, 2757 + 40, 5600, 8000):
            want = tr.at(src, fr[k], played=False)
            mats = pm.bone_matrices(k)
            root = mats[0] if mats else None
            vis = RD.mta_entries(p.files['model.mta'], p.texture_ids())[1] if p.files.get('model.mta') else {}
            shown = True
            if vis:
                _n, ks = next(iter(vis.values()))
                st = 1
                for f, s_ in ks:
                    if f <= k:
                        st = s_
                shown = bool(st)
            if (want[0] is None) != (not shown):
                bad.append('%s frame %d shown %s (track %s)' % (name, k, shown, want[0] is not None))
                continue
            if want[0] is not None and root is not None:
                rest = np.linalg.inv(np.asarray(__import__('sm4sheasystageeditor.formats', fromlist=['x'])
                                                .bone_worlds(p.bones())[0]))
                got = root @ rest
                exp = want[0]
                if p.animation() is not None and src == name:
                    exp = None                # (its own animation in it too: the place checked through the vertices)
                if exp is not None and np.abs(got[:3, 3] - exp[:3, 3]).max() > 0.05:
                    bad.append('%s frame %d at %s (track %s)' % (name, k, np.round(got[:3, 3], 2),
                                                                np.round(exp[:3, 3], 2)))
    check('BK the baked parts drawn where (and when) the track has them (the throne room\'s floor, the sun, the lava '
          'room\'s pillars)', bad, [])
    check('BK no warning left on the baked stage', sorted(PL.unresolved(doc)), [])
    return rep


def ge_checks(vstages, exe, rep):
    """the generic stage on Castle Siege's folder with the forms part's code written in"""
    from sm4sheasystageeditor import _paths  # noqa: F401
    from sm4sheasystageeditor import ppcemu as PE
    from sm4sheasystageeditor import stagesim as SS
    from sm4shclonetool import stage_forms as SF
    doc = load(vstages, 'XEmblem')
    sched = {'cycle': 600, 'entries': [(0, 0), (200, 1), (400, 2)]}
    reg = {'fighters': [], 'stages': [{'name': 'CloneSiege', 'kind': 0x80, 'forms': sched}]}
    m = PE.Machine(exe)
    lo = CAVE                        # (the tool's code space lies in the emulator's import range: the part assembled
    hi = lo + SF.SIZE                # for a free page below the game's code instead, the same code)
    m.mu.mem_map(lo, SF.SIZE)
    words, info = SF.build(m.w, reg['stages'], lo, hi)
    for a, w in words.items():
        m.setw(a, w)
    cam = m.alloc(0x800)             # the camera manager stood in for by an object with its vtable (its own code runs)
    m.setw(cam, CAM_VT)
    m.setw(CAM_PTR, cam)
    sim = SS.Sim(m, doc, kind=SS.GENERIC_KIND, fixes=True)
    st = sim.start()
    for o in (0x334, 0x338, 0x33C, 0x340):     # the stage's camera scales (its stprm's, not loaded here): 1.0
        m.setw(st + o, 0x3F800000)
    mgr = sim.mgr
    base_g, n = m.w(mgr + 0x14), m.w(mgr + 0xC)

    def on():
        return [i for i in range(n) if m.b(base_g + 0x88 * i + 0x68)]

    def boxes():                     # the stage's blast zone (+0xE8) and camera range (+0xF8)
        return [round(x, 1) for x in struct.unpack('>8f', m.read(st + 0xE8, 32))]

    def cam_boxes():                 # the camera manager's (what the camera and the out-of-bounds checks read)
        return [round(x, 1) for x in struct.unpack('>4f', m.read(m.call(CAM_BLAST, cam, 0), 16)) +
                struct.unpack('>4f', m.read(m.call(CAM_RANGE, cam), 16))]
    m0 = PE.Machine(exe)             # the generic stage without the part: every record's collisions on
    s0 = SS.Sim(m0, doc, kind=SS.GENERIC_KIND, fixes=True)
    s0.start()
    b0, n0 = m0.w(s0.mgr + 0x14), m0.w(s0.mgr + 0xC)
    all_on = [i for i in range(n0) if m0.b(b0 + 0x88 * i + 0x68)]
    m.setw(st, 0x80)                 # the stage's kind (the generic stage's +0, as the game's factory leaves it)
    rows = info['labels']['fm_rows']
    for r in range(2):               # a new match: the constructor's hook (the rows' clocks)
        m.setw(rows + 24 * r + 16, 0)
        m.setw(rows + 24 * r + 20, 0xFFFFFFFF)
    seen = []
    last = None
    for f in range(1, 1300):
        sim.frame()
        cur = (sim.lvd_state['record'], sim.lvd_state['mask'], tuple(on()), tuple(boxes()))
        if cur[:2] != (last[:2] if last else None):
            seen.append((f, cur[0], cur[1], len(cur[2]), cur[3][:4], cur[3], tuple(cam_boxes())))
        last = cur
    print('     GE %s' % [s[:5] for s in seen])
    check('GE the generic stage (a clone) has every record\'s collisions on after its set-up (%d grounds)' % len(all_on),
          len(all_on), 11)
    want = [(1, 0, 1), (201, 1, 2), (401, 2, 4), (601, 0, 1), (801, 1, 2), (1001, 2, 4), (1201, 0, 1)]
    check('GE the forms part switches the record on its schedule through the game\'s calls (frame, record, collision '
          'mask), twice round', [(f, r, mk) for f, r, mk, *_x in seen], want)
    check('GE each switch: that record\'s blast zone (XEmblem0N.lvd\'s) and only its grounds (3 / 5 / 3)',
          [(nn, b[0]) for _f, _r, _m, nn, b, *_x in seen[:3]], [(3, -210.0), (5, -180.0), (3, -230.0)])
    lvd = [(-210.0, 210.0, 180.0, -115.0, -150.0, 150.0, 130.0, -50.0),     # XEmblem00 / 01 / 02.lvd: blast zone,
           (-180.0, 180.0, 200.0, -40.0, -120.0, 120.0, 150.0, -20.0),      # camera range
           (-230.0, 230.0, 180.0, -135.0, -170.0, 170.0, 130.0, -60.0)]
    check('GE each switch: the camera manager holds that record\'s blast zone and camera range (its getters +0x10C, '
          '+0xF4: what the camera and the out-of-bounds checks read), the same as the stage\'s, twice round',
          [(f, r, cb == sb, cb) for f, r, _m, _n, _b, sb, cb in seen],
          [(f, r, True, lvd[r]) for f, r, _m in want])
    m2 = PE.Machine(exe)
    lo2 = CAVE
    m2.mu.mem_map(lo2, SF.SIZE)
    for a, w in SF.build(m2.w, reg['stages'], lo2, lo2 + SF.SIZE)[0].items():
        m2.setw(a, w)
    from sm4sheasystageeditor import stagesim as SS2
    vt = SS2.record(doc, machine=m2, frames=3000)
    check('GE vanilla Castle Siege with the part in: its own swaps as before (2651), nothing of the schedule',
          series(vt.lvd['record']), [(0, 0), (2651, 1)])


def cp_checks(vstages, work):
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import stage as ST
    src = load(vstages, 'Kalos')
    dst = load(vstages, 'XVillage')
    other = None
    for nm in sorted(os.listdir(os.path.join(vstages, 'melee'))):
        if nm in ('Kalos', 'XVillage') or other is not None:
            continue
        try:
            d = load(vstages, nm)
        except Exception:           # noqa: BLE001
            continue
        for pn, p in sorted(d.parts.items()):
            if p.animation() is None or not p.files.get('model.vbn') or not pn.startswith('dys_'):
                continue
            pm = RD.PartModel(p)
            if any(getattr(b, 'skin', None) is not None for b in pm.batches) and len(pm.bones) > 4:
                other = (d, pn)
                break
    ed = E.Editor(dst, log=lambda *a: None)
    rep = ed.copy_parts(src, ['dys_pochama_set', 'dys_pokabu_set'], at=(30.0, 20.0))
    d = np.r_[rep['offset'], 0.0]
    pairs = [(src.parts[a], dst.parts[b], d) for a, b in rep['parts']]
    if other is not None:
        rep2 = ed.copy_parts(other[0], [other[1]], at=(-40.0, 30.0))
        pairs.append((other[0].parts[other[1]], dst.parts[rep2['parts'][0][1]], np.r_[rep2['offset'], 0.0]))

    def posed(part, f):
        pm = RD.PartModel(part)
        mats = pm.bone_matrices(f)
        out = []
        for b in pm.batches:
            if getattr(b, 'skin', None) is not None:
                out.append(pm.skinned(b, mats)[0])
            elif b.bone >= 0 and mats:
                v = b.verts[:, :3].astype(np.float64)
                out.append(v @ mats[b.bone][:3, :3].T + mats[b.bone][:3, 3])
            else:
                out.append(b.verts[:, :3])
        return np.concatenate(out).astype(np.float64)
    worst = 0.0
    for a, b, dd in pairs:
        n = a.animation().frames if a.animation() is not None else 1
        for f in range(0, n, max(1, n // 12)):
            worst = max(worst, float(np.abs(posed(b, f) - dd - posed(a, f)).max()))
    check('CP two Kalos Pokemon and %s copied into Smashville at a click: every posed vertex = the source\'s + the move '
          '(worst %.4f; 1.15: tens of units)' % (other[1] if other else '(no other rigged part found)', worst),
          worst < 0.01 and other is not None)
    out = os.path.join(work, 'cp_stage')
    files = dst.save(out)
    back = ST.StageDoc.load(out, dst.name, 'melee')
    worst2 = 0.0
    for a, b, dd in pairs:
        bb = back.parts[b.name]
        n = a.animation().frames
        for f in range(0, n, max(1, n // 12)):
            worst2 = max(worst2, float(np.abs(posed(bb, f) - dd - posed(a, f)).max()))
    check('CP the same from the files written (model.nud, model.vbn, the .omo files: %d files) and read back (worst '
          '%.4f)' % (len(files), worst2), worst2 < 0.01)


def wa_checks(vstages, exe, out):
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import placement as PL
    from sm4sheasystageeditor import stagesim as SS
    for name, most in (('Kalos', 0), ('MarioU', 0), ('XEmblem', 0)):
        doc = load(vstages, name)
        before = sorted(PL.unresolved(doc))
        tr = SS.make(doc, exe, folder=out)
        ed = E.Editor(doc, log=lambda *a: None)
        ed.attach_track(tr)
        after = sorted(PL.unresolved(doc))
        print('     WA %s: %d without the track (a clone\'s view): %s; %d with it: %s' % (
            name, len(before), ', '.join(before), len(after), ', '.join(after)))
        check('WA %s: the warnings its track resolves (%d -> %d)' % (name, len(before), len(after)),
              len(after) <= most)


def main():
    work, vstages, exe = sys.argv[1:4]
    out = os.path.join(work, 'tracks')
    os.makedirs(out, exist_ok=True)
    from sm4sheasystageeditor import ppcemu as PE
    if not PE.HAVE:
        check('the unicorn module is installed', False)
        sys.exit(1)
    doc, tr = sc_checks(vstages, exe, out)
    ka_checks(vstages, exe, out)
    mu_checks(vstages, exe, out)
    tr_checks(tr, out)
    fo_checks(doc, tr)
    ed = ed_checks(doc, tr)
    rep = bk_checks(ed, tr, vstages, exe)
    ge_checks(vstages, exe, rep)
    cp_checks(vstages, work)
    wa_checks(vstages, exe, out)
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
