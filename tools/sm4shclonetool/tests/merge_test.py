#!/usr/bin/env python3
"""(2.2) Patch packs and the merge on a vanilla master, end to end (merge.py, pack.py):

  python3 tools/sm4shclonetool/tests/merge_test.py WORK DATA VANILLA.rpx PNG_DIR [OLD_PACKAGE.zip]

Two projects built independently with the command line, each placing its clone after Fox, each with a stage, and
imports into the same vanilla fighters (Zero Suit Samus: a motion and a sound each; Fox: an effect and an article each;
B also into its own clone):
  A: fox -> foxclone (+ an imported PNG portrait: an own file its creator changed), BattleField_f -> CloneField
  B: szerosuit -> zssclone, BattleField_f -> CloneTwo (page 2); built by the OLD_PACKAGE's tool when given (a project
     of an older Sm4shCloneTool, exported by this one)
exported as packs, merged into an empty project in both orders, must each equal the project that built both sets in
that order, byte for byte: every file of INSTALL_TO_data*, the Sm4shCommand names / aliases, the registry, and every
executable output (the patched rpx, the SD / Aroma patch files, the Cemu pack with its registry file). Also: B merged
into project A = the same; the registry in the outputs (the Aroma file's meta, the Cemu pack's json) read back; a
name taken refused (nothing written); a merge that fails after the data replay, and one that fails at the executable,
leave the project byte for byte as it was (the rollback transaction); a damaged pack refused.
"""
import copy
import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)
from sm4shclonetool import _paths  # noqa: F401,E402
from sm4shclonetool import merge as MG  # noqa: E402
from sm4shclonetool import pack as PK  # noqa: E402
from sm4shclonetool import pac as PAC  # noqa: E402
from sm4shclonetool import patchset as PS  # noqa: E402
from sm4shclonetool import exe as X  # noqa: E402
from sm4shclonetool.session import Session  # noqa: E402

RES, FAILS = [], []


def check(what, got, want=True):
    ok = got == want
    RES.append('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    if not ok:
        FAILS.append(what)
    print(RES[-1], flush=True)
    return ok


def wav(path, seconds, channels, rate=44100, f0=440):
    with wave.open(path, 'wb') as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        n = int(seconds * rate)
        fr = [struct.pack('<%dh' % channels, *[int(12000 * min(1.0, i / 800.0, (n - i) / 800.0) *
                                                    math.sin(2 * math.pi * f * i / rate))
                                                for f in (f0, f0 * 1.5)[:channels]]) for i in range(n)]
        w.writeframes(b''.join(fr))


def steps(inp, png):
    return {
        'A1': ['build', '--fighter', 'fox:foxclone:ui_name=Foxclone,title=Fox Clone,after=Fox,weapons=blaster',
               '--stage', 'BattleField_f:CloneField:title=Clone Field',
               '--portrait', 'foxclone:chr_00:01=%s' % os.path.join(png, 'fox_chr_00_01.png')],
        'A2': ['import', '--motion', 'szerosuit:MergeSpinA=%s,copy=0x50' % os.path.join(inp, 'spin.omo'),
               '--effect', 'fox:szerosuit:5', '--sound', 'szerosuit:%s,alias=BeepA' % os.path.join(inp, 'beep.wav'),
               '--article', 'fox:gun2=szerosuit/paralyzer_bullet'],
        'B1': ['build', '--fighter', 'szerosuit:zssclone:ui_name=Zssclone,title=Zero Clone,after=Fox',
               '--stage', 'BattleField_f:CloneTwo:title=Clone Two,page=2'],
        'B2': ['import', '--motion', 'szerosuit:MergeIdleB=%s,loop=1' % os.path.join(inp, 'idle.omo'),
               '--effect', 'fox:szerosuit:2', '--sound', 'szerosuit:%s,alias=ChordB' % os.path.join(inp, 'chord.wav'),
               '--sound', 'zssclone:%s,alias=BeepZ' % os.path.join(inp, 'beep2.wav'),
               '--effect', 'zssclone:szerosuit:11,name=PtcZsscloneMerge',
               '--article', 'fox:gun3=szerosuit/paralyzer_bullet'],
    }


def cli(tool, data, exe, out, args, logf):
    cmd = [sys.executable, os.path.join(tool, 'cli.py'), args[0], '--data', data, '--exe', exe, '--out', out,
           '--exe-output', 'all'] + args[1:]
    with open(logf, 'a') as f:
        f.write('$ %s\n' % ' '.join(cmd))
        f.flush()
        rc = subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT)
    return rc


def tree(out):
    """{relative path: sha1} of what a project folder delivers (README.txt, the project file and the merge report
    left out: dates, history)"""
    skip = {'README.txt', 'sm4shclonetool_project.json', 'merge_report.txt', 'merge_report.json'}
    got = {}
    for root, ds, fs in os.walk(out):
        ds[:] = [d for d in ds if not d.startswith('.sm4shclonetool')]
        for f in fs:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, out).replace(os.sep, '/')
            if rel in skip:
                continue
            got[rel] = hashlib.sha1(open(p, 'rb').read()).hexdigest()
    return got


def everything(out):
    """{relative path: sha1} of every file of the folder (for the rollback checks)"""
    got = {}
    for root, _ds, fs in os.walk(out):
        for f in fs:
            p = os.path.join(root, f)
            got[os.path.relpath(p, out)] = hashlib.sha1(open(p, 'rb').read()).hexdigest()
    return got


def diff(a, b):
    return sorted(set(k for k in set(a) | set(b) if a.get(k) != b.get(k)))


def registry(out):
    return json.load(open(os.path.join(out, 'sm4shclonetool_project.json')))['registry']


def run(work, data, exe, png, old_zip=None):
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work)
    logf = os.path.join(work, 'merge_log.txt')
    inp = os.path.join(work, 'in')
    os.makedirs(inp)
    zroot = os.path.join(data, 'fighter', 'szerosuit')
    zp = PAC.Pac.load(os.path.join(zroot, 'motion', 'body', 'main.pac'))
    open(os.path.join(inp, 'spin.omo'), 'wb').write(zp.get('FitSZerosuitBodyMainC00Attack11.omo'))
    open(os.path.join(inp, 'idle.omo'), 'wb').write(zp.get('FitSZerosuitBodyMainA00Wait1.omo'))
    wav(os.path.join(inp, 'beep.wav'), 0.3, 1)
    wav(os.path.join(inp, 'beep2.wav'), 0.25, 1, f0=550)
    wav(os.path.join(inp, 'chord.wav'), 0.3, 2, 48000)
    st = steps(inp, png)
    old_tool = None
    if old_zip and os.path.exists(old_zip):
        old_tool = os.path.join(work, 'old_tool')
        zipfile.ZipFile(old_zip).extractall(old_tool)
        old_tool = os.path.join(old_tool, next(d for d in os.listdir(old_tool)
                                               if os.path.exists(os.path.join(old_tool, d, 'cli.py'))))
    P = lambda n: os.path.join(work, n)  # noqa: E731

    def project(name, order, tool=TOOL):
        out = P(name)
        rcs = [cli(tool, data, exe, out, st[k], logf) for k in order]
        return out, rcs
    # ---------------------------------------------------------------- the two projects, the sequential ones
    a, rc_a = project('A', ['A1', 'A2'])
    b, rc_b = project('B', ['B1', 'B2'], old_tool or TOOL)
    old_ver = json.load(open(os.path.join(b, 'sm4shclonetool_project.json')))['builds'][0]['tool']
    check('projects A (this tool) and B (%s) built: each with its clone at kind 0x41 / id 59, its stage at 0x38'
          % ('Sm4shCloneTool %s, an older version' % old_ver if old_tool else 'this tool'),
          (rc_a + rc_b, [(f['kind'], f['ui_id']) for f in registry(a)['fighters'] + registry(b)['fighters']],
           [x['cosmetic'] for x in registry(a)['stages'] + registry(b)['stages']]),
          ([0, 0, 0, 0], [(0x41, 59), (0x41, 59)], [0x38, 0x38]))
    # ---------------------------------------------------------------- export
    say = lambda _t: None  # noqa: E731
    sa = Session(data, a, exe, log=say)
    sb = Session(data, b, exe, log=say)
    pa, pb = P('A.s4pack'), P('B.s4pack')
    ma = PK.export(sa, pa, 'Pack A', 'tester', say)
    mb = PK.export(sb, pb, 'Pack B', 'tester', say)
    ra, rb = PK.read(pa), PK.read(pb)
    own_a = {k: e for k, e in ra['files'].items() if e['role'] == 'own'}
    edited_a = sorted(k for k, e in own_a.items() if e.get('edited'))
    art = [k for k in edited_a if '/gun2' in k]
    check('pack A: its own files; changed from what the records make: the PNG portrait, and the imported article\'s '
          'folders (%d files: the importer\'s, carried as they are) (%d own)' % (len(art), len(own_a)),
          ([k.rsplit('/', 1)[-1] for k in edited_a if k not in art], len(art) > 0), (['chr_00_Foxclone_01.nut'], True))
    check('pack A / B: placement read back (each clone after Fox, id 10), no hand edit to a shared file, the import '
          'sources of vanilla Zero Suit Samus carried', (ra['placement'], rb['placement'],
                                             sum(1 for e in list(ra['files'].values()) + list(rb['files'].values())
                                                 if e['role'] == 'shared_edit'),
                                             any(e['role'] == 'replay' and '/fighter/szerosuit/' in k for k, e in
                                                 rb['files'].items())),
          ({'foxclone': {'after': 10}}, {'zssclone': {'after': 10}}, 0, True))
    check('pack B (from an older version\'s project): its registry as authored, the format fields defaulted',
          ([f['name'] for f in rb['registry']['fighters']], rb['format'], rb['raw'], rb['fixed_ids']),
          (['zssclone'], 1, [], False))
    _ = (ma, mb)
    # ---------------------------------------------------------------- merge = a sequential build, both orders
    for order, packs, seq_steps in (('A, B', [pa, pb], ['A1', 'A2', 'B1', 'B2']),
                                    ('B, A', [pb, pa], ['B1', 'B2', 'A1', 'A2'])):
        tag = order.replace(', ', '')
        seq, rcs = project('seq' + tag, seq_steps)
        m = P('merged' + tag)
        s = Session(data, m, exe, log=lambda t: open(logf, 'a').write(t + '\n'), exe_output='all')
        summary = MG.merge(s, packs, log=lambda t: open(logf, 'a').write(t + '\n'))
        ts, tm = tree(seq), tree(m)
        d = diff(ts, tm)
        outs = sorted({k.split('/')[0] for k in tm})
        check('merge %s = the project that built them in that order, byte for byte (%d files: %s; registry equal)%s'
              % (order, len(tm), ', '.join(outs), ' builds %s' % rcs if any(rcs) else ''),
              (d[:8], registry(seq) == registry(m)), ([], True))
        rep = summary['merged']['packs'][1]
        check('merge %s: the second pack\'s ids shifted (kind 0x41 -> 0x42, id 59 -> 60, cosmetic 0x38 -> 0x39, stage '
              'kind 0x80 -> 0x82), its imports into vanilla fighters renumbered after the first\'s' % order,
              (rep['maps']['kind'], rep['maps']['ui_id'], rep['maps']['cosmetic'], rep['maps']['stage_kind'],
               sorted((rep['maps'].get('imports') or {}).keys())),
              ({'65': 66}, {'59': 60}, {'56': 57}, {'128': 130}, ['effects', 'motions', 'sounds']))
        if tag == 'AB':
            # the registry in the outputs (2.2)
            pf = os.path.join(m, 'INSTALL_TO_sd', 'wiiu', 'sm4shclonetool', '%016X.patch' % PS.TITLE_IDS[0])
            ps = PS.read_plugin(open(pf, 'rb').read())
            cj = json.load(open(os.path.join(m, 'INSTALL_TO_cemu', 'graphicPacks', 'Sm4shCloneTool_Clones',
                                             PS.PACK_JSON)))
            check('the SD / Aroma patch file\'s meta and the Cemu pack\'s %s carry the registry (ids as built) and '
                  'the master it was built for' % PS.PACK_JSON,
                  ([f['kind'] for f in ps.meta['registry']['fighters']], ps.meta['master']['v288'],
                   cj['registry'] == ps.meta['registry'], cj['moduleMatches'][0]),
                  ([0x41, 0x42], X.inspect(exe).get('v288', False), True, '0x%08X' % PS.V288_CEMU_HASH))
            # B merged into project A itself (the project's own clones first)
            a2 = P('A_into')
            shutil.copytree(a, a2)
            s2 = Session(data, a2, exe, log=say, exe_output='all')
            MG.merge(s2, [pb], log=say)
            check('pack B merged into project A = the same (the project\'s own clones keep their ids and files)',
                  (diff(ts, tree(a2))[:8], registry(seq) == registry(a2)), ([], True))
            shutil.rmtree(a2)
        shutil.rmtree(seq)
        shutil.rmtree(m)
    # ---------------------------------------------------------------- refusals and the rollback
    t = P('target')
    shutil.copytree(a, t)
    before = everything(t)
    s = Session(data, t, exe, log=say, exe_output='all')
    err = None
    try:
        MG.merge(s, [pa], log=say)
    except MG.MergeError as e:
        err = str(e)
    check('a pack whose names are taken (pack A into project A): refused, the names and a free one suggested, nothing '
          'written', (err is not None and 'foxclone' in err and 'is taken' in err and 'CloneField' in err,
                      diff(before, everything(t))), (True, []))
    for where, target in (('after the data replay', '_shared_edits'), ('at the executable', 'build')):
        mod = MG if target == '_shared_edits' else X
        orig = getattr(mod, target)

        def boom(*_a, **_k):
            raise RuntimeError('a failure injected %s' % where)
        setattr(mod, target, boom)
        raised = None
        try:
            MG.merge(Session(data, t, exe, log=say, exe_output='all'), [pb], log=say)
        except RuntimeError as e:
            raised = str(e)
        finally:
            setattr(mod, target, orig)
        check('a merge that fails %s leaves the project byte for byte as it was (no snapshot, no unpacked pack left)'
              % where, (raised is not None, diff(before, everything(t))[:5]), (True, []))
    bad = P('bad.s4pack')
    with zipfile.ZipFile(pa) as zin, zipfile.ZipFile(bad, 'w') as zout:
        for n in zin.namelist():
            if not n.endswith('chr_00_Foxclone_01.nut') or not n.startswith('files/'):
                zout.writestr(n, zin.read(n))
    try:
        PK.read(bad)
        err = None
    except PK.PackError as e:
        err = str(e)
    check('a damaged pack (a listed file missing) is refused', err is not None and 'damaged' in err, True)
    for x in (t, a, b, bad, pa, pb):
        if os.path.isdir(x):
            shutil.rmtree(x)
        elif os.path.exists(x):
            os.unlink(x)
    if old_tool:
        shutil.rmtree(os.path.dirname(old_tool))


def main():
    work, data, exe, png = sys.argv[1:5]
    old = sys.argv[5] if len(sys.argv) > 5 else None
    run(work, data, exe, png, old)
    print('\n%d checks, %d failed' % (len(RES), len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
