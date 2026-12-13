#!/usr/bin/env python3
"""Checks the select-screen face checks (port_check U3 portrait-ids, U4 css-faces; chara_layout.face_problems) and
add_stage.used_texture_ids on zlib-packed files.

  python3 tools/css_faces_test.py [CHARA_LM TEXLIST]

- used_texture_ids: a zlib-packed .nut's ids count as used, several folders joined with os.pathsep;
- U3: a package's chr_10 icon sharing a texture id with another chr_10 icon is an ERROR, two chr_00 files a WARN,
  unique ids nothing;
- with CHARA_LM / TEXLIST (ui/lumen/chara/): face_problems is clean for num_058 .. num_096 as given, and finds each
  fault put into num_066: face_008 at scale 0, face_049 off the screen, face_020 not placed, rep_lock_mc's face_049
  label on face_050's frame, texlist.lst without chara_face_rep_08.
"""
import os
import struct
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import add_stage  # noqa: E402
import chara_layout as CL  # noqa: E402
import port_check as PC  # noqa: E402

fails = 0


def check(what, got, want):
    global fails
    ok = got == want
    fails += not ok
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))


def fake_nut(*ids):
    return b'NTWU' + b''.join(b'\0' * 12 + b'GIDX' + b'\0\0\0\x10' + struct.pack('>I', t) for t in ids)


def write(root, rel, data):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(data)


with tempfile.TemporaryDirectory() as t:
    a, b = os.path.join(t, 'a'), os.path.join(t, 'b')
    write(a, 'replace/chr/chr_10/chr_10_Wario_01.nut', zlib.compress(fake_nut(0x2800161D)))
    write(b, 'replace/chr/chr_10/chr_10_Supamario_01.nut', fake_nut(0x2801000A))
    check('used_texture_ids: a zlib-packed file\'s id', add_stage.used_texture_ids(a), {0x2800161D})
    check('used_texture_ids: two folders', add_stage.used_texture_ids(os.pathsep.join([a, b])), {0x2800161D, 0x2801000A})

    def u3(files):
        root = os.path.join(t, 'pkg%d' % len(os.listdir(t)))
        for rel, data in files.items():
            write(root, rel, data)
        rep = PC.Report()
        PC.check_portrait_ids(PC.Install([root]), {}, rep)
        return sorted({(s, c) for s, c, _m in rep.items if s != 'INFO'})
    check('U3: unique ids', u3({'ui/replace/chr/chr_10/chr_10_Wario_01.nut': fake_nut(0x2800161D),
                                'ui/replace/chr/chr_10/chr_10_Supamario_01.nut': fake_nut(0x2801000A)}), [])
    check('U3: two chr_10 icons (one packed) share an id', u3({
        'ui/replace/chr/chr_10/chr_10_Wario_01.nut': zlib.compress(fake_nut(0x2800161D)),
        'ui/replace/append/chr/chr_10/chr_10_Lucas_01.nut': fake_nut(0x2800161D)}), [('ERROR', 'U3 portrait-ids')])
    check('U3: a chr_10 icon and a lumen chara image share an id', u3({
        'ui/replace/chr/chr_10/chr_10_Supamario_01.nut': fake_nut(0x28000001),
        'ui/lumen/chara/img-00001.nut': fake_nut(0x28000001)}), [('ERROR', 'U3 portrait-ids')])
    check('U3: two chr_00 files share an id', u3({
        'ui/replace/chr/chr_00/chr_00_Mario_01.nut': fake_nut(0x280008B0),
        'ui/replace/chr/chr_00/chr_00_Wario_01.nut': fake_nut(0x280008B0)}), [('WARN', 'U3 portrait-ids')])

if len(sys.argv) > 2:
    lm_data, tl = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read()
    tex = CL.texlist_names(tl)
    check('texlist: chara_face_rep_01 / 96', (tex.get('chara_face_rep_01'), tex.get('chara_face_rep_96')), (3, 98))
    lm = CL.Lm(lm_data)
    labels = {v: k for k, v in lm.frames()[1].items()}
    check('face_problems clean for every count in the file (58 ..)',
          [n for n in range(58, 97) if 'num_%03d' % n in labels and CL.face_problems(lm, n, tex)], [])

    def key_place(lm, n, k):
        """the keyframe placement tag index of face_k at num_n"""
        f = labels['num_%03d' % n]
        st = lm.simulate()[f]
        d = [d for d, e in st.items() if e['name'] == 'face_%03d' % k][0]
        return [i for i in lm.keyframes()[f] if lm.tags[i][0] == CL.T_PLACE and CL.words(lm.tags[i][1])[5] >> 16 == d][0]

    def faulty(fn):
        m = CL.Lm(lm_data)
        fn(m)
        return CL.face_problems(CL.Lm(m.data()), 66, tex)

    def set_matrix(k, row):
        def fn(m):
            i = key_place(m, 66, k)
            w = CL.words(m.tags[i][1])
            w[7] = CL.append_rows(m.tags[m.ti[CL.T_TRANSFORMS]], [row], 6)[0]
            m.tags[i][1] = CL.pack(w)
        return fn
    check('face_008 at scale 0', [e[:22] for e in faulty(set_matrix(8, (0, 0, 0, 0, 48.7, -156.5)))],
          ['face_008: scale 0 (0, ', ])
    check('face_049 off the screen', [e[:27] for e in faulty(set_matrix(49, (0.75, 0, 0, 0.75, 1500, 80.9)))],
          ['face_049: centre (1500, 81)'])

    def unplace(m):
        i = key_place(m, 66, 20)
        m.tags[i][0] = 0xF014                       # an inert tag in its place: the keyframe no longer places face_020
    check('face_020 not placed', [e for e in faulty(unplace) if e.startswith('face_020')],
          ['face_020: not placed in the keyframe (no portrait)'])

    def relabel(m):
        lock = [c for c, _m, name in CL.first_frame(m, CL.char_tags(m)[0x1ae]) if name == 'rep_lock_mc'][0]
        labs, _fr, _k = CL.sprite_frames(m, lock)
        i = CL.char_tags(m)[lock] + 1
        while m.tags[i][0] == CL.T_LABEL:
            w = CL.words(m.tags[i][1])
            if m.sy[w[0]] == 'face_049':
                w[1] = labs['face_050']
                m.tags[i][1] = CL.pack(w)
            i += 1
    check('rep_lock_mc face_049 on face_050\'s frame', [e for e in faulty(relabel)],
          ['face_049: rep_lock_mc frame face_049 shows atlas [52], chara_face_rep_49 is atlas 51'])
    tex2 = {('x' if k == 'chara_face_rep_08' else k): v for k, v in tex.items()}
    check('texlist without chara_face_rep_08', [e for e in CL.face_problems(lm, 66, tex2) if 'texlist' in e],
          ['face_008: texlist.lst has no chara_face_rep_08 (nothing for the binder to replace)'])
else:
    print('(no CHARA_LM TEXLIST: the face_problems checks on a real chara.lm skipped)')

print('\n%s' % ('all ok' if not fails else '%d FAILED' % fails))
sys.exit(1 if fails else 0)
